"""STEP 8 OF THE PROPOSED ALGORITHM: RETURN THE RESULT

    8a  Estimated regression coefficients ............. result_tables()  "coefficients"
    8b  Predicted waiting times of each model ......... result_tables()  "predictions"
    8c  MSE and RMSE of each model and differences .... result_tables()  "study_metrics", "study_comparisons"
    8d  Station condition, seven scores, total score .. result_tables()  "predictions"
    8e  Station summary, capped values, screening ..... result_tables()  "station_summary", "review_audit", ...
    8f  Settings and records to repeat the run ........ export_experiment(), run_warnings()

The website reads result_tables(). export_experiment() saves the Excel file, CSV files, charts and trained models.
Step 9: END.
"""
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
import json
import math
import platform
import uuid
import joblib
import numpy as np
import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from .config import LABELS, ROW_ID, TARGET
from .step1_dataset_collection import SOURCE_WARNINGS, resolve_group_column
from .step2_irregularity_detection import review_bundle
from .step3_interaction_terms import correlation_evidence, interaction_specification
from .step6_model_evaluation import (INTERACTION_WAIT, STUDY_ARMS, TRADITIONAL_ERROR, TRADITIONAL_WAIT,
                                     condition_comparison, labeled_metrics)

VALIDATION_TABLES = ("vif", "heldout_significance", "cv_summary", "cv_significance", "cv_folds",
                     "classification_agreement", "classification_confusion", "classification_comparison")

# ==================================================================================================
# STEP 8a to 8f. The result tables
# ==================================================================================================


def result_tables(result):
    """STEP 8a to 8f. Every table that the website and the Excel file show."""
    prepared = result.prepared
    split = pd.DataFrame({ROW_ID: list(prepared.training.index) + list(prepared.test.index),
                          "Partition": ["training"] * len(prepared.training) + ["test"] * len(prepared.test)})
    split["Used for Training"] = split[ROW_ID].isin(result.training.index)
    split["Used for Original Training (A/D)"] = split.Partition.eq("training")
    split["Used for IQR-controlled Training (B/C)"] = split["Used for Training"]
    flags = prepared.flags.merge(result.audit, on=ROW_ID, how="left")
    coefficients = result.models.coefficients()             # STEP 8a
    study = getattr(result, "study", {})
    tables = {
        "predictions": with_traditional(result.predictions, study),  # STEP 8b and 8d
        "metrics": result.metrics,                          # STEP 8c
        "mode_metrics": result.mode_metrics,
        "station_summary": result.station_summary,          # STEP 8e
        "comparison": result.comparison,
        "coefficients": coefficients,
        "interaction_coefficients": coefficients[coefficients.Type.isin(["pairwise", "higher-order"])],
        "selected_interactions": pd.DataFrame([
            {"Order": term["order"], "Predictors": " × ".join(term["factors"]), "Main Effects Retained": True,
             "Added for Hierarchy": term["added_for_hierarchy"]}
            for term in interaction_specification(prepared.config)
        ], columns=["Order", "Predictors", "Main Effects Retained", "Added for Hierarchy"]),
        "iqr_flags": flags,                                 # STEP 8e: flagged values
        "iqr_bounds": prepared.iqr_bounds.reset_index(),    # STEP 8e: Q1, Q3, IQR, bounds
        "review_audit": result.audit,                       # STEP 8e: original and capped values
        "category_evidence": result.classifier.evidence,
        "severity_thresholds": result.classifier.thresholds.reset_index(),
        "category_encoding": result.models.features.encoding_table(),
        "interaction_centering": result.models.features.centering_table(),
        "model_diagnostics": pd.DataFrame(result.models.diagnostics),
        "split_membership": split,
        "original_training": prepared.training,
        "reviewed_training": result.training,
        "original_test": prepared.test,
        "warnings": pd.DataFrame({"Warning": result.warnings}),
    }
    screening = getattr(prepared, "interaction_screening", None)
    if isinstance(screening, pd.DataFrame):
        tables["interaction_screening"] = screening         # STEP 8e: the terms that were tried
    try:
        tables["interaction_correlation"], tables["interaction_correlation_groups"] = correlation_evidence(
            result.training, [*prepared.config.pairwise_interactions, *prepared.config.higher_order_interactions])
    except (KeyError, ValueError, TypeError):  # a dataset without both numerical predictors has no matrix to show
        pass
    if study:
        original_coefficients = study["original_model"].coefficients().copy()  # b values of the Traditional MLR
        original_coefficients["Model"] = f"A: {STUDY_ARMS['A']}"
        tables.update(study_metrics=labeled_metrics(study["metrics"]), study_comparisons=study["comparisons"],
                      study_predictions=study["predictions"], original_coefficients=original_coefficients,
                      original_model_checks=pd.DataFrame(study["original_model"].diagnostics))
        tables["closeness_summary"], tables["closeness_by_observation"] = closeness_tables(prepared, study)
        if "interaction_model" in study:  # SOP 2 on its own (arm D): no IQR-controlled data in any of these
            only = study["interaction_model"].coefficients().copy()
            only["Model"] = f"D: {STUDY_ARMS['D']}"
            tables["interaction_only_coefficients"] = only
            if isinstance(study.get("interaction_only_screening"), pd.DataFrame):
                tables["interaction_only_screening"] = study["interaction_only_screening"]
        try:  # SOP 3: conditions from the Traditional (arm A) and the Enhanced (arm C) prediction
            label = "Overall Station Classification"
            traditional = result.classifier.classify(prepared.test, study["predictions"]["A Predicted Wait"])[label].astype(str)
            enhanced = result.predictions[label].astype(str)
            order = ["Normal Operation", "Minor Delay", "Moderate Delay", "Severe Delay", "Requires Researcher Decision"]
            shown = [c for c in order if (traditional == c).any() or (enhanced == c).any()]
            shown += sorted((set(traditional) | set(enhanced)) - set(shown))
            tables["condition_counts"] = pd.DataFrame({"Condition": shown,
                                                       "Traditional MLR": [int((traditional == c).sum()) for c in shown],
                                                       "Enhanced MLR": [int((enhanced == c).sum()) for c in shown]})
        except Exception:  # informative only; never blocks the other tables
            pass
    validation = getattr(result, "validation", {}) or {}
    for name in VALIDATION_TABLES:
        if isinstance(validation.get(name), pd.DataFrame):
            tables[name] = validation[name]
    if study and "classification_comparison" in tables:
        # Recomputed so runs saved before arm A became the Traditional column show the same comparison.
        tables["classification_comparison"] = condition_comparison(
            result.classifier, prepared.test, study["predictions"], validation["classification_agreement"])
    provenance = getattr(prepared, "provenance", {})
    if provenance:
        tables["source_notes"] = pd.DataFrame(provenance.get("workbook_notes", []))
        if tables["source_notes"].empty:
            tables["source_notes"] = pd.DataFrame(columns=["Sheet", "Row", "Note"])
        tables["research_documentation"] = pd.DataFrame([
            {"Field": "Source status", "Value": provenance.get("status", "undocumented")},
            {"Field": "Interpretation", "Value": provenance.get("message", "")},
            *[{"Field": k, "Value": v} for k, v in provenance.get("researcher_notes", {}).items()],
        ])
    return tables  # back to export_experiment() in step8_return_results.py, line 180


