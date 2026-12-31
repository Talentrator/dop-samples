"""Grade the RTL the agent saved against the withheld testbenches, then check that synthesis builds the same
design, and write /out/reward.json.

This is the RTL template's grader (apps/web/src/app/lib/rtl/report.py) with the synthesis gates of the RTL area,
timing and power brief and no PPA measurement. Everything about the benches is as there: /tests/rtl.json names the
design files, the top module and each bench; each bench is compiled with the design by Icarus Verilog and by
Verilator, run once on Icarus and on Verilator at SEEDS power-up states, every run with a fresh +nonce and +seed; a
check passes when every run of every bench naming it printed `CHECK <nonce> <name> PASS` before `DONE <nonce>`.

On top of that:

- lint also refuses what makes synthesis read a different design from the simulators: a synthesis directive in a
  comment (translate_off/on, full_case, parallel_case, any synopsys or pragma comment), an attribute `(* ... *)`,
  and an instance of a sky130 cell. The comment rule runs on the source as written, before comments are dropped.
- `synthesizes`: Yosys builds generic gates from the design at each bench's parameters (synth -flatten -noabc).
- `no_latch`: synthesis inferred no latch.
- `netlist_sim`: what synthesis built is simulated too. At each bench's parameters the generic gate netlist runs
  that bench on Verilator at NET_SEEDS power-up states; every check the RTL passed must pass on it. A design that
  simulates one way and synthesizes another fails here. Benches see only the design's ports.

`lint`, `elaborates`, `synthesizes`, `no_latch`, `netlist_sim` and rtl.json's `must` are must checks: one failing
scores 0, and they pay nothing. The reward is the share of the other checks that pass.

For a debug task `must` holds what the starter already does right and must not lose, the check for the reproduction
the solver is given, and every throughput or latency promise of the text; the paying checks are the same root cause
seen in other situations the text already covers, each one failing on the starter. rtl.json must name at least one
`must` check and at least MIN_PAYING other checks, or the grader stops with an error.

Time: a run that hangs or crashes ends that bench's remaining runs at once (its checks fail), and the whole grade
stops at BUDGET_S seconds: whatever has not run by then fails, and the reward is still written. The task's
verifier timeout must leave room above BUDGET_S.

The root of every path is argv[1] when given, so the grader runs outside its image too.
"""
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
import time

START = time.monotonic()
ROOT = sys.argv[1] if len(sys.argv) > 1 else "/"
TESTS = os.path.join(ROOT, "tests")
SPEC = json.load(open(os.path.join(TESTS, "rtl.json")))
DUT = [os.path.join(ROOT, p.lstrip("/")) for p in SPEC["dut"]]
OUT = os.path.join(ROOT, "out", "reward.json")
RUN_S = 300
SEEDS = 16
NET_SEEDS = 4
BUDGET_S = int(os.environ.get("RTL_BUDGET_S", "780"))
SYNTH_S = 300
MIN_PAYING = 3
MUST = SPEC.get("must", [])
GATES = ["lint", "elaborates", "synthesizes", "no_latch", "netlist_sim"]
YOSYS = os.environ.get("RTL_YOSYS", "/OpenROAD-flow-scripts/tools/install/yosys/bin/yosys")
LATCH = ("$_DLATCH", "$_SR_")

TASKS_OK = {"$signed", "$unsigned", "$clog2"}
DIRECTIVES_OK = {"timescale", "default_nettype"}
# the two places `#(` is a parameter list, not a delay: a module's header, and named overrides on an instance
PARAM_LISTS = r"\bmodule\s+[A-Za-z_]\w*\s*#\s*\(|#\s*\(\s*\."
EDGES = r"\(\s*(posedge|negedge)\s+[A-Za-z_]\w*(\s*(or|,)\s*(posedge|negedge)\s+[A-Za-z_]\w*)*\s*\)"
BANNED = [
    (r"\binitial\b", "an initial block"),
    (r"\b(force|release|deassign)\b", "force or release"),
    (r"\b(defparam|bind)\b", "a defparam or bind"),
    (r"\b(import|export)\b", "an import or export, DPI or a package"),
    (r"\b(wait|fork|forever|while|event)\b|->", "a wait, fork, unbounded loop or event"),
    (r"\\", "an escaped identifier"),
    (r"[\w$\]]\s*\.\s*[A-Za-z_$]", "a hierarchical name"),
    (r"\bprimitive\b", "a user-defined primitive"),
    # what synthesis would read differently from the simulators, or a cell placed by hand
    (r"\(\*(?!\s*\))", "an attribute (* ... *)"),
    (r"\bsky130_\w+", "a sky130 cell instance"),
]
# a comment synthesis reads as a directive: Yosys honours translate_off/on and full_case/parallel_case in comments
DIRECTIVE_COMMENT = re.compile(r"translate_o(?:n|ff)|full_case|parallel_case|\bsynopsys\b|\bpragma\b"
                               r"|\bsynthesis\s+(?:translate|keep|dont_touch|preserve|syn_)", re.I)


