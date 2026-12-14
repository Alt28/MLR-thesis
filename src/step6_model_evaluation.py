"""STEP 6 OF THE PROPOSED ALGORITHM: MODEL EVALUATION

    6a  Compare the predictions with the actual waits . metrics()
    6b  Compute MSE and RMSE .......................... metrics()
    6c  Compare the MSE and RMSE of the models ........ controlled_comparison()
    6d  Traditional vs Solution 1, vs Solution 2, and
        vs Enhanced; and the station conditions ....... controlled_comparison(), classification_agreement()

Called by run_experiment() in proposed_algorithm.py. Next: step7_station_classification.py
The statistical checks at the bottom describe variability within this dataset only.
"""
import math
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import cohen_kappa_score, mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import RepeatedKFold
from .config import LABELS, ROW_ID, TARGET
from .step1_dataset_collection import resolve_group_column
from .step4_5_training_and_prediction import MLRModels

METRICS = ("MSE", "RMSE", "MAE", "R2")
LOWER_IS_BETTER = {"MSE": True, "RMSE": True, "MAE": True, "R2": False}

# ==================================================================================================
# The four models that are compared, all on the same test rows
# ==================================================================================================

PROTOCOL_VERSION = 1
STUDY_ARMS = {
    "A": "Traditional MLR (original data, no IQR, no interaction terms)",
    "B": "MLR + IQR (Solution 1 only, no interaction terms)",
    "D": "MLR + Interaction Terms (Solution 2 only, original data, no IQR)",
    "C": "Enhanced MLR (Solution 1 IQR + Solution 2 interaction terms)",
}
# Arm A is the Traditional MLR. The "Baseline ..." columns stored by the two-model workflow are arm B:
# the additive model after the IQR control, i.e. the Enhanced MLR without its interaction terms.
TRADITIONAL_WAIT = "Traditional Predicted Waiting Time"
TRADITIONAL_ERROR = "Traditional Error (actual - predicted)"
# Arm D is SOP 2 on its own: the Traditional MLR plus interaction terms, still without any IQR control.
INTERACTION_WAIT = "Interaction Terms Only Predicted Waiting Time"
MAIN_COMPARISON = ("A vs C (Traditional vs Enhanced); A vs B tests Solution 1 alone, A vs D tests Solution 2 alone, "
                   "and B vs C tests the interaction terms after the IQR control")


def labeled_metrics(scores):
    """Scores with the current model names; runs saved earlier stored older names."""
    return scores.assign(Model=scores["Arm"].map(STUDY_ARMS).fillna(scores["Model"]))


# ==================================================================================================
# STEP 6a and 6b. MSE and RMSE
# ==================================================================================================


def metrics(actual, predicted):
    """STEP 6a and 6b. Compare the predicted waits with the actual waits: MSE, RMSE, MAE and R2."""
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    mse = float(mean_squared_error(actual, predicted))  # MSE = average of (actual - predicted) squared
    if not math.isfinite(mse):
        raise ValueError("MSE is non-finite; check the recorded values and model conditioning.")
    # R² is undefined for fewer than two observations or a constant actual wait.
    r2 = float(r2_score(actual, predicted)) if len(actual) >= 2 and np.ptp(actual) > 0 else float("nan")
    # RMSE = square root of the MSE, so it is in minutes.
    return {"MSE": mse, "RMSE": math.sqrt(mse), "MAE": float(mean_absolute_error(actual, predicted)), "R2": r2}  # back to controlled_comparison() in step6_model_evaluation.py, line 84


# ==================================================================================================
# STEP 6c and 6d. Compare the models
# ==================================================================================================