def with_traditional(frame, study):
    """STEP 8b. Add the Traditional (arm A) and interaction-terms-only (arm D) predictions to the stored prediction columns."""
    if not study or TRADITIONAL_WAIT in frame:
        return frame
    arm = study["predictions"].set_index(ROW_ID)
    position = list(frame.columns).index("Baseline Predicted Waiting Time")
    frame = frame.copy()
    frame.insert(position, TRADITIONAL_WAIT, frame[ROW_ID].map(arm["A Predicted Wait"]))  # Model A
    frame.insert(position + 1, TRADITIONAL_ERROR, frame[ROW_ID].map(arm["A Error (actual - predicted)"]))
    if "D Predicted Wait" in arm:
        frame.insert(position + 2, INTERACTION_WAIT, frame[ROW_ID].map(arm["D Predicted Wait"]))  # Model D
    return frame


def closeness_tables(prepared, study):
    """How close the Traditional (arm A) and Enhanced (arm C) predictions are to the recorded waits.

    Returns the overall comparison and the per-observation table it is counted from. A tie means both
    predictions miss the actual wait by the same amount.
    """
    p = study["predictions"]
    actual, first, second = p[TARGET], p["A Predicted Wait"], p["C Predicted Wait"]
    a, c = (first - actual).abs(), (second - actual).abs()  # how far from the actual wait
    wins = int((a < c).sum()), int((c < a).sum())
    overall = pd.DataFrame([{"Measure": f"Observations where this model is closer (of {len(p)})",
                             "Traditional MLR": wins[0], "Enhanced MLR": wins[1],
                             "Better": "Tie" if wins[0] == wins[1] else "Enhanced" if wins[1] > wins[0] else "Traditional"}])
    context = [column for column in ("Station / Stop", "Time of Day", "Day of Week", "Month of Year") if column in prepared.test]
    rows = pd.concat([p[[ROW_ID]], prepared.test.loc[p.index, context]], axis=1)
    rows = rows.assign(**{TARGET: actual, TRADITIONAL_WAIT: first, "Traditional Off By (min)": a,
                          "Enhanced Predicted Waiting Time": second, "Enhanced Off By (min)": c})
    rows.insert(1, "Closer Model", ["Enhanced" if y < x else "Traditional" if x < y else "Tie" for x, y in zip(a, c)])
    return overall, rows


# ==================================================================================================
# STEP 8f. Save the files: Excel, CSV, charts, settings, trained models
# ==================================================================================================