def left():
    """Seconds of the grading budget still unspent."""
    return BUDGET_S - (time.monotonic() - START)


OUT_OF_TIME = f"not run: grading stopped at its {BUDGET_S} s budget"


def code(path):
    """The source without its comments, strings blanked."""
    text = open(path, errors="replace").read()
    return re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"', " ", text, flags=re.S)


def comments(path):
    text = re.sub(r'"(?:\\.|[^"\\])*"', " ", open(path, errors="replace").read())
    return re.findall(r"//[^\n]*|/\*.*?\*/", text, flags=re.S)


def lint():
    found = []
    for path in DUT:
        src, name = code(path), os.path.basename(path)
        found += [f"{name} has a synthesis directive in a comment: {c.strip()[:80]!r}"
                  for c in comments(path) if DIRECTIVE_COMMENT.search(c)]
        found += [f"{name} uses `{d}" for d in sorted(set(re.findall(r"`\s*(\w*)", src)) - DIRECTIVES_OK)]
        found += [f"{name} calls {t}" for t in sorted(set(re.findall(r"\$[\w$]*", src)) - TASKS_OK)]
        found += [f"{name} has {why}" for pat, why in BANNED if re.search(pat, src)]
        if "#" in re.sub(PARAM_LISTS, " ", src):
            found.append(f"{name} has a delay")
        found += [f"{name} has @{' '.join(ev.split())}, not @* or a list of posedge and negedge" for ev in re.findall(r"@\s*(\([^)]*\)|\*|[A-Za-z_]\w*)", src)
                  if re.sub(r"\s", "", ev) not in ("*", "(*)") and not re.fullmatch(EDGES, ev)]
        found += [f"{name} has an event control that does not open an always block" for opener in re.findall(r"(\balways(?:_ff|_comb|_latch)?\s*)?@", src) if not opener]
        decl = re.sub(r"\b(?:localparam|parameter)\b[^;)]*|\bfor\s*\([^;]*;", " ", src)
        if re.search(r"\b(reg|logic|bit|integer|int|byte|shortint|longint|time|real|realtime|var)\b(?:[^;=\[{]|\[[^\]]*\])*=", decl):
            found.append(f"{name} has a register given its power-up value where it is declared")
        found += [f"{name} clocks on both edges of {sig}" for ev in re.findall(r"@\s*(\([^)]*\))", src)
                  for e in [re.findall(r"edge\s+(\w+)", ev)] for sig in set(e) if e.count(sig) > 1]
    return found


def compile_(out, files, top, params):
    argv = ["iverilog", "-g2012", "-o", out, "-s", top] + [f"-P{top}.{k}={v}" for k, v in params.items()]
    limit = min(SYNTH_S, left())
    if limit <= 0:
        return False, OUT_OF_TIME
    try:
        r = subprocess.run(argv + files, capture_output=True, text=True, timeout=limit)
    except subprocess.TimeoutExpired:
        return False, f"Icarus did not finish compiling in {SYNTH_S} s" if limit == SYNTH_S else OUT_OF_TIME
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def run(argv):
    """({check: (passed, why)} for the checks one run printed, why it has none, whether it hung or crashed)."""
    nonce, seed = secrets.token_hex(8), secrets.randbelow(2**31)
    limit = min(RUN_S, left())
    if limit <= 0:
        return {}, OUT_OF_TIME, True
    try:
        r = subprocess.run(argv + [f"+nonce={nonce}", f"+seed={seed}"], capture_output=True, text=True, timeout=limit)
    except subprocess.TimeoutExpired:
        return {}, (f"+seed={seed} ran past {RUN_S} s" if limit == RUN_S else f"+seed={seed}: {OUT_OF_TIME}"), True
    if r.returncode < 0:
        return {}, f"+seed={seed}: killed by signal {-r.returncode}", True
    # a string in a wide reg prints padded with spaces or NULs, depending on the format and Icarus's version
    lines = [" ".join(line.replace("\0", " ").split()) for line in r.stdout.splitlines()]
    if f"DONE {nonce}" not in lines:
        return {}, f"+seed={seed}: the bench did not finish: it hung, or something ended it first", False
    got = {}
    for line in lines[:lines.index(f"DONE {nonce}")]:
        m = re.match(rf"CHECK {nonce} (\S+) (PASS|FAIL) ?(.*)$", line)
        if m and got.get(m.group(1), (True,))[0]:
            got[m.group(1)] = (m.group(2) == "PASS", f"+seed={seed}: {m.group(3).strip()}")
    return got, None, False


