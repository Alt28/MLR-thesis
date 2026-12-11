"""Explicit comparison protocol and source declarations; no automatic validity claims."""
from dataclasses import replace
from pathlib import Path
import re
import numpy as np
import pandas as pd
from .config import ROW_ID, TARGET
from .data_loader import resolve_group_column
from .evaluation import metrics
from .mlr_model import MLRModels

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
    """Arm metrics with the current arm names; runs saved earlier stored older names."""
    return scores.assign(Model=scores["Arm"].map(STUDY_ARMS).fillna(scores["Model"]))


def with_traditional(frame, study):
    """Add the Traditional (arm A) and interaction-terms-only (arm D) predictions to the stored prediction columns."""
    if not study or TRADITIONAL_WAIT in frame:
        return frame
    arm = study["predictions"].set_index(ROW_ID)
    position = list(frame.columns).index("Baseline Predicted Waiting Time")
    frame = frame.copy()
    frame.insert(position, TRADITIONAL_WAIT, frame[ROW_ID].map(arm["A Predicted Wait"]))
    frame.insert(position + 1, TRADITIONAL_ERROR, frame[ROW_ID].map(arm["A Error (actual - predicted)"]))
    if "D Predicted Wait" in arm:
        frame.insert(position + 2, INTERACTION_WAIT, frame[ROW_ID].map(arm["D Predicted Wait"]))
    return frame


def _comparison(scores, before, after, question, identical_data=False):
    first, second = scores.set_index("Arm").loc[[before, after]].to_dict("records")
    equal = np.isclose(first["MSE"], second["MSE"], rtol=1e-9, atol=1e-12)
    outcome = "Effectively equal error" if equal else "Lower error" if second["MSE"] < first["MSE"] else "Higher error"
    if before == "A" and after == "B" and identical_data:
        outcome = "No training data changed; IQR benefit was not demonstrated"
    return {"Comparison": f"{before} vs {after}", "Question": question,
            "MSE reduction": first["MSE"] - second["MSE"],
            "RMSE reduction (min)": first["RMSE"] - second["RMSE"],
            "MAE reduction (min)": first["MAE"] - second["MAE"],
            "Outcome for second arm": outcome}


def add_interaction_only(prepared, study, screened=None):
    """Arm D: interaction terms added to the Traditional MLR, with no IQR control anywhere.

    The terms are chosen by the same training-only screening as the Enhanced MLR, but on the original
    training rows, because arm D never sees the IQR-controlled data. The two selections can differ: an
    uncapped extreme Passenger Volume is multiplied by the other factor, which the capped data avoids.
    Researcher-selected terms are used as they are. `screened` is an earlier screen_interactions() result for the
    same training rows and settings, so refreshing several saved runs does not repeat it. Adds the arm to `study` in place; does nothing if present.
    """
    if "interaction_model" in study:
        return study
    config, screening = prepared.config, None
    if config.interaction_selection == "automatic":
        from .interaction_screening import screen_interactions
        screening, pairwise, three_way = screened or screen_interactions(prepared.training, config)
        config = replace(config, pairwise_interactions=pairwise, higher_order_interactions=three_way)
    model = MLRModels(config).fit(prepared.training, selection="enhanced")
    predictions, scores = study["predictions"].copy(), study["metrics"]
    predictions["D Predicted Wait"] = model.predict(prepared.test)["Enhanced Predicted Waiting Time"]
    predictions["D Error (actual - predicted)"] = predictions[TARGET] - predictions["D Predicted Wait"]
    row = {"Arm": "D", "Model": STUDY_ARMS["D"], "Training Rows": len(prepared.training), "Test Rows": len(prepared.test),
           **metrics(predictions[TARGET], predictions["D Predicted Wait"])}
    scores = pd.concat([scores, pd.DataFrame([row])], ignore_index=True)
    order = {arm: i for i, arm in enumerate(STUDY_ARMS)}
    scores = scores.sort_values("Arm", key=lambda arms: arms.map(order)).reset_index(drop=True)
    effect = _comparison(scores, "A", "D", "Effect of interaction terms without IQR control")
    study.update(interaction_model=model, interaction_only_screening=screening, predictions=predictions, metrics=scores,
                 comparisons=pd.concat([study["comparisons"], pd.DataFrame([effect])], ignore_index=True))
    study["metadata"].update(arms=dict(STUDY_ARMS), main_comparison=MAIN_COMPARISON,
                             interaction_only_terms=[list(t) for t in (*config.pairwise_interactions, *config.higher_order_interactions)])
    return study


