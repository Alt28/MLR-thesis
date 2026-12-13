"""Re-export saved runs after a change in labels or result tables, without training the saved models again.

The fitted models, predictions and metrics stay exactly as saved. Runs saved before arm D existed (interaction
terms without IQR control) get that one extra model; the names of the arms, the SOP 3 comparison and the
exported files are rebuilt.

    .venv/Scripts/python scripts/refresh_saved_runs.py                       (the runs shipped with the code)
    .venv/Scripts/python scripts/refresh_saved_runs.py .web-data <run id>    (local runs, or --all; restart the server afterwards)
"""
from pathlib import Path
import json
import shutil
import sys

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.app.services.seed_runs import SEED_ROOT, LARGE_FILES  # noqa: E402
from src.step8_return_results import export_experiment  # noqa: E402
from src.config import SCHEMA_VERSION, TARGET  # noqa: E402
from src.step3_interaction_terms import choose_interaction_terms  # noqa: E402
from src.step4_5_training_and_prediction import MLRModels, predict_all_models  # noqa: E402
from src.step6_model_evaluation import condition_comparison, controlled_comparison, paired_error_tests  # noqa: E402


SCREENED = {}  # runs trained on the same rows with the same settings choose the same terms


def interaction_only_model(result):
    """Model D of this run: the saved one, or a new one for runs saved before Model D existed."""
    prepared, config, study = result.prepared, result.prepared.config, result.study
    key = (prepared.source_hash, config.cv_folds, config.random_state, tuple(prepared.training.index))
    if "interaction_model" in study:
        SCREENED.setdefault(key, (study["interaction_model"].config, study.get("interaction_only_screening")))
        return study["interaction_model"], study.get("interaction_only_screening")
    if key not in SCREENED or config.interaction_selection != "automatic":
        SCREENED[key] = choose_interaction_terms(prepared.training, config)
    config_d, screening = SCREENED[key]
    return MLRModels(config_d).fit(prepared.training, selection="enhanced"), screening


def refresh(folder, seed, only_missing=False):
    metadata = json.loads((folder / "metadata.json").read_text(encoding="utf-8"))
    state = joblib.load(folder / "state.joblib")
    result = state["result"]
    if result is None or not getattr(result, "study", None):
        if only_missing:
            return print(f"{folder.name}: skipped (no controlled comparison saved)")
        raise SystemExit(f"{folder.name}: no completed result with a controlled comparison to refresh.")
    if only_missing and "interaction_model" in result.study:
        interaction_only_model(result)
        return print(f"{folder.name}: already up to date")
    prepared, study = result.prepared, result.study
    before = study["metrics"].drop(columns="Model").copy()
    model_d, screening = interaction_only_model(result)
    predictions = predict_all_models(prepared.test, study["original_model"], model_d, result.models.predict(prepared.test))
    study.update(controlled_comparison(prepared, result.training, predictions, model_d.config),
                 interaction_model=model_d, interaction_only_screening=screening)
    tests = result.validation["heldout_significance"]
    if "A vs D" not in set(tests["Comparison"]):
        result.validation["heldout_significance"] = pd.concat([tests, paired_error_tests(
            study["predictions"][TARGET], study["predictions"],
            [("A", "D", "Effect of interaction terms without IQR control", "A Predicted Wait", "D Predicted Wait")])], ignore_index=True)
    result.validation["classification_comparison"] = condition_comparison(
        result.classifier, result.prepared.test, study["predictions"], result.validation["classification_agreement"])
    after = study["metrics"].drop(columns="Model")
    pd.testing.assert_frame_equal(before, after[after.Arm.isin(before.Arm)].reset_index(drop=True))
    old = Path(metadata["export_dir"].replace("\\", "/")).name if metadata.get("export_dir") else None
    export = export_experiment(result, folder / "runs")
    previous = folder / "runs" / old if old else None
    if previous is not None and (previous / "web_experiment.json").is_file():
        shutil.copy2(previous / "web_experiment.json", export / "web_experiment.json")
    if seed:  # the repository keeps one export per run; downloads are rebuilt on the server
        for path in export.rglob("*"):
            if path.is_file() and path.name in LARGE_FILES:
                path.unlink()
        if previous is not None and previous.is_dir():
            shutil.rmtree(previous)
    else:
        from zipfile import ZipFile, ZIP_DEFLATED
        with ZipFile(export / "experiment-bundle.zip", "w", ZIP_DEFLATED) as archive:
            for path in export.rglob("*"):
                if path.is_file() and path.suffix != ".zip":
                    archive.write(path, path.relative_to(export))
    metadata["export_dir"] = str(export)
    joblib.dump(state, folder / "state.tmp")
    (folder / "state.tmp").replace(folder / "state.joblib")
    (folder / "metadata.json").write_text(json.dumps(metadata, indent=2, allow_nan=False), encoding="utf-8")
    print(f"{folder.name}: refreshed ({export.name})")


def main():
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else SEED_ROOT
    chosen = sys.argv[2:]
    folders = sorted(p.parent for p in root.glob("*/metadata.json"))
    everything = chosen == ["--all"]
    if everything:  # every finished run of the current predictor schema that has no arm D yet
        done = []
        for folder in folders:
            meta = json.loads((folder / "metadata.json").read_text(encoding="utf-8"))
            if meta["status"] == "complete" and meta["config"].get("schema_version") == SCHEMA_VERSION and (folder / "state.joblib").is_file():
                done.append(folder.name)
        chosen = done
    for folder in folders:
        if not chosen and root != SEED_ROOT:
            raise SystemExit("Name the run ids to refresh in this folder.")
        if not chosen or folder.name in chosen:
            refresh(folder, root == SEED_ROOT, everything)


if __name__ == "__main__":
    main()
