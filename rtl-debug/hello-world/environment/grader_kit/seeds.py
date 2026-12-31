"""Run every hidden bench over a fixed range of stimulus seeds, on the RTL and on the synthesized netlist, for the seed
log in references/steps.md.

    python3 seeds.py <root> [first] [last]        (defaults 0 and 199)

<root> is laid out as the grader sees it: <root>/tests holds report.py's rtl.json and the benches, and the design
files sit at the paths rtl.json's "dut" names under <root>. For each bench it builds three simulations once, as
report.py does: the RTL on Icarus Verilog, the RTL on Verilator, and the generic gate netlist Yosys builds from the RTL
at the bench's parameters, on Verilator. Then for each stimulus seed s it runs all three with +seed=s, the Verilator
ones at power-up seed 1 + s % 16. Unlike the grader, the seeds are fixed, so the same command gives the same table.

Prints one line per failing run and a summary per bench and check, with the slowest run's time. Exits 1 if any run
failed a check, hung or crashed.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time

ROOT = sys.argv[1]
FIRST = int(sys.argv[2]) if len(sys.argv) > 2 else 0
LAST = int(sys.argv[3]) if len(sys.argv) > 3 else 199
TESTS = os.path.join(ROOT, "tests")
SPEC = json.load(open(os.path.join(TESTS, "rtl.json")))
DUT = [os.path.join(ROOT, p.lstrip("/")) for p in SPEC["dut"]]
RUN_S = 300
BUILD_S = 300
YOSYS = os.environ.get("RTL_YOSYS", "/OpenROAD-flow-scripts/tools/install/yosys/bin/yosys")


def must(r, what):
    if r.returncode:
        sys.exit(f"{what}: {(r.stdout + r.stderr)[-1500:]}")


def verilate(files, top, params, obj):
    must(subprocess.run(["verilator", "--binary", "--timing", "-j", "2", "-Wno-fatal", "-Wno-lint", "-Wno-style",
                         "--timescale", "1ns/1ps", "--x-initial", "unique", "--x-assign", "unique", "--top-module", top,
                         "-Mdir", obj, "-o", "vsim"] + [f"-G{k}={v}" for k, v in params.items()] + files,
                        capture_output=True, text=True, timeout=BUILD_S), f"{top} does not build in Verilator")
    return os.path.join(obj, "vsim")


def netlist(params, out):
    """The generic gate netlist at these parameters, as report.py's synthesize() and with_parameters() make it."""
    chparam = " ".join(f"-chparam {k} {json.dumps(v) if isinstance(v, str) else v}" for k, v in params.items())
    script = os.path.join(out, "synth.ys")
    with open(script, "w") as f:
        f.write("\n".join([*[f"read_verilog -sv {p}" for p in DUT],
                           f"hierarchy -check -top {SPEC['module']} {chparam}",
                           f"synth -top {SPEC['module']} -flatten -noabc",
                           f"write_verilog -noattr {out}/generic.v", ""]))
    must(subprocess.run([YOSYS, "-q", script], capture_output=True, text=True, timeout=BUILD_S), "synthesis failed")
    text = open(os.path.join(out, "generic.v")).read()
    decl = "".join(f"  parameter {k} = {json.dumps(v) if isinstance(v, str) else v};\n" for k, v in params.items())
    text = re.sub(rf"(\bmodule\s+{re.escape(SPEC['module'])}\s*\([^;]*\);[ \t]*\n)", lambda m: m.group(1) + decl, text, count=1)
    path = os.path.join(out, "generic_p.v")
    open(path, "w").write(text)
    return path


def build(b):
    """[(label, argv-maker)] for the three simulations of this bench."""
    tb = [os.path.join(TESTS, f) for f in b["files"]]
    params = {**b["params"], **b["tb_params"]}
    top = b["top"]
    obj = tempfile.mkdtemp(prefix="seeds-")
    vvp = os.path.join(obj, "sim.vvp")
    must(subprocess.run(["iverilog", "-g2012", "-o", vvp, "-s", top] + [f"-P{top}.{k}={v}" for k, v in params.items()]
                        + DUT + tb, capture_output=True, text=True, timeout=BUILD_S), f"{top} does not compile on Icarus")
    rtl = verilate(DUT + tb, top, params, os.path.join(obj, "rtl"))
    net_dir = os.path.join(obj, "net")
    os.makedirs(net_dir)
    net = verilate([netlist(b["params"], net_dir)] + tb, top, params, os.path.join(net_dir, "obj"))
    pu = lambda s: [f"+verilator+seed+{1 + s % 16}", "+verilator+rand+reset+2"]
    return [("Icarus RTL", lambda s: ["vvp", "-n", vvp]),
            ("Verilator RTL", lambda s: [rtl] + pu(s)),
            ("Verilator netlist", lambda s: [net] + pu(s))]


def run(argv, seed, checks):
    nonce = f"s{seed}"
    t0 = time.monotonic()
    try:
        r = subprocess.run(argv + [f"+nonce={nonce}", f"+seed={seed}"], capture_output=True, text=True, timeout=RUN_S)
    except subprocess.TimeoutExpired:
        return {n: "hung" for n in checks}, RUN_S
    took = time.monotonic() - t0
    lines = [" ".join(line.replace("\0", " ").split()) for line in r.stdout.splitlines()]
    if f"DONE {nonce}" not in lines:
        return {n: "did not finish" for n in checks}, took
    got = {n: "never reported" for n in checks}
    for line in lines[:lines.index(f"DONE {nonce}")]:
        m = re.match(rf"CHECK {nonce} (\S+) (PASS|FAIL) ?(.*)$", line)
        if m and m.group(1) in got and got[m.group(1)] in ("never reported", None):
            got[m.group(1)] = None if m.group(2) == "PASS" else (m.group(3) or "FAIL")
    return got, took


bad = 0
for i, b in enumerate(SPEC["benches"]):
    sims = build(b)
    where = f"bench {i} {b['top']} {json.dumps({**b['params'], **b['tb_params']})}"
    for label, make in sims:
        fails = {n: 0 for n in b["checks"]}
        slowest = 0.0
        for s in range(FIRST, LAST + 1):
            got, took = run(make(s), s, b["checks"])
            slowest = max(slowest, took)
            for n, why in got.items():
                if why:
                    fails[n] += 1
                    bad += 1
                    print(f"FAIL {where} {label} seed {s}: {n}: {why}")
        runs = LAST - FIRST + 1
        print(f"{where} {label}: seeds {FIRST}..{LAST}, {runs} runs, slowest run {slowest:.1f} s, "
              + ", ".join(f"{n} {runs - fails[n]}/{runs}" for n in b["checks"]))
sys.exit(1 if bad else 0)
