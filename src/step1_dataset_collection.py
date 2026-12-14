"""STEP 1 OF THE PROPOSED ALGORITHM: DATASET COLLECTION

    1a  Gather the six predictor variables ............ load_dataset() -> validate_data()
    1b  Identify the dependent variable ............... validate_data()  (Actual Waiting Time)
    1c  Organize the predictors into X, the wait into y  organize_x_and_y()
    1d  Divide into training and test sets (80/20) .... split_dataset()

Called by prepare_experiment() in proposed_algorithm.py. Next: step2_irregularity_detection.py
"""
from pathlib import Path
from io import BytesIO
import json
import re
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from .config import PREDICTORS, CATEGORICAL, NUMERICAL, CATEGORY_VALUES, SCHEMA_VERSION, TARGET, ROW_ID, ResearchConfig

# ==================================================================================================
# STEP 1a and 1b. Gather the six predictors and the actual waiting time
# ==================================================================================================


def load_dataset(path):
    """STEP 1a. Gather the recorded observations from the uploaded file."""
    path = Path(path)
    return load_dataset_bytes(path.name, path.read_bytes(), require_target=True)  # go to load_dataset_bytes() in step1_dataset_collection.py (Stop 16)


def load_dataset_bytes(name, content, require_target=False):
    """Read the file, then check every column."""
    suffix = Path(name).suffix.lower()
    stream = BytesIO(content)
    data = read_frame(stream, suffix)                       # open the CSV or Excel file
    return validate_data(data, require_target=require_target)  # check the columns


def read_frame(stream, suffix):
    """Open the CSV or Excel file."""
    text_columns = {c: str for c in (ROW_ID, "Station / Stop", "Station ID", "Station", "Observation ID", "Source Observation ID", "Source Stop ID", "Source Route ID", "MTA Complex ID")}
    if suffix == ".csv":
        header = pd.read_csv(stream, header=None, nrows=1, keep_default_na=False).iloc[0]
        stream.seek(0)
        if header.duplicated().any():
            raise ValueError("Duplicate column names are not allowed.")
        return pd.read_csv(stream, dtype=text_columns, keep_default_na=False)  # back to load_dataset_bytes() in step1_dataset_collection.py, line 34
    if suffix == ".xlsx":
        with pd.ExcelFile(stream) as book:
            headings = pd.read_excel(book, header=None, nrows=1, keep_default_na=False)
            if headings.empty:
                raise ValueError("This file has no observations or column headings. Fill a current template first.")
            header = headings.iloc[0]
            if header.duplicated().any():
                raise ValueError("Duplicate column names are not allowed.")
            data = pd.read_excel(book, dtype=text_columns, keep_default_na=False)
            if "Source_Audit" in book.sheet_names:
                data = attach_source_audit(data, pd.read_excel(book, sheet_name="Source_Audit", dtype=text_columns, keep_default_na=False))
            return data  # back to load_dataset_bytes() in step1_dataset_collection.py, line 34
    raise ValueError("Use a CSV or .xlsx Excel file.")


