"""Artificial fixture: the screening scores every non-station pairwise and three-way term on training rows only."""
import numpy as np
import pandas as pd
from conftest import declared_config
from src.proposed_algorithm import prepare_experiment, run_experiment
from src.step3_interaction_terms import screen_interactions


def test_screening_lists_all_combinations_and_selects_the_best_pair(fixture_data):
    data = fixture_data.copy()
    rng = np.random.default_rng(0)
    data["Passenger Volume"] = rng.uniform(10, 500, len(data))
    data["Vehicle Frequency"] = rng.uniform(2, 30, len(data))
    # A genuine volume x frequency effect, so this pair should rank first among pairwise terms.
    data["Actual Waiting Time"] = 5 + 0.0004 * (data["Passenger Volume"] - 250) * (30 - data["Vehicle Frequency"]) + rng.normal(0, .05, len(data))
    prepared = prepare_experiment(data, declared_config(interaction_selection="automatic", iqr_treatment="review"))
    table, pairwise, three_way = screen_interactions(prepared.training, prepared.config)
    assert (table.Order == "pairwise").sum() == 15 and (table.Order == "three-way").sum() == 20
    assert table[table.Interaction.str.contains("Station / Stop")]["CV MSE"].isna().all()
    assert pairwise == [("Passenger Volume", "Vehicle Frequency")]
    assert table.Selected.sum() == len(pairwise) + len(three_way)
    result = run_experiment(prepared)
    assert [tuple(t) for t in result.prepared.config.pairwise_interactions] == pairwise
    assert set(result.predictions.index) == set(prepared.test.index)   # the test rows were never used for selection


def test_correlation_evidence_uses_training_rows_and_selected_factors(fixture_data):
    from src.step3_interaction_terms import correlation_evidence
    data = fixture_data.copy()
    rng = np.random.default_rng(1)
    data["Passenger Volume"] = rng.uniform(10, 500, len(data))
    data["Vehicle Frequency"] = rng.uniform(2, 30, len(data))
    # Volume raises the wait only when service is infrequent: the correlation must differ between the two halves.
    data["Actual Waiting Time"] = 5 + 0.01 * data["Passenger Volume"] * (data["Vehicle Frequency"] < 16) + rng.normal(0, .05, len(data))
    prepared = prepare_experiment(data, declared_config(interaction_selection="manual", iqr_treatment="review"))
    matrix, groups = correlation_evidence(prepared.training, [("Passenger Volume", "Vehicle Frequency", "Time of Day")])
    assert list(matrix.Variable) == ["Passenger Volume", "Vehicle Frequency", "Actual Waiting Time"]
    assert np.allclose(np.diag(matrix.iloc[:, 1:].to_numpy(float)), 1)
    assert groups.Observations.iloc[0] == len(prepared.training)
    low, high = groups.iloc[1], groups.iloc[2]
    assert low["r (Passenger Volume, wait)"] > high["r (Passenger Volume, wait)"]
    assert set(groups["Split by"]) >= {"Time of Day"}
