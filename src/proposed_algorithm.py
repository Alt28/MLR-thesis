"""THE PROPOSED ALGORITHM, STEP BY STEP. START READING HERE.

Each step of the thesis (Chapter 3, Proposed Algorithm) is one block below, in the same order. Every block calls
the file of that step:

    Step 1        step1_dataset_collection.py
    Step 2        step2_irregularity_detection.py        SOLUTION 1: IQR
    Step 3        step3_interaction_terms.py             SOLUTION 2: interaction terms
    Step 4 and 5  step4_5_training_and_prediction.py
    Step 6        step6_model_evaluation.py
    Step 7        step7_station_classification.py        SOLUTION 3: station condition
    Step 8        step8_return_results.py

When each function runs on the website:

    Upload a dataset    prepare_experiment()         Step 1, Step 2a and 2b
    Click Train         run_experiment()             Step 2c to Step 8
    Test & Predict      predict_new_observations()   Step 2d, Step 5 and Step 7, with the saved models (no training)

The four models (Step 4):

    A  Traditional MLR           original data, no IQR, no interaction terms
    B  MLR + IQR                 Solution 1 only
    D  MLR + Interaction Terms   Solution 2 only, original data, no IQR
    C  Enhanced MLR              Solution 1 + Solution 2
"""
from copy import deepcopy
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import Path
import pandas as pd
from .config import TARGET
from .step1_dataset_collection import (dataset_mode, load_dataset, source_declarations, split_dataset,
                                       transport_labels, validate_data)
from .step2_irregularity_detection import control_training, fit_iqr, flag_irregularities, predictor_bounds
from .step3_interaction_terms import choose_interaction_terms
from .step4_5_training_and_prediction import MLRModels, predict_all_models
from .step6_model_evaluation import (INTERACTION_WAIT, TRADITIONAL_WAIT, compare_models, controlled_comparison,
                                     metrics_by_mode, validation_report)
from .step7_station_classification import StationClassifier, aggregate_station_scores
from .step8_return_results import run_warnings


def prepare_experiment(source, config):
    """Runs when a dataset is uploaded: STEP 1, STEP 2a and STEP 2b."""
    config = deepcopy(config).validate()  # go to ResearchConfig.validate() in config.py (Stop 13)

    # ------------------------------------------------------------------------------------------------
    # STEP 1. DATASET COLLECTION
    # ------------------------------------------------------------------------------------------------
    # 1a, 1b. Gather the six predictors and the actual waiting time, and check them.
    if isinstance(source, pd.DataFrame):
        data = validate_data(source)
        source_name = "in-memory dataset"
        source_hash = sha256(data.to_csv(index=False).encode("utf-8")).hexdigest()
    else:
        source = Path(source)
        data = load_dataset(source)                         # go to load_dataset() in step1_dataset_collection.py
        source_name = str(source.resolve())
        source_hash = sha256(source.read_bytes()).hexdigest()
    check_transport_mode(data, config)  # go to check_transport_mode() in proposed_algorithm.py (Stop 28)
    # 1c. X and y are separated by organize_x_and_y() when the models are trained (Step 4).
    # 1d. Divide the dataset: 80% training, 20% test, random seed 42.
    train, test = split_dataset(data, config)               # go to split_dataset() in step1_dataset_collection.py

    # ------------------------------------------------------------------------------------------------
    # STEP 2. IRREGULARITY DETECTION (SOLUTION 1)
    # ------------------------------------------------------------------------------------------------
    # 2a. Q1, Q3, IQR, lower bound and upper bound, from the training rows only.
    bounds = fit_iqr(train, config.iqr_columns, config.iqr_multiplier)  # go to fit_iqr() in step2_irregularity_detection.py
    # 2b. Flag the training values outside the bounds.
    flags = flag_irregularities(train, bounds)              # go to flag_irregularities() in step2_irregularity_detection.py

    return PreparedExperiment(config, data, train, test, bounds, flags, source_name, source_hash,
                              source_declarations(source, config.research_notes))  # go to source_declarations() in step1_dataset_collection.py (Stop 40)