def validate_data(frame, require_target=True, allow_missing_predictors=False):
    """STEP 1a and 1b. Check that the six predictors and the Actual Waiting Time are complete and valid."""
    frame = frame.copy()
    if "Observed Vehicle Frequency" in frame:
        if "Vehicle Frequency" in frame:
            raise ValueError("Use only Vehicle Frequency, or its import alias, not both columns.")
        frame = frame.rename(columns={"Observed Vehicle Frequency": "Vehicle Frequency"})
    # STEP 1a: the six predictors. STEP 1b: the Actual Waiting Time, which is what the model learns to predict.
    required = [*PREDICTORS, *([TARGET] if require_target else [])]  # the six predictors + Actual Waiting Time
    if frame.columns.duplicated().any():
        raise ValueError("Duplicate column names are not allowed.")
    missing = set(required) - set(frame.columns)            # columns that are not in the file
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))
    if frame.empty:
        raise ValueError("This file has no observations. Fill the template with recorded data first.")
    data = frame.copy()
    for col in required:
        if allow_missing_predictors and col in NUMERICAL:
            continue
        if data[col].isna().any():
            raise ValueError(f"{col}: missing values; correct the source file before importing.")
    for col in (*NUMERICAL, *([TARGET] if require_target else [])):
        if data[col].map(lambda value: isinstance(value, (bool, np.bool_))).any():
            raise ValueError(f"{col}: all values must be numerical, not booleans.")
        missing = data[col].isna() | data[col].astype(str).str.strip().eq("")
        review_only = allow_missing_predictors and col in NUMERICAL
        if missing.any() and not review_only:
            raise ValueError(f"{col}: missing values; recorded values are required.")
        try:
            data[col] = pd.to_numeric(data[col].mask(missing), errors="raise").astype(float)  # text to number
        except (ValueError, TypeError) as exc:
            raise ValueError(f"{col}: all values must be numerical.") from exc
        present = data.loc[~missing, col] if review_only else data[col]
        if not np.isfinite(present).all() or (present < 0).any():
            raise ValueError(f"{col}: values must be finite and nonnegative.")
    for col in CATEGORICAL:
        data[col] = data[col].astype(str).str.strip()
        if data[col].eq("").any():
            raise ValueError(f"{col}: empty category values are not allowed.")
        if col in CATEGORY_VALUES:
            canonical = {value.casefold(): value for value in CATEGORY_VALUES[col]}
            normalized = data[col].str.casefold().map(canonical)
            if normalized.isna().any():
                raise ValueError(f"{col}: unexpected categories. Use: {', '.join(CATEGORY_VALUES[col])}.")
            data[col] = normalized
    if ROW_ID not in data:
        source_id = next((c for c in ("Observation ID", "Source Observation ID") if c in data
                          and not data[c].fillna("").astype(str).str.strip().eq("").all()), None)
        data.insert(0, ROW_ID, data[source_id] if source_id else [f"R{i:06d}" for i in range(1, len(data) + 1)])
    if data[ROW_ID].isna().any():
        raise ValueError("Record IDs must not be missing.")
    data[ROW_ID] = data[ROW_ID].astype(str).str.strip()
    if data[ROW_ID].duplicated().any() or data[ROW_ID].eq("").any():
        raise ValueError("Record IDs must be unique and nonempty.")
    validate_prediction_timing(data)  # go to validate_prediction_timing() in step1_dataset_collection.py (Stop 25)
    return data.set_index(ROW_ID, drop=False)  # back to load_dataset_bytes() in step1_dataset_collection.py, line 35


def validate_prediction_timing(data):
    """Check supplied audit timestamps; six-column files still need a researcher declaration."""
    origin = next((c for c in ("Prediction Timestamp", "Passenger Arrival Timestamp") if c in data), None)
    if origin is None:
        return  # back to validate_data() in step1_dataset_collection.py, line 117
    moments = pd.to_datetime(data[origin], errors="coerce", utc=True)
    if moments.isna().any():
        raise ValueError(f"{origin}: valid timestamps are required when timing metadata is supplied.")
    for col in ("Frequency Window End", "Passenger Volume Window End", "Inputs Available At"):
        if col in data:
            ends = pd.to_datetime(data[col], errors="coerce", utc=True)
            if ends.isna().any() or (ends > moments).any():
                raise ValueError(f"{col}: counts must be available no later than the prediction time; future-window data would leak information.")


def attach_source_audit(data, audit):
    """Join only by an explicit unique identifier or an explicitly exported CSV row number."""
    keys = [c for c in (ROW_ID, "Observation ID", "Source Observation ID") if c in data and c in audit]
    row_key = "Six-column CSV row number"
    if keys:
        key = keys[0]
    elif row_key in audit:
        data = data.copy()
        data[row_key] = np.arange(2, len(data) + 2)
        key = row_key
    else:
        raise ValueError("Source_Audit needs a shared observation ID or explicit Six-column CSV row number. Duplicate predictor combinations cannot identify observations.")
    if (audit[key].isna().any() or audit[key].astype(str).str.strip().eq("").any()
            or data[key].isna().any() or data[key].astype(str).str.strip().eq("").any()
            or audit[key].duplicated().any() or data[key].duplicated().any()):
        raise ValueError("Source_Audit observation keys must be unique and complete.")
    if set(data[key]) != set(audit[key]):
        raise ValueError("Source_Audit keys do not match the dataset exactly; do not join by apparent row similarity.")
    renamed = audit.rename(columns={c: f"Source audit: {c}" for c in audit if c != key and c in data})
    return data.merge(renamed, on=key, how="left", validate="one_to_one", sort=False)


