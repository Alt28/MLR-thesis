"""Local ETL packages, registered by a manifest; raw downloads stay outside Git."""
import json
import os
from pathlib import Path
from ..config import PROJECT_ROOT, MAX_UPLOAD_BYTES


def library_root():
    return Path(os.environ.get("MLR_DATASET_LIBRARY_DIR", PROJECT_ROOT / "data" / "collected")).resolve()


def max_training_rows():
    """Largest training file the library offers; 0 means no limit.

    On Render (which sets RENDER) the free instance has a fraction of one CPU, so the full 10,000-row training
    files take many minutes to train there. The hosted library offers the 2,000-row files instead; the full
    runs ship as saved runs (backend/seed_runs). Set MLR_LIBRARY_MAX_TRAINING_ROWS to override."""
    value = os.environ.get("MLR_LIBRARY_MAX_TRAINING_ROWS")
    if value is not None and value.strip():
        return max(0, int(value))
    return 2000 if os.environ.get("RENDER") else 0


def entries():
    root = library_root()
    manifest = root / "library.json"
    if not manifest.is_file():
        return []
    items = json.loads(manifest.read_text(encoding="utf-8"))
    limit = max_training_rows()
    available = []
    for item in items:
        file = (root / item["filename"]).resolve()
        use = purpose(item)
        if limit and use == "training" and int(item.get("records") or 0) > limit:
            continue
        if (file.parent == root and file.suffix in (".csv", ".xlsx")
                and file.is_file() and 0 < file.stat().st_size <= MAX_UPLOAD_BYTES):
            available.append({**item, "purpose": use})
    return available


def purpose(item):
    """Training files have recorded waits; prediction files leave Actual Waiting Time blank.
    Source-review files (missing predictors to complete) are listed on both pages."""
    if item.get("purpose") in ("training", "prediction", "both"):
        return item["purpose"]
    if item.get("kind") == "source_review":
        return "both"
    return "prediction" if "PREDICTION" in item["filename"].upper() else "training"


def dataset_path(dataset_id):
    item = next((item for item in entries() if item["id"] == dataset_id), None)
    if item is None:
        raise FileNotFoundError("This library dataset is unavailable. Run the ETL import export again.")
    return library_root() / item["filename"]
