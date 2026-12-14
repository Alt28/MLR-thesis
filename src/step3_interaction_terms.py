"""STEP 3 OF THE PROPOSED ALGORITHM: INTERACTION TERMS  (SOLUTION 2)

    3a  Keep the six predictors as main effects ....... FeatureBuilder.fit()
    3b  Screen every pair of predictors ............... screen_interactions()
    3c  Screen every group of three predictors ........ screen_interactions()
    3d  Add the selected terms to the predictors ...... FeatureBuilder.fit() and transform()
    3e  Same structure for training and test rows ..... FeatureBuilder.transform()
    3f  0/1 columns for the categories ................ FeatureBuilder.fit()
    3g  Center the numbers; keep the hierarchy ........ FeatureBuilder.fit(), interaction_specification()
    3h  Score each candidate by 5-fold CV MSE ......... _cv_mse()

Called by run_experiment() in proposed_algorithm.py. Next: step4_5_training_and_prediction.py

Terms with Station / Stop are listed but not tried: with hundreds of stations, one such term adds hundreds to
thousands of coefficients, which the training rows cannot estimate reliably. The test rows are never used here.
"""
from dataclasses import replace
from itertools import combinations, product
import json
import numpy as np
import pandas as pd
from sklearn.model_selection import KFold
from .config import PREDICTORS, CATEGORICAL, CATEGORY_VALUES, NUMERICAL, TARGET

EXCLUDED = "Station / Stop"
SCREEN_COLUMNS = ["Order", "Interaction", "CV MSE", "Change vs additive (%)", "Rank in order", "Selected", "Status"]

# ==================================================================================================
# STEP 3b, 3c and 3h. Choose the interaction terms (training rows only)
# ==================================================================================================


def choose_interaction_terms(training, config):
    """Return the settings with the selected terms written in, and the screening table.

    With interaction_selection = "manual" the terms listed in config.py are used as they are and there is no table.
    """
    if config.interaction_selection != "automatic":
        return config, None
    table, pairwise, three_way = screen_interactions(training, config)  # try all the combinations
    return replace(config, pairwise_interactions=pairwise, higher_order_interactions=three_way), table  # back to run_experiment() in proposed_algorithm.py, line 93