# ==================================================================================================
# STEP 1c. Predictor matrix X and target vector y
# ==================================================================================================


def organize_x_and_y(data):
    """STEP 1c. X = the six predictors. y = the Actual Waiting Time in minutes. Used when the models are trained."""
    X = data[list(PREDICTORS)]                              # X1 to X6
    y = data[TARGET]                                        # Actual Waiting Time
    return X, y  # back to MLRModels.fit() in step4_5_training_and_prediction.py, line 45


# ==================================================================================================
# STEP 1d. Training set (80%) and test set (20%)
# ==================================================================================================


def split_dataset(data, config):
    """STEP 1d. Divide the dataset: 80% for training and 20% for testing, always the same rows (seed 42)."""
    config.validate()
    if len(data) < 10:
        raise ValueError("At least 10 recorded observations are needed to create a split; substantially more are needed for research.")
    if config.split_method == "grouped":
        train, test, column = grouped_split(data, config)
        if len(train) < 2 or len(test) < 2:
            raise ValueError(f"The grouped split needs at least two training and two test rows. Adjust the test fraction or add more {column} groups.")
    else:
        train, test = train_test_split(data, test_size=config.test_size, random_state=config.random_state)  # 80% / 20%, seed 42
        if len(train) < 2 or len(test) < 2:
            raise ValueError("The chosen split needs at least two training and two test rows.")
    return train.copy(), test.copy()  # back to prepare_experiment() in proposed_algorithm.py, line 64


GROUP_COLUMNS = ("Station / Stop", "Station ID", "Station")


def resolve_group_column(data, config):
    """Metadata identifier that keeps related observations in one partition; never a predictor."""
    configured = str(getattr(config, "split_group_column", "") or "").strip()
    lookup = {str(column).strip().lower(): column for column in data.columns}
    for name in ([configured] if configured else list(GROUP_COLUMNS)):
        if name.strip().lower() in lookup:
            return lookup[name.strip().lower()]
    if configured:
        raise ValueError(f"Grouped splitting needs the '{configured}' column; this dataset does not contain it.")
    raise ValueError("Grouped splitting needs a Station ID (or Station) column, or a configured group column.")


def grouped_split(data, config):
    """Keep every observation of one group together, so repeated trips cannot span both partitions."""
    column = resolve_group_column(data, config)
    groups = data[column].astype(str).str.strip()
    if data[column].isna().any() or groups.eq("").any():
        raise ValueError(f"{column}: grouped splitting requires a group value for every observation.")
    if groups.nunique() < 2:
        raise ValueError(f"{column}: grouped splitting requires at least two distinct groups.")
    splitter = GroupShuffleSplit(n_splits=1, test_size=config.test_size, random_state=config.random_state)
    train_rows, test_rows = next(splitter.split(data, groups=groups))
    return data.iloc[train_rows], data.iloc[test_rows], column


# ==================================================================================================
# Bus or train. Each has its own model; the mode itself is never a predictor
# ==================================================================================================

MODE_COLUMNS = ("transport mode", "transportation mode", "mode of transport", "transport type")
MODE_VALUES = {"bus": "bus", "buses": "bus", "train": "train", "trains": "train",
               "rail": "train", "lrt": "train", "mrt": "train", "pnr": "train"}


