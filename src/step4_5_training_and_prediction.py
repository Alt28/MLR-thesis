"""STEP 4 AND STEP 5 OF THE PROPOSED ALGORITHM: MODEL TRAINING AND WAIT-TIME PREDICTION

    4a  Train the baseline MLR (main effects only) .... MLRModels.fit(selection="baseline")
    4b  Train the Enhanced MLR (+ interaction terms) .. MLRModels.fit()
    4c  Estimate the coefficients by OLS .............. LinearRegression().fit(x, y) inside MLRModels.fit()
    5a  Predict with the baseline MLR ................. MLRModels.predict()
    5b  Predict with the Enhanced MLR ................. MLRModels.predict()
    5c  Store the predictions of every model .......... predict_all_models()

Called by run_experiment() in proposed_algorithm.py. Next: step6_model_evaluation.py
"""
from copy import copy
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import LinearRegression
from .config import ROW_ID, TARGET, SCHEMA_VERSION
from .step1_dataset_collection import organize_x_and_y
from .step2_irregularity_detection import cap_new_observations
from .step3_interaction_terms import FeatureBuilder

INFERENCE_COLUMNS = ["Std. Error", "t Statistic", "p-value", "95% CI Lower", "95% CI Upper"]

# ==================================================================================================
# STEP 4 (fit) and STEP 5 (predict)
# ==================================================================================================


