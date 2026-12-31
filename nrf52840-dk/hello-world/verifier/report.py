"""Run the withheld suite and write the one file DOP reads: /out/reward.json.

``strict_pass`` is every check passing. ``reward`` is the fraction that passed:
three of five right has to score above none, or the task carries no gradient.
The answer-file test is ``must``: failing it scores 0, and DOP pays nothing for it.
"""

from __future__ import annotations

import json
import subprocess
import sys

CTRF = "/out/ctrf.json"
OUT = "/out/reward.json"
SUITE = "/tests/test_outputs.py"


def main() -> int:
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "--ctrf", CTRF, SUITE, "-rA"],
        capture_output=True,
        text=True,
        cwd="/tests",
    )
    tail = (proc.stdout + proc.stderr)[-4000:]

    try:
        with open(CTRF) as f:
            tests = json.load(f)["results"]["tests"]
    except (OSError, ValueError, KeyError):
        tests = []

    if not tests:
        # The suite could not run at all: no report, or one that collected
        # nothing because the suite errored on import. That is a broken harness,
        # not a score — write no report and exit non-zero, so DOP raises instead
        # of recording a zero the model did not earn.
        print(tail, file=sys.stderr)
        return 1

    total = len(tests)
    passed = sum(1 for t in tests if t.get("status") == "passed")
    names = [t["name"] for t in tests]
    failed = [t["name"] for t in tests if t.get("status") != "passed"]
    strict = passed == total
    # each failed test in its own words, whole: pytest's summary line cuts them
    # to the terminal's width, and the tail above keeps only the last of them
    said = {t["name"]: _said(t.get("trace")) for t in tests if t["name"] in failed}

    with open(OUT, "w") as f:
        json.dump(
            {
                "reward": passed / total,
                "strict_pass": strict,
                "counters": {"checks_passed": passed, "checks_total": total},
                "failure_category": None if strict else _category(failed),
                "info": {"failed": failed, "checks": names, "stdout_tail": tail,
                         "must": [n for n in names if n.endswith("::test_answer_file_exists")],
                         "messages": {k: v for k, v in said.items() if v}},
            },
            f,
        )
    return 0


def _said(trace: str | None) -> str:
    """A failed test's message: pytest's "E" lines, up to the assert it rewrote.

        E       AssertionError: got 1.0, want 3.3 to 3.5
        E       assert 3.3 <= 1.0

    is "got 1.0, want 3.3 to 3.5". A message of many lines, a compiler's
    errors say, keeps them, each indented as pytest printed it. A chained
    exception prints a block of them for each; the last is the one raised.
    """
    # "E" and a space, as pytest marks them: not firmware's own "Error:" or "EXIT 1"
    blocks: list[list[str]] = []
    prev = False
    for line in (trace or "").splitlines():
        e = line == "E" or line.startswith("E ")
        if e and not prev:
            blocks.append([])
        if e:
            blocks[-1].append(line[1:])
        prev = e
    lines = blocks[-1] if blocks else []
    if not lines:
        return ""
    pad = len(lines[0]) - len(lines[0].lstrip())
    out: list[str] = []
    for line in lines:
        if out and line[pad:].startswith("assert "):
            break
        out.append(line[pad:])
    text = "\n".join(out).strip()
    return text.removeprefix("AssertionError: ")[:4000]


def _category(failed: list[str]) -> str:
    """Name the failure by what it tells you, not by which test tripped.

    Must be one of DOP's terms, or the run is refused:
    `budget_breach`, `build_failed`, `no_answer_file`, `not_measured`,
    `tampering`, `tests_failed`, `wrong_answer`
    """
    if any("file_exists" in n for n in failed):
        return "no_answer_file"
    if any("tolerance" in n for n in failed):
        return "wrong_answer"
    return "tests_failed"


if __name__ == "__main__":
    raise SystemExit(main())