def screen_interactions(training, config):
    """STEP 3b, 3c and 3h. Try every pair and every group of three predictors; keep the best one of each.

    Returns the screening table, the selected pair and the selected group of three. A term is selected only if it
    lowers the cross-validated error of the model without interactions.
    """
    folds = list(KFold(min(config.cv_folds, max(2, len(training) // 10)), shuffle=True,  # STEP 3h: 5 parts
                       random_state=config.random_state).split(training))
    base = replace(config, pairwise_interactions=[], higher_order_interactions=[])
    additive = _cv_mse(training, base, folds)               # error without interaction terms
    rows = [{"Order": "none", "Interaction": "Additive model (no interaction)", "Status": "Screened",
             "CV MSE": additive, "Change vs additive (%)": 0.0}]
    for order, size in (("pairwise", 2), ("three-way", 3)):  # STEP 3b: 15 pairs. STEP 3c: 20 groups of three.
        for term in combinations(PREDICTORS, size):         # each pair, then each group of three
            row = {"Order": order, "Interaction": " × ".join(term)}
            if EXCLUDED in term:
                rows.append({**row, "Status": "Not fitted (too many stations)",
                             "CV MSE": np.nan, "Change vs additive (%)": np.nan})
                continue
            candidate = replace(base, pairwise_interactions=[term] if size == 2 else [],
                                higher_order_interactions=[term] if size == 3 else [])
            try:
                mse = _cv_mse(training, candidate, folds)   # error with this term
                rows.append({**row, "Status": "Screened", "CV MSE": mse, "Change vs additive (%)": (mse - additive) / additive * 100})
            except Exception as exc:  # a candidate that cannot be estimated is reported, not hidden
                rows.append({**row, "Status": f"Not estimable: {exc}"[:160], "CV MSE": np.nan, "Change vs additive (%)": np.nan})
    table = pd.DataFrame(rows)
    table["Rank in order"] = np.nan
    table["Selected"] = False
    selected = {}
    for order in ("pairwise", "three-way"):
        scored = table[(table.Order == order) & table["CV MSE"].notna()].sort_values("CV MSE")  # lowest error first
        table.loc[scored.index, "Rank in order"] = range(1, len(scored) + 1)
        if len(scored) and scored["CV MSE"].iloc[0] < additive:  # the lowest error wins, if it beats "no interaction"
            best = scored.index[0]
            table.at[best, "Selected"] = True
            selected[order] = tuple(table.at[best, "Interaction"].split(" × "))
    pairwise = [selected["pairwise"]] if "pairwise" in selected else []
    three_way = [selected["three-way"]] if "three-way" in selected else []
    return table[SCREEN_COLUMNS], pairwise, three_way  # back to choose_interaction_terms() in step3_interaction_terms.py, line 40


def _cv_mse(training, config, folds):
    """STEP 3h. Average error (MSE) over the 5 folds: learn from 4 parts, check on the 5th, five times."""
    from .step4_5_training_and_prediction import MLRModels  # here, because step 4 also needs this file
    enhanced = bool(config.pairwise_interactions or config.higher_order_interactions)
    column = "Enhanced Predicted Waiting Time" if enhanced else "Baseline Predicted Waiting Time"
    errors = []
    for fit_rows, check_rows in folds:
        fit, check = training.iloc[fit_rows], training.iloc[check_rows]  # 4 parts to learn, 1 part to check
        model = MLRModels(config).fit(fit, selection="enhanced" if enhanced else "baseline", inference=False)  # train
        predicted = model.predict(check)[column]            # predict the 5th part
        errors.append(float(np.mean((check[TARGET] - predicted) ** 2)))  # MSE of this fold
    return float(np.mean(errors))                           # average of the 5 folds


# ==================================================================================================
# STEP 3a, 3d, 3e, 3f and 3g. Build the columns of the regression
# ==================================================================================================


def interaction_specification(config):
    """STEP 3g (hierarchy). The selected terms, plus the missing smaller parts of each three-way term."""
    terms, seen = [], set()
    for term in [*config.pairwise_interactions, *config.higher_order_interactions]:
        terms.append({"factors": tuple(term), "added_for_hierarchy": False})
        seen.add(frozenset(term))
    if getattr(config, "hierarchical_interactions", False):
        for term in config.higher_order_interactions:
            for size in range(2, len(term)):
                for part in combinations(term, size):       # the pairs inside the group of three
                    if frozenset(part) not in seen:
                        terms.append({"factors": tuple(part), "added_for_hierarchy": True})
                        seen.add(frozenset(part))
    for term in terms:
        term["order"] = "pairwise" if len(term["factors"]) == 2 else "higher-order"
    return terms  # back to FeatureBuilder.fit() in step3_interaction_terms.py, line 143


class FeatureBuilder:
    """Turns the six predictors into the columns of the regression: main effects first, then the interaction terms."""

    def __init__(self, config):
        self.config = config

    def fit(self, training):
        """Learn the columns from the training rows only."""
        self.config.validate()
        # STEP 3f: 0/1 columns for each category; the alphabetically first category is the reference (no column).
        self.categories = {c: sorted(training[c].unique().tolist()) for c in CATEGORICAL}
        self.blocks = {}
        for col in PREDICTORS:
            self.blocks[col] = ([col] if col in NUMERICAL else
                                [f"{col}[{json.dumps(value, ensure_ascii=False)}]" for value in self.categories[col][1:]])
        # STEP 3a: all six original predictors stay in the model as main effects.
        self.main_columns = [name for col in PREDICTORS for name in self.blocks[col]]
        self.interaction_columns = {}
        self.hierarchy_columns = set()
        # STEP 3d: list the product columns to add, for example Passenger Volume × Vehicle Frequency.
        self.terms = interaction_specification(self.config)  # go to interaction_specification() in step3_interaction_terms.py (Stop 77)
        for term in self.terms:
            for encoded_columns in product(*(self.blocks[col] for col in term["factors"])):
                name = " × ".join(encoded_columns)
                self.interaction_columns[name] = encoded_columns
                if term["added_for_hierarchy"]:
                    self.hierarchy_columns.add(name)
        # STEP 3g (centering): the training mean is subtracted before multiplying; this reduces multicollinearity.
        self.centers = ({col: float(training[col].astype(float).mean()) for col in NUMERICAL}
                        if getattr(self.config, "center_interactions", False) else {})
        return self  # back to MLRModels.fit() in step4_5_training_and_prediction.py, line 46

    def transform(self, data, enhanced=False):
        """STEP 3e. The same columns for training, test and new rows. enhanced=True adds the interaction terms."""
        n = len(data)
        arrays, names = [], []
        for col in PREDICTORS:
            if col in NUMERICAL:
                arrays.append(data[col].to_numpy(dtype=float).reshape(-1, 1)); names.append(col)  # a number stays as it is
            else:
                categories = self.categories[col]
                codes = pd.Categorical(data[col], categories=categories).codes
                block = np.zeros((n, max(len(categories) - 1, 0)))
                rows = np.nonzero(codes > 0)[0]
                block[rows, codes[rows] - 1] = 1.0          # 1 = the row is in this category
                arrays.append(block); names.extend(self.blocks[col])
        matrix = np.hstack(arrays) if arrays else np.zeros((n, 0))
        if enhanced and self.interaction_columns:  # STEP 3d: multiply the factors, then add the products as new columns
            centers = getattr(self, "centers", {})
            position = {name: i for i, name in enumerate(names)}
            factor_values = {}
            def values(name):
                if name not in factor_values:
                    v = matrix[:, position[name]]
                    factor_values[name] = v - centers[name] if name in centers else v  # centering: value - training average
                return factor_values[name]
            products = np.empty((n, len(self.interaction_columns)))
            for j, factors in enumerate(self.interaction_columns.values()):
                v = values(factors[0]).copy()
                for f in factors[1:]:
                    v *= values(f)  # for example: centered Passenger Volume × centered Vehicle Frequency
                products[:, j] = v
            matrix = np.hstack([matrix, products])          # main effects + interaction terms
            names = names + list(self.interaction_columns)
        if not np.isfinite(matrix).all():
            raise ValueError("Non-finite model features. Check numerical magnitudes and interaction definitions.")
        return pd.DataFrame(matrix, index=data.index, columns=names)  # back to MLRModels.fit() in step4_5_training_and_prediction.py, line 57

    def unknown_categories(self, data):
        output = pd.Series("", index=data.index, name="Unseen Categories")
        for col in CATEGORICAL:
            missing = ~data[col].isin(self.categories[col])
            if missing.any():
                prefix = output.loc[missing].map(lambda value: value + "; " if value else "")
                output.loc[missing] = prefix + col + "=" + data.loc[missing, col].astype(str)
        return output  # back to MLRModels.predict() in step4_5_training_and_prediction.py, line 90

    def centering_table(self):
        centers = getattr(self, "centers", {})
        return pd.DataFrame([{"Predictor": col, "Training Mean Used for Centering": value} for col, value in centers.items()],
                            columns=["Predictor", "Training Mean Used for Centering"])

    def encoding_table(self):
        return pd.DataFrame([
            {"Predictor": col, "Category": category, "Reference": i == 0,
             "Encoded Column": "(reference; all contrasts zero)" if i == 0 else self.blocks[col][i - 1]}
            for col in CATEGORICAL for i, category in enumerate(self.categories[col])
        ])


# ==================================================================================================
# Evidence shown on screen: why these factors need an interaction term
# ==================================================================================================


def correlation_evidence(training, terms):
    """Pearson correlations that show why the interaction terms are needed (training rows only).

    Returns (matrix, groups). The matrix pairs Passenger Volume, Vehicle Frequency and the actual wait. The groups
    table repeats the volume-wait and frequency-wait relationship inside each level of every fitted categorical
    factor (selected terms first): if a relationship changes from one group to another, the effect of one predictor
    depends on the other, which is what an interaction term models.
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
