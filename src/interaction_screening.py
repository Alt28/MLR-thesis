"""Training-only screening of every pairwise and three-way interaction of the six predictors.

Each candidate is added on its own to the additive model and scored by k-fold cross-validated MSE on the
IQR-controlled training rows; the held-out test rows are never used. The selected specification is the
best pairwise term plus the best three-way term (hierarchy adds the three-way term's lower-order parts),
each kept only if it lowers the cross-validated MSE of the additive model.

Combinations that include Station / Stop are listed but not fitted: with hundreds of stations, one such term
adds hundreds to thousands of coefficients, which the training rows cannot estimate reliably.
"""
from dataclasses import replace
from itertools import combinations
import numpy as np
import pandas as pd
from sklearn.model_selection import KFold
from .config import CATEGORICAL, CATEGORY_VALUES, PREDICTORS, TARGET
from .mlr_model import MLRModels

EXCLUDED = "Station / Stop"
SCREEN_COLUMNS = ["Order", "Interaction", "CV MSE", "Change vs additive (%)", "Rank in order", "Selected", "Status"]


def _cv_mse(training, config, folds):
    enhanced = bool(config.pairwise_interactions or config.higher_order_interactions)
    column = "Enhanced Predicted Waiting Time" if enhanced else "Baseline Predicted Waiting Time"
    errors = []
    for fit_rows, check_rows in folds:
        fit, check = training.iloc[fit_rows], training.iloc[check_rows]
        model = MLRModels(config).fit(fit, selection="enhanced" if enhanced else "baseline", inference=False)
        predicted = model.predict(check)[column]
        errors.append(float(np.mean((check[TARGET] - predicted) ** 2)))
    return float(np.mean(errors))


def screen_interactions(training, config):
    """Return (screening table, selected pairwise list, selected three-way list)."""
    folds = list(KFold(min(config.cv_folds, max(2, len(training) // 10)), shuffle=True,
                       random_state=config.random_state).split(training))
    base = replace(config, pairwise_interactions=[], higher_order_interactions=[])
    additive = _cv_mse(training, base, folds)
    rows = [{"Order": "none", "Interaction": "Additive model (no interaction)", "Status": "Screened",
             "CV MSE": additive, "Change vs additive (%)": 0.0}]
    for order, size in (("pairwise", 2), ("three-way", 3)):
        for term in combinations(PREDICTORS, size):
            row = {"Order": order, "Interaction": " × ".join(term)}
            if EXCLUDED in term:
                rows.append({**row, "Status": "Not fitted (too many stations)",
                             "CV MSE": np.nan, "Change vs additive (%)": np.nan})
                continue
            candidate = replace(base, pairwise_interactions=[term] if size == 2 else [],
                                higher_order_interactions=[term] if size == 3 else [])
            try:
                mse = _cv_mse(training, candidate, folds)
                rows.append({**row, "Status": "Screened", "CV MSE": mse, "Change vs additive (%)": (mse - additive) / additive * 100})
            except Exception as exc:  # a candidate that cannot be estimated is reported, not hidden
                rows.append({**row, "Status": f"Not estimable: {exc}"[:160], "CV MSE": np.nan, "Change vs additive (%)": np.nan})
    table = pd.DataFrame(rows)
    table["Rank in order"] = np.nan
    table["Selected"] = False
    selected = {}
    for order in ("pairwise", "three-way"):
        scored = table[(table.Order == order) & table["CV MSE"].notna()].sort_values("CV MSE")
        table.loc[scored.index, "Rank in order"] = range(1, len(scored) + 1)
        if len(scored) and scored["CV MSE"].iloc[0] < additive:
            best = scored.index[0]
            table.at[best, "Selected"] = True
            selected[order] = tuple(table.at[best, "Interaction"].split(" × "))
    pairwise = [selected["pairwise"]] if "pairwise" in selected else []
    three_way = [selected["three-way"]] if "three-way" in selected else []
    return table[SCREEN_COLUMNS], pairwise, three_way


def correlation_evidence(training, terms):
    """Pearson correlations that show why the interaction terms are needed (training rows only).

    Returns (matrix, groups). The matrix pairs Passenger Volume, Vehicle Frequency and the actual wait. The groups table repeats the volume-wait and frequency-wait relationship inside each level of every
    fitted categorical factor (selected terms first): if a relationship changes from one group to another, the effect of one
    predictor depends on the other, which is what an interaction term models.
    """
    pv, vf = "Passenger Volume", "Vehicle Frequency"
    data = training[[pv, vf, TARGET]].astype(float)
    matrix = data.corr().round(4)
    matrix.insert(0, "Variable", matrix.index)
    matrix = matrix.reset_index(drop=True)

    def describe(split, label, rows):
        part = data.loc[rows]
        enough = len(part) >= 3 and part[pv].std() > 0 and part[vf].std() > 0 and part[TARGET].std() > 0
        slope = float(np.polyfit(part[pv], part[TARGET], 1)[0]) * 100 if enough else np.nan
        return {"Split by": split, "Group": label, "Observations": int(len(part)),
                "r (Passenger Volume, wait)": part[pv].corr(part[TARGET]) if enough else np.nan,
                "Wait change per 100 passengers (min)": slope,
                "r (Vehicle Frequency, wait)": part[vf].corr(part[TARGET]) if enough else np.nan,
                "r (Passenger Volume, Vehicle Frequency)": part[pv].corr(part[vf]) if enough else np.nan}

    median = float(data[vf].median())
    rows = [describe("All training rows", "All", data.index),
            describe(f"{vf} (median {median:g})", f"Low (≤ {median:g})", data.index[data[vf] <= median]),
            describe(f"{vf} (median {median:g})", f"High (> {median:g})", data.index[data[vf] > median])]
    # Every fitted categorical factor, not only those in the selected terms, so the combinations can be compared.
    factors = [f for term in terms for f in term if f in CATEGORICAL and f != EXCLUDED]
    factors += [f for f in CATEGORICAL if f != EXCLUDED and f in training]
    for factor in dict.fromkeys(factors):
        levels = [v for v in CATEGORY_VALUES.get(factor, ()) if (training[factor] == v).any()] or sorted(training[factor].dropna().unique())
        rows += [describe(factor, str(level), training.index[training[factor] == level]) for level in levels]
    groups = pd.DataFrame(rows)
    numeric = groups.columns[3:]
    groups[numeric] = groups[numeric].astype(float).round(4)
    return matrix, groups


def apply_screening(prepared, training):
    """Screen on the IQR-controlled training rows and write the selected terms into the experiment config."""
    table, pairwise, three_way = screen_interactions(training, prepared.config)
    prepared.config.pairwise_interactions = pairwise
    prepared.config.higher_order_interactions = three_way
    prepared.interaction_screening = table
    return table
