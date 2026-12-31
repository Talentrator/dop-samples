#!/usr/bin/env python3
"""Regenerate the files that are copies, so that they can't drift from their sources:

  <brief>/<sample>/references/{gold,naive_a,naive_b}.py  from  solution/, mistake_a/ and mistake_b/
  <brief>/<sample>/verifier/{bench,report}.py            from  common/ (where the sample has them)

    tools/sync.py            write them
    tools/sync.py --check    only say what is out of date (exit 1)
"""

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REFS = {"solution": "gold", "mistake_a": "naive_a", "mistake_b": "naive_b"}


def reference(src: pathlib.Path) -> str:
    """A script that writes the project's files under /app, as DOP's references/ are written."""
    note = src / "NOTE.txt"
    files = {str(p.relative_to(src)): p.read_text() for p in sorted(src.rglob("*"))
             if p.is_file() and p != note}
    head = note.read_text().strip() if note.exists() else src.name
    body = "".join(f"    {name!r}: {text!r},\n" for name, text in files.items())
    return (f'"""{head}"""\n\nfrom pathlib import Path\n\nFILES = {{\n{body}}}\n\n'
            'for name, body in FILES.items():\n    path = Path("/app") / name\n'
            "    path.parent.mkdir(parents=True, exist_ok=True)\n    path.write_text(body)\n")


def main() -> int:
    check, stale = "--check" in sys.argv, []

    def put(path: pathlib.Path, text: str) -> None:
        if path.exists() and path.read_text() == text:
            return
        stale.append(str(path.relative_to(ROOT)))
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)

    for sol in sorted(ROOT.glob("*/*/solution")):
        sample = sol.parent
        for src, ref in REFS.items():
            if (sample / src).is_dir():
                put(sample / "references" / f"{ref}.py", reference(sample / src))
        tests = sample / "verifier" / "test_outputs.py"
        if not tests.exists():      # graded by its brief's own kit, from a plan
            continue
        uses_bench = "import bench" in tests.read_text()
        for name in ("bench.py", "report.py") if uses_bench else ("report.py",):
            put(sample / "verifier" / name, (ROOT / "common" / name).read_text())
    print("\n".join(("stale: " if check else "wrote: ") + s for s in stale) or "up to date")
    return 1 if check and stale else 0


if __name__ == "__main__":
    raise SystemExit(main())
