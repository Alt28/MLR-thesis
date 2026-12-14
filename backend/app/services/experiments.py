"""The trainings of the website: saved files, revision checks, and calls to the Proposed Algorithm in src/.

    create()       upload          -> prepare_experiment()        Step 1, 2a, 2b
    _train_job()   Train button    -> run_experiment()            Step 2c to 7, then export_experiment() Step 8
    predict()      Test & Predict  -> predict_new_observations()  Step 2d, 5, 7

No formula is in this file. The algorithm is in src/proposed_algorithm.py.
"""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from threading import RLock
from zipfile import ZipFile, ZIP_DEFLATED
import json
import uuid
import joblib
import pandas as pd
from fastapi import HTTPException
from src.config import ResearchConfig, SCHEMA_VERSION, ROW_ID, PREDICTORS, TARGET
from src.proposed_algorithm import (predict_new_observations, prepare_experiment, require_training_declarations,
                                    run_experiment)
from src.step1_dataset_collection import (SOURCE_WARNINGS, dataset_mode, documented_units, load_prediction_dataset_bytes,
                                          source_declarations, transport_labels, transport_summary)
from src.step2_irregularity_detection import (apply_reviews, cap_to_bounds, control_training, predictor_bounds,
                                              review_fingerprint)
from src.step3_interaction_terms import choose_interaction_terms
from src.step4_5_training_and_prediction import MLRModels
from src.step6_model_evaluation import (INTERACTION_WAIT, TRADITIONAL_WAIT, classification_agreement, labeled_metrics,
                                        metrics, paired_error_tests)
from src.step7_station_classification import CLASSIFICATION_VERSION, StationClassifier, aggregate_station_scores
from src.step8_return_results import export_experiment, result_tables, save_figures, spreadsheet_safe


def now():
    return datetime.now(timezone.utc).isoformat()


def records(frame):
    return json.loads(frame.to_json(orient="records", double_precision=12))


# Recorded for flagged training observations the researcher did not individually correct or exclude.
DEFAULT_RETAIN_REASON = ("Retained by default: the value comes from the recorded source data and no correction or "
                         "exclusion was recorded; an IQR flag alone is not treated as a data error.")


def category_lists(result):
    features = getattr(result.models, "features", None)
    categories = getattr(features, "categories", {}) or {}
    return {col: [str(v) for v in values] for col, values in categories.items()}

