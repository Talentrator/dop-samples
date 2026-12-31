Grader kit for "PLC programs in Structured Text (PLC · ST)" tasks
=================================================================

Every task on this brief is graded inside the locked `PLC · ST (STruC++ 0.8.1 +
g++ + plcsim)` grader box (`8951ee98`): pinned Debian forky snapshot
(`20261124T000000Z`), STruC++ 0.8.1 (`strucpp`), `g++ 16`, Python 3 with `numpy`
and `pytest 9.1.1`, and `/opt/plcsim`, 4 vCPU, 4 GiB RAM, 10 GiB disk, internet
off, `timeout_s = 600`.

All files uploaded in the DOP web builder `verifier/` panel land flat in
`/tests/`. Never use nested subdirectories under `verifier/` in the web builder
(the web uploader flattens filenames).

1. Deterministic grading only (no LLM judges)
---------------------------------------------
Every criterion in `task.json` MUST be backed by deterministic IEC 61131-3
compilation (`STruC++` + `g++`) and scan-by-scan `plcsim` plant simulation
checks. Never add LLM judge criteria (`"measure": {"kind": "judge"}`).

2. Files to upload into `verifier/` (flat filenames)
----------------------------------------------------
Option A (recommended turnkey `plcsim` runner, flat `/tests/`):
  report.py         Copy from `environment/grader_kit/report.py`. Compiles
                    `/app/plc/*.st` against `/tests/IO.st`, runs all hidden
                    scenarios on `/tests/monitors.py` (or `/tests/cell.py`),
                    and writes `/out/reward.json` with whitelisted categories.
  IO.st             Your withheld copy of the I/O CONFIGURATION.
  cell.py           Your withheld copy of the plant model.
  monitors.py       Your withheld `JUDGED = True` subclass checking every safety
                    and throughput rule (imports `cell` from `/tests/`).
  index.json        Scenario group list: `[{"name": "H_nom_1", "group": "nominal"}, ...]`.
  H_*.json          Hidden scenario JSON files matching the names in `index.json`.
  (Nested `verifier/sim/monitors.py` + `verifier/scenarios/index.json` pushed
   via CLI `dop push` is also detected automatically by `report.py`.)

Option B (custom deterministic `grade.py`, flat `/tests/`):
  report.py         Copy from `environment/grader_kit/report.py`.
  grade.py          Invoked as `python3 /tests/grade.py /app <result.json>` with
                    `PLCSIM_HOME=/opt/plcsim` and `PYTHONPATH=/opt/plcsim:/tests`.
                    Writes `{"checks": {"name": {"passed": true/false, "weight": 1.0, "note": "..."}}, "failure_category": "..."}`.

Option C (`pytest` suite, flat `/tests/`):
  report.py         Copy from `environment/grader_kit/report.py` (or scaffold default).
  test_outputs.py   Pytest checks run in `/tests/` with `plcsim`, `strucpp`,
                    `g++`, and `numpy` available.

3. Model artifact contract
--------------------------
- Hand-in folder: `/app/plc/` containing `PROGRAM Main` in `*.st` files.
- Add `/app/plc/` (with trailing slash) on the Correct answer screen so the
  grader receives the submitted ST program.
- Nothing the model can edit in the agent box is trusted by the grader: keep
  your own copies of `IO.st`, plant model, monitors, and hidden scenarios inside
  `verifier/`.

4. Whitelisted `failure_category` values (`dop/taxonomy.py`)
------------------------------------------------------------
Any other string causes a DOP HarnessError. Use ONLY:
  `None` (when `strict_pass` is true), `no_answer_file`, `tampering`,
  `not_measured`, `build_failed`, `tests_failed`, `wrong_answer`, `budget_breach`.
