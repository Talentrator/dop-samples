"""Measure a Verilog design's area and timing after synthesis to sky130hd.

One file, run the same way by the model's `make ppa` and by the grader, so the numbers the model sees are the
numbers it is graded on.

    python3 ppa_flow.py <ppa.json> <out dir> <design.v> [<design.v> ...]

ppa.json (the task's, beside its locked SDC):
    {"top": "fir", "params": {"TAPS": 8}, "sdc": "constraint.sdc", "abc_delay_ps": 4000, ...}
`sdc` is relative to ppa.json's folder. Other keys (the grader's checks) are ignored here.

Optional power: with "power": {"tb": "tb_power.v", "top": "tb_power", "scope": "tb_power/dut", "seed": 1} the
mapped netlist runs that testbench on Icarus with the sky130hd cell models (functional, unit delay), its parameter
SEED set to `seed`; the testbench dumps the design's switching to power.vcd in the working folder and prints
POWER_DONE; OpenSTA reads that activity and reports power. The testbench instantiates the top with no parameter
override (the netlist is synthesized at `params`) and sees only its ports. The task's copy of ppa.json and the
grader's name the same testbench with different fixed seeds, so the workload the grader measures has the same
statistics as the one `make ppa` shows but other values.

Writes <out>/ppa.json, either
    {"area_um2", "cells", "flops", "latches", "wns_ns", "tns_ns"}   or   {"error": "..."}
with "timing_error" in place of wns_ns and tns_ns when the design cannot be timed under the SDC.
(plus power_uw, power_internal_uw, power_switching_uw, power_leakage_uw when power is asked for, or
"power_error") and keeps <out>/generic.v (generic gates written as plain Verilog, for simulating what synthesis built),
<out>/mapped.v (the sky130hd netlist) and <out>/synth.log, sta.log.

The grader sets DEADLINE (a time.monotonic() value) so that no step runs past its grading budget; `make ppa` leaves
it unset and each step has only its own limit.
"""
import json
import os
import subprocess
import sys
import time

ORFS = "/OpenROAD-flow-scripts"
YOSYS = os.environ.get("PPA_YOSYS", f"{ORFS}/tools/install/yosys/bin/yosys")
OPENROAD = os.environ.get("PPA_OPENROAD", f"{ORFS}/tools/install/OpenROAD/bin/openroad")
LIB = os.environ.get("PPA_LIB", f"{ORFS}/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib")
LEF_DIR = f"{ORFS}/flow/platforms/sky130hd/lef"     # openroad links a netlist only once a technology is read
CELL_MODELS = ["/opt/sky130hd/verilog/primitives.v", "/opt/sky130hd/verilog/sky130_fd_sc_hd.v"]
POWER_SIM_S = 300
# the cells the SDC kit's synth.sh keeps out of a mapping: low-power, probe, clock and delay cells
DONT_USE = "-dont_use *lpflow* -dont_use *probe* -dont_use sky130_fd_sc_hd__clk* -dont_use sky130_fd_sc_hd__dly*"
SYNTH_S = 300
# Yosys's default ABC script for a liberty mapping, without &fraig and scorr: on an 8-multiplier block they took
# 200 of 207 s and changed area by under 1 %; without them the block maps in about 2 s
ABC_SCRIPT = "+strash;dc2;dretime;strash;&get,-n;&dch,-f;&nf,{D};&put"
STA_S = 300
DEADLINE = None
OUT_OF_TIME = "not run: grading stopped at its time budget"
FLOP = ("$_DFF", "$_SDFF", "$_ALDFF", "$_DFFSR")
LATCH = ("$_DLATCH", "$_SR_")


def limit(cap):
    """Seconds a step may take: its own cap, or less when the grader's DEADLINE comes first."""
    return cap if DEADLINE is None else min(cap, DEADLINE - time.monotonic())


def timed_out(cap, what):
    """Why a step that hit its limit stopped."""
    return f"{what} ran past {cap} s" if DEADLINE is None or DEADLINE - time.monotonic() > 1 else OUT_OF_TIME