def controlled_comparison(prepared, controlled, predictions, interaction_config):
    """STEP 6c and 6d. The error of each model, and how much each solution lowers it.

    A vs B = Solution 1 alone, A vs D = Solution 2 alone, A vs C = both solutions (the Enhanced MLR).
    `predictions` is the table from predict_all_models().
    """
    original, capped = len(prepared.training), len(controlled)
    training_rows = {"A": original, "B": capped, "D": original, "C": capped}
    scores = pd.DataFrame([  # STEP 6b: MSE and RMSE of each model
        {"Arm": arm, "Model": name, "Training Rows": training_rows[arm], "Test Rows": len(predictions),
         **metrics(predictions[TARGET], predictions[f"{arm} Predicted Wait"])}  # MSE and RMSE of this model
        for arm, name in STUDY_ARMS.items()])
    identical_data = prepared.training.equals(controlled)
    differences = pd.DataFrame([_comparison(scores, *pair, identical_data) for pair in (  # STEP 6c and 6d
        ("A", "B", "Effect of IQR control of unusual values"),  # Solution 1
        ("B", "C", "Effect of selected interaction terms after IQR control"),
        ("A", "C", "Combined workflow comparison"),         # Solution 1 + 2
        ("A", "D", "Effect of interaction terms without IQR control"))])  # Solution 2
    grouped = prepared.config.split_method == "grouped"
    metadata = {
        "version": PROTOCOL_VERSION, "arms": dict(STUDY_ARMS), "review_changed_training_data": not identical_data,
        "same_test_observations": True, "test_record_ids": list(prepared.test.index),
        "split_method": "grouped_holdout" if grouped else "random_holdout",
        "split_group_column": resolve_group_column(prepared.original, prepared.config) if grouped else None,
        "test_fraction": prepared.config.test_size,
        "random_seed": prepared.config.random_state,
        "interpretation": "Descriptive results for one fixed holdout. No statistical significance or generalization guarantee is inferred.",
        "main_comparison": MAIN_COMPARISON,
        "interaction_only_terms": [list(t) for t in (*interaction_config.pairwise_interactions,
                                                     *interaction_config.higher_order_interactions)],
    }
    return {"metrics": scores, "comparisons": differences, "predictions": predictions, "metadata": metadata}  # back to run_experiment() in proposed_algorithm.py, line 122


def _comparison(scores, before, after, question, identical_data=False):
    """How much the error went down from one model to the other."""
    first, second = scores.set_index("Arm").loc[[before, after]].to_dict("records")
    equal = np.isclose(first["MSE"], second["MSE"], rtol=1e-9, atol=1e-12)
    outcome = "Effectively equal error" if equal else "Lower error" if second["MSE"] < first["MSE"] else "Higher error"
    if before == "A" and after == "B" and identical_data:
        outcome = "No training data changed; IQR benefit was not demonstrated"
    return {"Comparison": f"{before} vs {after}", "Question": question,  # back to controlled_comparison() in step6_model_evaluation.py, line 87
            "MSE reduction": first["MSE"] - second["MSE"],  # positive = lower error
            "RMSE reduction (min)": first["RMSE"] - second["RMSE"],
            "MAE reduction (min)": first["MAE"] - second["MAE"],
            "Outcome for second arm": outcome}


def compare_models(actual, predictions):
    """MSE and RMSE of the two models fitted on the IQR-controlled rows: without and with the interaction terms."""
    baseline = metrics(actual, predictions["Baseline Predicted Waiting Time"])  # Model B
    enhanced = metrics(actual, predictions["Enhanced Predicted Waiting Time"])  # Model C
    table = pd.DataFrame([{"Model": "Baseline MLR", **baseline}, {"Model": "Enhanced MLR", **enhanced}])
    rows = []
    for key in METRICS:
        change = baseline[key] - enhanced[key]
        lower = LOWER_IS_BETTER[key]
        improvement = (100 * change / baseline[key]) if lower and baseline[key] > 0 else np.nan
        better = bool(change > 0) if lower else bool(change < 0)
        rows.append({"Metric": key, "Baseline minus Enhanced": change, "Improvement (%)": improvement,
                     "Better Direction": "lower" if lower else "higher",
                     "Enhanced Better": better if math.isfinite(change) and not np.isclose(change, 0, atol=1e-12) else False})
    differences = pd.DataFrame(rows)
    if np.isclose(baseline["MSE"], enhanced["MSE"], rtol=1e-9, atol=1e-12):
        conclusion = "Both models have effectively equal held-out error in this experiment."
    elif enhanced["MSE"] < baseline["MSE"]:
        conclusion = "Enhanced MLR has lower held-out MSE and RMSE in this experiment."
    else:
        conclusion = "Enhanced MLR has higher held-out MSE and RMSE in this experiment."
    return table, differences, conclusion  # back to run_experiment() in proposed_algorithm.py, line 124