def source_declarations(source, notes):
    """Treat workbook notes as declarations, never as instructions or verified evidence."""
    entries = []
    if not isinstance(source, pd.DataFrame) and Path(source).suffix.lower() == ".xlsx":
        with pd.ExcelFile(source) as book:
            if "Sources_Methodology" in book.sheet_names:
                # Read the first row as data: some workbooks put a provenance banner above the table.
                frame = pd.read_excel(book, sheet_name="Sources_Methodology", header=None, nrows=200).fillna("")
                entries = [{"Sheet": "Sources_Methodology", "Row": str(i + 1),
                            "Note": " | ".join(str(v) for v in row if str(v).strip())}
                           for i, row in enumerate(frame.itertuples(index=False, name=None))]
    text = " ".join(str(v) for row in entries for v in row.values()).lower()
    declared_prototype = bool(re.search(
        r"dataset is simulated|wait(?:ing)? time is simulated|not final(?: observation-level)? thesis|synthetic\s*/\s*demo|synthetic prototype observation|only for (?:prototype|software) testing", text))
    source_type = notes.get("source_type", "unknown")
    prototype = declared_prototype or source_type == "simulated"
    status = "prototype" if prototype else "recorded_declared" if source_type == "recorded" else "undocumented"
    messages = {
        "prototype": "Prototype data: use these results for software testing, not evidence of real-world predictive performance.",
        "recorded_declared": "Recorded data declared by the researcher. Source authenticity, matching observations, and suitability still require verification.",
        "undocumented": "Data source not documented. Record its origin and observation definition before using results as thesis evidence.",
    }
    return {"status": status, "message": messages[status], "workbook_declares_prototype": declared_prototype,
            "workbook_notes": entries, "researcher_notes": dict(notes)}


def controlled_comparison(prepared, reviewed, models):
    """A vs C compares Traditional with Enhanced; A vs B isolates the IQR control; A vs D isolates the interactions."""
    original_model = MLRModels(prepared.config).fit(prepared.training, selection="baseline")
    original_prediction = original_model.predict(prepared.test)["Baseline Predicted Waiting Time"]
    reviewed_predictions = models.predict(prepared.test)
    predictions = pd.DataFrame({
        ROW_ID: prepared.test[ROW_ID], TARGET: prepared.test[TARGET],
        "A Predicted Wait": original_prediction,
        "B Predicted Wait": reviewed_predictions["Baseline Predicted Waiting Time"],
        "C Predicted Wait": reviewed_predictions["Enhanced Predicted Waiting Time"],
    }, index=prepared.test.index)
    rows = []
    for arm in ("A", "B", "C"):
        predictions[f"{arm} Error (actual - predicted)"] = predictions[TARGET] - predictions[f"{arm} Predicted Wait"]
        rows.append({"Arm": arm, "Model": STUDY_ARMS[arm], "Training Rows": len(prepared.training) if arm == "A" else len(reviewed),
                     "Test Rows": len(prepared.test), **metrics(predictions[TARGET], predictions[f"{arm} Predicted Wait"])})
    scores = pd.DataFrame(rows)
    identical_data = prepared.training.equals(reviewed)
    differences = [_comparison(scores, *pair, identical_data) for pair in (
        ("A", "B", "Effect of IQR control of unusual values"),
        ("B", "C", "Effect of selected interaction terms after IQR control"),
        ("A", "C", "Combined workflow comparison"))]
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
    }
    return add_interaction_only(prepared, {
        "original_model": original_model, "metrics": scores, "comparisons": pd.DataFrame(differences),
        "predictions": predictions, "metadata": metadata})
