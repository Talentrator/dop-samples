"""DOP-compliant deterministic verifier entrypoint for PLC · ST tasks.

Supports three deterministic `/tests/` layouts (all work flat in `/tests/` for
DOP web builder uploads; nested `sim/` and `scenarios/` also work for CLI pushes):
1. `/tests/grade.py` invoked as `python3 /tests/grade.py /app <result.json>`, writing
   `{"checks": {"name": {"passed": bool, "weight": 1.0, "note": str}}, "failure_category": str|None}`.
2. `/tests/IO.st` + scenario index (`/tests/index.json` or `/tests/scenarios/index.json`)
   + plant/monitor module (`/tests/monitors.py`, `/tests/sim/monitors.py`,
   `/tests/cell.py`, or `/tests/sim/cell.py`), compiled with STruC++ 0.8.1 + g++
   and simulated scan by scan via `/opt/plcsim`.
3. `/tests/test_outputs.py` executed via `pytest` with JUnit XML parsing.

Emits `/out/reward.json` using only DOP-whitelisted `failure_category` values
from `dop/taxonomy.py`. Deterministic checks only: LLM judges are forbidden.
"""
from __future__ import annotations

import json
import multiprocessing as mp
import os
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET

TESTS = os.environ.get("TESTS_DIR", "/tests")
APP = os.environ.get("APP_DIR", "/app")
PROGRAM_DIR = os.environ.get("PLC_PROGRAM_DIR", os.path.join(APP, "plc"))
OUT = os.environ.get("REWARD_OUT", os.environ.get("PLC_OUT", "/out/reward.json"))
JUNIT = os.environ.get("JUNIT_OUT", "/out/junit.xml")
PLCSIM_HOME = os.environ.get("PLCSIM_HOME", "/opt/plcsim")
GRADE_TIMEOUT_S = int(os.environ.get("DOP_GRADE_TIMEOUT_S", "540"))
SCENARIO_WALL_S = int(os.environ.get("PLC_SCENARIO_WALL_S", "120"))

ALLOWED_CATEGORIES = frozenset({
    "tampering",
    "not_measured",
    "build_failed",
    "tests_failed",
    "wrong_answer",
    "budget_breach",
    "no_answer_file",
})
RENAMED_CATEGORIES = {"no_submission": "no_answer_file"}


def _plc_env() -> dict[str, str]:
    env = dict(os.environ)
    env.setdefault("PLCSIM_HOME", PLCSIM_HOME)
    py_parts = [p for p in env.get("PYTHONPATH", "").split(":") if p]
    for path in (PLCSIM_HOME, TESTS):
        if path not in py_parts:
            py_parts.insert(0, path)
    env["PYTHONPATH"] = ":".join(py_parts)
    return env


def _write(payload: dict) -> None:
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)


def _norm_category(raw: str | None, strict: bool, default: str) -> str | None:
    if strict:
        return None
    if raw in RENAMED_CATEGORIES:
        raw = RENAMED_CATEGORIES[raw]
    if raw in ALLOWED_CATEGORIES:
        return raw
    return default


def _st_files(program_dir: str) -> list[str]:
    if not os.path.isdir(program_dir):
        return []
    found = []
    for root, _, names in os.walk(program_dir):
        for name in sorted(names):
            if name.lower().endswith(".st"):
                found.append(os.path.join(root, name))
    return sorted(found)


def _run_grade_py(grade_py: str) -> int:
    if not _st_files(PROGRAM_DIR):
        _write({
            "reward": 0.0,
            "strict_pass": False,
            "counters": {"checks_passed": 0, "checks_total": 0},
            "failure_category": "no_answer_file",
            "info": {"checks": [], "failed": [], "error": f"no .st files in {PROGRAM_DIR}"},
        })
        return 0

    with tempfile.TemporaryDirectory() as tmp:
        res_path = os.path.join(tmp, "grade.json")
        try:
            proc = subprocess.run(
                [sys.executable, grade_py, APP, res_path],
                capture_output=True,
                text=True,
                cwd=TESTS,
                env=_plc_env(),
                timeout=GRADE_TIMEOUT_S,
            )
            tail = (proc.stdout + proc.stderr)[-4000:]
        except subprocess.TimeoutExpired:
            _write({
                "reward": 0.0,
                "strict_pass": False,
                "counters": {"checks_passed": 0, "checks_total": 0},
                "failure_category": "budget_breach",
                "info": {"checks": [], "failed": [], "error": f"grade.py exceeded {GRADE_TIMEOUT_S}s"},
            })
            return 0

        if not os.path.isfile(res_path):
            print(tail, file=sys.stderr)
            return 1

        data = json.load(open(res_path, encoding="utf-8"))
        checks = data.get("checks") or {}
        names = list(checks.keys())
        total_w = 0.0
        earned_w = 0.0
        failed = []
        notes = {}
        for name, item in checks.items():
            w = float(item.get("weight", 1.0))
            total_w += w
            if item.get("passed"):
                earned_w += w
            else:
                failed.append(name)
            if item.get("note"):
                notes[name] = str(item["note"])[:600]

        strict = bool(names) and not failed
        reward = 1.0 if strict else (earned_w / total_w if total_w > 0 else 0.0)
        if not strict and reward >= 1.0:
            reward = 0.999
        cat = _norm_category(data.get("failure_category"), strict, "tests_failed")
        _write({
            "reward": round(reward, 6),
            "strict_pass": strict,
            "counters": {"checks_passed": len(names) - len(failed), "checks_total": len(names)},
            "failure_category": cat,
            "info": {
                "checks": names,
                "failed": failed,
                "check_notes": notes,
                "stdout_tail": tail[-3000:],
            },
        })
        return 0


