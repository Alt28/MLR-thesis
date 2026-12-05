import json
from pathlib import Path
from backend.app.services.seed_runs import SEED_ROOT, restore_seed_runs


def test_bundled_runs_restore_into_empty_storage(tmp_path):
    restored = restore_seed_runs(tmp_path)
    assert sorted(restored) == sorted(p.parent.name for p in SEED_ROOT.glob("*/metadata.json"))
    for sid in restored:
        meta = json.loads((tmp_path / sid / "metadata.json").read_text(encoding="utf-8"))
        assert meta["status"] == "complete"
        export = Path(meta["export_dir"])
        assert export.parent == tmp_path.resolve() / sid / "runs"
        assert (export / "experiment-bundle.zip").is_file()
    # A restart keeps existing runs instead of copying them again.
    assert restore_seed_runs(tmp_path) == []