def metrics_by_mode(prepared, predictions, transport_modes):
    """The same scores listed under Bus or Train."""
    rows = []
    for mode in ("bus", "train"):
        selected = transport_modes.eq(mode)
        if not selected.any():
            continue
        for label, prefix in (("Baseline MLR", "Baseline"), ("Enhanced MLR", "Enhanced")):
            rows.append({
                "Transport Mode": mode.title(), "Model": label, "Test Rows": int(selected.sum()),
                **metrics(prepared.test.loc[selected, TARGET],
                          predictions.loc[selected, f"{prefix} Predicted Waiting Time"]),
            })
    return pd.DataFrame(rows, columns=["Transport Mode", "Model", "Test Rows", *METRICS])  # back to run_experiment() in proposed_algorithm.py, line 125


# ==================================================================================================
# STEP 6d. Station conditions from the predicted waits against the actual waits (Solution 3)
# ==================================================================================================

PENDING = "Pending configuration"


def classification_agreement(classifier, test, predicted_classification):
    """STEP 6d. Compare the conditions from the predicted waits with the conditions from the actual waits."""
    reference = classifier.classify(test, test[TARGET])     # condition from the actual wait
    actual_label = reference["Overall Station Classification"]
    predicted_label = predicted_classification["Overall Station Classification"]
    order = [*LABELS, PENDING]
    confusion = pd.crosstab(actual_label, predicted_label).reindex(index=order, columns=order, fill_value=0)
    confusion.index.name = "Label from actual wait"
    confusion = confusion.reset_index().rename(columns={c: f"Predicted-wait label: {c}" for c in order})
    resolved = actual_label.isin(LABELS) & predicted_label.isin(LABELS)
    rank = {label: i for i, label in enumerate(LABELS)}
    a, p = actual_label[resolved].map(rank), predicted_label[resolved].map(rank)
    wait_actual = reference["Predicted Waiting Time Severity"]
    wait_predicted = predicted_classification["Predicted Waiting Time Severity"]

    def kappa(weights=None):
        if len(a) < 2 or len(set(a) | set(p)) < 2:
            return np.nan
        with np.errstate(divide="ignore", invalid="ignore"):
            value = cohen_kappa_score(a, p, labels=list(range(len(LABELS))), weights=weights)
        return float(value) if np.isfinite(value) else np.nan

    resolved_count = int(resolved.sum())
    summary = pd.DataFrame([
        {"Measure": "Test observations", "Value": len(test), "Note": ""},
        {"Measure": "Observations resolved under both labels", "Value": resolved_count,
         "Note": "Agreement is computed only where both labels are one of the four conditions."},
        {"Measure": "Exact agreement (%)", "Value": 100 * float((a == p).mean()) if resolved_count else np.nan, "Note": ""},
        {"Measure": "Agreement within one condition level (%)", "Value": 100 * float(((a - p).abs() <= 1).mean()) if resolved_count else np.nan, "Note": ""},
        {"Measure": "Cohen's kappa", "Value": kappa(), "Note": "Chance-corrected agreement; undefined when only one condition occurs."},
        {"Measure": "Linear-weighted Cohen's kappa", "Value": kappa("linear"), "Note": "Partial credit for adjacent conditions."},
        {"Measure": "Waiting-time factor agreement (%)", "Value": 100 * float((wait_actual == wait_predicted).mean()),
         "Note": "Agreement of the predicted-wait severity score alone, across all test observations."},
    ])
    return summary, confusion  # back to validation_report() in step6_model_evaluation.py, line 238


def condition_comparison(classifier, test, study_predictions, enhanced_agreement):
    """STEP 6d, SOP 3: the same seven-factor rules applied to the Traditional (arm A) and Enhanced (arm C) predictions,
    each compared with the condition obtained from the actual wait. The Traditional MLR itself outputs minutes only."""
    traditional = classifier.classify(test, study_predictions["A Predicted Wait"])  # condition from the Traditional prediction
    trad_summary, _ = classification_agreement(classifier, test, traditional)
    enh = enhanced_agreement.set_index("Measure")["Value"]
    trad = trad_summary.set_index("Measure")["Value"]
    keep = ["Exact agreement (%)", "Agreement within one condition level (%)", "Cohen's kappa", "Linear-weighted Cohen's kappa", "Waiting-time factor agreement (%)"]
    return pd.DataFrame([{"Measure": m, "Traditional MLR": trad.get(m), "Enhanced MLR": enh.get(m)} for m in keep])  # back to validation_report() in step6_model_evaluation.py, line 241


# ==================================================================================================
# Statistical checks: paired tests and repeated cross-validation
# ==================================================================================================

ALPHA = 0.05


