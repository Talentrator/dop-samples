"""verifier/report.py for a timing-constraints task: grade the hand-in SDC and write /out/reward.json.

Set SDC to the path your prompt names. The grader box copies only that file from the engineer's box.
"""
import json
import os
import subprocess
import sys

SDC = "/app/<block>/constraints/<top>.sdc"      # the hand-in, as your prompt names it
os.makedirs("/out", exist_ok=True)
if not os.path.isfile(SDC):
    # no hand-in: score 0, do not crash
    json.dump({"reward": 0.0, "strict_pass": False, "failure_category": "no_submission", "counters": {},
               "info": {"checks": [], "failed": [], "missing": SDC}}, open("/out/reward.json", "w"))
    sys.exit(0)
r = subprocess.run([sys.executable, "/tests/sdcgrade.py", "/tests/plan.json", SDC, "--out", "/out/reward.json"])
sys.exit(r.returncode)
