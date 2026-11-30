"""Reference-category encoding and only the explicitly selected interaction blocks."""
from itertools import combinations, product
import json
import numpy as np
import pandas as pd
from .config import PREDICTORS, CATEGORICAL, NUMERICAL


def interaction_specification(config):
    """Selected terms, plus missing lower-order components of each higher-order term when hierarchy is enabled."""
    terms, seen = [], set()
    for term in [*config.pairwise_interactions, *config.higher_order_interactions]:
        terms.append({"factors": tuple(term), "added_for_hierarchy": False})
        seen.add(frozenset(term))
    if getattr(config, "hierarchical_interactions", False):
        for term in config.higher_order_interactions:
            for size in range(2, len(term)):
                for part in combinations(term, size):
                    if frozenset(part) not in seen:
                        terms.append({"factors": tuple(part), "added_for_hierarchy": True})
                        seen.add(frozenset(part))
    for term in terms:
        term["order"] = "pairwise" if len(term["factors"]) == 2 else "higher-order"
    return terms


class FeatureBuilder:
    def __init__(self, config):
        self.config = config

    def fit(self, training):
        self.config.validate()
        self.categories = {c: sorted(training[c].unique().tolist()) for c in CATEGORICAL}
        self.blocks = {}
        for col in PREDICTORS:
            self.blocks[col] = ([col] if col in NUMERICAL else
                                [f"{col}[{json.dumps(value, ensure_ascii=False)}]" for value in self.categories[col][1:]])
        self.main_columns = [name for col in PREDICTORS for name in self.blocks[col]]
        self.interaction_columns = {}
        self.hierarchy_columns = set()
        self.terms = interaction_specification(self.config)
        for term in self.terms:
            for encoded_columns in product(*(self.blocks[col] for col in term["factors"])):
                name = " × ".join(encoded_columns)
                self.interaction_columns[name] = encoded_columns
                if term["added_for_hierarchy"]:
                    self.hierarchy_columns.add(name)
        # Centering reduces collinearity between main effects and their products; main effects stay unscaled.
        self.centers = ({col: float(training[col].astype(float).mean()) for col in NUMERICAL}
                        if getattr(self.config, "center_interactions", False) else {})
        return self

    def transform(self, data, enhanced=False):
        # Vectorized: one-hot blocks via category codes, products via numpy (same columns and values as before).
        n = len(data)
        arrays, names = [], []
        for col in PREDICTORS:
            if col in NUMERICAL:
                arrays.append(data[col].to_numpy(dtype=float).reshape(-1, 1)); names.append(col)
            else:
                categories = self.categories[col]
                codes = pd.Categorical(data[col], categories=categories).codes
                block = np.zeros((n, max(len(categories) - 1, 0)))
                rows = np.nonzero(codes > 0)[0]
                block[rows, codes[rows] - 1] = 1.0
                arrays.append(block); names.extend(self.blocks[col])
        matrix = np.hstack(arrays) if arrays else np.zeros((n, 0))
        if enhanced and self.interaction_columns:
            centers = getattr(self, "centers", {})
            position = {name: i for i, name in enumerate(names)}
            factor_values = {}
            def values(name):
                if name not in factor_values:
                    v = matrix[:, position[name]]
                    factor_values[name] = v - centers[name] if name in centers else v
                return factor_values[name]
            products = np.empty((n, len(self.interaction_columns)))
            for j, factors in enumerate(self.interaction_columns.values()):
                v = values(factors[0]).copy()
                for f in factors[1:]:
                    v *= values(f)
                products[:, j] = v
            matrix = np.hstack([matrix, products])
            names = names + list(self.interaction_columns)
        if not np.isfinite(matrix).all():
            raise ValueError("Non-finite model features. Check numerical magnitudes and interaction definitions.")
        return pd.DataFrame(matrix, index=data.index, columns=names)

    def unknown_categories(self, data):
        output = pd.Series("", index=data.index, name="Unseen Categories")
        for col in CATEGORICAL:
            missing = ~data[col].isin(self.categories[col])
            if missing.any():
                prefix = output.loc[missing].map(lambda value: value + "; " if value else "")
                output.loc[missing] = prefix + col + "=" + data.loc[missing, col].astype(str)
        return output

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
