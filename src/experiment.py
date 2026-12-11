"""Reproducible orchestration shared by the web and command-line interfaces."""
from copy import deepcopy
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import Path
import pandas as pd
from .config import TARGET, ROW_ID
from .data_loader import load_dataset, validate_data, split_dataset, resolve_group_column, dataset_mode, SOURCE_WARNINGS
from .irregularity_detection import fit_iqr, flag_irregularities, apply_reviews, control_training, predictor_bounds
from .mlr_model import MLRModels
from .evaluation import compare_models, metrics
from .station_classification import StationClassifier, aggregate_station_scores
from .research_protocol import source_declarations, controlled_comparison
from .transport_metadata import transport_labels
from .validation import validation_report


@dataclass
class PreparedExperiment:
    config: object
    original: pd.DataFrame
    training: pd.DataFrame
    test: pd.DataFrame
    iqr_bounds: pd.DataFrame
    flags: pd.DataFrame
    source: str
    source_hash: str
    provenance: dict = field(default_factory=dict)


@dataclass
class ExperimentResult:
    prepared: PreparedExperiment
    training: pd.DataFrame
    audit: pd.DataFrame
    models: MLRModels
    classifier: StationClassifier
    predictions: pd.DataFrame
    metrics: pd.DataFrame
    comparison: pd.DataFrame
    conclusion: str
    warnings: list
    study: dict = field(default_factory=dict)
    mode_metrics: pd.DataFrame = field(default_factory=pd.DataFrame)
    station_summary: pd.DataFrame = field(default_factory=pd.DataFrame)
    station_aggregation: dict = field(default_factory=dict)
    validation: dict = field(default_factory=dict)


def prepare_experiment(source, config):
    config = deepcopy(config).validate()
    if isinstance(source, pd.DataFrame):
        data = validate_data(source)
        source_name = "in-memory dataset"
        source_hash = sha256(data.to_csv(index=False).encode("utf-8")).hexdigest()
    else:
        source = Path(source)
        data = load_dataset(source)
        source_name = str(source.resolve())
        source_hash = sha256(source.read_bytes()).hexdigest()
    mode = dataset_mode(data)
    declared = config.research_notes.get("transport_mode", "unknown")
    if declared == "mixed" or (mode != "unknown" and declared not in ("unknown", mode)):
        raise ValueError("Bus and Train require separate models. The declared mode must match the dataset.")
    train, test = split_dataset(data, config)
    bounds = fit_iqr(train, config.iqr_columns, config.iqr_multiplier)
    return PreparedExperiment(config, data, train, test, bounds, flag_irregularities(train, bounds), source_name, source_hash, source_declarations(source, config.research_notes))


def require_training_declarations(prepared):
    config = prepared.config
    labels, _ = transport_labels(prepared.original, config)
    if len(set(labels)) != 1 or not set(labels) <= {"bus", "train"}:
        raise ValueError("Set the dataset transport mode to Bus or Train before training. Keep separate models for each mode.")
    if not config.observed_targets_confirmed:
        raise ValueError("Confirm that Actual Waiting Time contains recorded passenger waits in Research documentation; inferred or simulated waits are not research outcomes.")
    if not config.prediction_inputs_available:
        raise ValueError("Confirm in Research documentation that passenger and vehicle counts were available at the prediction time, from completed observation windows.")