def validation_report(prepared, training, models, classifier, predictions, study):
    """Every statistical check of one run; failures are recorded instead of stopping the experiment."""
    report, notes = {}, []
    pairs = [("B", "C", "Effect of selected interaction terms after IQR control", "B Predicted Wait", "C Predicted Wait"),
             ("A", "B", "Effect of IQR control of unusual values", "A Predicted Wait", "B Predicted Wait"),
             ("A", "C", "Combined workflow comparison", "A Predicted Wait", "C Predicted Wait")]
    if "D Predicted Wait" in study["predictions"]:
        pairs.append(("A", "D", "Effect of interaction terms without IQR control", "A Predicted Wait", "D Predicted Wait"))
    report["heldout_significance"] = paired_error_tests(study["predictions"][TARGET], study["predictions"], pairs)  # go to paired_error_tests() in step6_model_evaluation.py (Stop 133)
    try:
        folds, summary, test, metadata = cross_validate(training, prepared.config)  # 5 folds, repeated 10 times
        report.update(cv_folds=folds, cv_summary=summary, cv_significance=test, cv_metadata=metadata)
    except ValueError as exc:
        notes.append(f"Cross-validation unavailable: {exc}")
    report["classification_agreement"], report["classification_confusion"] = classification_agreement(
        classifier, prepared.test, predictions)
    try:
        report["classification_comparison"] = condition_comparison(
            classifier, prepared.test, study["predictions"], report["classification_agreement"])
    except Exception as exc:  # reported, never fatal
        notes.append(f"Traditional-vs-Enhanced classification comparison unavailable: {exc}")
    report["vif"] = models.vif_table()
    report["notes"] = notes
    return report


def _verdict(p_value, mean_difference, second):
    if not math.isfinite(p_value):
        return "Test not applicable"
    direction = f"{second} lower error" if mean_difference > 0 else f"{second} higher error"
    if p_value < ALPHA:
        return f"Statistically significant at α = {ALPHA} ({direction})"
    return f"Not statistically significant at α = {ALPHA}"


def paired_error_tests(actual, predictions, pairs):
    """Wilcoxon signed-rank and paired t-tests on per-observation squared errors of two arms."""
    actual = np.asarray(actual, dtype=float)
    rows = []
    for first, second, question, first_column, second_column in pairs:
        first_error = (actual - np.asarray(predictions[first_column], dtype=float)) ** 2
        second_error = (actual - np.asarray(predictions[second_column], dtype=float)) ** 2
        difference = first_error - second_error
        identical = np.allclose(difference, 0, atol=1e-12)
        base = {"Comparison": f"{first} vs {second}", "Question": question, "Observations": len(difference),
                "Mean Squared-Error Difference (first − second)": float(difference.mean()),
                "Median Squared-Error Difference (first − second)": float(np.median(difference))}
        for test in ("Wilcoxon signed-rank", "Paired t-test"):
            statistic, p_value = np.nan, np.nan
            if not identical and len(difference) >= 2:
                try:
                    outcome = (stats.wilcoxon(first_error, second_error) if test.startswith("Wilcoxon")
                               else stats.ttest_rel(first_error, second_error))
                    statistic, p_value = float(outcome.statistic), float(outcome.pvalue)
                except ValueError:
                    pass
            result = "Identical predictions; no difference to test" if identical else _verdict(
                p_value, base["Mean Squared-Error Difference (first − second)"], second)
            rows.append({**base, "Test": test, "Statistic": statistic, "p-value": p_value, "Result": result})
    return pd.DataFrame(rows)  # back to validation_report() in step6_model_evaluation.py, line 232