def run_experiment(prepared, decisions=None):
    """Runs when Train is clicked: STEP 2c to STEP 8. The test rows are never used for learning."""
    require_training_declarations(prepared)

    # ------------------------------------------------------------------------------------------------
    # STEP 2. IRREGULARITY DETECTION (SOLUTION 1), continued
    # ------------------------------------------------------------------------------------------------
    # 2c, 2e. Cap the flagged training values at the nearest bound, and record the original and capped values.
    # prepared.training stays as it is: the Traditional MLR learns from those original rows.
    capped_training, audit = control_training(prepared, decisions)  # go to control_training() in step2_irregularity_detection.py

    # ------------------------------------------------------------------------------------------------
    # STEP 3. PAIRWISE AND HIGHER-ORDER INTERACTION TERMS (SOLUTION 2)
    # ------------------------------------------------------------------------------------------------
    # 3b, 3c, 3h. Try every pair and every group of three; keep the pair and the group with the lowest 5-fold CV error.
    prepared.config, prepared.interaction_screening = choose_interaction_terms(capped_training, prepared.config)  # go to step3_interaction_terms.py
    config = prepared.config
    # The same search on the original rows, for the model that uses Solution 2 alone (Model D).
    config_d, screening_d = choose_interaction_terms(prepared.training, config)
    # 3a, 3d, 3e, 3f, 3g. The columns are built by FeatureBuilder inside MLRModels.fit() and predict().

    # ------------------------------------------------------------------------------------------------
    # STEP 4. MULTIPLE LINEAR REGRESSION MODEL TRAINING (Ordinary Least Squares)
    # ------------------------------------------------------------------------------------------------
    # 4a. Baseline: the Traditional MLR (Model A). Original rows, no IQR, no interaction terms.
    traditional = MLRModels(config).fit(prepared.training, selection="baseline")  # go to fit() in step4_5_training_and_prediction.py
    # 4b. The Enhanced MLR (Model C). The same call also fits MLR + IQR without interaction terms (Model B).
    models = MLRModels(config).fit(capped_training)         # the same fit(), now with the capped rows
    # Solution 2 alone (Model D): original rows + interaction terms, no IQR.
    interaction_only = MLRModels(config_d).fit(prepared.training, selection="enhanced")  # the same fit()
    # 2d. Save the training bounds inside Models B and C, so new observations are capped the same way.
    if config.iqr_treatment == "cap":
        models.clip_bounds = predictor_bounds(prepared.iqr_bounds)  # go to step2_irregularity_detection.py

    # ------------------------------------------------------------------------------------------------
    # STEP 5. WAIT-TIME PREDICTION (the 20% test rows)
    # ------------------------------------------------------------------------------------------------
    predictions = models.predict(prepared.test)             # go to predict() in step4_5_training_and_prediction.py
    all_predictions = predict_all_models(prepared.test, traditional, interaction_only, predictions)  # go to the same file

    # ------------------------------------------------------------------------------------------------
    # STEP 6. MODEL EVALUATION
    # ------------------------------------------------------------------------------------------------
    # 6a, 6b, 6c, 6d. MSE and RMSE of the four models; A vs B, A vs D and A vs C.
    study = controlled_comparison(prepared, capped_training, all_predictions, config_d)  # go to step6_model_evaluation.py
    study.update(original_model=traditional, interaction_model=interaction_only, interaction_only_screening=screening_d)
    metrics, comparison, conclusion = compare_models(prepared.test[TARGET], predictions)  # go to compare_models() in step6_model_evaluation.py (Stop 109)
    mode_metrics = metrics_by_mode(prepared, predictions, transport_labels(prepared.test, config)[0])

    # ------------------------------------------------------------------------------------------------
    # STEP 7. STATION CLASSIFICATION (SOLUTION 3)
    # ------------------------------------------------------------------------------------------------
    # 7b. Learn the severity rules from the training rows.
    classifier = StationClassifier(config).fit(capped_training)  # go to fit() in step7_station_classification.py
    # 7a to 7f. Six predictors + the wait predicted by the Enhanced MLR -> score -> station condition.
    classified = classifier.classify(prepared.test, predictions["Enhanced Predicted Waiting Time"])  # go to classify() in the same file
    # 6d. Statistical checks, and agreement between the predicted and the actual station conditions.
    validation = validation_report(prepared, capped_training, models, classifier, classified, study)  # go to step6_model_evaluation.py

    # ------------------------------------------------------------------------------------------------
    # STEP 8. RETURN THE RESULT (tables and files are made by step8_return_results.py)
    # ------------------------------------------------------------------------------------------------
    output = join_columns(prepared.test, predictions, classified)  # go to join_columns() in proposed_algorithm.py (Stop 138)
    station_summary, station_aggregation = aggregate_station_scores(output, config.station_thresholds)  # go to step7_station_classification.py
    warnings = run_warnings(prepared, audit, models, output, study, validation)  # go to run_warnings() in step8_return_results.py
    return ExperimentResult(prepared, capped_training, audit, models, classifier, output, metrics, comparison,  # back to ExperimentStore._train_job() in experiments.py, line 544
                            conclusion, warnings, study, mode_metrics, station_summary, station_aggregation, validation)