def transport_labels(frame, config):
    """Bus/train label of every row. It is never a predictor."""
    columns = {str(c).strip().lower(): c for c in frame.columns}
    column = next((columns[key] for key in MODE_COLUMNS if key in columns), None)
    if column is not None and frame[column].fillna("").astype(str).str.strip().eq("").all():
        column = None  # An unused optional template column may be declared in the UI.
    if column is not None:
        # Explicit invalid/missing row values stay unspecified, even with a dataset declaration.
        labels = frame[column].fillna("").astype(str).str.strip().str.lower().map(MODE_VALUES).fillna("unspecified")
    else:
        declared = getattr(config, "research_notes", {}).get("transport_mode", "unknown")
        labels = pd.Series(declared if declared in ("bus", "train") else "unspecified", index=frame.index)
    return labels, column  # back to dataset_mode() in step1_dataset_collection.py, line 245


def dataset_mode(data):
    """Bus or train. The two are never mixed in one model."""
    labels, column = transport_labels(data, ResearchConfig())  # go to transport_labels() in step1_dataset_collection.py (Stop 30)
    modes = set(labels)
    if column and (len(modes) != 1 or "unspecified" in modes):
        raise ValueError("Use separate Bus and Train datasets, with a consistent valid Transport Mode on every row.")
    return next(iter(modes)) if column else "unknown"  # back to check_transport_mode() in proposed_algorithm.py, line 173


def transport_summary(prepared):
    labels, column = transport_labels(prepared.original, prepared.config)
    def counts(index):
        values = labels.loc[index].value_counts()
        return {mode: int(values.get(mode, 0)) for mode in ("bus", "train", "unspecified")}
    return {"column": column, "dataset_counts": counts(prepared.original.index),
            "test_counts": counts(prepared.test.index),
            "source": "Recorded metadata column" if column else "Researcher dataset declaration"}


# ==================================================================================================
# Files for the Test & Predict page (new observations)
# ==================================================================================================


def recorded_target_mask(data):
    """Zero is a recorded wait. Only nulls and empty/whitespace cells are unknown."""
    if TARGET not in data:
        return pd.Series(False, index=data.index)
    values = data[TARGET]
    return values.notna() & values.astype(str).str.strip().ne("")


def load_prediction_dataset_bytes(name, content, allow_actual=False):
    """Rows to predict. With allow_actual, a file whose every row has a recorded wait keeps it for scoring only."""
    data = load_dataset_bytes(name, content, require_target=False)
    recorded = recorded_target_mask(data)
    if allow_actual and recorded.any():
        if not recorded.all():
            raise ValueError(f"Fill {TARGET} on every row to test the models, or leave the whole column blank to predict only.")
        values = pd.to_numeric(data[TARGET], errors="coerce")
        if values.isna().any() or (values < 0).any():
            raise ValueError(f"{TARGET} must be a number of minutes, zero or more, on every row.")
        data[TARGET] = values.astype(float)
        return data  # back to ExperimentStore.predict() in experiments.py, line 441
    if recorded.any():
        raise ValueError(
            f"Prediction-only files must omit {TARGET} or leave every value in that column blank; "
            "use the training and evaluation workflow for recorded waits."
        )
    # An empty target is neither a predictor nor an observed outcome. Never impute it.
    return data.drop(columns=[TARGET], errors="ignore")  # back to ExperimentStore.predict() in experiments.py, line 441


# ==================================================================================================
# Preview of an uploaded file, and empty templates
# ==================================================================================================

FULL_VIEW_ROWS = 5000

SOURCE_WARNINGS = (
    "Passenger Volume and Vehicle Frequency must be recorded in windows ending no later than the prediction time; full future-hour totals would leak future information.",
    "NYC subway: Vehicle Frequency is station-complex service, potentially across multiple platforms; it is not necessarily service on the passenger's platform.",
    "AC Transit APC: counts may cover only counter-equipped buses. They must not be described as complete fleet service frequency.",
    "SUNT: repeated vehicle-presence counts are not distinct hourly bus arrivals. Identify service events before calculating Vehicle Frequency.",
)