class MLRModels:
    """One or two regressions fitted on the same training rows.

    "Baseline MLR" = main effects only. "Enhanced MLR" = main effects + interaction terms.
    Which thesis model it is depends on the rows given to fit(): see run_experiment() in proposed_algorithm.py.
    """

    def __init__(self, config):
        self.config = config
        self.clip_bounds = None  # STEP 2d: {predictor: (lower, upper)}, set for the Enhanced MLR only

    def fit(self, training, selection="both", inference=True):
        """STEP 4. Train on the given rows. selection = baseline, enhanced, or both."""
        self.schema_version = SCHEMA_VERSION
        if selection not in ("baseline", "enhanced", "both"):
            raise ValueError("Select baseline, enhanced, or both models.")
        X, y = organize_x_and_y(training)                     # STEP 1c: X = six predictors, y = actual wait
        self.features = FeatureBuilder(self.config).fit(X)    # STEP 3: the columns of the regression
        self.models = {}
        self.diagnostics = []
        self.warnings = []
        self.inference = {}
        self.vif = {}
        # STEP 4a (enhanced=False): y = b0 + b1X1 + ... + bnXn
        # STEP 4b (enhanced=True):  the same equation + bij(XiXj) + bijk(XiXjXk)
        for label, enhanced in [("Baseline MLR", False), ("Enhanced MLR", True)]:
            if selection != "both" and enhanced != (selection == "enhanced"):
                continue
            x = self.features.transform(X, enhanced=enhanced)  # the columns of X
            model = LinearRegression().fit(x, y)              # STEP 4c: Ordinary Least Squares computes the b's
            self.models[label] = model
            rank = int(model.rank_)
            singular = model.singular_
            condition = float(singular[0] / singular[-1]) if len(singular) and singular[-1] > 0 else None
            diagnostic = {"Model": label, "Training Rows": len(training), "Feature Count": x.shape[1],
                          "Centered Design Rank": rank, "Residual Degrees of Freedom": len(training) - rank - 1,
                          "Condition Number": condition,
                          "Interaction Factors Centered": bool(enhanced and getattr(self.features, "centers", {}))}
            if inference:
                self.inference[label], _ = ols_inference(x, y, model)  # p-values
                self.vif[label] = variance_inflation(x)     # VIF
                finite = [row["VIF"] for row in self.vif[label] if np.isfinite(row["VIF"])]
                diagnostic["Maximum VIF"] = max(finite) if finite else None
                if any(v > 10 for v in finite):
                    self.warnings.append(f"{label}: at least one term has VIF above 10; individual coefficients are imprecise even if predictions are stable.")
            self.diagnostics.append(diagnostic)
            if rank < x.shape[1]:
                self.warnings.append(f"{label}: rank-deficient design; coefficients are not uniquely identifiable.")
            if len(training) <= x.shape[1] + 1:
                self.warnings.append(f"{label}: too few training rows relative to the feature count for reliable interpretation.")
            if condition is None or condition > 1e8:
                self.warnings.append(f"{label}: poorly conditioned design; coefficient estimates may be unstable.")
        for col, categories in self.features.categories.items():
            if len(categories) == 1:
                self.warnings.append(f"{col}: only one training category, so its contrast and corresponding interactions cannot be estimated.")
        return self  # back to run_experiment() in proposed_algorithm.py, line 103

    def predict(self, data, strict_categories=False):
        """STEP 5. Predicted waiting time in minutes = b0 + b1X1 + ... using the trained coefficients."""
        if getattr(self, "schema_version", None) != SCHEMA_VERSION:
            raise ValueError("Incompatible saved model schema. Train new models using the current six predictors.")
        unknown = self.features.unknown_categories(data)  # go to FeatureBuilder.unknown_categories() in step3_interaction_terms.py (Stop 96)
        if strict_categories and unknown.ne("").any():
            raise ValueError("Unseen station or category: " + "; ".join(unknown[unknown.ne("")].unique()[:5]) +
                             ". This model has no fitted contrast for these values. Use a model trained on these stations/categories or retrain with recorded waits.")
        inputs = cap_new_observations(data, getattr(self, "clip_bounds", None))  # STEP 2d (no change in the Traditional MLR)
        output = pd.DataFrame(index=data.index)
        # STEP 5a: model without interaction terms. STEP 5b: Enhanced MLR.
        for label, enhanced, prefix in [("Baseline MLR", False, "Baseline"), ("Enhanced MLR", True, "Enhanced")]:
            if label not in self.models:
                continue
            prediction = self.models[label].predict(self.features.transform(inputs, enhanced))  # b0 + b1X1 + b2X2 + ...
            if not np.isfinite(prediction).all():
                raise ValueError("Model produced non-finite predictions.")
            output[f"{prefix} Predicted Waiting Time"] = prediction  # STEP 5c: store the predictions
            output[f"{prefix} Negative Prediction"] = prediction < 0
            if TARGET in data:
                output[f"{prefix} Error (actual - predicted)"] = data[TARGET] - prediction  # error = actual - predicted
        output["Unseen Categories"] = unknown
        return output  # back to run_experiment() in proposed_algorithm.py, line 115

    def interaction_breakdown(self, data):
        """How each interaction term of the Enhanced MLR enters the prediction of one observation.

        For every selected term (and the lower-order parts added under the hierarchy principle) this returns the
        encoded column that applies to the observation, its value (numerical factors are IQR-capped like in
        predict() and centered at their training means), the fitted coefficient, and coefficient × value, the
        minutes that term adds to the Enhanced prediction. A categorical factor at its reference category makes
        the term zero. Only the first row of `data` is used.
        """
        if "Enhanced MLR" not in getattr(self, "models", {}):
            raise ValueError("Train the Enhanced MLR before viewing its interaction terms.")
        row = data.iloc[[0]]
        clipped = cap_new_observations(row, getattr(self, "clip_bounds", None))
        x = self.features.transform(clipped, enhanced=True)
        model = self.models["Enhanced MLR"]
        coefficient = dict(zip(model.feature_names_in_, model.coef_))
        centers = getattr(self.features, "centers", {})
        numeric = {}
        for col in centers:
            raw, used = float(row[col].iloc[0]), float(clipped[col].iloc[0])
            numeric[col] = {"value": raw, "capped": used if used != raw else None, "center": centers[col],
                            "centered": used - centers[col]}
        terms = []
        for term in self.features.terms:
            factors = term["factors"]
            names = [n for n, cols in self.features.interaction_columns.items()
                     if [c.split("[")[0] for c in cols] == list(factors)]
            active = [n for n in names if x[n].iloc[0] != 0]
            category = {f: str(row[f].iloc[0]) for f in factors if f in self.features.categories}
            reference = {f: self.features.categories[f][0] for f in category if str(self.features.categories[f][0]) == category[f]}
            column = active[0] if active else None
            value = float(x[column].iloc[0]) if column else 0.0
            coef = float(coefficient[column]) if column else None
            terms.append({"term": " × ".join(factors), "factors": list(factors), "order": term["order"],
                          "added_for_hierarchy": term["added_for_hierarchy"], "category": category,
                          "reference": reference, "column": column, "value": value, "coefficient": coef,
                          "contribution": value * coef if column else 0.0})  # minutes added by this term
        return {"numeric": numeric, "terms": terms,
                "total": float(sum(t["contribution"] for t in terms)),
                "enhanced": float(model.predict(x)[0]),
                "without_interactions": float(self.models["Baseline MLR"].predict(self.features.transform(clipped))[0])
                if "Baseline MLR" in self.models else None}

    def only(self, label):
        """A copy that keeps just one of the two fitted models."""
        single = copy(self)
        single.models = {label: self.models[label]}
        single.diagnostics = [row for row in self.diagnostics if row["Model"] == label]
        single.inference = {label: self.inference[label]} if label in self.inference else {}
        single.vif = {label: self.vif[label]} if label in self.vif else {}
        others = tuple(f"{name}:" for name in self.models if name != label)
        single.warnings = [text for text in self.warnings if not text.startswith(others)]
        return single

    def coefficients(self):
        """STEP 8a. The estimated regression coefficients with their standard errors and p-values."""
        result = []
        inference = getattr(self, "inference", {})
        added = getattr(self.features, "hierarchy_columns", set())
        for label, model in self.models.items():
            rows = [{"Model": label, "Term": "Intercept", "Type": "intercept", "Added for Hierarchy": False, "Coefficient": model.intercept_}]  # b0
            for term, coefficient in zip(model.feature_names_in_, model.coef_):
                factors = self.features.interaction_columns.get(term)
                term_type = "main effect" if factors is None else ("pairwise" if len(factors) == 2 else "higher-order")
                rows.append({"Model": label, "Term": term, "Type": term_type, "Added for Hierarchy": term in added,  # b1, b2, b3, ...
                             "Coefficient": coefficient})
            for row, extra in zip(rows, inference.get(label, [{}] * len(rows))):
                row.update({column: extra.get(column, np.nan) for column in INFERENCE_COLUMNS})
            result.extend(rows)
        return pd.DataFrame(result, columns=["Model", "Term", "Type", "Added for Hierarchy", "Coefficient", *INFERENCE_COLUMNS])

    def vif_table(self):
        """STEP 8f. Multicollinearity check (variance inflation factor) of every term."""
        vif = getattr(self, "vif", {})
        return pd.DataFrame([{"Model": label, **row} for label in self.models for row in vif.get(label, [])],
                            columns=["Model", "Term", "VIF", "Note"])


