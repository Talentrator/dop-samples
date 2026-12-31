"""Grade the hand-in /app/pdmrx/constraints/pdmrx_top.sdc and write /out/reward.json.

The grader (sdcgrade.py) loads the SDC with sdcg.tcl into OpenSTA on its own copy of the netlist and library and
on each hidden probe netlist, measures what the constraints do, and scores every check in plan.json on its own:
complete, accurate, safe (probe netlists and the whole-design check that every path the reference times stays
timed) and not over-constrained. A hand-in that does not load cleanly scores 0. See sdcgrade.py for each check.
A grader that cannot run writes no reward file and exits non-zero.
"""
import json
import os
import subprocess
import sys

SDC = "/app/pdmrx/constraints/pdmrx_top.sdc"
os.makedirs("/out", exist_ok=True)
if not os.path.isfile(SDC):
    json.dump({"reward": 0.0, "strict_pass": False, "failure_category": "no_submission", "counters": {},
               "info": {"checks": [], "failed": [], "missing": SDC}}, open("/out/reward.json", "w"))
    sys.exit(0)
r = subprocess.run([sys.executable, "/tests/sdcgrade.py", "/tests/plan.json", SDC, "--out", "/out/reward.json"])
sys.exit(r.returncode)
