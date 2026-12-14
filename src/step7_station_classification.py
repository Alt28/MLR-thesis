"""STEP 7 OF THE PROPOSED ALGORITHM: MULTI-FACTOR THRESHOLD-BASED STATION CLASSIFICATION  (SOLUTION 3)

    7a  The seven factors: six predictors + the wait
        predicted by the Enhanced MLR ................. StationClassifier.classify()
    7b  Severity score 0, 1, 2 or 3 for each factor ... numerical_severity(), waiting_time_severity(),
                                                        and the rules learned in StationClassifier.fit()
    7c  Multi-Factor Station Score = average of seven . StationClassifier.classify()
    7d  Station condition from the score .............. station_label()
    7e  Return the classification ..................... StationClassifier.classify()
    7f  A negative predicted wait counts as zero here . StationClassifier.classify()

Called by run_experiment() in proposed_algorithm.py. Next: step8_return_results.py
"""
import numpy as np
import pandas as pd
from scipy import stats
from .config import CATEGORICAL, NUMERICAL, PREDICTORS, TARGET, LABELS, STATION_THRESHOLDS, WAIT_THRESHOLDS
from .step3_interaction_terms import FeatureBuilder

CLASSIFICATION_VERSION = 5
INSUFFICIENT = "Insufficient Variation for Classification"
UNDEFINED = "Requires Researcher Decision"
NO_EFFECT = "No detectable adjusted effect"
EFFECT_ALPHA = 0.05
# Both measured predictors need a documented unit before any station label is issued.
REQUIRED_UNITS = {"Vehicle Frequency": "vehicle_frequency_unit"}
SEVERITIES = ("Normal", "Minor", "Moderate", "Severe")
# Numerical-resolution safeguards, not statistical significance tests.
VARIATION_RTOL = 1e-9
VARIATION_ATOL = 1e-12
CORRELATION_ZERO_TOLERANCE = 1e-12


# ==================================================================================================
# STEP 7b. Severity scores, and STEP 7d. the condition bands
# ==================================================================================================


def numerical_severity(values, quartiles, direction="higher"):
    """STEP 7b. Up to Q1 = 0, up to Q2 = 1, up to Q3 = 2, above Q3 = 3; reversed when a low value is worse."""
    if direction not in ("higher", "lower"):
        raise ValueError("Numerical severity direction must be higher or lower.")
    scores = np.searchsorted(np.asarray(quartiles, dtype=float), np.asarray(values, dtype=float), side="left")  # 0, 1, 2 or 3
    return scores if direction == "higher" else 3 - scores  # back to StationClassifier.classify() in step7_station_classification.py, line 226


def waiting_time_severity(predictions, thresholds=WAIT_THRESHOLDS):
    """STEP 7b. Predicted wait: up to 5 minutes = 0, up to 8 = 1, up to 12 = 2, more than 12 = 3."""
    return np.searchsorted(thresholds, np.maximum(0, predictions), side="left")  # 0, 1, 2 or 3


def station_label(score, thresholds=STATION_THRESHOLDS):
    """STEP 7d. Below 0.75 Normal Operation, below 1.50 Minor Delay, below 2.25 Moderate Delay, up to 3 Severe Delay."""
    if not np.isfinite(score) or not 0 <= score <= 3:
        raise ValueError("Combined station score must be finite and between 0 and 3.")
    return LABELS[np.searchsorted(thresholds, score, side="right")]  # name of the condition


# ==================================================================================================
# STEP 7a to 7f. The classifier
# ==================================================================================================