def inspect_dataset_bytes(name, content):
    """Validate an upload and identify its purpose without creating a training run."""
    data = validate_data(read_frame(BytesIO(content), Path(name).suffix.lower()),
                         require_target=False, allow_missing_predictors=True)
    missing = {col: int(data[col].isna().sum()) for col in NUMERICAL if data[col].isna().any()}
    recorded = int(recorded_target_mask(data).sum())
    if 0 < recorded < len(data):
        raise ValueError(
            f"{TARGET} is recorded for {recorded} of {len(data)} rows. "
            "Separate rows with recorded waits into a training file and rows with blank waits "
            "into a prediction file. Do not fill unknown waits with zero or estimates."
        )
    if recorded:
        validate_data(data, require_target=True)
    source_notes = []
    for col in ("Source Reference", "Source Dataset", "Passenger Volume Definition", "Vehicle Frequency Definition", "Definition Note", "Time Band Definition", "Timing Note"):
        if col in data:
            for value in data[col].dropna().astype(str).unique()[:10]:
                if value.strip(): source_notes.append(f"{col}: {value}")
    return {"purpose": "training" if recorded else "source_review" if missing else "prediction", "rows": len(data),
            "recorded_waits": recorded, "unknown_waits": len(data) - recorded,
            "target_column_present": TARGET in data.columns, "schema_version": SCHEMA_VERSION,
            "preview": json.loads(data.head(20).to_json(orient="records")),
            # Small files (prediction sets) also return every row for the "View Full Dataset" window.
            "all_rows": json.loads(data.to_json(orient="records")) if len(data) <= FULL_VIEW_ROWS else None,
            "columns": list(data.columns), "transport_mode": dataset_mode(data),
            "missing_predictors": missing, "source_notes": source_notes,
            "warnings": list(SOURCE_WARNINGS)}


def write_templates(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame(columns=PREDICTORS + (TARGET, "Transport Mode", "Observation ID"))
    for suffix in ("csv", "xlsx"):
        path = directory / f"transportation_template.{suffix}"
        if path.exists():
            existing = pd.read_csv(path) if suffix == "csv" else pd.read_excel(path)
            if not existing.empty:
                raise ValueError(f"{path.name} contains observations. Preserve it and choose a different template directory.")
            if list(existing.columns) == list(frame.columns):
                continue
        if suffix == "csv":
            frame.to_csv(path, index=False)
        else:
            frame.to_excel(path, index=False)


# ==================================================================================================
# Notes about the data source: measurement unit and recorded/simulated declaration
# ==================================================================================================

UNIT_FIELDS = {'vehicle frequency': 'vehicle_frequency_unit', 'observed vehicle frequency': 'vehicle_frequency_unit'}
UNIT_NAMES = {
    'vehicle_frequency_unit': {
        'vehicles/hour': 'vehicles/hour', 'vehicles per hour': 'vehicles/hour',
    },
}


def documented_units(path):
    """Read exact Variable/Unit columns in Sources_Methodology. Conflicts stay blank."""
    if Path(path).suffix.lower() != '.xlsx':
        return {}
    with pd.ExcelFile(path) as book:
        sheet = next((s for s in book.sheet_names if s.lower() == 'sources_methodology'), None)
        if not sheet:
            return {}
        rows = pd.read_excel(book, sheet_name=sheet, header=None, nrows=200, keep_default_na=False)
    columns = None
    declared = {key: set() for key in UNIT_NAMES}
    for row in rows.itertuples(index=False, name=None):
        cells = [str(value).strip().lower() for value in row]
        if 'variable' in cells and 'unit' in cells:
            columns = (cells.index('variable'), cells.index('unit'))
            continue
        if columns:
            variable, unit = cells[columns[0]], cells[columns[1]]
            key = UNIT_FIELDS.get(variable)
            if key and unit:
                # Unknown declarations also count as conflicts; never silently replace them.
                declared[key].add(UNIT_NAMES[key].get(unit, 'unsupported:' + unit))
    if any(any(v.startswith('unsupported:') for v in values) for values in declared.values()):
        raise ValueError('Vehicle Frequency must be documented as actual recorded operations in vehicles/hour. The workbook declares an incompatible unit.')
    return {key: next(iter(values)) for key, values in declared.items()
            if len(values) == 1 and not next(iter(values)).startswith('unsupported:')}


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
    return {"status": status, "message": messages[status], "workbook_declares_prototype": declared_prototype,  # back to prepare_experiment() in proposed_algorithm.py, line 75
            "workbook_notes": entries, "researcher_notes": dict(notes)}
