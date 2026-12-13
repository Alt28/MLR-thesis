"""CODE_GUIDE.md shows exact line numbers, so it must be rebuilt whenever the code moves."""
from scripts.build_code_guide import GUIDE, build


def test_guide_matches_the_code():
    assert GUIDE.read_text(encoding="utf-8") == build(), "Run: python scripts/build_code_guide.py"
