#!/usr/bin/env python3
"""Grade a sample's answers with its brief's own grader, as DOP's Verify does.

    tools/grade.py <brief>/<sample> [--sock /tmp/dop-bench/<board>.sock] [--only gold]

Needs Docker, and for a hardware sample the board's bench socket (Hashlist Lab's bench PC has
it; authors use Verify in DOP instead). The correct answer must score 1.0 and each mistake less.
"""

import argparse
import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("sample")
    ap.add_argument("--sock")
    ap.add_argument("--only", nargs="*", default=["gold", "naive_a", "naive_b"])
    a = ap.parse_args()
    sample = (ROOT / a.sample).resolve()
    tag = "dop-sample-" + "-".join(sample.parts[-2:])
    subprocess.run(["docker", "build", "-q", "-t", tag, "-f", str(sample.parent / "grader.Dockerfile"),
                    str(sample)], check=True, stdout=subprocess.DEVNULL)
    ok = True
    for ref in a.only:
        if not (sample / "references" / f"{ref}.py").exists():
            continue
        with tempfile.TemporaryDirectory(dir="/tmp") as out:
            sock = ["-v", f"{a.sock}:/run/bench.sock"] if a.sock else []
            r = subprocess.run(["docker", "run", "--rm", "--network", "none", *sock, "-v", f"{out}:/out",
                                "-v", f"{sample}/references:/refs:ro", tag, "sh", "-c",
                                f"python3 /refs/{ref}.py && python3 /tests/report.py"], capture_output=True, text=True)
            res = pathlib.Path(out, "reward.json")
            if not res.exists():
                print(f"{ref}: NOT GRADED\n{(r.stdout + r.stderr)[-3000:]}")
                ok = False
                continue
            d = json.loads(res.read_text())
        print(f"{a.sample} {ref}: {d['reward']:.2f}")
        for name, said in d["info"]["messages"].items():
            print(f"    {name.split('::')[-1]}: {said[:400]}")
        ok &= (d["reward"] == 1) == (ref == "gold")
    print("SOUND" if ok else "NOT SOUND")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
