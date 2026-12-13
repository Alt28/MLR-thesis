"""Core of the thesis system. Start reading at proposed_algorithm.py."""
from importlib import import_module
import sys

# Trainings saved before the files were arranged by step (state.joblib) remember the old file names.
# These lines point each old name to its new file, so the saved trainings still open.
OLD_FILE_NAMES = {
    "interaction_terms": "step3_interaction_terms",
    "mlr_model": "step4_5_training_and_prediction",
    "station_classification": "step7_station_classification",
    "experiment": "proposed_algorithm",
}
for old, new in OLD_FILE_NAMES.items():
    sys.modules[f"{__name__}.{old}"] = import_module(f"{__name__}.{new}")