class StationClassifier:
    """Learns the severity rules from the training rows with fit(), then labels observations with classify()."""

    def __init__(self, config):
        self.config = config

    def undeclared_units(self):
        """Factors whose measurement unit has not been documented for this experiment."""
        return [factor for factor, field in REQUIRED_UNITS.items()
                if not str(getattr(self.config, field, "")).strip()]

    def fit(self, training):
        """STEP 7b. Learn the severity rules from the IQR-controlled training rows only."""
        self.config.validate()
        self.method_version = CLASSIFICATION_VERSION
        self.automatic = getattr(self.config, "category_scoring", "manual") == "automatic"
        self.thresholds = training[list(NUMERICAL)].quantile([.25, .5, .75], interpolation="linear").T  # Q1, Q2, Q3 of each number
        self.thresholds.columns = ["Q1", "Q2", "Q3"]
        self.thresholds.index.name = "Factor"
        self.target_quartiles = training[TARGET].quantile([.25, .5, .75], interpolation="linear").to_numpy(dtype=float)  # Q1, Q2, Q3 of the actual waits
        self.target_status = variation_status(training[TARGET], self.target_quartiles)  # go to variation_status() in step7_station_classification.py (Stop 113)
        self.basis = getattr(self.config, "severity_basis", "adjusted")
        self.adjusted = (adjusted_effects(training, self.config) if self.basis == "adjusted" and self.target_status == "Valid"
                         else {"available": False, "reason": "Marginal basis selected." if self.basis == "marginal"
                               else "Actual waiting time has insufficient variation.", "factors": {}})
        self._fit_numerical_rules(training)  # Passenger Volume and Vehicle Frequency
        self._fit_category_rules(training)   # Station / Stop, Time of Day, Day of Week, Month of Year
        self.rule_metadata = self._rule_record(training)
        return self

    def _fit_numerical_rules(self, training):
        """STEP 7b. Quartiles Q1, Q2, Q3 of each numerical factor, and whether a high or a low value is worse."""
        adjusted_factors = self.adjusted["factors"] if self.adjusted["available"] else {}
        self.directions = {}
        self.factor_status = {}
        self.no_effect = set()
        for col in NUMERICAL:
            q = self.thresholds.loc[col, ["Q1", "Q2", "Q3"]].to_numpy(dtype=float)
            status = variation_status(training[col], q)
            correlation = None
            if status == "Valid" and self.target_status == "Valid":
                candidate = float(training[col].corr(training[TARGET]))
                if np.isfinite(candidate): correlation = candidate
            configured = self.config.numerical_directions.get(col)
            direction = configured
            adjusted = adjusted_factors.get(col)
            if configured:
                source = "Researcher configuration"
            elif adjusted is not None and status == "Valid":
                if adjusted["p_value"] >= EFFECT_ALPHA:
                    source = f"{NO_EFFECT} (p = {adjusted['p_value']:.3g}); every value scores 0"
                    self.no_effect.add(col)                 # no effect on the wait: score 0
                else:
                    source = "Adjusted MLR coefficient (other factors held constant)"
                    direction = "higher" if adjusted["coefficient"] > 0 else "lower"  # which side means a longer wait
            else:
                source = "Training Pearson correlation"
                if correlation is not None and abs(correlation) > CORRELATION_ZERO_TOLERANCE:
                    direction = "higher" if correlation > 0 else "lower"
            if status == "Valid" and direction is None and col not in self.no_effect:
                status = UNDEFINED
            # Even a configured direction cannot make constant quartiles meaningful.
            self.directions[col] = direction if status == "Valid" else None
            if status != "Valid":
                self.no_effect.discard(col)
            self.factor_status[col] = status
            self.thresholds.loc[col, "Direction"] = self.directions[col]
            self.thresholds.loc[col, "Configured Direction"] = configured
            self.thresholds.loc[col, "Direction Source"] = source
            self.thresholds.loc[col, "Adjusted MLR Coefficient"] = adjusted["coefficient"] if adjusted else None
            self.thresholds.loc[col, "Adjusted Effect p-value"] = adjusted["p_value"] if adjusted else None
            self.thresholds.loc[col, "Training Pearson Correlation"] = correlation
            self.thresholds.loc[col, "Status"] = status
            self.thresholds.loc[col, "Training Unique Values"] = training[col].nunique()

    def _fit_category_rules(self, training):
        """STEP 7b. Score of each category: its mean training wait placed in the quartiles of the training waits."""
        self.category_mappings = {col: {} for col in CATEGORICAL}
        self.evidence = category_evidence(training)         # average wait of each category
        rows = self.evidence.to_dict(orient="records")
        # Include explicitly configured categories absent from training, without fabricating evidence.
        for col in CATEGORICAL:
            seen = set(training[col])
            for category in self.config.category_severity.get(col, {}):
                if category not in seen:
                    rows.append({"Factor": col, "Category": category, "Training Count": 0,
                                 "Mean Actual Wait": None, "Median Actual Wait": None})
        automatic = self.automatic
        for row in rows:
            col, category = row["Factor"], row["Category"]
            override = self.config.category_severity.get(col, {}).get(category)
            mean = row.get("Mean Actual Wait")
            # Automatic: the category's mean training wait placed in the training actual-wait quartiles
            # (<= Q1 = 0, (Q1, Q2] = 1, (Q2, Q3] = 2, > Q3 = 3). Approved manual mappings take precedence.
            derived = (int(np.searchsorted(self.target_quartiles, float(mean), side="left"))  # 0, 1, 2 or 3
                       if automatic and self.target_status == "Valid" and mean is not None and np.isfinite(mean) else None)
            if self.config.classification_approved and override is not None:
                score, source = override, "Approved researcher mapping"
            elif derived is not None:
                score, source = derived, "Automatic: mean training wait vs. training wait quartiles"
            else:
                score = None
                source = ("No training observations for this category" if automatic
                          else "Pending documented classification approval")
            status = "Valid" if score is not None else UNDEFINED
            if score is not None: self.category_mappings[col][category] = score
            row.update({"Q1": self.target_quartiles[0], "Q2": self.target_quartiles[1], "Q3": self.target_quartiles[2],
                        "Threshold Variable": TARGET, "Direction": "higher", "Mapping Source": source,
                        "Status": status, "Severity Score": score, "Derived Severity Score": derived,
                        "Severity": SEVERITIES[score] if score is not None else status})
        self.evidence = pd.DataFrame(rows)

    def _rule_record(self, training):
        """The rules of this run, saved with the results (STEP 8f)."""
        adjusted_factors = self.adjusted["factors"] if self.adjusted["available"] else {}
        return {  # back to StationClassifier.fit() in step7_station_classification.py, line 91
            "classification_approved": self.config.classification_approved,
            "category_scoring": self.config.category_scoring,
            "category_method": ("Automatic: each station/calendar category scores 0-3 by placing its mean reviewed-training "
                                "actual wait in the training actual-wait quartiles; approved manual mappings take precedence."
                                if self.automatic else
                                "Explicit documented mappings only; no calendar or station severity is inferred."),
            "approval_rationale": self.config.research_notes.get("classification_rationale", ""),
            "classification_version": self.method_version, "training_rows": len(training),
            "quartile_source": "IQR-controlled training data only", "quantile_interpolation": "linear",
            "actual_wait_quartiles": dict(zip(("Q1", "Q2", "Q3"), self.target_quartiles.tolist())),
            "actual_wait_variation_status": self.target_status,
            "category_mappings": self.category_mappings, "numerical_directions": self.directions,
            "severity_basis": self.basis,
            "adjusted_model": {"available": self.adjusted["available"], "reason": self.adjusted["reason"],
                               "effect_alpha": EFFECT_ALPHA,
                               "factor_p_values": {c: f["p_value"] for c, f in adjusted_factors.items()},
                               "no_detectable_effect": sorted(self.no_effect)},
            "direction_method": ("Configured direction takes precedence; otherwise the sign of the additive OLS coefficient "
                                 "(other factors held constant). A factor whose partial F-test p-value is at least "
                                 f"{EFFECT_ALPHA} has no detectable effect and scores 0. Falls back to the training Pearson "
                                 "correlation sign when the additive fit is unavailable or the marginal basis is selected."),
            "variation_relative_tolerance": VARIATION_RTOL, "variation_absolute_tolerance": VARIATION_ATOL,
            "correlation_zero_tolerance": CORRELATION_ZERO_TOLERANCE,
            "measurement_units": {factor: str(getattr(self.config, field, "")).strip()
                                  for factor, field in REQUIRED_UNITS.items()},
            "wait_thresholds": list(self.config.wait_thresholds), "station_thresholds": list(self.config.station_thresholds),
        }

    def classify(self, observations, predicted_wait):
        """STEP 7a to 7f. Seven factors -> seven severity scores -> one average score -> one station condition."""
        predictions = np.asarray(predicted_wait, dtype=float)  # from the Enhanced MLR
        if len(predictions) != len(observations) or not np.isfinite(predictions).all():
            raise ValueError("Classification requires one finite predicted wait per observation.")
        output = pd.DataFrame(index=observations.index)
        # STEP 7b: severity 0, 1, 2 or 3 for each of the seven factors.
        for col in CATEGORICAL:  # Station / Stop, Time of Day, Day of Week, Month of Year
            evidence = self.evidence[self.evidence.Factor.eq(col)].set_index("Category")
            output[f"{col} Severity"] = observations[col].map(self.category_mappings[col]).astype(float)  # score of the category
            output[f"{col} Classification Status"] = observations[col].map(evidence.Status).fillna(UNDEFINED)
            output[f"{col} Category Mean"] = observations[col].map(evidence["Mean Actual Wait"])
        for col in NUMERICAL:  # Passenger Volume, Vehicle Frequency
            direction = self.directions[col]
            if col in getattr(self, "no_effect", set()):
                output[f"{col} Severity"] = 0.0
            else:
                output[f"{col} Severity"] = (
                    numerical_severity(observations[col], self.thresholds.loc[col, ["Q1", "Q2", "Q3"]], direction)  # score of the number
                    if direction else np.nan)
            output[f"{col} Classification Status"] = self.factor_status[col]
        output["Waiting Time Used for Classification"] = np.maximum(0, predictions)  # STEP 7f: a negative wait counts as 0
        output["Predicted Waiting Time Severity"] = waiting_time_severity(predictions, self.config.wait_thresholds)  # score of the wait
        output["Predicted Waiting Time Classification Status"] = "Valid"
        severity_columns = [f"{c} Severity" for c in PREDICTORS] + ["Predicted Waiting Time Severity"]  # the seven scores
        complete = output[severity_columns].notna().all(axis=1)
        active = self.config.classification_approved or getattr(self, "automatic", False)
        if not active: complete[:] = False
        undeclared = self.undeclared_units()
        if undeclared: complete[:] = False
        # STEP 7c: Multi-Factor Station Score = sum of the seven severity scores / 7.
        output["Multi-Factor Station Score"] = output[severity_columns].sum(axis=1, min_count=7).div(7).where(complete)
        # STEP 7d: score -> Normal Operation, Minor Delay, Moderate Delay or Severe Delay.
        output["Overall Station Classification"] = output["Multi-Factor Station Score"].map(
            lambda score: station_label(score, self.config.station_thresholds) if pd.notna(score) else "Pending configuration")  # go to station_label() in step7_station_classification.py (Stop 129)
        reasons = []
        for rid in observations.index:
            missing = [f"{col}: {output.at[rid, col + ' Classification Status']}" for col in PREDICTORS
                       if pd.isna(output.at[rid, col + " Severity"])]
            missing.extend(f"{factor} unit: {UNDEFINED}" for factor in undeclared)
            if not active:
                missing.append("Revised seven-factor classification requires documented research approval")
            reasons.append("; ".join(missing))
        output["Missing Classification Definitions"] = reasons
        return output  # STEP 7e