def synthesize(files, top, params, out, delay_ps, generic_only=False):
    """Yosys: generic synthesis (kept as generic.v), then, unless generic_only, mapping to sky130hd (mapped.v).
    Returns (stats, error); generic_only stats have no area or cells."""
    chparam = " ".join(f"-chparam {k} {json.dumps(v) if isinstance(v, str) else v}" for k, v in params.items())
    script = os.path.join(out, "synth.ys")
    with open(script, "w") as f:
        f.write("\n".join([
            *[f"read_verilog -sv {p}" for p in files],
            f"hierarchy -check -top {top} {chparam}",
            f"synth -top {top} -flatten -noabc",          # generic gates without ABC: the mapping below optimizes
            f"tee -q -o {out}/generic_stat.json stat -json",
            f"write_verilog -noattr {out}/generic.v",
            *([] if generic_only else [
            f"dfflibmap -dont_use *lpflow* -liberty {LIB}",
            f"abc -script {ABC_SCRIPT} -D {int(delay_ps)} {DONT_USE} -liberty {LIB}",
            "opt_clean -purge",
            "hilomap -hicell sky130_fd_sc_hd__conb_1 HI -locell sky130_fd_sc_hd__conb_1 LO",
            "setundef -zero",
            "insbuf -buf sky130_fd_sc_hd__buf_2 A X",
            "check",
            f"tee -q -o {out}/mapped_stat.json stat -json -liberty {LIB}",
            f"write_verilog -noattr -noexpr -nodec {out}/mapped.v"]),
            "",
        ]))
    log = os.path.join(out, "synth.log")
    lim = limit(SYNTH_S)
    if lim <= 0:
        return None, OUT_OF_TIME
    try:
        r = subprocess.run([YOSYS, "-q", "-l", log, script], capture_output=True, text=True, timeout=lim)
    except subprocess.TimeoutExpired:
        return None, timed_out(SYNTH_S, "synthesis")
    if r.returncode:
        said = (r.stdout + r.stderr).strip() or open(log, errors="replace").read()
        return None, f"synthesis failed: {said[-1500:]}"
    types = json.load(open(f"{out}/generic_stat.json"))["design"].get("num_cells_by_type", {})
    stats = {
        "flops": sum(n for t, n in types.items() if t.startswith(FLOP)),
        "latches": sum(n for t, n in types.items() if t.startswith(LATCH)),
    }
    if not generic_only:
        mapped = json.load(open(f"{out}/mapped_stat.json"))["design"]
        stats = {"area_um2": round(float(mapped["area"]), 3), "cells": int(mapped["num_cells"]), **stats}
    return stats, None