# ==================================================================================================
# STEP 5c. One table with the predictions of all four models
# ==================================================================================================


def predict_all_models(test, traditional, interaction_only, predictions):
    """STEP 5c. Predicted wait and error of every model on the same test rows.

    A = Traditional MLR, B = MLR + IQR, D = MLR + interaction terms, C = Enhanced MLR (see STUDY_ARMS in step 6).
    """
    table = pd.DataFrame({
        ROW_ID: test[ROW_ID], TARGET: test[TARGET],
        "A Predicted Wait": traditional.predict(test)["Baseline Predicted Waiting Time"],  # Model A: Traditional MLR
        "B Predicted Wait": predictions["Baseline Predicted Waiting Time"],  # Model B: MLR + IQR
        "C Predicted Wait": predictions["Enhanced Predicted Waiting Time"],  # Model C: Enhanced MLR
    }, index=test.index)
    for arm in ("A", "B", "C"):
        table[f"{arm} Error (actual - predicted)"] = table[TARGET] - table[f"{arm} Predicted Wait"]  # error = actual - predicted
    table["D Predicted Wait"] = interaction_only.predict(test)["Enhanced Predicted Waiting Time"]  # Model D: MLR + Interaction Terms
    table["D Error (actual - predicted)"] = table[TARGET] - table["D Predicted Wait"]
    return table  # back to run_experiment() in proposed_algorithm.py, line 116


