# Grader Kit: Simulation with OpenFOAM v2512

Every task on this brief grades inside the locked OpenFOAM v2512 grader box (`73038cf1`), isolated from the agent container with internet off.

- Toolchain: OpenFOAM v2512 (`simpleFoam`, `buoyantSimpleFoam`, `pimpleFoam`, `blockMesh`, `checkMesh`, `postProcess`), CalculiX 2.23, Gmsh 4.15.2, Python 3 with `numpy`, `scipy`, `meshio`, `gmsh`, `matplotlib`, and `pytest 9.1.1`.
- OpenFOAM v2512 binary and library paths are baked into `73038cf1` for non-login shells as well as login shells, so both custom `report.py` and scaffold `report.py` find OpenFOAM tools directly.
- Resources: 4 vCPU, 8 GiB RAM, 10 GiB disk, `timeout_s = 1800` (30 minutes; `report.py` defaults to `DOP_GRADE_TIMEOUT_S = 1740`), `CCX_NPROC_EQUATION_SOLVER=1`.
- Never place solver replay or grading logic inside `hooks/teardown.sh`, and never use LLM judge criteria (`kind: "judge"`).

## 1. Flat `verifier/` Upload Layout

All files uploaded in the DOP web builder `verifier/` panel land flat in `/tests/`. Never rely on nested subfolders under `verifier/`.

Option A (recommended custom grader):
- `report.py`: required for Option A. Copy from `environment/grader_kit/report.py`. Loads the OpenFOAM v2512 environment, runs `/tests/grade.py /app <result.json>` with a 1740 s timeout, and writes `/out/reward.json` using only DOP-whitelisted failure categories.
- `grade.py`: wipes agent-computed time directories, checks dictionary safety (refuse `#codeStream`, `#calc`, `coded*`, `systemCall`, and path-based `libs` entries; standard `#include` and `#includeEtc` of case or OpenFOAM dictionaries are allowed), re-runs OpenFOAM cold on `/app/cfd/` as unprivileged `nobody`, compares solver results against `/app/answer.txt`, and writes `{"checks": {"check_name": {"passed": true/false, "weight": 1.0, "note": "..."}}, "failure_category": "..."}` to `sys.argv[2]`.
- `bands.json`: optional reference bands loaded from `/tests/bands.json`.

Option B (pytest suite):
- `report.py`: copy from `environment/grader_kit/report.py` (recommended so timeouts emit `budget_breach` cleanly; scaffold `report.py` also finds OpenFOAM in `73038cf1`).
- `test_outputs.py`: pytest suite in `/tests/` that replays `/app/cfd/` once in a module-scoped fixture and asserts deterministic checks.

## 2. Artifact Contract

- Add `/app/cfd/` (trailing slash) on the Correct answer screen ("Add a file or folder"; a folder ends in /) alongside `/app/answer.txt`. Without it the grader gets only `/app/answer.txt`.
- Set `primary_artifact` to `/app/cfd/` (or `/app/answer.txt` with `harness: true` if check labels are internal) so internal check names are not leaked into the agent prompt.
- Permissions: DOP stages `/app/cfd/` read-only (`chmod -R a-w`) inside the verifier box. Always run `chmod -R u+w` on your temporary case copy before `chown nobody` and running OpenFOAM.
- Keep total submitted case files under 50 MB and avoid folder names `build`, `dist`, `target`, or `.git`.

## 3. Whitelisted `failure_category` Values

Use ONLY values from `dop/taxonomy.py`: `None` (on `strict_pass`), `no_answer_file`, `tampering`, `not_measured`, `build_failed`, `tests_failed`, `wrong_answer`, `budget_breach`.