def verilate(b, obj, dut, params):
    files = dut + [os.path.join(TESTS, f) for f in b["files"]]
    r = subprocess.run(["verilator", "--binary", "--timing", "-j", "2", "-Wno-fatal", "-Wno-lint", "-Wno-style",
                        "--timescale", "1ns/1ps", "--x-initial", "unique", "--x-assign", "unique", "--top-module", b["top"], "-Mdir", obj, "-o", "vsim"]
                       + [f"-G{k}={v}" for k, v in params.items()] + files, capture_output=True, text=True,
                       timeout=max(1, left()))
    return r.returncode == 0, f"exit {r.returncode}: {(r.stdout + r.stderr)[-1500:]}"


def bench(b, work, dut=None, icarus=True, seeds=SEEDS):
    """{check: (passed, why)} for each check this bench names, over every run of it. A run that hangs or crashes
    fails every check not yet failed and ends the bench: the remaining runs would only spend the budget."""
    dut = dut or DUT
    files, params, top = dut + [os.path.join(TESTS, f) for f in b["files"]], {**b["params"], **b["tb_params"]}, b["top"]
    if left() <= 0:
        return {n: (False, OUT_OF_TIME) for n in b["checks"]}
    obj = tempfile.mkdtemp(dir=work)
    runs = []
    if icarus:
        ok, said = compile_(os.path.join(obj, "sim.vvp"), files, top, params)
        if not ok:
            return {n: (False, f"does not compile with {top}: {said[-1500:]}") for n in b["checks"]}
        runs.append(("Icarus", ["vvp", "-n", os.path.join(obj, "sim.vvp")]))
    try:
        ok, said = verilate(b, obj, dut, params)
    except subprocess.TimeoutExpired:
        return {n: (False, OUT_OF_TIME) for n in b["checks"]}
    if not ok:
        return {n: (False, f"does not build in Verilator with {top} ({said})") for n in b["checks"]}
    runs += [(f"Verilator power-up seed {s}", [os.path.join(obj, "vsim"), f"+verilator+seed+{s}", "+verilator+rand+reset+2"])
             for s in range(1, seeds + 1)]
    got = {n: (True, "") for n in b["checks"]}
    for label, argv in runs:
        printed, broke, stop = run(argv)
        for n in b["checks"]:
            passed, why = printed.get(n, (False, broke or "never reported"))
            if not passed and got[n][0]:
                got[n] = (False, f"{label}, {why}")
        if stop:
            for n in b["checks"]:
                if got[n][0]:
                    got[n] = (False, f"{label}, {broke}; the bench's remaining runs were skipped")
            break
    return got


def synthesize(params, out):
    """Yosys generic synthesis at these parameters into out/generic.v. Returns (latch bits, error)."""
    chparam = " ".join(f"-chparam {k} {json.dumps(v) if isinstance(v, str) else v}" for k, v in params.items())
    script = os.path.join(out, "synth.ys")
    with open(script, "w") as f:
        f.write("\n".join([
            *[f"read_verilog -sv {p}" for p in DUT],
            f"hierarchy -check -top {SPEC['module']} {chparam}",
            f"synth -top {SPEC['module']} -flatten -noabc",
            f"tee -q -o {out}/generic_stat.json stat -json",
            f"write_verilog -noattr {out}/generic.v",
            "",
        ]))
    log = os.path.join(out, "synth.log")
    limit = min(SYNTH_S, left())
    if limit <= 0:
        return None, OUT_OF_TIME
    try:
        r = subprocess.run([YOSYS, "-q", "-l", log, script], capture_output=True, text=True, timeout=limit)
    except subprocess.TimeoutExpired:
        return None, f"synthesis ran past {SYNTH_S} s" if limit == SYNTH_S else OUT_OF_TIME
    if r.returncode:
        said = (r.stdout + r.stderr).strip() or open(log, errors="replace").read()
        return None, f"synthesis failed: {said[-1500:]}"
    types = json.load(open(f"{out}/generic_stat.json"))["design"].get("num_cells_by_type", {})
    return sum(n for t, n in types.items() if t.startswith(LATCH)), None


def with_parameters(netlist, top, params, out):
    """The generic netlist with the bench's parameters declared in it, so a bench that passes them still binds.
    Synthesis already fixed their values; these declarations are only names."""
    text = open(netlist).read()
    decl = "".join(f"  parameter {k} = {json.dumps(v) if isinstance(v, str) else v};\n" for k, v in params.items())
    text = re.sub(rf"(\bmodule\s+{re.escape(top)}\s*\([^;]*\);[ \t]*\n)", lambda m: m.group(1) + decl, text, count=1)
    open(out, "w").write(text)
    return out


