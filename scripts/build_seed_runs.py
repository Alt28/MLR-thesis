"""Train the bundled train and bus runs that the hosted server restores on every start.

Render's free plan erases its disk when the server sleeps or redeploys, so these runs ship
with the code. Run from the project root after changing the model code:

    .venv/Scripts/python scripts/build_seed_runs.py
"""
from pathlib import Path
import shutil
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.app.services.experiments import ExperimentStore  # noqa: E402
from backend.app.schemas.requests import AnalysisRequest  # noqa: E402
from backend.app.services.seed_runs import SEED_ROOT, LARGE_FILES  # noqa: E402

DATASETS = ["TRAIN_NYC_HEADWAY_WAITS_TRAINING.csv", "BUS_NYC_HEADWAY_WAITS_TRAINING.csv"]


def main():
    if SEED_ROOT.exists():
        shutil.rmtree(SEED_ROOT)
    store = ExperimentStore(SEED_ROOT)
    try:
        for name in DATASETS:
            path = ROOT / "data" / "collected" / name
            summary = store.create(name, path.read_bytes())
            sid = summary["id"]
            store.analyze(sid, AnalysisRequest(revision=summary["revision"], approve_interactions=True,
                                               retain_remaining=True, declare_inputs=True))
            while store.get(sid)["status"] == "running":
                time.sleep(1)
            s = store.get(sid)
            if s["status"] != "complete":
                raise SystemExit(f"{name}: training ended with status {s['status']}: {s['error']}")
            print(f"{name}: complete ({sid})")
    finally:
        store.close()
    # Downloads are rebuilt on the server; leaving them out keeps the repository small.
    for path in SEED_ROOT.rglob("*"):
        if path.is_file() and path.name in LARGE_FILES:
            path.unlink()
    for folder in SEED_ROOT.rglob("web-figures-dark"):
        shutil.rmtree(folder)


if __name__ == "__main__":
    main()