def run_experiment(prepared, decisions=None, fitted_models=None):
    require_training_declarations(prepared)
    config = prepared.config
    train, audit = control_training(prepared, decisions)
    if fitted_models is None and config.interaction_selection == "automatic" and getattr(prepared, "interaction_screening", None) is None:
        from .interaction_screening import apply_screening
        apply_screening(prepared, train)
    models = fitted_models if fitted_models is not None else MLRModels(config).fit(train)
    if config.iqr_treatment == "cap":
        models.clip_bounds = predictor_bounds(prepared.iqr_bounds)
    predictions = models.predict(prepared.test)
    classifier = StationClassifier(config).fit(train)
    classified = classifier.classify(prepared.test, predictions["Enhanced Predicted Waiting Time"])
    # Prefix any metadata collisions; metadata never enters either model.
    originals = prepared.test.copy()
    originals = originals.rename(columns={c: f"Source metadata: {c}" for c in originals.columns if c in predictions or c in classified})
    output = pd.concat([originals, predictions, classified], axis=1)
    evaluation, comparison, conclusion = compare_models(prepared.test[TARGET], predictions)
    transport_modes, _ = transport_labels(prepared.test, config)
    mode_rows = []
    for mode in ("bus", "train"):
        selected = transport_modes.eq(mode)
        if not selected.any():
            continue
        for label, prefix in (("Baseline MLR", "Baseline"), ("Enhanced MLR", "Enhanced")):
            mode_rows.append({
                "Transport Mode": mode.title(), "Model": label, "Test Rows": int(selected.sum()),
                **metrics(prepared.test.loc[selected, TARGET],
                          predictions.loc[selected, f"{prefix} Predicted Waiting Time"]),
            })
    mode_metrics = pd.DataFrame(mode_rows, columns=["Transport Mode", "Model", "Test Rows", "MSE", "RMSE", "MAE", "R2"])
    station_summary, station_aggregation = aggregate_station_scores(output, config.station_thresholds)
    warnings = list(models.warnings) + list(SOURCE_WARNINGS)
    unreviewed = int(audit.Action.eq("retain_unreviewed").sum())
    if unreviewed:
        warnings.append(f"{unreviewed} flagged training observations retained without completed review.")
    unseen = int(predictions["Unseen Categories"].ne("").sum())
    if unseen:
        warnings.append(f"{unseen} test rows contain categories absent from training; zero reference contrasts were used.")
    pending = int(output["Overall Station Classification"].eq("Pending configuration").sum())
    if pending:
        warnings.append(f"{pending} observations have unresolved classification factors or measurement units. See Missing Classification Definitions.")
    negative = int(predictions[["Baseline Negative Prediction", "Enhanced Negative Prediction"]].any(axis=1).sum())
    if negative:
        warnings.append(f"{negative} test rows have negative predictions. Metrics use raw predictions; classification floors the enhanced wait at zero.")
    if not config.pairwise_interactions and not config.higher_order_interactions:
        warnings.append("No interactions were selected; baseline and enhanced specifications are identical.")
    if prepared.original.drop(columns=ROW_ID).duplicated().any():
        warnings.append("Duplicate observations exist. Confirm these are independent recordings; random splitting may overstate generalization for repeated or correlated observations.")
    warnings.extend(split_warnings(prepared))
    study = controlled_comparison(prepared, train, models)
    warnings.extend("Original-data baseline: " + warning for warning in study["original_model"].warnings)
    warnings.extend("Interaction terms without IQR: " + warning.replace("Enhanced MLR: ", "") for warning in study["interaction_model"].warnings)
    provenance = getattr(prepared, "provenance", {})
    if provenance.get("status") != "recorded_declared":
        warnings.append(provenance.get("message", "Data source not documented."))
    if not study["metadata"]["review_changed_training_data"]:
        warnings.append("IQR review did not change training data; no benefit from correction/exclusion is demonstrated by this run.")
    validation = validation_report(prepared, train, models, classifier, classified, study)
    warnings.extend(validation["notes"])
    warnings.append(f"Held-out evaluation uses one fixed {'grouped' if config.split_method == 'grouped' else 'random'} holdout of {len(prepared.test)} observations. "
                    "Paired tests and repeated cross-validation describe variability within this dataset only; they do not establish real-world validity.")
    return ExperimentResult(prepared, train, audit, models, classifier, output, evaluation, comparison,
                            conclusion, warnings, study, mode_metrics, station_summary, station_aggregation, validation)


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