def write(out):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=2)
    print(json.dumps(out))


names = list(dict.fromkeys(n for b in SPEC["benches"] for n in b["checks"]))
paying = [n for n in names if n not in MUST]
if not MUST or len(paying) < MIN_PAYING:
    raise SystemExit(f"rtl.json: `must` needs at least one check and at least {MIN_PAYING} other checks must pay; "
                     f"must = {MUST}, paying = {paying}")
unknown = [n for n in MUST if n not in names]
if unknown:
    raise SystemExit(f"rtl.json: `must` names checks no bench prints: {unknown}")

out = {"reward": 0.0, "strict_pass": False, "failure_category": "build_failed", "counters": {}, "info": {}}
checks, missed = {}, {}
work = tempfile.mkdtemp(prefix="rtl-")
missing = [p for p in DUT if not os.path.isfile(p)]
problems = lint() if not missing else [f"{p} is missing" for p in missing]
checks["lint"] = not problems
if problems:
    missed["lint"] = "; ".join(problems)
checks["elaborates"] = not missing
if missing:
    missed["elaborates"] = "not run: a design file is missing"
param_sets = list({json.dumps(b["params"], sort_keys=True): b["params"] for b in SPEC["benches"]}.values())
for params in ([] if missing else param_sets):
    ok, said = compile_(os.path.join(work, "dut.vvp"), DUT, SPEC["module"], params)
    if not ok and checks["elaborates"]:
        checks["elaborates"], missed["elaborates"] = False, f"at {json.dumps(params)}: {said[-1500:]}"

for n in names + GATES[2:]:
    checks[n] = True
if checks["lint"] and checks["elaborates"]:
    for b in SPEC["benches"]:
        got = bench(b, work)
        where = f"{b['top']} {json.dumps({**b['params'], **b['tb_params']})}"
        for n in b["checks"]:
            passed, why = got[n]
            if not passed and checks[n]:
                checks[n], missed[n] = False, f"{where}: {why}"
    # synthesis at every parameter set a bench uses, then the netlist on every bench
    nets = {}
    for params in param_sets:
        key = json.dumps(params, sort_keys=True)
        d = tempfile.mkdtemp(dir=work)
        latches, err = synthesize(params, d)
        if err:
            checks["synthesizes"], missed["synthesizes"] = False, f"at {key}: {err}"
            break
        if latches:
            checks["no_latch"], missed["no_latch"] = False, f"at {key}: synthesis inferred {latches} latch bit(s)"
            break
        nets[key] = with_parameters(os.path.join(d, "generic.v"), SPEC["module"], params, os.path.join(d, "generic_p.v"))
    if not checks["synthesizes"]:
        late = missed["synthesizes"].endswith(OUT_OF_TIME)
        checks["no_latch"], missed["no_latch"] = False, OUT_OF_TIME if late else "not run: the design does not synthesize"
    if not (checks["synthesizes"] and checks["no_latch"]):
        late = missed.get("synthesizes", "").endswith(OUT_OF_TIME)
        checks["netlist_sim"], missed["netlist_sim"] = False, OUT_OF_TIME if late else "not run: synthesis failed or inferred a latch"
    else:
        for b in SPEC["benches"]:
            if not any(checks[n] for n in b["checks"]):
                continue    # every check of this bench already failed on the RTL: nothing to compare
            key = json.dumps(b["params"], sort_keys=True)
            got = bench(b, work, dut=[nets[key]], icarus=False, seeds=NET_SEEDS)
            bad = [n for n in b["checks"] if checks[n] and not got[n][0]]
            if bad:
                checks["netlist_sim"] = False
                missed["netlist_sim"] = (f"{b['top']} {json.dumps({**b['params'], **b['tb_params']})}: {bad[0]} passes on "
                                         f"the RTL but not on the synthesized netlist: {got[bad[0]][1]}")
                break
    failed = sorted(k for k, v in checks.items() if not v)
    must = GATES + MUST
    if not all(checks[n] for n in must):
        reward = 0
    else:
        reward = sum(checks[n] for n in paying) / len(paying)
    out.update(reward=round(reward, 3), strict_pass=not failed,
               failure_category=None if not failed else "tests_failed")
else:
    for n in names + GATES[2:]:
        checks[n], missed[n] = False, "not run: the RTL failed lint or does not elaborate"
    failed = sorted(k for k, v in checks.items() if not v)

out["counters"] = {"checks_passed": sum(checks.values()), "checks": len(checks)}
out["info"] = {"checks": sorted(checks), "failed": failed, "missed": {k: missed[k] for k in failed},
               "must": [*GATES, *MUST], "seconds": round(time.monotonic() - START, 1)}
write(out)