def export_experiment(result, output_root="outputs"):
    """STEP 8. Save everything needed to check or repeat the run: Excel, CSV, charts, settings and trained models."""
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ") + "_" + uuid.uuid4().hex[:6]
    directory = Path(output_root).resolve() / run_id
    directory.mkdir(parents=True, exist_ok=False)
    csv_dir = directory / "csv"
    csv_dir.mkdir()
    tables = result_tables(result)                          # all the tables above
    with pd.ExcelWriter(directory / "experiment.xlsx", engine="openpyxl") as writer:
        for name, table in tables.items():
            safe = spreadsheet_safe(table)
            safe.to_csv(csv_dir / f"{name}.csv", index=False, encoding="utf-8-sig")  # CSV file
            safe.to_excel(writer, sheet_name=name[:31], index=False)  # Excel sheet
            sheet = writer.sheets[name[:31]]
            sheet.freeze_panes = "A2"
            sheet.auto_filter.ref = sheet.dimensions
            for column in sheet.columns:
                sheet.column_dimensions[column[0].column_letter].width = min(48, max(14, len(str(column[0].value)) + 2))
    rules = getattr(result.classifier, "rule_metadata", {"classification_version": 1})
    (directory / "classification_rules.json").write_text(json.dumps(rules, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    provenance = getattr(result.prepared, "provenance", {})
    study = getattr(result, "study", {})
    (directory / "data_provenance.json").write_text(json.dumps(provenance, indent=2, ensure_ascii=False), encoding="utf-8")
    (directory / "research_protocol.json").write_text(json.dumps(study.get("metadata", {}), indent=2, ensure_ascii=False), encoding="utf-8")
    config = result.prepared.config.to_dict()
    decisions = {row[ROW_ID]: {"action": row["Action"], "reason": row["Reason"],
                              "corrections": json.loads(row["Corrections"])}
                 for _, row in result.audit.iterrows() if row["Action"] not in ("retain_unreviewed", "cap")}
    (directory / "review_decisions.json").write_text(json.dumps(review_bundle(result.prepared, decisions), indent=2), encoding="utf-8")
    config_text = json.dumps(config, indent=2, ensure_ascii=False)
    (directory / "config.json").write_text(config_text, encoding="utf-8")  # the settings
    packages = {name: version(name) for name in ("numpy", "pandas", "scikit-learn", "scipy", "matplotlib", "openpyxl", "joblib")}
    source_root = Path(__file__).resolve().parent.parent
    code_paths = [source_root / "main.py", *sorted((source_root / "src").glob("*.py")), *sorted((source_root / "backend").rglob("*.py"))]
    code_hashes = {str(p.relative_to(source_root)): sha256(p.read_bytes()).hexdigest() for p in code_paths}
    validation = getattr(result, "validation", {}) or {}
    manifest = {
        "run_id": run_id, "created_utc": datetime.now(timezone.utc).isoformat(),
        "source": result.prepared.source, "source_sha256": result.prepared.source_hash,
        "config_sha256": sha256(config_text.encode("utf-8")).hexdigest(),
        "python": platform.python_version(), "packages": packages, "source_code_sha256": code_hashes,
        "training_original": len(result.prepared.training), "training_reviewed": len(result.training), "test": len(result.prepared.test),
        "quantile_interpolation": "linear", "metrics_use_raw_predictions": True,
        "schema_version": config["schema_version"],
        "classification_rules": rules, "research_protocol": study.get("metadata", {}), "data_provenance": provenance,
        "mode_metrics": json_safe(result.mode_metrics.to_dict(orient="records")),
        "station_aggregation": result.station_aggregation,
        "statistical_checks": json_safe({
            "center_interactions": result.prepared.config.center_interactions,
            "heldout_significance": validation["heldout_significance"].to_dict(orient="records") if "heldout_significance" in validation else [],
            "cross_validation": validation.get("cv_metadata", {}),
            "cv_significance": validation["cv_significance"].to_dict(orient="records") if "cv_significance" in validation else [],
            "classification_agreement": validation["classification_agreement"].to_dict(orient="records") if "classification_agreement" in validation else [],
            "notes": validation.get("notes", []),
        }),
        "comparison_conclusion": result.conclusion, "warnings": result.warnings,
    }
    joblib.dump({"original_baseline": study.get("original_model"), "interaction_only": study.get("interaction_model"), "models": result.models, "classifier": result.classifier, "config": config, "manifest": manifest}, directory / "models.joblib")
    manifest["figures"] = save_figures(result, directory / "figures")  # the charts
    (directory / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    summary = "# MLR experiment\n\n" + result.conclusion + "\n\n" + result.metrics.to_string(index=False)
    summary += "\n\n## Interpretation\n\nThis conclusion applies only to this held-out split. Classification uses reviewed-training numerical thresholds and explicitly approved category mappings; constant factors remain unresolved. These are descriptive decision-support rules, not independently validated station conditions. Both models use identical reviewed training rows.\n"
    if study:
        summary += "\n\n## Controlled comparisons\n\n" + labeled_metrics(study["metrics"]).to_string(index=False)
        summary += "\n\n" + study["comparisons"].to_string(index=False)
        summary += "\n\nA vs B examines the IQR control of unusual values; B vs C examines interactions; A vs C examines the combined workflow. Positive reductions mean lower error for the second arm. If training records are unchanged, no review benefit is demonstrated.\n"
    if "heldout_significance" in validation:
        columns = ["Comparison", "Test", "p-value", "Result"]
        summary += "\n\n## Statistical checks\n\n" + validation["heldout_significance"][columns].to_string(index=False)
        if "cv_significance" in validation:
            summary += "\n\n" + validation["cv_summary"].to_string(index=False)
            summary += "\n\n" + validation["cv_significance"][["Test", "Folds", "p-value", "Result"]].to_string(index=False)
        summary += "\n\nThese tests describe variability within this dataset; they do not establish real-world validity.\n"
    summary += "\n\n## Data source\n\n" + provenance.get("message", "Data source not documented.")
    summary += "\n## Review and limitations\n\n" + ("\n".join("- " + w for w in result.warnings) or "No automatic diagnostic warnings.")
    summary += "\n\nRaw predictions are retained for evaluation. Negative enhanced predictions are floored at zero for classification only. Error columns mean actual minus predicted. Text beginning with spreadsheet formula prefixes is escaped in CSV/Excel exports.\n"
    (directory / "SUMMARY.md").write_text(summary, encoding="utf-8")
    (directory / "METHODOLOGY.md").write_text(methodology_report(result, manifest), encoding="utf-8")
    return directory  # back to ExperimentStore._train_job() in experiments.py, line 552


def json_safe(value):
    """Replace NaN and infinity with null so manifests stay strict JSON."""
    if isinstance(value, dict):
        return {k: json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def spreadsheet_safe(frame):
    """Escape spreadsheet formula prefixes in source text; numeric values stay numeric."""
    return frame.map(lambda x: "'" + x if isinstance(x, str) and x.startswith(("=", "+", "-", "@", "\t", "\r")) else x)


# ==================================================================================================
# STEP 8f. Notes and limits of the run
# ==================================================================================================


def run_warnings(prepared, audit, models, output, study, validation):
    """STEP 8f. Everything the reader of the results should know about this run."""
    config = prepared.config
    warnings = list(models.warnings) + list(SOURCE_WARNINGS)
    unreviewed = int(audit.Action.eq("retain_unreviewed").sum())
    if unreviewed:
        warnings.append(f"{unreviewed} flagged training observations retained without completed review.")
    unseen = int(output["Unseen Categories"].ne("").sum())
    if unseen:
        warnings.append(f"{unseen} test rows contain categories absent from training; zero reference contrasts were used.")
    pending = int(output["Overall Station Classification"].eq("Pending configuration").sum())
    if pending:
        warnings.append(f"{pending} observations have unresolved classification factors or measurement units. See Missing Classification Definitions.")
    negative = int(output[["Baseline Negative Prediction", "Enhanced Negative Prediction"]].any(axis=1).sum())
    if negative:
        warnings.append(f"{negative} test rows have negative predictions. Metrics use raw predictions; classification floors the enhanced wait at zero.")
    if not config.pairwise_interactions and not config.higher_order_interactions:
        warnings.append("No interactions were selected; baseline and enhanced specifications are identical.")
    if prepared.original.drop(columns=ROW_ID).duplicated().any():
        warnings.append("Duplicate observations exist. Confirm these are independent recordings; random splitting may overstate generalization for repeated or correlated observations.")
    warnings.extend(split_warnings(prepared))
    warnings.extend("Original-data baseline: " + warning for warning in study["original_model"].warnings)
    warnings.extend("Interaction terms without IQR: " + warning.replace("Enhanced MLR: ", "") for warning in study["interaction_model"].warnings)
    provenance = getattr(prepared, "provenance", {})
    if provenance.get("status") != "recorded_declared":
        warnings.append(provenance.get("message", "Data source not documented."))
    if not study["metadata"]["review_changed_training_data"]:
        warnings.append("IQR review did not change training data; no benefit from correction/exclusion is demonstrated by this run.")
    warnings.extend(validation["notes"])
    warnings.append(f"Held-out evaluation uses one fixed {'grouped' if config.split_method == 'grouped' else 'random'} holdout of {len(prepared.test)} observations. "
                    "Paired tests and repeated cross-validation describe variability within this dataset only; they do not establish real-world validity.")
    return warnings  # back to run_experiment() in proposed_algorithm.py, line 142


def split_warnings(prepared):
    """Report observed group overlap instead of assuming that records are independent."""
    config = prepared.config
    try:
        column = resolve_group_column(prepared.original, config)
    except ValueError:
        return []
    groups = prepared.original[column].astype(str).str.strip()
    if config.split_method == "grouped":
        return [f"Grouped split by {column}: test groups are absent from training, so station-level leakage is avoided. Observations can still be dependent within a group."]
    shared = set(groups.loc[prepared.training.index]) & set(groups.loc[prepared.test.index]) - {""}
    if shared:
        return [f"Random split placed {len(shared)} {column} value(s) in both the training and test partitions. Select the grouped split if repeated {column} observations are dependent."]
    return []


# ==================================================================================================
# Charts
# ==================================================================================================

# The stored "Baseline" columns are arm B: the additive model after the IQR control.
MODEL_NAMES = {"Baseline": "MLR + IQR", "Enhanced": "Enhanced MLR"}
BLUE = "#2563a6"
TEAL = "#0b877c"


def save_figures(result, directory, dark=False):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    names = []
    for name, figure in iter_figures(result, dark=dark):
        path = directory / f"{name}.png"
        figure.savefig(path, dpi=180)
        names.append(path.name)
        figure.clear()
        del figure  # release the rendered canvas before building the next figure
    return names


def iter_figures(result, dark=False):
    """Yield (name, figure) one at a time so only one rendered figure is held in memory."""
    for name, figure in _build_figures(result, dark):
        if dark: _darken(figure)
        yield name, figure


def create_figures(result, dark=False):
    return dict(iter_figures(result, dark))


def _build_figures(result, dark):
    p = result.predictions
    blue, teal = ("#8dacf0", "#72d9b7") if dark else (BLUE, TEAL)
    for prefix, color in [("Baseline", blue), ("Enhanced", teal)]:
        figure, ax = new_chart(f"Actual vs {MODEL_NAMES[prefix]} predicted wait", "Actual waiting time (minutes)", "Raw predicted waiting time (minutes)")
        y = p[f"{prefix} Predicted Waiting Time"]
        ax.scatter(p[TARGET], y, color=color, alpha=.7, s=27)
        lo, hi = min(p[TARGET].min(), y.min()), max(p[TARGET].max(), y.max())
        if lo == hi: hi = lo + 1
        ax.plot([lo, hi], [lo, hi], color="#777777", linestyle="--", label="Perfect agreement")
        ax.legend(frameon=False)
        yield f"actual_vs_{prefix.lower()}", figure
    for prefix, color in [("Baseline", blue), ("Enhanced", teal)]:
        figure, ax = new_chart(f"Residuals vs {MODEL_NAMES[prefix]} predicted wait", "Raw predicted waiting time (minutes)", "Residual: actual − predicted (minutes)")
        ax.scatter(p[f"{prefix} Predicted Waiting Time"], p[f"{prefix} Error (actual - predicted)"], color=color, alpha=.7, s=27)
        ax.axhline(0, color="#777777", linestyle="--", label="Zero residual")
        ax.legend(frameon=False)
        yield f"residuals_{prefix.lower()}", figure
    for metric, unit in [("MSE", "minutes squared"), ("RMSE", "minutes")]:
        figure, ax = new_chart(f"Held-out {metric} comparison", ylabel=f"{metric} ({unit})")
        study = getattr(result, "study", {}) or {}
        if study:  # Traditional (A), Solution 1 alone (B), Solution 2 alone (D), both solutions (C)
            labels = {"A": "Traditional MLR", "B": "MLR + IQR", "D": "MLR + Interaction\nTerms", "C": "Enhanced MLR"}
            shades = {"A": "#9aa5b1" if dark else "#7b8794", "B": blue, "D": "#a58bd6" if dark else "#7a5bb5", "C": teal}
            scores = study["metrics"].set_index("Arm")[metric]
            arms = [arm for arm in labels if arm in scores]
            names, values, colors = [labels[arm] for arm in arms], scores.loc[arms], [shades[arm] for arm in arms]
        else:
            names, values, colors = ["MLR + IQR", "Enhanced MLR"], result.metrics[metric], [blue, teal]
        bars = ax.bar(names, values, color=colors, width=.55)
        ax.bar_label(bars, fmt="%.4g", padding=4)
        ax.margins(y=.18)
        yield metric.lower(), figure
    figure, ax = new_chart("Station classifications on held-out observations", ylabel="Observation count")
    categories = [*LABELS, "Pending configuration"]
    counts = p["Overall Station Classification"].value_counts().reindex(categories, fill_value=0)
    bars = ax.bar([x.replace(" ", "\n", 1) for x in categories], counts, color=[teal, "#d6b353", "#d48947", "#bd5555", "#9da5b0"])
    ax.bar_label(bars, padding=3)
    ax.margins(y=.15)
    yield "station_classifications", figure
    validation = getattr(result, "validation", {}) or {}
    folds = validation.get("cv_folds")
    if folds is not None and len(folds):
        figure, ax = new_chart(f"Cross-validation MSE across {len(folds)} folds (IQR-controlled training data)", ylabel="Validation MSE (minutes squared)")
        boxes = ax.boxplot([folds["Baseline MSE"], folds["Enhanced MSE"]], patch_artist=True, widths=.5)
        ax.set_xticks([1, 2], ["MLR + IQR (no interactions)", "Enhanced MLR"])
        for box, color in zip(boxes["boxes"], [blue, teal]):
            box.set(facecolor=color, alpha=.55)
        yield "cv_mse", figure
    confusion = validation.get("classification_confusion")
    if confusion is not None and len(confusion):
        figure = Figure(figsize=(8, 6), layout="constrained")
        FigureCanvasAgg(figure)
        ax = figure.subplots()
        values = confusion.drop(columns=confusion.columns[0]).to_numpy()
        names = [*LABELS, "Pending configuration"]
        ax.imshow(values, cmap="Blues")
        ax.set_xticks(range(len(names)), [n.replace(" ", "\n", 1) for n in names], fontsize=8)
        ax.set_yticks(range(len(names)), names, fontsize=8)
        ax.set(title="Station condition: actual-wait label vs predicted-wait label",
               xlabel="Label using Enhanced MLR predicted wait", ylabel="Label using actual wait")
        peak = values.max() if values.size else 0
        for (row, col), count in np.ndenumerate(values):
            ax.text(col, row, str(count), ha="center", va="center", gid="cell-count",
                    color="white" if peak and count > peak / 2 else "#1f2933")
        yield "classification_agreement", figure
    figure, ax = new_chart("IQR screening of original training observations", ylabel="Unique observation count")
    flagged = result.prepared.flags[ROW_ID].nunique()
    bars = ax.bar(["Not flagged", "Flagged for review"], [len(result.prepared.training) - flagged, flagged], color=[teal, "#c18446"])
    ax.bar_label(bars, padding=3)
    ax.margins(y=.15)
    yield "iqr_screening", figure
    x = result.models.features.transform(result.training, enhanced=True)
    coefficient_rows = result.models.coefficients()
    interaction_rows = coefficient_rows[(coefficient_rows.Model == "Enhanced MLR") & coefficient_rows.Type.isin(["pairwise", "higher-order"])
                                        & ~coefficient_rows["Added for Hierarchy"].astype(bool)]
    for number, (_, row) in enumerate(interaction_rows.iterrows(), 1):
        figure, ax = new_chart(f"Interaction term {number}: fitted contribution", "Observed training interaction product", "Term contribution to wait (minutes)")
        ax.scatter(x[row.Term], x[row.Term] * row.Coefficient, color=teal, s=24, alpha=.65)
        figure.text(.5, .015, row.Term + "\nOne fitted term only; not a causal effect or total predicted wait.", ha="center", fontsize=8, wrap=True)
        figure.get_layout_engine().set(rect=(0, .1, 1, .9))
        yield f"interaction_{number:02d}", figure


def new_chart(title, xlabel="", ylabel=""):
    figure = Figure(figsize=(8, 5), layout="constrained")
    FigureCanvasAgg(figure)
    axis = figure.subplots()
    axis.set(title=title, xlabel=xlabel, ylabel=ylabel)
    axis.spines[["top", "right"]].set_visible(False)
    axis.grid(axis="y", alpha=.18)
    axis.set_axisbelow(True)
    return figure, axis


def _darken(figure):
    from matplotlib.text import Text
    figure.set_facecolor("#161d26")
    for ax in figure.axes:
        ax.set_facecolor("#161d26")
        ax.tick_params(colors="#a1b0bf")
        for spine in ax.spines.values(): spine.set_color("#526174")
        ax.grid(axis="y", color="#91a4b8", alpha=.15)
    for text in figure.findobj(match=Text):
        if text.get_gid() != "cell-count": text.set_color("#dce6f0")


# ==================================================================================================
# METHODOLOGY.md: a written record of what this run did
# ==================================================================================================


def methodology_report(result, manifest):
    """Markdown record of the methods actually applied in this run, for the manuscript."""
    prepared, config = result.prepared, result.prepared.config
    classifier, study = result.classifier, getattr(result, "study", {})
    provenance = getattr(prepared, "provenance", {})
    rules = getattr(classifier, "rule_metadata", {})
    protocol = study.get("metadata", {})
    grouped = config.split_method == "grouped"
    actions = result.audit.Action.value_counts().to_dict() if len(result.audit) else {}
    unresolved = int(result.predictions["Overall Station Classification"].eq("Pending configuration").sum())
    distribution = result.predictions["Overall Station Classification"].value_counts()

    def block(frame):
        return "\n```text\n" + frame.to_string(index=False) + "\n```\n"

    text = [
        "# Methodology as implemented",
        "",
        f"Run `{manifest['run_id']}`, generated {manifest['created_utc']}. Every value below describes this run only.",
        "Use it to align the manuscript with the software; it is not evidence of real-world validity.",
        "",
        "## 1. Dataset and provenance",
        "",
        f"- Source: `{prepared.source}` (SHA-256 `{prepared.source_hash[:16]}…`)",
        f"- Observations: {len(prepared.original)}; six predictors plus Actual Waiting Time in minutes.",
        f"- Vehicle Frequency: actual recorded operations in {config.vehicle_frequency_unit}; Passenger Volume: recorded count in the documented completed window.",
        f"- Predictor schema: {config.schema_version}; numerical: Passenger Volume, Vehicle Frequency; categorical: Station / Stop, Time of Day, Day of Week, Month of Year.",
        f"- Source status: {provenance.get('status', 'undocumented')} — {provenance.get('message', '')}",
    ]
    notes = provenance.get("researcher_notes", {})
    text += [f"- Researcher declaration — {key}: {value}" for key, value in notes.items()] if notes else [
        "- No researcher source declaration was recorded for this run."]

    text += [
        "",
        "## 2. Partitioning before any learning",
        "",
        f"- Method: {'grouped holdout' if grouped else 'random holdout'} "
        f"({protocol.get('split_method', 'random_holdout')}), test fraction {config.test_size}, seed {config.random_state}.",
        f"- Training observations: {len(prepared.training)} original, {len(result.training)} after review. Test observations: {len(prepared.test)}.",
    ]
    text.append(
        f"- Grouping column: `{protocol.get('split_group_column')}`; every observation sharing a group stays in one partition."
        if grouped else
        "- Observations were assigned independently; repeated stations or trips can appear in both partitions.")
    text += [
        "- IQR fences, categorical encoding, severity quartiles, and category means are fitted only on training rows.",
        "",
        "## 3. IQR-based irregularity detection (training only)",
        "",
        f"- Screened variables: {', '.join(config.iqr_columns)}; multiplier {config.iqr_multiplier}.",
        f"- IQR = Q3 − Q1; Lower Bound = Q1 − {config.iqr_multiplier}·IQR; Upper Bound = Q3 + {config.iqr_multiplier}·IQR.",
        f"- Flagged training observations: {prepared.flags[ROW_ID].nunique()}.",
        f"- Recorded decisions: {', '.join(f'{k} = {v}' for k, v in actions.items()) or 'none'}. "
        "`retain_unreviewed` means the observation was kept without an individual decision.",
        "`cap` means the value was automatically capped at the training IQR fence (not a researcher decision).",
        "- Flagged rows are never deleted automatically, and the held-out partition is never reviewed.",
        block(prepared.iqr_bounds.reset_index()),
        "## 4. Model specification and estimation",
        "",
        "- Both models keep all six predictors as main effects and are estimated by Ordinary Least Squares with an intercept.",
        "- Categorical predictors use training-only reference-category indicators:",
        block(result.models.features.encoding_table()),
    ]
    specification = interaction_specification(config)
    terms = [(" × ".join(t["factors"]), t["order"]) for t in specification if not t["added_for_hierarchy"]]
    added = [" × ".join(t["factors"]) for t in specification if t["added_for_hierarchy"]]
    text += [f"- Enhanced-model interaction terms ({len(terms)}): " +
             ("; ".join(f"{name} ({order})" for name, order in terms) or "none selected")]
    text.append(
        f"- Hierarchy principle: lower-order components of each higher-order term are included automatically ({'; '.join(added)}). "
        "With every lower-order term present, centering only reparametrizes the model, so predictions do not depend on "
        "where each variable's zero lies." if added else
        "- No lower-order interaction components were added." + ("" if getattr(config, "hierarchical_interactions", False) else
                                                                  " Hierarchy enforcement is turned off."))
    centering = result.models.features.centering_table()
    if len(centering):
        text += ["- Numerical factors are centered at their training means before interaction products are formed "
                 "(main effects stay in original units). Main-effect coefficients of the enhanced model therefore describe "
                 "the effect at the training mean of the interacting predictors.", block(centering)]
    else:
        text.append("- Interaction products use uncentered predictor values.")
    text += ["- Fitted design diagnostics:", block(pd.DataFrame(result.models.diagnostics))]
    vif = result.models.vif_table()
    if len(vif):
        text += ["- Variance inflation factors (VIF = 1 / (1 − R²) of each term regressed on the others; above 10 indicates "
                 "strong multicollinearity):", block(vif)]
    text += ["- OLS coefficients with classical standard errors, t statistics, two-sided p-values, and 95% confidence "
             "intervals (valid under the usual OLS assumptions of independent, constant-variance errors):",
             block(result.models.coefficients())]

    text += ["## 5. Experiment arms and evaluation", ""]
    if study:
        text += ["- " + f"Arm {arm}: {name}" for arm, name in STUDY_ARMS.items()]
        text += [
            f"- All arms are scored on the same {len(prepared.test)} test observations.",
            block(labeled_metrics(study["metrics"])), block(study["comparisons"]),
        ]
    text += [
        "- Main reported comparison: Traditional MLR (Arm A) vs Enhanced MLR (Arm C). The table below isolates the interaction "
        "terms: \"Baseline MLR\" is Arm B (MLR + IQR, no interaction terms), not the Traditional MLR.",
        block(result.metrics), block(result.comparison),
        f"- Conclusion recorded for this run: {result.conclusion}",
        "- Error = actual − predicted. MSE, RMSE, and MAE use raw predictions, including negative values. "
        "R2 is the held-out coefficient of determination (1 − SSE/SST on the test observations); it can be negative.",
    ]
    if len(result.mode_metrics):
        text += ["- Metrics for this single-mode model (Bus and Train are fitted separately):",
                 block(result.mode_metrics)]
    validation = getattr(result, "validation", {}) or {}
    if "heldout_significance" in validation:
        text += [
            "### 5.1 Paired tests on the held-out observations",
            "",
            "- Each test observation contributes the difference of its squared errors under two arms (first − second). "
            "The Wilcoxon signed-rank test and the paired t-test check whether that difference is centered at zero; α = 0.05.",
            "- Observations from the same station or period may be dependent, which these tests do not model.",
            block(validation["heldout_significance"]),
        ]
    if "cv_summary" in validation:
        meta = validation.get("cv_metadata", {})
        text += [
            "### 5.2 Repeated k-fold cross-validation (reviewed training partition only)",
            "",
            f"- Design: {meta.get('design')}, {meta.get('folds')} folds × {meta.get('repeats')} repeats = "
            f"{meta.get('fitted_folds')} fitted folds, seed {meta.get('seed')}. The held-out test observations are never used.",
            "- In every fold the encoding, centering means, and OLS coefficients are re-estimated on that fold's training rows only. "
            "IQR review decisions are taken as already recorded on the full training partition.",
            "- The corrected resampled t-test (Nadeau & Bengio, 2003) adjusts the fold-level variance for overlapping training sets.",
            block(validation["cv_summary"]), block(validation["cv_significance"]),
        ]
    for note in validation.get("notes", []):
        text.append(f"- {note}")

    text += [
        "## 6. Multi-Factor Threshold-Based Station Classification",
        "",
        "- Seven factors: the six predictors plus the Enhanced MLR predicted waiting time; each carries weight 1/7.",
        "- Multi-Factor Station Score = (sum of the seven severity scores) / 7, evaluated unrounded.",
        f"- Predicted-wait severity bands (minutes): ≤ {config.wait_thresholds[0]} = 0; "
        f"≤ {config.wait_thresholds[1]} = 1; ≤ {config.wait_thresholds[2]} = 2; above = 3.",
        f"- Overall bands: [0, {config.station_thresholds[0]}) Normal Operation; "
        f"[{config.station_thresholds[0]}, {config.station_thresholds[1]}) Minor Delay; "
        f"[{config.station_thresholds[1]}, {config.station_thresholds[2]}) Moderate Delay; "
        f"[{config.station_thresholds[2]}, 3] Severe Delay.",
        "- Numerical factors use reviewed-training quartiles with linear interpolation (≤ Q1 = 0, ≤ Q2 = 1, ≤ Q3 = 2, above = 3; "
        "reversed for lower-is-worse)." + (
            " Direction comes from the configured setting, otherwise from the sign of that factor's coefficient in an additive "
            "OLS fit on the reviewed training rows (all six factors together, so each effect is measured with the others held "
            f"constant). A factor whose partial F-test p-value is at least {rules.get('adjusted_model', {}).get('effect_alpha', 0.05)} "
            "has no detectable effect and scores 0 for every value."
            if getattr(classifier, "basis", "marginal") == "adjusted" and rules.get("adjusted_model", {}).get("available") else
            " Direction comes from the configured setting, otherwise from the sign of the training Pearson correlation with "
            "Actual Waiting Time."),
        block(classifier.thresholds.reset_index()),
        f"- Revised classification approved: {config.classification_approved}. Rationale: {config.research_notes.get('classification_rationale', '') or 'not documented'}.",
        "- Station / Stop, Time of Day, Day of Week, and Month of Year receive no automatic severity scores. Only explicitly approved mappings are applied. Category means are descriptive evidence, not operational severity thresholds.",
        block(classifier.evidence),
        "- Negative predictions keep their raw value in evaluation; only the classification input is floored at zero.",
        f"- Label distribution across the {len(result.predictions)} test observations:",
        block(distribution.rename("Observations").rename_axis("Overall Station Classification").reset_index()),
        f"- Unresolved observations (Requires Researcher Decision): {unresolved}. "
        "They stay in the denominator and their reasons are exported per observation.",
    ]
    if "classification_agreement" in validation:
        text += [
            "- Classification agreement check: each test observation is classified twice, once with the Enhanced MLR "
            "predicted wait and once with its actual wait; the other six factors are identical. This shows how prediction "
            "error changes the station condition. It does not validate the thresholds against operational standards.",
            block(validation["classification_agreement"]),
            "- Rows: label from the actual wait. Columns: label from the predicted wait.",
            block(validation["classification_confusion"]),
        ]
    aggregation = result.station_aggregation or {}
    text.append(
        f"- Station summary grouped by `{aggregation.get('grouping_column')}`: {aggregation.get('station_count', 0)} stations, "
        f"{aggregation.get('ungrouped_records', 0)} test rows without an identifier. It averages classifiable scores "
        "for the test period only and is not a real-time station state."
        if aggregation.get("available") else
        f"- Station-level summary unavailable: {aggregation.get('reason', 'no station identifier present')}.")

    text += [
        "",
        "## 7. Environment and reproducibility",
        "",
        f"- Python {manifest['python']}; " + ", ".join(f"{name} {ver}" for name, ver in manifest["packages"].items()) + ".",
        "- The bundle stores the source hash, configuration hash, source-code hashes, split membership, review decisions, "
        "fitted models, and classification rules.",
        "",
        "## 8. Limitations recorded for this run",
        "",
        *[f"- {warning}" for warning in result.warnings],
        "",
        "These statements describe software behavior on the supplied dataset. They do not establish operational validity "
        "of the thresholds or real-world predictive performance.",
        "",
    ]
    return "\n".join(text)