# ==================================================================================================
# Evidence behind the rules of STEP 7b (training rows only)
# ==================================================================================================


def category_evidence(training):
    """Number of rows, mean wait and median wait of every category in the training rows."""
    frames = []
    for col in CATEGORICAL:
        grouped = training.groupby(col, sort=True)[TARGET].agg(["count", "mean", "median"])
        grouped.index.name = "Category"
        grouped = grouped.reset_index().rename(columns={"count": "Training Count", "mean": "Mean Actual Wait", "median": "Median Actual Wait"})
        grouped.insert(0, "Factor", col)
        frames.append(grouped)
    return pd.concat(frames, ignore_index=True)  # back to StationClassifier._fit_category_rules() in step7_station_classification.py, line 142


def adjusted_effects(training, config):
    """Additive OLS on reviewed training rows: each factor's effect with the other five held constant.

    Returns per-factor coefficients (minutes) and a partial F-test p-value, or a reason when the fit is unusable.
    """
    try:
        builder = FeatureBuilder(config).fit(training)
        x = builder.transform(training)
    except ValueError as exc:
        return {"available": False, "reason": str(exc), "factors": {}}
    design = np.column_stack([np.ones(len(x)), x.to_numpy(dtype=float)])
    y = training[TARGET].to_numpy(dtype=float)
    n, k = design.shape
    if np.linalg.matrix_rank(design) < k or n - k <= 0:
        return {"available": False, "reason": "The additive design is rank-deficient or has too few training rows.", "factors": {}}
    beta = np.linalg.lstsq(design, y, rcond=None)[0]
    rss = float(np.sum((y - design @ beta) ** 2))
    df = n - k
    columns = list(x.columns)
    factors = {}
    for col in PREDICTORS:
        names = builder.blocks[col]
        if not names:
            continue
        positions = [1 + columns.index(name) for name in names]
        reduced = np.delete(design, positions, axis=1)
        reduced_rss = float(np.sum((y - reduced @ np.linalg.lstsq(reduced, y, rcond=None)[0]) ** 2))
        gain = max(reduced_rss - rss, 0.0)
        if rss > 0:
            p_value = float(stats.f.sf((gain / len(names)) / (rss / df), len(names), df))
        else:
            p_value = 0.0 if gain > 0 else 1.0
        if col in NUMERICAL:
            factors[col] = {"coefficient": float(beta[positions[0]]), "p_value": p_value}
        else:
            effects = {builder.categories[col][0]: 0.0}
            effects.update({category: float(beta[p]) for category, p in zip(builder.categories[col][1:], positions)})
            factors[col] = {"effects": effects, "p_value": p_value}
    return {"available": True, "reason": None, "factors": factors, "residual_df": df}  # back to StationClassifier.fit() in step7_station_classification.py, line 86


