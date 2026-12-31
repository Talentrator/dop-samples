"""Grade a hand-in and write the one file DOP reads: /out/reward.json.

1. Collect the program: every .st file in /app/plc.
2. Compile it against the grader's own IO.st with STruC++ and g++ (plcsim), and check the interface rules: no
   located variables, no CONFIGURATION, RESOURCE or TASK in the hand-in, a PROGRAM Main, and exactly IO.st's I/O.
3. Run every hidden scenario on the grader's own copy of the plant model, scan by scan, 4 at a time.
   A scenario passes when the task is met and no safety rule is broken; any safety violation fails it.
4. One check per scenario group (test_outputs.py::test_<group>): it passes when every scenario in the group passes.
   The task's criteria (task.json) give the groups their points; `reward` here is the share of checks passed and
   `strict_pass` is every check passing.

If the grader itself cannot run (a missing file of its own, an exception here), no reward file is written and the
exit code is non-zero: a broken grader must not look like a model scoring 0.
"""
from __future__ import annotations

import glob
import json
import multiprocessing as mp
import os
import sys
import time

sys.path.insert(0, "/opt/plcsim")
from plcsim import build as B  # noqa: E402
from plcsim import engine  # noqa: E402
from plcsim.iomap import IOMap  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PROGRAM_DIR = os.environ.get("PLC_PROGRAM_DIR", "/app/plc")
OUT = os.environ.get("PLC_OUT", "/out/reward.json")
IO = os.path.join(HERE, "IO.st")
# the plant with the task's rules checked around it (sim/monitors.py); a plant that judges itself (sim/cell.py) else
CELL = os.path.join(HERE, "sim", "monitors.py")
if not os.path.isfile(CELL):
    CELL = os.path.join(HERE, "sim", "cell.py")
SCEN = os.path.join(HERE, "scenarios")
SCENARIO_WALL_S = 300


def _run_one(args):
    exe, name = args
    sc = engine.load_scenario(os.path.join(SCEN, name + ".json"))
    try:
        return engine.run(exe, IOMap.load(IO), CELL, sc, None)
    except Exception as e:  # a hand-in that breaks the host (it cannot break the plant): the scenario fails
        return {"scenario": name, "passed": False, "task_success": False, "safety_ok": True, "violations": [],
                "cpu_stop": {"t": 0, "reason": f"{type(e).__name__}: {e}"}, "interface": [], "failures": [],
                "detail": {}, "scans": 0, "sim_seconds": 0, "wall_seconds": 0, "stop": "error"}


def _why(res: dict) -> str:
    parts = []
    if res.get("cpu_stop"):
        parts.append(f"CPU STOP at {res['cpu_stop']['t']:.2f} s ({res['cpu_stop']['reason']})")
    parts += [f"{v['rule']} at {v['t']:.2f} s: {v['text']}" for v in res.get("violations", [])[:3]]
    parts += res.get("failures", [])[:3]
    parts += res.get("interface", [])
    return "; ".join(parts) or "failed"


def main() -> int:
    t0 = time.monotonic()
    index = json.load(open(os.path.join(SCEN, "index.json")))
    GROUPS = list(dict.fromkeys(s["group"] for s in index))
    checks = ["test_outputs.py::test_build"] + [f"test_outputs.py::test_{g}" for g in GROUPS]
    files = B.program_files(PROGRAM_DIR)
    info = {"checks": checks, "failed": [], "messages": {}, "scenarios": {}}

    def finish(category):
        failed = info["failed"]
        passed = len(checks) - len(failed)
        info["grade_seconds"] = round(time.monotonic() - t0, 1)
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        json.dump({"reward": passed / len(checks), "strict_pass": not failed,
                   "counters": {"checks_passed": passed, "checks_total": len(checks),
                                "scenarios_passed": sum(1 for r in info["scenarios"].values() if r["passed"]),
                                "scenarios_total": len(index)},
                   "failure_category": None if not failed else category, "info": info}, open(OUT, "w"), indent=1)
        return 0

    if not files:
        info["failed"] = list(checks)
        info["messages"]["test_outputs.py::test_build"] = f"no .st files in {PROGRAM_DIR}"
        return finish("no_submission")
    try:
        b = B.build(IO, files)
    except B.BuildError as e:
        info["failed"] = list(checks)
        info["messages"]["test_outputs.py::test_build"] = f"{e.stage}: {e.text[-1500:]}"
        return finish("wrong_answer")
    names = [s["name"] for s in index]
    with mp.get_context("fork").Pool(int(os.environ.get("PLC_WORKERS", "4")), maxtasksperchild=1) as pool:
        jobs = {n: pool.apply_async(_run_one, ((b.exe, n),)) for n in names}
        for n, job in jobs.items():
            try:
                res = job.get(timeout=SCENARIO_WALL_S)
            except mp.TimeoutError:
                res = {"scenario": n, "passed": False, "violations": [], "failures": ["grading time limit"],
                       "interface": [], "cpu_stop": None}
            info["scenarios"][n] = {"passed": res["passed"], "why": "" if res["passed"] else _why(res),
                                    "sim_seconds": res.get("sim_seconds"), "wall_seconds": res.get("wall_seconds"),
                                    "detail": res.get("detail", {})}
            if res.get("interface"):
                info["messages"]["test_outputs.py::test_build"] = "; ".join(res["interface"])
    if "test_outputs.py::test_build" in info["messages"]:
        info["failed"] = list(checks)
        return finish("wrong_answer")
    for g in GROUPS:
        bad = [s["name"] for s in index if s["group"] == g and not info["scenarios"][s["name"]]["passed"]]
        if bad:
            name = f"test_outputs.py::test_{g}"
            info["failed"].append(name)
            info["messages"][name] = " | ".join(f"{n}: {info['scenarios'][n]['why']}" for n in bad)[:1500]
    return finish("wrong_answer")


if __name__ == "__main__":
    raise SystemExit(main())
