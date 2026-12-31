"""Grade every SDC in a folder with sdcgrade and print/write a table: score, strict pass, failed checks.

usage: refcheck.py <plan.json> <sdc dir> <out.csv> [parallel]
"""
import concurrent.futures as cf
import csv
import glob
import json
import os
import subprocess
import sys

plan, sdir, out = sys.argv[1:4]
par = int(sys.argv[4]) if len(sys.argv) > 4 else 3
here = os.path.dirname(os.path.abspath(__file__))
grader = os.path.join(here, "sdcgrade.py")
files = sorted(glob.glob(os.path.join(sdir, "*.sdc")))


def one(f):
    res = f + ".reward.json"
    r = subprocess.run([sys.executable, grader, plan, f, "--out", res, "--jobs", "4"], capture_output=True, text=True)
    if r.returncode or not os.path.exists(res):
        return f, None, r.stdout[-500:] + r.stderr[-1500:]
    return f, json.load(open(res)), ""


rows = []
with cf.ThreadPoolExecutor(par) as ex:
    for f, d, err in ex.map(one, files):
        name = os.path.basename(f)[:-4]
        if d is None:
            rows.append([name, "ERROR", "", err.replace("\n", " ")[:300]])
            continue
        rows.append([name, f"{d['reward']:.3f}", d["strict_pass"], " ".join(d["info"]["failed"])])
with open(out, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["reference", "score", "strict_pass", "failed_checks"])
    w.writerows(rows)
for r in rows:
    print(f"{r[0]:32s} {r[1]:>6s} {str(r[2]):5s} {r[3]}")