def variation_status(values, quartiles):
    """Quartiles are usable only when the values actually differ."""
    values = np.asarray(values, dtype=float)
    quartiles = np.asarray(quartiles, dtype=float)
    if not len(values) or not np.isfinite(values).all() or not np.isfinite(quartiles).all():
        return INSUFFICIENT
    tolerance = VARIATION_ATOL + VARIATION_RTOL * float(np.max(np.abs(values)))
    if len(np.unique(values)) < 2 or np.ptp(values) <= tolerance:
        return INSUFFICIENT
    q_tolerance = VARIATION_ATOL + VARIATION_RTOL * float(np.max(np.abs(quartiles)))
    return INSUFFICIENT if np.ptp(quartiles) <= q_tolerance else "Valid"  # back to StationClassifier.fit() in step7_station_classification.py, line 84


# ==================================================================================================
# STEP 8e. Summary per station
# ==================================================================================================


def aggregate_station_scores(predictions, thresholds=STATION_THRESHOLDS, station_column="Station / Stop"):
    """STEP 8e. Station-level summary: the average score of the observations of each station."""
    columns = ["Station ID", "Test Records", "Classifiable Records", "Unresolved Records",
               "Mean Multi-Factor Station Score", "Overall Station Classification"]
    station_names = {station_column.lower(), "station"}
    source_column = next((column for column in predictions.columns
                          if str(column).strip().lower() in station_names), None)
    if source_column is None:
        return pd.DataFrame(columns=columns), {
            "available": False, "grouping_column": station_column,
            "reason": f"Add a {station_column} column to enable station-level summaries.",
            "station_count": 0, "ungrouped_records": len(predictions),
        }

    identifiers = predictions[source_column]
    has_identifier = identifiers.notna() & identifiers.astype(str).str.strip().ne("")
    grouped = pd.DataFrame({
        "Station ID": identifiers.loc[has_identifier].astype(str).str.strip(),
        "Multi-Factor Station Score": pd.to_numeric(
            predictions.loc[has_identifier, "Multi-Factor Station Score"], errors="coerce"),
    })
    if grouped.empty:
        return pd.DataFrame(columns=columns), {
            "available": False, "grouping_column": source_column,
            "reason": f"No test observations have a nonempty {source_column} value.",
            "station_count": 0, "ungrouped_records": len(predictions),
        }

    summary = grouped.groupby("Station ID", sort=True).agg(
        **{
            "Test Records": ("Multi-Factor Station Score", "size"),
            "Classifiable Records": ("Multi-Factor Station Score", "count"),
            "Mean Multi-Factor Station Score": ("Multi-Factor Station Score", "mean"),  # average per station
        }
    ).reset_index()
    summary["Unresolved Records"] = summary["Test Records"] - summary["Classifiable Records"]
    summary["Overall Station Classification"] = summary["Mean Multi-Factor Station Score"].map(
        lambda score: station_label(score, thresholds) if pd.notna(score) else "Pending configuration")
    summary = summary[columns]
    return summary, {  # back to run_experiment() in proposed_algorithm.py, line 141
        "available": True, "grouping_column": source_column, "reason": None,
        "station_count": len(summary), "ungrouped_records": int((~has_identifier).sum()),
        "aggregation": "Mean of classifiable held-out observation scores per station; unresolved records are counted, not scored.",
    }
