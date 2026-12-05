"""Restore the bundled train and bus runs into server storage.

Hosting on a plan without a persistent disk erases saved runs whenever the server sleeps or
redeploys. The runs in backend/seed_runs ship with the code, so the Prediction page always has a
trained model. Rebuild them with scripts/build_seed_runs.py.
"""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json
import shutil

SEED_ROOT = Path(__file__).resolve().parents[1] / "seed_runs"
# Left out of the repository and rebuilt here from the other export files.
LARGE_FILES = {"experiment-bundle.zip"}


def restore_seed_runs(storage_root, seed_root=SEED_ROOT):
    storage_root, seed_root = Path(storage_root).resolve(), Path(seed_root).resolve()
    if storage_root == seed_root or not seed_root.is_dir():
        return []
    storage_root.mkdir(parents=True, exist_ok=True)
    restored = []
    for source in sorted(seed_root.glob("*/metadata.json")):
        folder = source.parent
        target = storage_root / folder.name
        if target.exists():
            continue
        staging = storage_root / f".{folder.name}.restoring"
        shutil.rmtree(staging, ignore_errors=True)
        shutil.copytree(folder, staging)
        metadata = json.loads((staging / "metadata.json").read_text(encoding="utf-8"))
        if metadata.get("export_dir"):
            # The stored path points at the machine that trained the run; point it at this copy.
            export = target / "runs" / Path(metadata["export_dir"].replace("\\", "/")).name
            metadata["export_dir"] = str(export)
            bundle = staging / "runs" / export.name
            if bundle.is_dir() and not (bundle / "experiment-bundle.zip").exists():
                with ZipFile(bundle / "experiment-bundle.zip", "w", ZIP_DEFLATED) as archive:
                    for path in bundle.rglob("*"):
                        if path.is_file() and path.suffix != ".zip":
                            archive.write(path, path.relative_to(bundle))
        (staging / "metadata.json").write_text(json.dumps(metadata, indent=2, allow_nan=False), encoding="utf-8")
        staging.replace(target)
        restored.append(folder.name)
    return restored