def timing(out, top, sdc):
    """OpenSTA (inside openroad) on mapped.v with the task's SDC. Returns ({wns_ns, tns_ns}, error)."""
    res = os.path.join(out, "sta.json")
    drv = os.path.join(out, "sta.tcl")
    with open(drv, "w") as f:
        f.write(f"""read_liberty {{{LIB}}}
read_lef {{{LEF_DIR}/sky130_fd_sc_hd.tlef}}
read_lef {{{LEF_DIR}/sky130_fd_sc_hd_merged.lef}}
read_verilog {{{out}/mapped.v}}
link_design {top}
read_sdc {{{sdc}}}
check_setup -verbose -no_clock -loops > {{{out}/check_setup.txt}}
set wns [sta::worst_slack_cmd max]
set tns [sta::total_negative_slack_cmd max]
set fh [open {{{res}}} w]
puts $fh "{{\\"wns_s\\": $wns, \\"tns_s\\": $tns}}"
close $fh
""")
    lim = limit(STA_S)
    if lim <= 0:
        return None, OUT_OF_TIME
    try:
        r = subprocess.run([OPENROAD, "-no_init", "-no_splash", "-exit", drv], capture_output=True, text=True,
                           timeout=lim, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return None, timed_out(STA_S, "timing analysis")
    with open(os.path.join(out, "sta.log"), "w") as f:
        f.write(r.stdout + r.stderr)
    if not os.path.isfile(res):
        return None, f"timing analysis failed (exit {r.returncode}): {(r.stdout + r.stderr)[-1500:]}"
    got = json.load(open(res))
    # a register no SDC clock reaches, or a combinational loop, is logic OpenSTA does not time: a design could hide
    # its slow paths behind a clock it makes itself
    setup = open(os.path.join(out, "check_setup.txt"), errors="replace").read().strip()
    if setup:
        return None, f"not fully timed under the SDC: {' '.join(setup.splitlines()[:6])[:600]}"
    if abs(got["wns_s"]) > 1e20:
        return None, "the SDC times no path of this design: no clock reaches its registers, or no I/O delay is set"
    return {"wns_ns": round(got["wns_s"] * 1e9, 4), "tns_ns": round(got["tns_s"] * 1e9, 4)}, None


def power(out, top, sdc, cfg, spec_dir):
    """Switching activity from a gate-level run of mapped.v, then OpenSTA's power. Returns ({power_*_uw}, error)."""
    tb = os.path.join(spec_dir, cfg["tb"])
    vvp = os.path.join(out, "power.vvp")
    lim = limit(POWER_SIM_S)
    if lim <= 0:
        return None, OUT_OF_TIME
    try:
        r = subprocess.run(["iverilog", "-g2012", "-DFUNCTIONAL", "-DUNIT_DELAY=#1", "-s", cfg["top"],
                            f"-P{cfg['top']}.SEED={int(cfg.get('seed', 1))}", "-o", vvp, tb, f"{out}/mapped.v", *CELL_MODELS],
                           capture_output=True, text=True, timeout=lim)
    except subprocess.TimeoutExpired:
        return None, timed_out(POWER_SIM_S, "compiling the power testbench")
    if r.returncode:
        return None, f"the power testbench does not compile with the netlist: {(r.stdout + r.stderr)[-1200:]}"
    lim = limit(POWER_SIM_S)
    if lim <= 0:
        return None, OUT_OF_TIME
    try:
        r = subprocess.run(["vvp", "-n", vvp], cwd=out, capture_output=True, text=True, timeout=lim)
    except subprocess.TimeoutExpired:
        return None, timed_out(POWER_SIM_S, "the power testbench on the netlist")
    if "POWER_DONE" not in r.stdout or not os.path.isfile(os.path.join(out, "power.vcd")):
        return None, f"the power testbench did not finish on the netlist: {(r.stdout + r.stderr)[-800:]}"
    drv = os.path.join(out, "power.tcl")
    rep = os.path.join(out, "power.txt")
    with open(drv, "w") as f:
        f.write(f"""read_liberty {{{LIB}}}
read_lef {{{LEF_DIR}/sky130_fd_sc_hd.tlef}}
read_lef {{{LEF_DIR}/sky130_fd_sc_hd_merged.lef}}
read_verilog {{{out}/mapped.v}}
link_design {top}
read_sdc {{{sdc}}}
read_vcd -scope {cfg["scope"]} {{{out}/power.vcd}}
report_power -digits 6 > {{{rep}}}
""")
    lim = limit(STA_S)
    if lim <= 0:
        return None, OUT_OF_TIME
    try:
        r = subprocess.run([OPENROAD, "-no_init", "-no_splash", "-exit", drv], capture_output=True, text=True,
                           timeout=lim, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return None, timed_out(STA_S, "power analysis")
    log = r.stdout + r.stderr
    with open(os.path.join(out, "power.log"), "w") as f:
        f.write(log)
    annotated = [int(w) for line in log.splitlines() if line.startswith("Annotated") for w in line.split() if w.isdigit()]
    if not annotated or not annotated[0]:
        return None, f"no switching activity matched the netlist (is scope {cfg['scope']} right?): {log[-600:]}"
    total = [line.split() for line in open(rep) if line.startswith("Total")] if os.path.isfile(rep) else []
    if not total:
        return None, f"power analysis failed (exit {r.returncode}): {log[-800:]}"
    internal, switching, leakage, tot = (float(v) * 1e6 for v in total[0][1:5])
    os.remove(os.path.join(out, "power.vcd"))
    return {"power_uw": round(tot, 3), "power_internal_uw": round(internal, 3),
            "power_switching_uw": round(switching, 3), "power_leakage_uw": round(leakage, 6)}, None


def measure(spec_path, out, files):
    spec = json.load(open(spec_path))
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    files = [os.path.abspath(p) for p in files]
    sdc = os.path.join(os.path.dirname(os.path.abspath(spec_path)), spec["sdc"])
    result, err = synthesize(files, spec["top"], spec.get("params", {}), out, spec.get("abc_delay_ps", 4000))
    if not err and result["latches"]:
        # sky130hd mapping leaves latches as generic cells, which OpenSTA cannot link: say so instead of timing it
        err = f"synthesis inferred {result['latches']} latch bit(s); a design with latches is not timed"
        result = {**result, "error": err}
        with open(os.path.join(out, "ppa.json"), "w") as f:
            json.dump(result, f, indent=2)
        return result
    if not err:
        t, terr = timing(out, spec["top"], sdc)
        if t:
            result.update(t)
        else:
            result["timing_error"] = terr       # synthesis stands: its area is still measured
        if spec.get("power"):
            pw, perr = power(out, spec["top"], sdc, spec["power"], os.path.dirname(os.path.abspath(spec_path)))
            if pw:
                result.update(pw)
            else:
                result["power_error"] = perr
    result = {"error": err} if err else result
    with open(os.path.join(out, "ppa.json"), "w") as f:
        json.dump(result, f, indent=2)
    return result


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    got = measure(sys.argv[1], sys.argv[2], sys.argv[3:])
    print(json.dumps(got, indent=2))
    sys.exit(1 if any(k in got for k in ("error", "timing_error", "power_error")) else 0)
