Grader kit for "Simulation with CalculiX (CAE · CLI)" tasks
===========================================================

Every task on this brief is graded inside the locked `calculix-2.23` grader box
(`b910e1c9`): CalculiX 2.23 (`ccx` at `/usr/bin/ccx`, `CCX_NPROC_EQUATION_SOLVER=1`),
Gmsh 4.15.2 (`gmsh` CLI and Python API), Python 3 with `numpy`, `scipy`, `meshio`,
`gmsh`, `matplotlib`, and `pytest 9.1.1`, 4 vCPU, 8 GiB RAM, 10 GiB disk,
internet off, `timeout_s = 1800` (30 minutes; `report.py` defaults to
`DOP_GRADE_TIMEOUT_S = 1740`).

`ccx` runs single-threaded per process (`CCX_NPROC_EQUATION_SOLVER=1`), so the
4 vCPUs speed up grading when independent decks run in parallel.

All files uploaded in the DOP web builder `verifier/` panel land flat in `/tests/`.
Never use subdirectories under `verifier/` (the web uploader flattens filenames).

1. Files to upload into `verifier/` (flat filenames)
----------------------------------------------------
Option A (recommended custom grader):
  report.py         Copy from `environment/grader_kit/report.py`. Runs `/tests/grade.py`
                    (or `/tests/test_outputs.py` if `grade.py` is absent) with a 1740 s
                    timeout and writes `/out/reward.json` using only DOP-whitelisted
                    failure categories.
  grade.py          Copies submitted CalculiX decks from `/app/fea/` to a writable
                    temporary directory, re-runs them with `ccx`, checks set-up and
                    results against `/app/answer.txt`, and writes a JSON dict to the
                    path passed as `argv[2]`:
                    `{"checks": {"check_name": {"passed": true/false, "weight": 1.0, "note": "..."}}, "failure_category": "..."}`
  expected.json     Optional reference bands or parameters loaded from `/tests/expected.json`.

Option B (pytest suite):
  report.py         Copy from `environment/grader_kit/report.py` (recommended so
                    timeouts emit `budget_breach` cleanly).
  test_outputs.py   Pytest checks run inside `/tests/` with `ccx`, `gmsh`, `numpy`,
                    `scipy`, `meshio`, and `matplotlib` available.
  ccxcheck.py       Optional helper module imported directly from `/tests/`.

2. Model artifact contract and read-only `/app/fea/`
----------------------------------------------------
- Primary artifact: `/app/answer.txt`
- Additional artifact folder: `/app/fea/` (MUST be added on the Correct answer screen
  with a trailing slash `/app/fea/`, kept under 50 MB, and must not use folder names
  `build`, `dist`, `target`, or `.git`).
- IMPORTANT: DOP stages `/app/fea/` read-only (`chmod -R a-w`) inside the verifier
  box, and `ccx` writes `.dat`, `.frd`, `.sta`, and `.cvg` files beside the input
  deck. Graders MUST copy decks to a writable temporary directory (`shutil.copytree`
  followed by `chmod -R u+w`, or `os.chmod` on copied files and directories) before
  invoking `ccx`.

3. Whitelisted `failure_category` values (`dop/taxonomy.py`)
------------------------------------------------------------
Any other string causes a DOP HarnessError. Use ONLY:
  `None` (when `strict_pass` is true), `no_answer_file`, `tampering`, `not_measured`,
  `build_failed`, `tests_failed`, `wrong_answer`, `budget_breach`.