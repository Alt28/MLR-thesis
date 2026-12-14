"""CODE_GUIDE.md and the "go to" / "back to" comments show exact line numbers, so they must follow the code."""
import ast
import re

from scripts.build_code_guide import GUIDE, ROOT, build


def test_guide_matches_the_code():
    assert GUIDE.read_text(encoding="utf-8") == build(), "Run: python scripts/build_code_guide.py"


def test_back_to_comments_point_at_the_call():
    """`# back to f() in file.py, line N` must name a line N in file.py that calls the function the comment is in."""
    files = {p.name: p for p in [*(ROOT / "src").glob("*.py"), *(ROOT / "backend").rglob("*.py")]}
    checked = 0
    for path in files.values():
        text = path.read_text(encoding="utf-8-sig")
        lines = text.splitlines()
        functions = [n for n in ast.walk(ast.parse(text)) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        for number, line in enumerate(lines, 1):
            m = re.search(r"# back to ([\w.]+)\(\) in (\S+\.py), line (\d+)", line)
            if not m:
                continue
            called = min((f for f in functions if f.lineno <= number <= f.end_lineno), key=lambda f: f.end_lineno - f.lineno).name
            target = files[m.group(2)].read_text(encoding="utf-8-sig").splitlines()[int(m.group(3)) - 1]
            assert re.search(rf"\b{called}\(", target), f"{path.name}:{number} points at a line that does not call {called}()"
            checked += 1
    assert checked > 40