def _find_plcsim_layout() -> tuple[str, str, str] | None:
    io_path = os.path.join(TESTS, "IO.st")
    if not os.path.isfile(io_path):
        return None
    scen_dir = None
    for candidate in (TESTS, os.path.join(TESTS, "scenarios")):
        if os.path.isfile(os.path.join(candidate, "index.json")):
            scen_dir = candidate
            break
    if scen_dir is None:
        return None
    cell_path = None
    for candidate in (
        os.path.join(TESTS, "monitors.py"),
        os.path.join(TESTS, "sim", "monitors.py"),
        os.path.join(TESTS, "cell.py"),
        os.path.join(TESTS, "sim", "cell.py"),
    ):
        if os.path.isfile(candidate):
            cell_path = candidate
            break
    if cell_path is None:
        return None
    return io_path, scen_dir, cell_path


def _why_scenario(res: dict) -> str:
    parts = []
    if res.get("cpu_stop"):
        parts.append(f"CPU STOP at {res['cpu_stop']['t']:.2f} s ({res['cpu_stop']['reason']})")
    parts += [f"{v['rule']} at {v['t']:.2f} s: {v['text']}" for v in res.get("violations", [])[:3]]
    parts += res.get("failures", [])[:3]
    parts += res.get("interface", [])
    return "; ".join(parts) or "failed"


def _run_plcsim_worker(args: tuple[str, str, str, str, str]) -> dict:
    exe, io_path, cell_path, scen_dir, name = args
    if PLCSIM_HOME not in sys.path:
        sys.path.insert(0, PLCSIM_HOME)
    cell_dir = os.path.dirname(cell_path)
    if cell_dir not in sys.path:
        sys.path.insert(0, cell_dir)
    from plcsim import engine
    from plcsim.iomap import IOMap

    sc = engine.load_scenario(os.path.join(scen_dir, name + ".json"))
    try:
        return engine.run(exe, IOMap.load(io_path), cell_path, sc, None)
    except Exception as exc:
        return {
            "scenario": name,
            "passed": False,
            "task_success": False,
            "safety_ok": True,
            "violations": [],
            "cpu_stop": {"t": 0, "reason": f"{type(exc).__name__}: {exc}"},
            "interface": [],
            "failures": [],
            "detail": {},
            "scans": 0,
            "sim_seconds": 0,
            "wall_seconds": 0,
            "stop": "error",
        }