# ==================================================================================================
# Checks of the fitted regression: standard errors, p-values, and multicollinearity (VIF)
# ==================================================================================================


def ols_inference(x, y, model):
    """Classical OLS standard errors, t statistics, p-values, and 95% intervals (intercept first)."""
    design = np.column_stack([np.ones(len(x)), x.to_numpy(dtype=float)])
    n, width = design.shape
    rank = np.linalg.matrix_rank(design)
    df = n - rank
    estimates = np.concatenate([[model.intercept_], model.coef_])
    empty = {"Std. Error": np.nan, "t Statistic": np.nan, "p-value": np.nan, "95% CI Lower": np.nan, "95% CI Upper": np.nan}
    if rank < width or df <= 0:
        return [dict(empty) for _ in estimates], df  # back to MLRModels.fit() in step4_5_training_and_prediction.py, line 68
    residuals = np.asarray(y, dtype=float) - model.predict(x)
    sigma2 = float(residuals @ residuals) / df
    covariance = sigma2 * np.linalg.pinv(design.T @ design)
    errors = np.sqrt(np.clip(np.diag(covariance), 0, None))
    critical = stats.t.ppf(.975, df)
    rows = []
    with np.errstate(divide="ignore", invalid="ignore"):
        for estimate, error in zip(estimates, errors):
            t_value = estimate / error if error > 0 else np.nan
            rows.append({"Std. Error": error, "t Statistic": t_value,
                         "p-value": float(2 * stats.t.sf(abs(t_value), df)) if np.isfinite(t_value) else np.nan,
                         "95% CI Lower": estimate - critical * error, "95% CI Upper": estimate + critical * error})
    return rows, df  # back to MLRModels.fit() in step4_5_training_and_prediction.py, line 68


def variance_inflation(x):
    """VIF_j = 1 / (1 - R²_j), regressing column j on the other design columns with an intercept."""
    rows = []
    values = x.to_numpy(dtype=float)
    fast = _vif_from_inverse(values)
    if fast is not None:
        for term, vif in zip(x.columns, fast):
            if np.isnan(vif):
                rows.append({"Term": term, "VIF": np.nan, "Note": "Constant in training data"})
            elif vif >= 1e12:
                rows.append({"Term": term, "VIF": np.nan, "Note": "Perfectly collinear with other terms"})
            else:
                rows.append({"Term": term, "VIF": vif, "Note": "High (> 10)" if vif > 10 else "Moderate (5–10)" if vif > 5 else ""})
        return rows
    for j, term in enumerate(x.columns):
        target = values[:, j]
        if np.ptp(target) == 0:
            rows.append({"Term": term, "VIF": np.nan, "Note": "Constant in training data"})
            continue
        others = np.column_stack([np.ones(len(values)), np.delete(values, j, axis=1)])
        fitted = others @ np.linalg.lstsq(others, target, rcond=None)[0]
        r2 = 1 - np.sum((target - fitted) ** 2) / np.sum((target - target.mean()) ** 2)
        if r2 >= 1 - 1e-12:
            rows.append({"Term": term, "VIF": np.nan, "Note": "Perfectly collinear with other terms"})
        else:
            vif = 1 / (1 - r2)
            rows.append({"Term": term, "VIF": vif, "Note": "High (> 10)" if vif > 10 else "Moderate (5–10)" if vif > 5 else ""})
    return rows


def _vif_from_inverse(values):
    """Exact identity VIF_j = [inv(R)]_jj for the correlation matrix R of the non-constant columns.

    One matrix inverse replaces one regression per column (hundreds with station dummies).
    Returns None when R is near-singular, so the per-column regressions decide collinearity.
    """
    keep = np.ptp(values, axis=0) > 0 if len(values) else np.zeros(values.shape[1], bool)
    result = np.full(values.shape[1], np.nan)
    if not keep.any():
        return result
    centered = values[:, keep] - values[:, keep].mean(axis=0)
    scale = np.sqrt((centered ** 2).sum(axis=0))
    corr = (centered / scale).T @ (centered / scale)
    if np.linalg.eigvalsh(corr).min() < 1e-9:
        return None
    result[keep] = np.diag(np.linalg.inv(corr))
    return result
