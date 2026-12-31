"""Run the checks in FreeCAD and write /out/reward.json: the share of the five checks that pass."""
import json
import os
import subprocess

CHECKS = ["one_solid", "length", "slides_on_the_shaft", "wall", "clear_of_the_housing"]
OUT = "/tmp/checks.json"


def write(done, category, why=""):
    failed = [c for c in CHECKS if not done.get(c, [False])[0]]
    result = {
        "reward": round((len(CHECKS) - len(failed)) / len(CHECKS), 4),
        "strict_pass": not failed,
        "failure_category": category if failed else None,
        "counters": {"checks_passed": len(CHECKS) - len(failed), "checks_total": len(CHECKS)},
        "info": {"checks": CHECKS, "failed": failed, "messages": {c: done.get(c, [False, why or "not measured"])[1] for c in CHECKS}},
    }
    os.makedirs("/out", exist_ok=True)
    with open("/out/reward.json", "w") as f:
        json.dump(result, f, indent=2)
    print(json.dumps(result))


if not os.path.isfile("/app/part.FCStd"):
    write({}, "no_answer_file", "there is no /app/part.FCStd")
else:
    if os.path.exists(OUT):
        os.remove(OUT)
    try:
        r = subprocess.run(["freecadcmd", "/tests/grade.py"], capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL)
        log = (r.stdout + r.stderr)[-600:]
    except subprocess.TimeoutExpired:
        log = "the checks took more than 600 s"
    done = json.load(open(OUT)) if os.path.exists(OUT) else {}
    write(done, "wrong_answer" if done else "build_failed", log)