def _run_plcsim(io_path: str, scen_dir: str, cell_path: str) -> int:
    t0 = time.monotonic()
    if PLCSIM_HOME not in sys.path:
        sys.path.insert(0, PLCSIM_HOME)
    from plcsim import build as B

    index = json.load(open(os.path.join(scen_dir, "index.json"), encoding="utf-8"))
    groups = list(dict.fromkeys(s["group"] for s in index))
    checks = ["test_outputs.py::test_build"] + [f"test_outputs.py::test_{g}" for g in groups]
    files = B.program_files(PROGRAM_DIR)
    info: dict = {"checks": checks, "failed": [], "messages": {}, "scenarios": {}}

    def finish(category: str) -> int:
        failed = info["failed"]
        passed = len(checks) - len(failed)
        strict = not failed
        info["grade_seconds"] = round(time.monotonic() - t0, 1)
        _write({
            "reward": round(passed / len(checks), 6),
            "strict_pass": strict,
            "counters": {
                "checks_passed": passed,
                "checks_total": len(checks),
                "scenarios_passed": sum(1 for r in info["scenarios"].values() if r["passed"]),
                "scenarios_total": len(index),
            },
            "failure_category": _norm_category(category, strict, "tests_failed"),
            "info": info,
        })
        return 0

    if not files:
        info["failed"] = list(checks)
        info["messages"]["test_outputs.py::test_build"] = f"no .st files in {PROGRAM_DIR}"
        return finish("no_answer_file")

    try:
        built = B.build(io_path, files)
    except B.BuildError as exc:
        info["failed"] = list(checks)
        info["messages"]["test_outputs.py::test_build"] = f"{exc.stage}: {exc.text[-1500:]}"
        return finish("build_failed")

    names = [s["name"] for s in index]
    timed_out = False
    workers = max(1, int(os.environ.get("PLC_WORKERS", "4")))
    ctx = mp.get_context("fork") if hasattr(os, "fork") else mp.get_context("spawn")
    with ctx.Pool(workers, maxtasksperchild=1) as pool:
        jobs = {n: pool.apply_async(_run_plcsim_worker, ((built.exe, io_path, cell_path, scen_dir, n),)) for n in names}
        for n, job in jobs.items():
            try:
                res = job.get(timeout=SCENARIO_WALL_S)
            except mp.TimeoutError:
                timed_out = True
                res = {
                    "scenario": n,
                    "passed": False,
                    "violations": [],
                    "failures": [f"grading time limit ({SCENARIO_WALL_S}s)"],
                    "interface": [],
                    "cpu_stop": None,
                }
            info["scenarios"][n] = {
                "passed": res["passed"],
                "why": "" if res["passed"] else _why_scenario(res),
                "sim_seconds": res.get("sim_seconds"),
                "wall_seconds": res.get("wall_seconds"),
                "detail": res.get("detail", {}),
            }
            if res.get("interface"):
                info["messages"]["test_outputs.py::test_build"] = "; ".join(res["interface"])

    if "test_outputs.py::test_build" in info["messages"]:
        info["failed"] = list(checks)
        return finish("build_failed")

    for g in groups:
        bad = [s["name"] for s in index if s["group"] == g and not info["scenarios"][s["name"]]["passed"]]
        if bad:
            name = f"test_outputs.py::test_{g}"
            info["failed"].append(name)
            info["messages"][name] = " | ".join(f"{n}: {info['scenarios'][n]['why']}" for n in bad)[:1500]

    return finish("budget_breach" if timed_out else "tests_failed")


def _run_pytest(suite: str) -> int:
    os.makedirs(os.path.dirname(JUNIT), exist_ok=True)
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", f"--junitxml={JUNIT}", suite, "-rA", "-q"],
            capture_output=True,
            text=True,
            cwd=TESTS,
            env=_plc_env(),
            timeout=GRADE_TIMEOUT_S,
        )
        tail = (proc.stdout + proc.stderr)[-6000:]
    except subprocess.TimeoutExpired:
        _write({
            "reward": 0.0,
            "strict_pass": False,
            "counters": {"checks_passed": 0, "checks_total": 0},
            "failure_category": "budget_breach",
            "info": {"checks": [], "failed": [], "error": f"pytest exceeded {GRADE_TIMEOUT_S}s"},
        })
        return 0

    try:
        cases = list(ET.parse(JUNIT).getroot().iter("testcase"))
    except (OSError, ET.ParseError):
        print(tail, file=sys.stderr)
        return 1

    names, failed, messages = [], [], {}
    for c in cases:
        name = f"test_outputs.py::{c.get('name')}"
        names.append(name)
        bad = [e for e in c if e.tag in ("failure", "error", "skipped")]
        if bad:
            failed.append(name)
            messages[name] = (bad[0].get("message") or bad[0].text or "")[-600:]
    total, passed = len(names), len(names) - len(failed)
    strict = total > 0 and not failed
    missing_st = not _st_files(PROGRAM_DIR)
    _write({
        "reward": round(passed / total, 6) if total else 0.0,
        "strict_pass": strict,
        "counters": {"checks_passed": passed, "checks_total": total},
        "failure_category": None if strict else ("no_answer_file" if missing_st else "tests_failed"),
        "info": {"failed": failed, "checks": names, "messages": messages, "stdout_tail": tail[-3000:]},
    })
    return 0


def main() -> int:
    grade_py = os.path.join(TESTS, "grade.py")
    if os.path.isfile(grade_py):
        return _run_grade_py(grade_py)
    layout = _find_plcsim_layout()
    if layout is not None:
        return _run_plcsim(*layout)
    return _run_pytest(os.path.join(TESTS, "test_outputs.py"))


if __name__ == "__main__":
    raise SystemExit(main())