class ExperimentStore:
    def __init__(self, root):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.sessions = {}
        self.lock = RLock()
        self.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="mlr-local")

    def close(self):
        self.executor.shutdown(wait=True)

    def directory(self, sid):
        try:
            if uuid.UUID(sid).hex != sid: raise ValueError()
        except (ValueError, AttributeError):
            raise HTTPException(404, "Experiment not found.")
        return self.root / sid

    def save(self, session):
        folder = self.directory(session["id"])
        modes, _ = transport_labels(session["prepared"].original, session["prepared"].config)
        session["transport_mode"] = next(iter(set(modes))) if len(set(modes)) == 1 else "unknown"
        if session.get("result") is not None:
            # Known categories let the Prediction page pick a run that covers every station in a new file.
            session["known_categories"] = category_lists(session["result"])
        else:
            session.pop("known_categories", None)
        serializable = {k: v for k, v in session.items() if k not in ("prepared", "partials", "result", "folder", "_cache")}
        temporary = folder / "metadata.tmp"
        temporary.write_text(json.dumps(serializable, indent=2, allow_nan=False), encoding="utf-8")
        temporary.replace(folder / "metadata.json")
        state_tmp = folder / "state.tmp"
        joblib.dump({"revision": session["revision"], "partials": session["partials"], "result": session["result"]}, state_tmp)
        state_tmp.replace(folder / "state.joblib")

    def get(self, sid):
        with self.lock:
            folder = self.directory(sid)
            if sid in self.sessions: return self.sessions[sid]
            path = folder / "metadata.json"
            if not path.exists(): raise HTTPException(404, "Experiment not found.")
            s = json.loads(path.read_text(encoding="utf-8"))
            if s.get("config", {}).get("schema_version") != SCHEMA_VERSION:
                raise HTTPException(409, "This saved experiment uses the previous predictor schema. Its files are preserved; import a current six-predictor dataset and train a new model.")
            s["prepared"] = prepare_experiment(folder / s["source_file"], ResearchConfig(**s["config"]))
            if s["prepared"].source_hash != s["source_hash"]:
                raise HTTPException(409, "The stored source file changed. Import it as a new experiment.")
            s.update(folder=folder, partials={}, result=None)
            if (folder / "state.joblib").exists():
                # Only server-created artifacts at generated paths are loaded. Uploads cannot supply this file.
                state = joblib.load(folder / "state.joblib")
                if state["revision"] == s["revision"]:
                    s.update(partials=state["partials"], result=state["result"])
            if s["status"] == "running":
                s.update(status="error", error="The previous training job was interrupted. You can run it again.")
            self.sessions[sid] = s
            return s

    def create(self, name, content):
        suffix = Path(name).suffix.lower()
        if suffix not in (".csv", ".xlsx"): raise ValueError("Upload a CSV or .xlsx Excel dataset.")
        sid = uuid.uuid4().hex
        folder = self.directory(sid)
        folder.mkdir()
        path = folder / ("source" + suffix)
        path.write_bytes(content)
        try:
            config = ResearchConfig(**documented_units(path))
            prepared = prepare_experiment(path, config)  # go to prepare_experiment() in proposed_algorithm.py (Stop 12)
        except Exception as exc:
            path.unlink(missing_ok=True)
            folder.rmdir()
            raise ValueError(f"Could not import the dataset: {exc}") from exc
        s = dict(id=sid, name=Path(name.replace("\\", "/")).name, created=now(), updated=now(), source_file=path.name,
                 source_hash=prepared.source_hash, config=config.to_dict(), revision=1, approved=False,
                 decisions={}, history=[], status="ready", error=None, export_dir=None,
                 prepared=prepared, partials={}, result=None, folder=folder)
        with self.lock:
            self.sessions[sid] = s
            self.save(s)
        return self.summary(s)

    def list(self):
        items = []
        for path in self.root.glob("*/metadata.json"):
            metadata = json.loads(path.read_text(encoding="utf-8"))
            items.append({**{k: metadata[k] for k in ("id", "name", "created", "revision", "status")},
                          "compatible": metadata.get("config", {}).get("schema_version") == SCHEMA_VERSION,
                          "transport_mode": metadata.get("transport_mode", "unknown")})
        return sorted(items, key=lambda s: s["created"], reverse=True)

    def known_categories(self, sid):
        """Categories each completed run was trained on; cached in metadata.json so runs are not reloaded."""
        folder = self.directory(sid)
        path = folder / "metadata.json"
        meta = json.loads(path.read_text(encoding="utf-8"))
        if "known_categories" in meta:
            return meta["known_categories"]
        result = None
        if sid in self.sessions:
            result = self.sessions[sid].get("result")
        elif (folder / "state.joblib").exists():
            state = joblib.load(folder / "state.joblib")
            if state.get("revision") == meta.get("revision"):
                result = state.get("result")
        if result is None:
            return None
        meta["known_categories"] = category_lists(result)
        temporary = folder / "metadata.tmp"
        temporary.write_text(json.dumps(meta, indent=2, allow_nan=False), encoding="utf-8")
        temporary.replace(path)
        return meta["known_categories"]

    def match(self, values, transport_mode="unknown"):
        """For each completed run of this mode, the uploaded categories it has never seen (empty = fully covered)."""
        output = []
        for item in self.list():
            if not item["compatible"] or item["status"] != "complete":
                continue
            if transport_mode in ("bus", "train") and item["transport_mode"] != transport_mode:
                continue
            known = self.known_categories(item["id"])
            if known is None:
                continue
            missing = {col: sorted({str(v) for v in vals} - set(known.get(col, [])))
                       for col, vals in values.items() if col in known}
            missing = {col: vals for col, vals in missing.items() if vals}
            output.append({"id": item["id"], "missing_count": sum(len(v) for v in missing.values()),
                           "missing": {col: vals[:10] for col, vals in missing.items()}})
        return output

    def check(self, s, revision):
        if s["status"] == "running": raise HTTPException(409, "Wait for the current training job to finish.")
        if s["revision"] != revision: raise HTTPException(409, "This experiment changed in another tab. Refresh before saving.")

    def invalidate(self, s, event):
        s["history"].append({"at": now(), "revision": s["revision"], **event})
        s.update(revision=s["revision"] + 1, updated=now(), status="ready", error=None, partials={}, result=None, export_dir=None)

    def configure(self, sid, request):
        with self.lock:
            s = self.get(sid)
            self.check(s, request.revision)
            config = ResearchConfig(**request.config).validate()
            prepared = prepare_experiment(s["folder"] / s["source_file"], config)
            reset_reviews = review_fingerprint(prepared) != review_fingerprint(s["prepared"])
            interaction_changed = any([list(term) for term in s["config"][key]] != [list(term) for term in config.to_dict()[key]] for key in ("pairwise_interactions", "higher_order_interactions"))
            self.invalidate(s, {"event": "configuration", "previous": s["config"], "new": config.to_dict(), "reviews_reset": reset_reviews})
            s["approved"] = request.approve_interactions or (s["approved"] and not interaction_changed)
            s["config"] = config.to_dict()
            s["prepared"] = prepared
            if reset_reviews: s["decisions"] = {}
            self.save(s)
            return self.summary(s)

    def review(self, sid, request):
        with self.lock:
            s = self.get(sid)
            self.check(s, request.revision)
            decisions = deepcopy(s["decisions"])
            decision = {"action": request.action, "reason": request.reason.strip(), "corrections": request.corrections}
            decisions[request.record_id] = decision
            apply_reviews(s["prepared"].training, s["prepared"].flags, decisions)
            self.invalidate(s, {"event": "review", "record_id": request.record_id, "previous": s["decisions"].get(request.record_id), "new": decision})
            s["decisions"] = decisions
            self.save(s)
            return self.summary(s)

    def derived(self, s):
        """Reviewed training rows, classifier and partial metrics, reused until the experiment changes.

        Every change (configuration, review, training) bumps the revision or replaces partials/result,
        which changes the key; results pages otherwise refit the classifier on every request.
        """
        key = (s["revision"], tuple(s["partials"]), id(s["result"]), id(s["prepared"]))
        cache = s.get("_cache")
        if cache is None or cache["key"] != key:
            p = s["prepared"]
            train, audit = control_training(p, s["decisions"])
            cache = {"key": key, "train": train, "audit": audit,
                     "classifier": StationClassifier(p.config).fit(train), "tables": None, "metrics": None}
            s["_cache"] = cache
        return cache

    def summary(self, s):
        p = s["prepared"]
        modes, _ = transport_labels(p.original, p.config)
        mode = next(iter(set(modes))) if len(set(modes)) == 1 else "unknown"
        s["transport_mode"] = mode
        cache = self.derived(s)
        train, classifier = cache["train"], cache["classifier"]
        combined = s["result"]
        classification_stale = combined is not None and getattr(combined.classifier, "method_version", 1) != CLASSIFICATION_VERSION
        if cache["metrics"] is None:
            metric_rows = []
            for label, fitted in s["partials"].items():
                prediction = fitted.predict(p.test)
                prefix = "Baseline" if label == "Baseline MLR" else "Enhanced"
                metric_rows.append({"Model": label, **metrics(p.test[TARGET], prediction[f"{prefix} Predicted Waiting Time"])})
            cache["metrics"] = metric_rows
        metric_rows = cache["metrics"]
        distribution = combined.predictions["Overall Station Classification"].value_counts().to_dict() if combined is not None else {}
        export = Path(s["export_dir"]) if s["export_dir"] else None
        study = getattr(combined, "study", {}) if combined is not None else {}
        validation = (getattr(combined, "validation", {}) or {}) if combined is not None else {}

        def checks(name):
            return records(validation[name]) if isinstance(validation.get(name), pd.DataFrame) else []
        return dict(id=s["id"], name=s["name"], created=s["created"], revision=s["revision"], status=s["status"], error=s["error"],
                    compatible=True, transport_mode=mode, schema_version=SCHEMA_VERSION,
                    approved=s["approved"], config=s["config"], records=len(p.original), training=len(p.training), reviewed_training=len(train),
                    test=len(p.test), flagged=int(p.flags[ROW_ID].nunique()), reviewed=len(s["decisions"]),
                    metadata=[c for c in p.original.columns if c not in (*PREDICTORS, TARGET, ROW_ID)],
                    trained=list(s["partials"]), metrics=records(pd.DataFrame(metric_rows)), comparison=records(combined.comparison) if combined is not None else [],
                    conclusion=combined.conclusion if combined is not None else None,
                    warnings=combined.warnings if combined is not None else list(dict.fromkeys(w for m in s["partials"].values() for w in m.warnings)), distribution=distribution,
                    evidence=records(classifier.evidence), thresholds=records(classifier.thresholds.reset_index()),
                    figures=[f.stem for f in sorted((export / "figures").glob("*.png"))] if export else [],
                    classification_version=CLASSIFICATION_VERSION, classification_stale=classification_stale,
                    classification_rules=classifier.rule_metadata,
                    transport=transport_summary(p), provenance=getattr(p, "provenance", {}), study_available=bool(study),
                    study_metrics=records(labeled_metrics(study["metrics"])) if study else [],
                    study_comparisons=records(study["comparisons"]) if study else [],
                    mode_metrics=records(combined.mode_metrics) if combined is not None else [],
                    station_aggregation=combined.station_aggregation if combined is not None else {
                        "available": False, "grouping_column": "Station ID",
                        "reason": "Station summaries are available after both models finish.",
                        "station_count": 0, "ungrouped_records": len(p.test),
                    },
                    research_protocol=study.get("metadata", {}),
                    validation=dict(available=bool(validation), heldout=checks("heldout_significance"),
                                    cv_summary=checks("cv_summary"), cv_test=checks("cv_significance"),
                                    cv_design=validation.get("cv_metadata", {}),
                                    classification=checks("classification_agreement"), notes=validation.get("notes", [])),
                    export_ready=export is not None and export.exists() and not classification_stale)

    def table(self, sid, name, search="", offset=0, limit=25, transport_mode="all"):
        with self.lock:
            s = self.get(sid)
            p = s["prepared"]
            cache = self.derived(s)
            if cache["tables"] is not None:
                return self._page(s, cache["tables"], name, search, offset, limit, transport_mode)
            audit, classifier = cache["audit"], cache["classifier"]
            tables = {"dataset": p.original, "bounds": p.iqr_bounds.reset_index(),
                      "flags": p.flags.merge(audit, on=ROW_ID, how="left"), "audit": audit,
                      "history": pd.DataFrame([{**e, "Details": json.dumps({k: v for k, v in e.items() if k not in ("at", "revision", "event")})} for e in s["history"]]).reindex(columns=["at", "revision", "event", "Details"]),
                      "thresholds": classifier.thresholds.reset_index(), "evidence": classifier.evidence}
            reviewed, _ = apply_reviews(p.training, p.flags, s["decisions"])
            tables["capped"] = cap_to_bounds(reviewed, p.iqr_bounds)[1] if p.config.iqr_treatment == "cap" else cap_to_bounds(reviewed.iloc[:0], p.iqr_bounds)[1]
            if s["partials"]:
                tables["coefficients"] = pd.concat([m.coefficients() for m in s["partials"].values()], ignore_index=True)
                tables["diagnostics"] = pd.DataFrame([d for m in s["partials"].values() for d in m.diagnostics])
            if s["result"] is not None:
                tables.update(result_tables(s["result"]))
                output = tables["predictions"]
                tables["classification"] = output[[c for c in output.columns if not c.endswith("Error (actual - predicted)")]]
            cache["tables"] = tables
            return self._page(s, tables, name, search, offset, limit, transport_mode)

    def _page(self, s, tables, name, search, offset, limit, transport_mode):
        p = s["prepared"]
        if name not in tables: raise HTTPException(404, "This result is not available yet.")
        frame = tables[name]
        if transport_mode != "all":
            if transport_mode not in ("bus", "train", "unspecified") or name not in ("predictions", "classification", "dataset"):
                raise HTTPException(400, "Transport filters apply only to dataset and prediction records.")
            labels, _ = transport_labels(p.original, p.config)
            ids = labels.index[labels.eq(transport_mode)]
            frame = frame.loc[frame[ROW_ID].isin(ids)]
        if search:
            mask = frame.astype(str).apply(lambda col: col.str.contains(search, case=False, regex=False)).any(axis=1)
            frame = frame.loc[mask]
        return {"columns": list(frame.columns), "rows": records(frame.iloc[offset:offset + limit]), "total": len(frame), "offset": offset}

    def record(self, sid, record_id):
        s = self.get(sid)
        p = s["prepared"]
        if record_id not in p.original.index: raise HTTPException(404, "Record not found.")
        return {"original": records(p.original.loc[[record_id]])[0], "decision": s["decisions"].get(record_id), "flagged": record_id in set(p.flags[ROW_ID])}

    @staticmethod
    def _prediction_evaluation(s, data, predictions, actual):
        """Accuracy of every arm on the same new rows, when the file records their actual waits.

        Rows used to fit the run are left out, so no model is scored on data it learned from.
        """
        fitted_ids = set(s["prepared"].training[ROW_ID].astype(str))
        ids = data[ROW_ID].astype(str) if ROW_ID in data else pd.Series("", index=data.index)
        keep = ~ids.isin(fitted_ids)
        result = {"rows": int(keep.sum()), "excluded_training_rows": int((~keep).sum()), "arms": {}, "tests": {}, "classification": {}}
        if keep.sum() < 2:
            return result  # back to ExperimentStore.predict() in experiments.py, line 470
        y = actual[keep]
        columns = {"A": TRADITIONAL_WAIT, "B": "Baseline Predicted Waiting Time",
                   "D": INTERACTION_WAIT, "C": "Enhanced Predicted Waiting Time"}
        columns = {arm: col for arm, col in columns.items() if col in predictions}
        result["arms"] = {arm: metrics(y, predictions.loc[keep, col]) for arm, col in columns.items()}
        pairs = [(a, b, "", columns[a], columns[b]) for a, b in (("A", "B"), ("A", "D"), ("B", "C"), ("A", "C")) if a in columns and b in columns]
        tests = paired_error_tests(y, predictions.loc[keep], pairs)
        for row in tests.to_dict("records"):
            p_value = row.get("p-value")
            result["tests"].setdefault(row["Comparison"], {})[row["Test"]] = None if p_value is None or pd.isna(p_value) else float(p_value)
        classifier = s["result"].classifier
        scored = data.loc[keep].assign(**{TARGET: y})
        for name, col in (("traditional", columns.get("A")), ("enhanced", columns["C"])):
            if col is None:
                continue
            try:
                labels = classifier.classify(scored, predictions.loc[keep, col])
                summary, _ = classification_agreement(classifier, scored, labels)
                value = dict(zip(summary["Measure"], summary["Value"]))
                result["classification"][name] = {
                    "exact": value.get("Exact agreement (%)"), "within_one": value.get("Agreement within one condition level (%)"),
                    "kappa": value.get("Cohen's kappa")}
            except Exception:  # agreement is supporting evidence; never block the predictions
                pass
        clean = lambda v: None if v is None or pd.isna(v) else float(v)
        result["arms"] = {arm: {k: clean(v) for k, v in m.items()} for arm, m in result["arms"].items()}
        result["classification"] = {k: {m: clean(v) for m, v in d.items()} for k, d in result["classification"].items()}
        return result  # back to ExperimentStore.predict() in experiments.py, line 470

    @staticmethod
    def _prediction_sop_summary(s, data, predictions, classified):
        """Traditional vs Enhanced, by problem, for new observations."""
        n = len(data)
        bounds = getattr(s["result"].models, "clip_bounds", None) or {}
        sop1 = []
        for col, (low, high) in bounds.items():
            if col not in data:
                continue
            values = pd.to_numeric(data[col], errors="coerce")
            above, below = int((values > high).sum()), int((values < low).sum())
            sop1.append({"predictor": col, "lower": float(low), "upper": float(high),
                         "above": above, "below": below, "max_value": float(values.max()) if n else None})
        with_iqr = predictions["Baseline Predicted Waiting Time"].astype(float)  # Arm B: MLR + IQR
        trad = predictions[TRADITIONAL_WAIT].astype(float) if TRADITIONAL_WAIT in predictions else None  # Arm A
        enh = predictions["Enhanced Predicted Waiting Time"].astype(float)
        waits = None
        if trad is not None:
            # SOP 1: Traditional MLR fitted on the original training data with inputs as entered (Arm A)
            # against the same additive model fitted on IQR-controlled data with capped inputs (Arm B).
            a, b = trad, with_iqr
            mask = pd.Series(False, index=data.index)
            for col, (low, high) in bounds.items():
                if col in data:
                    values = pd.to_numeric(data[col], errors="coerce")
                    mask |= (values > high) | (values < low)
            change = (b - a).abs()
            waits = {"without_mean": float(a.mean()), "with_mean": float(b.mean()),
                     "without_min": float(a.min()), "with_min": float(b.min()),
                     "without_max": float(a.max()), "with_max": float(b.max()),
                     "capped_rows": int(mask.sum()),
                     "without_capped_mean": float(a[mask].mean()) if mask.any() else None,
                     "with_capped_mean": float(b[mask].mean()) if mask.any() else None,
                     "mean_abs_change": float(change.mean()), "max_abs_change": float(change.max())}
        # SOP 2: the Traditional MLR (Arm A) against the same model with interaction terms (Arm D); no IQR control in either.
        sop2 = None
        if trad is not None and INTERACTION_WAIT in predictions:
            only = predictions[INTERACTION_WAIT].astype(float)
            diff = (only - trad).abs()
            sop2 = {"traditional_mean": float(trad.mean()), "interaction_mean": float(only.mean()),
                    "mean_abs_difference": float(diff.mean()), "max_abs_difference": float(diff.max()),
                    "share_over_one_minute": float((diff > 1).mean() * 100)}
        # SOP 3: the Traditional MLR gives minutes only; the conditions come from the Enhanced prediction and the six factors.
        sop3 = {"enhanced_counts": {}, "same_condition_pct": None,
                "traditional_mean": float(trad.mean()) if trad is not None else None}
        label = "Overall Station Classification"
        if label in classified:
            enh_label = classified[label].astype(str)
            sop3["enhanced_counts"] = {str(k): int(v) for k, v in enh_label.value_counts().items()}
            try:
                if trad is not None:
                    trad_label = s["result"].classifier.classify(data, trad)[label].astype(str)
                    sop3["same_condition_pct"] = float((trad_label == enh_label).mean() * 100)
            except Exception:  # the comparison is informative only; never block the predictions
                pass
        return {"rows": n, "sop1": sop1, "sop1_waits": waits, "sop2": sop2, "sop3": sop3}

    def predict(self, sid, name, content, revision=None, transport_mode="unknown", inputs_available=False):
        with self.lock:
            s = self.get(sid)
            if revision is not None:
                self.check(s, revision)
            if s["status"] != "complete" or s["result"] is None:
                raise HTTPException(409, "Complete both model fits before predicting new observations.")
            if getattr(s["result"].classifier, "method_version", 1) != CLASSIFICATION_VERSION:
                raise HTTPException(409, "Re-run the analysis to update the saved classification rules before predicting.")
            data = load_prediction_dataset_bytes(name, content, allow_actual=True)  # go to load_prediction_dataset_bytes() in step1_dataset_collection.py (Stop 156)
            # Recorded waits never enter either model; they only score the predictions afterwards.
            actual = data.pop(TARGET) if TARGET in data else None
            mode = dataset_mode(data)
            if mode != "unknown" and transport_mode not in ("unknown", mode):
                raise ValueError("The selected transport mode does not match the uploaded rows.")
            mode = mode if mode != "unknown" else transport_mode
            trained_modes, _ = transport_labels(s["prepared"].original, s["prepared"].config)
            if mode not in ("bus", "train") or set(trained_modes) != {mode}:
                raise ValueError("Choose a compatible trained model for the uploaded Bus or Train dataset. Transport modes cannot be pooled.")
            if not inputs_available:
                raise ValueError("Confirm that Passenger Volume and Vehicle Frequency were available at prediction time, not counted in a future window.")
            if "Transport Mode" not in data:
                data["Transport Mode"] = mode.title()
            # STEP 2d, STEP 5 and STEP 7 with the saved models; see src/proposed_algorithm.py.
            predictions, classified = predict_new_observations(s["result"], data)  # go to predict_new_observations() in proposed_algorithm.py (Stop 158)
            originals = data.copy()
            originals = originals.rename(columns={
                column: f"Source metadata: {column}"
                for column in originals.columns
                if column in predictions.columns or column in classified.columns
            })
            parts = [originals, predictions, classified]
            if actual is not None:
                parts.insert(1, actual.rename(TARGET).to_frame())
            output = pd.concat(parts, axis=1)
            station_summary, station_aggregation = aggregate_station_scores(
                output, s["prepared"].config.station_thresholds)
            sop_summary = self._prediction_sop_summary(s, data, predictions, classified)
            sop_summary["evaluation"] = None if actual is None else self._prediction_evaluation(s, data, predictions, actual)  # go to ExperimentStore._prediction_evaluation() in experiments.py (Stop 162)
            return {
                "sop_summary": sop_summary,
                "columns": list(output.columns), "rows": records(output),
                "station_summary": records(station_summary),
                "station_aggregation": station_aggregation,
                "experiment_id": s["id"], "model_revision": s["revision"],
                "schema_version": SCHEMA_VERSION, "warnings": list(SOURCE_WARNINGS),
            }

    def analyze(self, sid, request):
        """Confirm explicit research choices, then run the existing two-model workflow."""
        from ..schemas.requests import TrainingRequest
        with self.lock:
            s = self.get(sid)
            self.check(s, request.revision)
            if getattr(request, "declare_inputs", False):
                self._declare_inputs(s)  # go to ExperimentStore._declare_inputs() in experiments.py (Stop 48)
            require_training_declarations(s["prepared"])
            if not s["approved"] and not request.approve_interactions:
                raise HTTPException(409, "Approve the selected interaction terms before analysis.")
            remaining = sorted(set(s["prepared"].flags[ROW_ID]) - set(s["decisions"]))
            if remaining and not request.retain_remaining:
                raise HTTPException(409, "Review the IQR-flagged observations before analysis.")
            retain_reason = request.retain_reason.strip() or DEFAULT_RETAIN_REASON
            decisions = deepcopy(s["decisions"])
            for rid in remaining:
                decisions[rid] = dict(action="retain", reason=retain_reason, corrections={})
            apply_reviews(s["prepared"].training, s["prepared"].flags, decisions)
            if remaining or not s["approved"]:
                self.invalidate(s, {"event": "analysis_confirmation", "retained_records": remaining,
                                    "retain_reason": retain_reason if remaining else None,
                                    "interaction_specification_approved": True})
                s.update(decisions=decisions, approved=True)
                self.save(s)
            return self.train(sid, TrainingRequest(revision=s["revision"], selection="both"))  # go to ExperimentStore.train() in experiments.py (Stop 51)

    def _declare_inputs(self, s):
        p = s["prepared"]
        c = p.config
        if c.observed_targets_confirmed and c.prediction_inputs_available:
            return  # back to ExperimentStore.analyze() in experiments.py, line 487
        notes = dict(c.research_notes)
        if notes.get("source_type", "unknown") == "unknown":
            notes["source_type"] = "recorded"
        c.observed_targets_confirmed = c.prediction_inputs_available = True
        c.research_notes = notes
        c.validate()
        p.provenance = source_declarations(s["folder"] / s["source_file"], notes)
        self.invalidate(s, {"event": "declarations", "observed_targets_confirmed": True, "prediction_inputs_available": True,
                            "source_type": notes["source_type"]})
        s["config"] = c.to_dict()
        self.save(s)

    def train(self, sid, request):
        with self.lock:
            s = self.get(sid)
            self.check(s, request.revision)
            require_training_declarations(s["prepared"])
            if request.selection in ("both", "enhanced") and not s["approved"]:
                raise HTTPException(409, "Apply your interaction specification before training the enhanced model.")
            s.update(status="running", error=None)
            self.save(s)
            self.executor.submit(self._train_job, sid, request.selection)
            return {"status": "running", "revision": s["revision"]}

    def _train_job(self, sid, selection):
        """Runs in the background after Train is clicked."""
        s = self.get(sid)
        try:
            prepared, both = s["prepared"], {"Baseline MLR", "Enhanced MLR"}
            wanted = {"baseline": {"Baseline MLR"}, "enhanced": {"Enhanced MLR"}}.get(selection, both)
            result, export_dir, partials = None, None, dict(s["partials"])
            if wanted | set(partials) == both:
                result = run_experiment(prepared, s["decisions"])  # STEP 2c to STEP 7; see src/proposed_algorithm.py
                partials = {label: result.models.only(label) for label in ("Baseline MLR", "Enhanced MLR")}
            else:  # the API can also train one model alone; the website always trains both
                partials.update(self._train_one_model(prepared, s["decisions"], selection))
            with self.lock:
                s["config"] = prepared.config.to_dict()  # now with the interaction terms found in STEP 3
                s["approved"] = s["approved"] or prepared.config.interaction_selection == "automatic"
            if result is not None:
                export_dir = export_experiment(result, s["folder"] / "runs")  # STEP 8
                self._add_web_files(s, export_dir)
            with self.lock:
                s.update(partials=partials, result=result, export_dir=str(export_dir) if export_dir else None,
                         status="complete" if result is not None else "partial", updated=now())
                self.save(s)
        except Exception as exc:
            with self.lock:
                s.update(status="error", error=str(exc))
                self.save(s)

    @staticmethod
    def _train_one_model(prepared, decisions, selection):
        train, _ = control_training(prepared, decisions)
        prepared.config, prepared.interaction_screening = choose_interaction_terms(train, prepared.config)
        model = MLRModels(prepared.config).fit(train, selection)
        if prepared.config.iqr_treatment == "cap":
            model.clip_bounds = predictor_bounds(prepared.iqr_bounds)
        return {label: model for label in model.models}

    @staticmethod
    def _add_web_files(s, export_dir):
        """The experiment record of the website, and one ZIP with every result file."""
        (export_dir / "web_experiment.json").write_text(json.dumps({"experiment_id": s["id"], "revision": s["revision"], "dataset_name": s["name"], "interaction_specification_approved": s["approved"], "history": s["history"]}, indent=2), encoding="utf-8")
        with ZipFile(export_dir / "experiment-bundle.zip", "w", ZIP_DEFLATED) as archive:
            for path in export_dir.rglob("*"):
                if path.is_file() and path.suffix != ".zip": archive.write(path, path.relative_to(export_dir))

    def figure(self, sid, name, theme="light"):
        with self.lock:
            path = self.artifact(sid, "figure", name)
            if theme == "light": return path
            result = self.get(sid)["result"]
            directory = path.parent.parent / "web-figures-dark"
        # Use the same worker as training/export to serialize Matplotlib rendering.
        return self.executor.submit(self._dark_figure, result, directory, name).result()

    @staticmethod
    def _dark_figure(result, directory, name):
        path = directory / f"{name}.png"
        if not path.exists():
            save_figures(result, directory, dark=True)
        return path

    def artifact(self, sid, kind, name=None):
        s = self.get(sid)
        if not s["export_dir"]: raise HTTPException(409, "Train both models to create a complete result bundle.")
        directory = Path(s["export_dir"])
        if kind == "figure":
            if name not in self.summary(s)["figures"]: raise HTTPException(404, "Figure not found.")
            path = directory / "figures" / f"{name}.png"
        elif kind == "csv":
            allowed = result_tables(s["result"])
            if name not in allowed: raise HTTPException(404, "Table not found.")
            path = directory / "csv" / f"{name}.csv"
            if not path.is_file() and path.parent.is_dir():  # a table added after this run was exported
                spreadsheet_safe(allowed[name]).to_csv(path, index=False, encoding="utf-8-sig")
        else:
            filenames = {"excel": "experiment.xlsx", "bundle": "experiment-bundle.zip", "config": "config.json",
                         "reviews": "review_decisions.json", "methodology": "METHODOLOGY.md"}
            if kind not in filenames: raise HTTPException(404, "Export type not found.")
            path = directory / filenames[kind]
        if not path.is_file(): raise HTTPException(404, "Artifact not found.")
        return path