def predict_new_observations(result, data):
    """Runs on the Test & Predict page: STEP 2d, STEP 5 and STEP 7 with the saved models. Nothing is trained here."""
    study = getattr(result, "study", None) or {}
    traditional, interaction_only = study.get("original_model"), study.get("interaction_model")

    # STEP 5b. Models B and C. predict() first caps the inputs at the training bounds (STEP 2d).
    predictions = result.models.predict(data, strict_categories=True)  # go to step4_5_training_and_prediction.py
    # STEP 5a. The Traditional MLR (Model A): inputs used as entered, no IQR.
    if traditional is not None:
        predictions.insert(0, TRADITIONAL_WAIT, traditional.predict(data)["Baseline Predicted Waiting Time"])
    # Solution 2 alone (Model D): interaction terms, also no IQR.
    if interaction_only is not None:
        predictions.insert(1, INTERACTION_WAIT, interaction_only.predict(data)["Enhanced Predicted Waiting Time"])

    # STEP 7. Station condition from the six predictors and the Enhanced prediction.
    classified = result.classifier.classify(data, predictions["Enhanced Predicted Waiting Time"])  # go to step7_station_classification.py
    return predictions, classified  # back to ExperimentStore.predict() in experiments.py, line 456


# ==================================================================================================
# Checks before training, and the containers that carry the data from one step to the next
# ==================================================================================================


def check_transport_mode(data, config):
    """Bus and train data are never mixed in one model."""
    mode = dataset_mode(data)  # go to dataset_mode() in step1_dataset_collection.py (Stop 29)
    declared = config.research_notes.get("transport_mode", "unknown")
    if declared == "mixed" or (mode != "unknown" and declared not in ("unknown", mode)):
        raise ValueError("Bus and Train require separate models. The declared mode must match the dataset.")


def require_training_declarations(prepared):
    """Training starts only when the mode and the source of the waiting times are declared."""
    config = prepared.config
    labels, _ = transport_labels(prepared.original, config)
    if len(set(labels)) != 1 or not set(labels) <= {"bus", "train"}:
        raise ValueError("Set the dataset transport mode to Bus or Train before training. Keep separate models for each mode.")
    if not config.observed_targets_confirmed:
        raise ValueError("Confirm that Actual Waiting Time contains recorded passenger waits in Research documentation; inferred or simulated waits are not research outcomes.")
    if not config.prediction_inputs_available:
        raise ValueError("Confirm in Research documentation that passenger and vehicle counts were available at the prediction time, from completed observation windows.")


def join_columns(rows, predictions, classified):
    """One table: the observation, its predictions, and its station condition."""
    rows = rows.rename(columns={column: f"Source metadata: {column}" for column in rows.columns
                                if column in predictions or column in classified})
    return pd.concat([rows, predictions, classified], axis=1)  # back to run_experiment() in proposed_algorithm.py, line 140


@dataclass
class PreparedExperiment:
    """Output of prepare_experiment(): the dataset, its two partitions, and the IQR bounds and flags."""
    config: object
    original: pd.DataFrame
    training: pd.DataFrame
    test: pd.DataFrame
    iqr_bounds: pd.DataFrame
    flags: pd.DataFrame
    source: str
    source_hash: str
    provenance: dict = field(default_factory=dict)
    interaction_screening: object = None


@dataclass
class ExperimentResult:
    """Output of run_experiment(): everything that STEP 8 returns."""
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
