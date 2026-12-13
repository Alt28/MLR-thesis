"""The Traditional MLR is arm A everywhere: original training data, no IQR control, no interaction terms."""
from dataclasses import replace
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import pytest
from backend.app.services.seed_runs import SEED_ROOT
from src.config import TARGET
from src.step8_return_results import result_tables
from src.step4_5_training_and_prediction import MLRModels

ROOT = Path(__file__).resolve().parents[1]
SEEDS = sorted(SEED_ROOT.glob("*/state.joblib"))


@pytest.fixture(scope="module", params=SEEDS, ids=[p.parent.name[:8] for p in SEEDS])
def saved(request):
    result = joblib.load(request.param)["result"]
    return result, result_tables(result)


def test_traditional_prediction_comes_from_the_model_without_iqr(saved):
    result, tables = saved
    expected = result.study["original_model"].predict(result.prepared.test)["Baseline Predicted Waiting Time"]
    shown = tables["predictions"]["Traditional Predicted Waiting Time"]
    assert np.allclose(shown, expected)
    assert not np.allclose(shown, tables["predictions"]["Baseline Predicted Waiting Time"])
    assert getattr(result.study["original_model"], "clip_bounds", None) is None
    assert np.allclose(tables["predictions"]["Traditional Error (actual - predicted)"], result.prepared.test[TARGET] - expected)


def test_only_arm_a_is_called_traditional(saved):
    _, tables = saved
    names = tables["study_metrics"].set_index("Arm")["Model"]
    assert names["A"].startswith("Traditional MLR") and "no IQR" in names["A"]
    assert "Traditional" not in names["B"] and "Traditional" not in names["C"] and "Traditional" not in names["D"]


def test_sop2_model_has_interaction_terms_but_no_iqr(saved):
    result, tables = saved
    prepared, study = result.prepared, result.study
    terms = [tuple(t) for t in study["metadata"]["interaction_only_terms"]]
    config = replace(prepared.config, pairwise_interactions=[t for t in terms if len(t) == 2],
                     higher_order_interactions=[t for t in terms if len(t) == 3])
    expected = MLRModels(config).fit(prepared.training, selection="enhanced", inference=False).predict(prepared.test)
    assert np.allclose(study["predictions"]["D Predicted Wait"], expected["Enhanced Predicted Waiting Time"])
    assert study["interaction_model"].clip_bounds is None
    assert np.allclose(tables["predictions"]["Interaction Terms Only Predicted Waiting Time"], expected["Enhanced Predicted Waiting Time"])
    scores = study["metrics"].set_index("Arm")
    assert scores.loc["D", "Training Rows"] == scores.loc["A", "Training Rows"] == len(prepared.training)
    chosen = study["interaction_only_screening"]
    assert {" × ".join(t) for t in terms} == set(chosen.loc[chosen.Selected, "Interaction"])


def test_sop3_comparison_uses_the_traditional_minutes(saved):
    result, tables = saved
    classified = result.classifier.classify(result.prepared.test, result.study["predictions"]["A Predicted Wait"])
    expected = classified["Overall Station Classification"].value_counts().to_dict()
    counts = tables["condition_counts"].set_index("Condition")
    assert {k: int(v) for k, v in counts["Traditional MLR"].items() if v} == expected
    assert tables["classification_comparison"].set_index("Measure").loc["Exact agreement (%)", "Enhanced MLR"] > \
        tables["classification_comparison"].set_index("Measure").loc["Exact agreement (%)", "Traditional MLR"]


def test_prediction_files_with_actual_waits_match_the_blank_files():
    items = json.loads((ROOT / "data/collected/library.json").read_text(encoding="utf-8-sig"))
    checked = [i for i in items if i.get("has_actual")]
    assert len(checked) == 6
    for item in checked:
        path = ROOT / "data/collected" / item["filename"]
        filled = pd.read_csv(path, encoding="utf-8-sig")
        blank = pd.read_csv(path.with_name(path.name.replace("_WITH_ACTUAL", "")), encoding="utf-8-sig")
        assert len(filled) == item["records"] and filled[TARGET].ge(0).all() and blank[TARGET].isna().all()
        pd.testing.assert_frame_equal(filled.drop(columns=TARGET), blank.drop(columns=TARGET))
        training = pd.read_csv(ROOT / "data/collected" / f"{item['mode'].upper()}_NYC_HEADWAY_WAITS_TRAINING.csv",
                               usecols=["Record ID"], encoding="utf-8-sig")
        assert not set(filled["Record ID"]) & set(training["Record ID"])


def test_closeness_tables_count_every_test_observation(saved):
    result, tables = saved
    overall, rows = tables["closeness_summary"], tables["closeness_by_observation"]
    actual, p = result.prepared.test[TARGET], result.study["predictions"]
    traditional, enhanced = (p["A Predicted Wait"] - actual).abs(), (p["C Predicted Wait"] - actual).abs()
    counts = rows["Closer Model"].value_counts()
    first = overall.iloc[0]
    assert len(rows) == len(actual)
    assert first["Enhanced MLR"] == counts["Enhanced"] == (enhanced < traditional).sum()
    assert first["Traditional MLR"] == counts["Traditional"] == (traditional < enhanced).sum()
    assert len(overall) == 1 and first["Better"] == "Enhanced"