def cross_validate(training, config):
    """Repeated 5-fold check of MLR + IQR (B) against the Enhanced MLR (C), on the training rows only."""
    rows, failures = [], []
    for repeat, fold, train_rows, validation_rows in _fold_splits(training, config):
        fold_train, fold_validation = training.iloc[train_rows], training.iloc[validation_rows]
        try:
            fitted = MLRModels(config).fit(fold_train, inference=False)
            predicted = fitted.predict(fold_validation)
            row = {"Repeat": repeat, "Fold": fold, "Training Rows": len(fold_train), "Validation Rows": len(fold_validation)}
            for prefix in ("Baseline", "Enhanced"):
                for key, value in metrics(fold_validation[TARGET], predicted[f"{prefix} Predicted Waiting Time"]).items():
                    row[f"{prefix} {key}"] = value
            row["MSE Difference (Baseline − Enhanced)"] = row["Baseline MSE"] - row["Enhanced MSE"]
            rows.append(row)
        except ValueError as exc:
            failures.append(f"repeat {repeat}, fold {fold}: {exc}")
    folds = pd.DataFrame(rows)
    if folds.empty:
        raise ValueError("No cross-validation fold could be fitted. " + "; ".join(failures[:3]))
    summary = []
    for key in METRICS:
        base, enhanced = folds[f"Baseline {key}"], folds[f"Enhanced {key}"]
        valid = base.notna() & enhanced.notna()
        better = (enhanced[valid] < base[valid]) if LOWER_IS_BETTER[key] else (enhanced[valid] > base[valid])
        summary.append({"Metric": key, "Better Direction": "lower" if LOWER_IS_BETTER[key] else "higher",
                        "Baseline Mean": base.mean(), "Baseline SD": base.std(ddof=1),
                        "Enhanced Mean": enhanced.mean(), "Enhanced SD": enhanced.std(ddof=1),
                        "Mean Difference (Baseline − Enhanced)": (base - enhanced).mean(),
                        "Folds Where Enhanced Is Better (%)": 100 * better.mean() if valid.any() else np.nan})
    t_value, p_value, df = corrected_resampled_ttest(folds["MSE Difference (Baseline − Enhanced)"],
                                                     folds["Training Rows"], folds["Validation Rows"])
    mean_difference = folds["MSE Difference (Baseline − Enhanced)"].mean()
    test = pd.DataFrame([{
        "Comparison": "B vs C (Baseline vs Enhanced MLR)", "Test": "Corrected resampled t-test (Nadeau & Bengio, 2003)",
        "Folds": len(folds), "Mean MSE Difference (Baseline − Enhanced)": mean_difference,
        "SD of MSE Difference": folds["MSE Difference (Baseline − Enhanced)"].std(ddof=1),
        "t Statistic": t_value, "Degrees of Freedom": df, "p-value": p_value,
        "Result": _verdict(p_value, mean_difference, "C"),
    }])
    design = "grouped" if config.split_method == "grouped" else "random"
    metadata = {"design": f"{design} repeated k-fold", "folds": int(folds.Fold.max()), "repeats": int(folds.Repeat.max()),
                "fitted_folds": len(folds), "failed_folds": failures, "seed": config.random_state,
                "partition": "reviewed training partition only; test observations are never used"}
    return folds, pd.DataFrame(summary), test, metadata  # back to validation_report() in step6_model_evaluation.py, line 234


def _fold_splits(training, config):
    """Yield (repeat, fold, train positions, validation positions); grouped designs keep groups together."""
    folds, repeats, seed = config.cv_folds, config.cv_repeats, config.random_state
    if config.split_method == "grouped":
        column = resolve_group_column(training, config)
        groups = training[column].astype(str).str.strip().to_numpy()
        unique = np.unique(groups)
        folds = min(folds, len(unique))
        if folds < 2:
            raise ValueError(f"Cross-validation needs at least two {column} groups in the training partition.")
        for repeat in range(repeats):
            shuffled = np.random.default_rng(seed + repeat).permutation(unique)
            for fold, chunk in enumerate(np.array_split(shuffled, folds), 1):
                validation = np.isin(groups, chunk)
                yield repeat + 1, fold, np.flatnonzero(~validation), np.flatnonzero(validation)
        return
    folds = min(folds, len(training))
    splitter = RepeatedKFold(n_splits=folds, n_repeats=repeats, random_state=seed)
    for i, (train_rows, validation_rows) in enumerate(splitter.split(training)):
        yield i // folds + 1, i % folds + 1, train_rows, validation_rows


def corrected_resampled_ttest(differences, train_rows, validation_rows):
    """Nadeau & Bengio (2003) t-test for repeated cross-validation, correcting for overlapping training sets."""
    d = np.asarray(differences, dtype=float)
    count = len(d)
    if count < 2:
        return np.nan, np.nan, count - 1
    variance = d.var(ddof=1)
    ratio = float(np.mean(validation_rows)) / float(np.mean(train_rows))
    if variance <= 0:
        return np.nan, (1.0 if np.isclose(d.mean(), 0) else np.nan), count - 1
    t_value = d.mean() / math.sqrt((1 / count + ratio) * variance)
    return float(t_value), float(2 * stats.t.sf(abs(t_value), count - 1)), count - 1
