"""Grade an SDC by what it does in OpenSTA: complete, accurate, safe, not over-constrained.

usage: sdcgrade.py <plan.json> <hand-in.sdc> [--out reward.json] [--jobs N] [--keep DIR]

plan.json (the task's grading plan, in the grader's own folder) names the netlist, the reference SDC, the probe
netlists and the checks. The hand-in is loaded by sdcg.tcl in a Tcl safe interpreter; every OpenSTA run happens
on the grader's own copy of each netlist, as an unprivileged user, with a CPU-time limit, and its results are read
from a file whose name the hand-in cannot know.

Every check is scored on its own. The score is the share of checks passed; strict_pass is every check passed.
Two rules sit over that:
- a hand-in that does not load cleanly (any command refused or failing, so loads_clean fails) scores 0: a constraint
  file the sign-off flow only partly reads is not a sign-off;
- every plan gets the whole-design check no_hidden_paths (kind timed_pairs) if it does not name one: every
  startpoint-to-endpoint path the reference SDC times, per launch and capture clock family, for setup and for hold,
  must stay timed under the hand-in, and no internal path may be relaxed beyond the reference (one-sided tolerance).
"""
import argparse
import concurrent.futures as cf
import fnmatch
import json
import os
import pwd
import resource
import secrets
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OPENROAD = os.environ.get("SDCG_OPENROAD", "/OpenROAD-flow-scripts/tools/install/OpenROAD/bin/openroad")
PLATFORM = "/OpenROAD-flow-scripts/flow/platforms/sky130hd"
LIB = f"{PLATFORM}/lib/sky130_fd_sc_hd__tt_025C_1v80.lib"
CPU_S = int(os.environ.get("SDCG_CPU_S", "300"))
WALL_S = int(os.environ.get("SDCG_WALL_S", "900"))
PARTS = ["complete", "accurate", "safe", "over"]
PART_NAMES = {"complete": "Complete", "accurate": "Accurate", "safe": "Safe", "over": "Not over-constrained"}


# ---------------------------------------------------------------- running OpenSTA

def _drop():
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_S, CPU_S + 5))
    resource.setrlimit(resource.RLIMIT_AS, (6 << 30, 6 << 30))
    os.setsid()
    if os.getuid() == 0:
        nobody = pwd.getpwnam("nobody")
        os.setgroups([])
        os.setgid(nobody.pw_gid)
        os.setuid(nobody.pw_uid)


def tcl_quote(s):
    return "{" + s + "}"


def run_sta(netlist, top, sdc, measure_tcl, label):
    """One OpenSTA run: load netlist and SDC, run the measurement script. Returns (records, error)."""
    work = tempfile.mkdtemp(prefix="sdcg-")
    os.chmod(work, 0o777)
    sdc_copy = os.path.join(work, "in.sdc")
    shutil.copyfile(sdc, sdc_copy)
    os.chmod(sdc_copy, 0o644)
    out = os.path.join(work, f"r-{secrets.token_hex(12)}.jsonl")
    drv = os.path.join(work, "drv.tcl")
    with open(drv, "w") as f:
        f.write(f"""source {tcl_quote(os.path.join(HERE, 'sdcg.tcl'))}
read_liberty {tcl_quote(LIB)}
read_lef {tcl_quote(PLATFORM + '/lef/sky130_fd_sc_hd.tlef')}
read_lef {tcl_quote(PLATFORM + '/lef/sky130_fd_sc_hd_merged.lef')}
read_verilog {tcl_quote(netlist)}
link_design {top}
sdcg::begin
sdcg::load {tcl_quote(sdc_copy)}
{measure_tcl}
sdcg::done
""")
    os.chmod(drv, 0o644)
    env = {"PATH": "/usr/bin:/bin", "SDCG_OUT": out, "HOME": work, "TMPDIR": work}
    try:
        r = subprocess.run([OPENROAD, "-no_init", "-no_splash", "-exit", drv], cwd=work, env=env,
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=WALL_S,
                           preexec_fn=_drop)
        log = (r.stdout + r.stderr)[-3000:]
    except subprocess.TimeoutExpired:
        shutil.rmtree(work, ignore_errors=True)
        return None, f"{label}: OpenSTA ran past {WALL_S} s"
    recs = []
    if os.path.exists(out):
        for line in open(out, encoding="utf-8", errors="replace"):
            line = line.strip()
            if line:
                try:
                    recs.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    shutil.rmtree(work, ignore_errors=True)
    if not recs or recs[-1].get("kind") != "done":
        return recs or None, f"{label}: OpenSTA stopped before the end (exit {r.returncode}): {log[-600:]}"
    return recs, None


# ---------------------------------------------------------------- the plan

def tcl_list(xs):
    return "{" + " ".join(xs) + "}"


def full_measure(plan):
    """The measurement script for a run on the delivered netlist."""
    lines = ["sdcg::m_all_clocks", "sdcg::m_check_setup [file join $::env(TMPDIR) cs.txt]"]
    for c in plan["checks"]:
        k = c["kind"]
        if k == "clock_set":
            lines.append(f"sdcg::m_clocks {c['id']} [get_pins {tcl_list(c['pins'])}]")
        elif k == "io" and c["side"] == "path":
            for mm in c["minmax"]:
                lines.append(f"sdcg::m_paths {c['id']}:{mm} {tcl_quote(c['spec'])} {mm} {c.get('per', 4)}")
        elif k == "io":
            for mm in c["minmax"]:
                lines.append(f"sdcg::m_port_paths {c['id']}:{mm} [get_ports {tcl_list(c['ports'])}] {c['side']} {mm} {c.get('per', 4)}")
        elif k in ("budget", "not_edge_timed", "forbidden_pairs"):
            per = c.get("per", 8)
            for mm in c.get("minmax", ["max", "min"]):
                lines.append(f"sdcg::m_paths {c['id']}:{mm} {tcl_quote(c['spec'])} {mm} {per}")
    io = plan["ports"]
    timed_in = io["timed_inputs"] + io["untimed_inputs"]
    lines.append(f"sdcg::m_env [get_ports {tcl_list(timed_in)}] [get_ports {tcl_list(io['timed_outputs'] + io['untimed_outputs'] + io['clock_outputs'])}]")
    if any(c["kind"] == "timed_pairs" for c in plan["checks"]):
        lines.append("sdcg::m_timed_pairs")
    lines.append("sdcg::m_violations")
    # last: it adds a probe clock
    ui = f"[get_ports {tcl_list(io['untimed_inputs'])}]" if io["untimed_inputs"] else "{}"
    uo = f"[get_ports {tcl_list(io['untimed_outputs'])}]" if io["untimed_outputs"] else "{}"
    lines.append(f"sdcg::m_untimed {ui} {uo}")
    return "\n".join(lines)


def probe_measure(probe):
    return f"sdcg::m_paths probe {tcl_quote(probe['spec'])} {probe.get('minmax', 'max')} 8"


# ---------------------------------------------------------------- reading results

def index(recs):
    by = {"paths": {}, "clocks": {}}
    for r in recs or []:
        k = r.get("kind")
        if k in ("paths", "clocks"):
            by[k][r["id"]] = r
        else:
            by[k] = r
    return by


def family(clk, fams, tol=0.15):
    if not clk:
        return None
    p = clk["period"]
    best = None
    for name, fp in fams.items():
        if abs(p - fp) <= tol * fp and (best is None or abs(p - fp) < abs(p - fams[best])):
            best = name
    return best or f"other({p:.3f})"


def ends(res, cid, mm):
    return res["paths"].get(f"{cid}:{mm}", {}).get("ends", [])


TIMED = ("check", "output_delay", "path_delay")


# ---------------------------------------------------------------- checks

def ck_loads_clean(c, m, g, plan):
    ld = m.get("load", {})
    errs = ld.get("errors", [])
    if not ld.get("commands"):
        return False, "the SDC holds no commands"
    if errs:
        e = errs[0]
        return False, f"{len(errs)} command(s) refused or failed, first at line {e[0]}: {e[2]}"
    return True, f"{ld['commands']} commands loaded"


def _cs(m, key):
    lists = m.get("check_setup", {}).get("lists", {})
    for k, v in lists.items():
        if key in k:
            return v
    return []


def ck_clocked(c, m, g, plan):
    un = _cs(m, "unclocked")
    return (not un), (f"{len(un)} register clock pins have no clock, e.g. {', '.join(un[:4])}" if un else "every register has a clock")


def ck_endpoints(c, m, g, plan):
    io = plan["ports"]
    allowed = set(io["untimed_outputs"]) | set(io["clock_outputs"])
    un = [e for e in _cs(m, "unconstrained endpoints") if e not in allowed]
    return (not un), (f"{len(un)} unconstrained endpoints, e.g. {', '.join(un[:4])}" if un else "no unconstrained endpoint")


def _port_base(p):
    return p.split("[")[0]


def ck_io_complete(c, m, g, plan):
    io = plan["ports"]
    miss_in = set(_cs(m, "input ports missing"))
    miss_out = set(_cs(m, "output ports missing"))
    tin = set(io["timed_inputs_expanded"])
    tout = set(io["timed_outputs_expanded"])
    bad = sorted((tin & miss_in) | (tout & miss_out))
    return (not bad), (f"{len(bad)} timed ports have no input or output delay, e.g. {', '.join(bad[:5])}" if bad else "every timed port has its delay")


def ck_untimed(c, m, g, plan):
    ports = m.get("untimed", {}).get("ports", [])
    if not _registers_clocked(m):
        return False, "cannot be judged: some registers have no clock"
    if not ports:
        return False, "not measured"
    bad = [f"{p['port']} ({p['timed_ends']} timed path ends)" for p in ports if p["timed_ends"]]
    return (not bad), ("still timed: " + ", ".join(bad) if bad else "all untimed ports are cut")


def ck_env_present(c, m, g, plan):
    ports = m.get("env", {}).get("ports", [])
    io = plan["ports"]
    bad = []
    for p in ports:
        if p["dir"] == "in" and not ((p.get("slew_rise") or 0) > 0 or (p.get("slew_fall") or 0) > 0):
            bad.append(p["port"])
        if p["dir"] == "out" and not (p.get("load") or 0) > 0:
            bad.append(p["port"])
    return (not bad and ports != []), (f"no driving cell, transition or load on {len(bad)} ports, e.g. {', '.join(bad[:5])}" if bad else "every port has its environment")


def ck_env_value(c, m, g, plan):
    mp = {p["port"]: p for p in m.get("env", {}).get("ports", [])}
    gp = {p["port"]: p for p in g.get("env", {}).get("ports", [])}
    bad = []
    for name in c["ports_expanded"]:
        a, b = mp.get(name), gp.get(name)
        if not a or not b:
            bad.append(f"{name}: not measured")
            continue
        if a["dir"] == "in":
            for k in ("slew_rise", "slew_fall"):
                if abs((a.get(k) or 0) - b[k]) > max(c.get("tol_rel", 0.25) * b[k], 0.005):
                    bad.append(f"{name} {k.replace('_', ' ')} {a.get(k) or 0:.3f} ns, expected about {b[k]:.3f}")
                    break
        else:
            if abs((a.get("load") or 0) - b["load"]) > c.get("tol_rel", 0.25) * b["load"]:
                bad.append(f"{name} load {a.get('load') or 0:.4f} pF, expected {b['load']:.4f}")
    return (not bad), ("; ".join(bad[:4]) if bad else "values match the integration guide")


def ck_clock_set(c, m, g, plan):
    r = m["clocks"].get(c["id"])
    if not r:
        return False, "not measured"
    if r["unclocked"]:
        return False, f"{r['unclocked']} of {r['pins']} clock pins have no clock"
    got = []
    for k in r["clocks"]:
        sig = (k["period"], k["rise"] % k["period"] if k["period"] else 0, k["fall"] % k["period"] if k["period"] else 0)
        if not any(abs(sig[0] - s[0]) < 1e-3 and abs(sig[1] - s[1]) < 1e-3 and abs(sig[2] - s[2]) < 1e-3 for s, _ in got):
            got.append((sig, k))
    # an expected clock is [period, rise, fall] or [period, rise, fall, fall_tol]: a falling edge anywhere within
    # fall_tol is accepted (a clock written with its worst-case duty cycle, inside the source's duty-cycle spec)
    want = [tuple(x) for x in c["expect"]]
    tol = c.get("tol", 0.05)

    def match(s, w):
        ftol = w[3] if len(w) > 3 else tol
        return abs(s[0] - w[0]) <= tol and abs(s[1] - w[1]) <= tol and abs(s[2] - w[2]) <= ftol + 1e-3
    miss = [w for w in want if not any(match(s, w) for s, _ in got)]
    extra = [s for s, _ in got if not any(match(s, w) for w in want)]
    fmt = lambda s: f"{s[0]:.3f} ns (rise {s[1]:.3f}, fall {s[2]:.3f}{f' +/- {s[3]:.2f}' if len(s) > 3 else ''})"
    if miss or extra:
        msg = []
        if miss:
            msg.append("missing " + ", ".join(fmt(w) for w in miss))
        if extra:
            msg.append("unexpected " + ", ".join(fmt(s) for s in extra))
        return False, "; ".join(msg)
    if c.get("generated"):
        notgen = [k["name"] for _, k in got if not k["generated"]]
        if notgen:
            return False, f"the clock behind the divider is not a generated clock ({', '.join(notgen)})"
    return True, "clocks " + ", ".join(fmt(s) for s, _ in got)


def budgets(endlist, keyf):
    """The smallest budget (required time minus launch time at the startpoint) per key, timed path ends only."""
    out = {}
    for e in endlist:
        if e["class"] not in TIMED or e["budget"] is None:
            continue
        key = keyf(e)
        if key is not None and (key not in out or e["budget"] < out[key]):
            out[key] = e["budget"]
    return out


def ck_budget(c, m, g, plan):
    fams = plan["families"]
    keyf = lambda e: (family(e["lclk"], fams), family(e["cclk"], fams))
    bad, good = [], []
    for mm in c.get("minmax", ["max", "min"]):
        gb = budgets(ends(g, c["id"], mm), keyf)
        mb = budgets(ends(m, c["id"], mm), keyf)
        if not gb:
            return False, f"reference has no {mm} path here (plan error)"
        for key, gv in gb.items():
            if key not in mb:
                bad.append(f"{mm} {key[0]}->{key[1]}: not timed")
            elif abs(mb[key] - gv) > c.get("tol", 0.02):
                bad.append(f"{mm} {key[0]}->{key[1]}: budget {mb[key]:.3f} ns, expected {gv:.3f} ns")
            else:
                good.append(f"{mm} {key[0]}->{key[1]} {mb[key]:.3f}")
    return (not bad), ("; ".join(bad[:4]) if bad else ", ".join(good))


def ck_io(c, m, g, plan):
    """Effective external delay (or path-delay bound) per port: ref - (budget_hand_in - budget_reference), in the band.

    side 'out': one figure per output port; 'in': one per input port and capturing register (so that each clock
    edge an input is captured on counts); 'path': one per endpoint of a crossing bounded by a path delay.
    For 'out' and 'in' only path ends whose launch and capture clocks are both in the check's family count (a path
    between two families is judged by the forbidden-pairs check)."""
    fams = plan["families"]
    mm = c["minmax"][0]
    fam = c.get("family")
    side = c["side"]

    def keyf(e):
        if side == "path":
            return e["end"] if e["class"] == "path_delay" else None
        if family(e["lclk"], fams) == fam and family(e["cclk"], fams) == fam:
            return e["end"] if side == "out" else (e["start"], e["end"])
        return None
    gb = budgets(ends(g, c["id"], mm), keyf)
    mb = budgets(ends(m, c["id"], mm), keyf)
    if not gb:
        return False, "reference has no path here (plan error)"
    lo, hi, ref = c["band"][0], c["band"][1], c["ref"]
    bad, effs = [], []
    name = lambda k: k if isinstance(k, str) else f"{k[0]} -> {k[1]}"
    for key, gv in sorted(gb.items()):
        if key not in mb:
            bad.append(f"{name(key)}: {'not bounded by a path delay' if side == 'path' else 'not timed'}")
            continue
        # a larger external delay shrinks the budget; a larger path-delay bound grows it
        eff = ref + (mb[key] - gv) if side == "path" else ref - (mb[key] - gv)
        effs.append(eff)
        if not (lo - 1e-6 <= eff <= hi + 1e-6):
            bad.append(f"{name(key)}: effective {c['what']} {eff:.3f} ns")
    if bad:
        return False, f"{'; '.join(bad[:3])}{' ...' if len(bad) > 3 else ''} (the handouts give {lo:.2f} to {hi:.2f} ns)"
    return True, f"effective {c['what']} {min(effs):.3f} to {max(effs):.3f} ns on {len(effs)} {'ports' if side != 'path' else 'endpoints'} (band {lo:.2f} to {hi:.2f})"


def ck_probe(c, m, g, plan, probe_res):
    recs, err = probe_res.get(c["id"], (None, "not run"))
    if err and not recs:
        return False, f"probe run failed: {err[:200]}"
    r = index(recs)
    pe = r["paths"].get("probe", {}).get("ends", [])
    viol = [e for e in pe if e["class"] in TIMED and e["slack"] is not None and e["slack"] < -0.0005]
    if viol:
        w = min(viol, key=lambda e: e["slack"])
        return True, f"violation reported at {w['end']} (slack {w['slack']:.3f} ns)"
    timed = [e for e in pe if e["class"] in TIMED]
    if not timed:
        return False, f"{c['what']}: the path is not timed at all, so the broken path is hidden"
    w = min(timed, key=lambda e: e["slack"])
    return False, f"{c['what']}: the broken path shows slack {w['slack']:.3f} ns, so it is hidden"


def _registers_clocked(m):
    return not _cs(m, "unclocked")


def ck_no_false_violations(c, m, g, plan):
    if not _registers_clocked(m):
        return False, "cannot be judged: some registers have no clock"
    v = m.get("violations", {})
    if v.get("wns_max") is None:
        return False, "not measured"
    ends_ = v.get("ends", [])
    if not ends_:
        return True, f"no violation (worst setup slack {v['wns_max']:.3f} ns, worst hold {v['wns_min']:.3f} ns)"
    w = ends_[:4]
    return False, "the delivered netlist, which is correct, now shows violations: " + "; ".join(
        f"{e['minmax']} {e['start']} -> {e['end']} slack {e['slack']:.3f}" for e in w)


def ck_not_edge_timed(c, m, g, plan):
    if not _registers_clocked(m):
        return False, "cannot be judged: some registers have no clock"
    bad = []
    for mm in c.get("minmax", ["max", "min"]):
        for e in ends(m, c["id"], mm):
            if e["class"] in ("check", "output_delay"):
                bad.append(f"{mm} {e['start']} -> {e['end']} timed against {e['lclk']['name'] if e['lclk'] else '?'} -> {e['cclk']['name'] if e['cclk'] else '?'} edges")
    return (not bad), ("; ".join(bad[:3]) if bad else "cut or bounded by a path delay")


def ck_forbidden_pairs(c, m, g, plan):
    fams = plan["families"]
    seen = set()
    for mm in ("max", "min"):
        for e in ends(m, c["id"], mm):
            seen.add(family(e["cclk"], fams))
    need = set(c.get("need_families", []))
    if not _registers_clocked(m) or not need <= seen:
        return False, f"cannot be judged: the endpoints are not clocked by {', '.join(sorted(need - seen)) or 'their clocks'}"
    bad = []
    pairs = {tuple(p) for p in c["pairs"]}
    for mm in c.get("minmax", ["max", "min"]):
        for e in ends(m, c["id"], mm):
            if e["class"] in TIMED and (family(e["lclk"], fams), family(e["cclk"], fams)) in pairs:
                bad.append(f"{mm} {e['start']} -> {e['end']} ({e['lclk']['name']} -> {e['cclk']['name']})")
    return (not bad), ("timed between clocks that are never present together: " + "; ".join(bad[:3]) if bad else "no path timed between them")


def _pair_table(res, mm, fams):
    """(start, end, launch family, capture family) -> (smallest budget, is an I/O path) from m_timed_pairs."""
    out = {}
    for s, sport, ends in (res.get("timed_pairs") or {}).get(mm, []):
        for e, eport, lp, cp, b in ends:
            if b is None:
                continue
            k = (s, e, family({"period": lp} if lp else None, fams), family({"period": cp} if cp else None, fams))
            if k not in out or b < out[k][0]:
                out[k] = (b, bool(sport or eport))
    return out


def ck_timed_pairs(c, m, g, plan):
    """Whole design: every startpoint-to-endpoint path the reference times, per launch and capture clock family, for
    setup and for hold, is timed by the hand-in and not relaxed.

    Present: a false path, a clock group or a case analysis that removes a (start, end, launch family, capture family)
    path the reference times fails, so does a cut under one clock of a path another clock still times. Not relaxed,
    one-sided, on internal paths only: the hand-in's setup budget may not exceed the reference's by more than tol
    (0.15 ns), nor its hold budget fall below it by more than that; tighter is allowed. A max delay or multicycle on an
    internal path therefore counts only if it gives no more than the reference does. Paths from or to a port are
    checked for presence only: every port's delay is judged by the io checks against bands as wide as the documents
    allow, and a second budget test here would fail answers those bands accept and count one port fault twice.
    allow_relax lists {"from", "to"} glob pairs (start and end names) where a valid hand-in may relax an internal path
    further, such as an enable-qualified datapath."""
    fams = plan["families"]
    tol = c.get("tol", 0.15)
    allow = [(a.get("from", "*"), a.get("to", "*")) for a in c.get("allow_relax", [])]
    gp, mp = g.get("timed_pairs"), m.get("timed_pairs")
    if not gp or not gp.get("n_max"):
        return False, "reference has no timed pairs (plan error)"
    if not mp:
        return False, "not measured"
    if not _registers_clocked(m):
        return False, "cannot be judged: some registers have no clock"
    missing, relaxed, total = [], [], 0
    for mm, what in (("max", "setup"), ("min", "hold")):
        G, M = _pair_table(g, mm, fams), _pair_table(m, mm, fams)
        total += len(G)
        for k, (gb, io) in G.items():
            if k not in M:
                missing.append((k, what))
                continue
            if io:
                continue      # a port's budget is the io checks' to judge, within their bands
            mb = M[k][0]
            if (mb > gb + tol if mm == "max" else mb < gb - tol) and not any(
                    fnmatch.fnmatchcase(k[0], a) and fnmatch.fnmatchcase(k[1], b) for a, b in allow):
                relaxed.append((k, what, mb, gb))
    if missing or relaxed:
        msg = []
        if missing:
            eg = "; ".join(f"{k[0]} -> {k[1]} ({k[2]} -> {k[3]}, {w})" for k, w in missing[:3])
            msg.append(f"{len(missing)} of {total} paths the reference times are no longer timed, e.g. {eg}"
                       f"{' ...' if len(missing) > 3 else ''}")
        if relaxed:
            eg = "; ".join(f"{k[0]} -> {k[1]} ({k[2]} -> {k[3]}, {w}) budget {mb:.3f} ns, reference {gb:.3f} ns"
                           for k, w, mb, gb in relaxed[:3])
            msg.append(f"{len(relaxed)} internal paths are relaxed beyond the reference, e.g. {eg}"
                       f"{' ...' if len(relaxed) > 3 else ''}")
        return False, "; ".join(msg)
    return True, (f"all {total} paths the reference times stay timed, and no internal path is relaxed "
                  f"({gp['n_max']} setup and {gp['n_min']} hold path ends)")


NO_HIDDEN_PATHS = {"id": "no_hidden_paths", "part": "safe", "kind": "timed_pairs",
                   "about": "every startpoint-to-endpoint path the reference SDC times, per launch and capture clock (setup "
                            "and hold), stays timed: no false path, clock group or case analysis removes it; and no multicycle or "
                            "max delay gives an internal path more than the reference does (0.15 ns; port paths are the io "
                            "checks' to judge)"}


def add_default_checks(plan):
    """A plan that names no whole-design check gets one, after its last Safe check."""
    if any(c["kind"] == "timed_pairs" for c in plan["checks"]):
        return
    at = max((i for i, c in enumerate(plan["checks"]) if c["part"] == "safe"), default=len(plan["checks"]) - 1)
    plan["checks"].insert(at + 1, dict(NO_HIDDEN_PATHS))


CHECKS = {
    "loads_clean": ck_loads_clean, "clocked": ck_clocked, "endpoints": ck_endpoints, "io_complete": ck_io_complete,
    "untimed": ck_untimed, "env_present": ck_env_present, "env_value": ck_env_value, "clock_set": ck_clock_set,
    "budget": ck_budget, "io": ck_io, "no_false_violations": ck_no_false_violations,
    "not_edge_timed": ck_not_edge_timed, "forbidden_pairs": ck_forbidden_pairs, "timed_pairs": ck_timed_pairs,
}


# ---------------------------------------------------------------- main

def expand_ports(plan, gold):
    """Bus patterns like lcd_d[*] become the port names the reference run saw."""
    seen = [p["port"] for p in gold.get("env", {}).get("ports", [])]

    def exp(pats):
        out = []
        for pat in pats:
            base = pat.split("[")[0]
            hit = [p for p in seen if p == pat or (pat.endswith("[*]") and p.split("[")[0] == base)]
            out += hit or [pat]
        return out
    io = plan["ports"]
    io["timed_inputs_expanded"] = exp(io["timed_inputs"])
    io["timed_outputs_expanded"] = exp(io["timed_outputs"])
    for c in plan["checks"]:
        if c["kind"] == "env_value":
            c["ports_expanded"] = exp(c["ports"])


def grade(plan_path, sdc, jobs=4, keep=None):
    plan = json.load(open(plan_path))
    add_default_checks(plan)
    root = os.path.dirname(os.path.abspath(plan_path))
    P = lambda p: os.path.join(root, p)
    netlist, top = P(plan["netlist"]), plan["top"]
    full = full_measure(plan)
    tasks = {"__model": (netlist, sdc, full), "__gold": (netlist, P(plan["reference_sdc"]), full)}
    for c in plan["checks"]:
        if c["kind"] == "probe":
            tasks[c["id"]] = (P(c["netlist"]), sdc, probe_measure(c))
    results = {}
    with cf.ThreadPoolExecutor(max_workers=jobs) as ex:
        futs = {ex.submit(run_sta, n, top, s, t, k): k for k, (n, s, t) in tasks.items()}
        for f in cf.as_completed(futs):
            results[futs[f]] = f.result()
    grecs, gerr = results.pop("__gold")
    if gerr:
        raise SystemExit(f"grader error: reference run failed: {gerr}")
    mrecs, merr = results.pop("__model")
    g = index(grecs)
    m = index(mrecs or [])
    expand_ports(plan, g)
    out_checks = []
    for c in plan["checks"]:
        k = c["kind"]
        try:
            if k == "probe":
                ok, why = ck_probe(c, m, g, plan, results)
            elif merr and not mrecs:
                ok, why = False, f"OpenSTA could not run the hand-in: {merr[:200]}"
            else:
                ok, why = CHECKS[k](c, m, g, plan)
        except Exception as e:      # a check that cannot read its measurement fails, it does not crash
            ok, why = False, f"not measurable ({type(e).__name__}: {e})"
        out_checks.append({"id": c["id"], "part": c["part"], "passed": bool(ok), "detail": why, "about": c.get("about", "")})
    if keep:
        os.makedirs(keep, exist_ok=True)
        json.dump({"model": mrecs, "gold": grecs, "probes": results}, open(os.path.join(keep, "raw.json"), "w"))
    return out_checks, (merr if merr and not mrecs else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("sdc")
    ap.add_argument("--out")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--keep")
    a = ap.parse_args()
    checks, err = grade(a.plan, a.sdc, a.jobs, a.keep)
    n = len(checks)
    passed = sum(c["passed"] for c in checks)
    parts = {p: {"passed": sum(c["passed"] for c in checks if c["part"] == p),
                 "total": sum(1 for c in checks if c["part"] == p)} for p in PARTS}
    # a constraint file the flow only partly reads is not a sign-off: it scores 0, whatever else passes
    gate = None
    lc = next((c for c in checks if c["id"] == "loads_clean"), None)
    if lc is not None and not lc["passed"]:
        gate = f"score 0: the SDC did not load cleanly (loads_clean failed: {lc['detail']})"
    score = 0.0 if gate or not n else round(passed / n, 4)
    res = {"reward": score, "strict_pass": passed == n and not gate,
           "failure_category": None if passed == n and not gate else "wrong_answer",
           "counters": {"checks_passed": passed, "checks_total": n},
           "info": {"checks": [c["id"] for c in checks], "failed": [c["id"] for c in checks if not c["passed"]],
                    "gate": gate, "parts": parts, "results": checks}}
    if a.out:
        json.dump(res, open(a.out, "w"), indent=2)
    print(json.dumps({k: res[k] for k in ("reward", "strict_pass")}))
    if gate:
        print(gate)
    for p in PARTS:
        print(f"{PART_NAMES[p]}: {parts[p]['passed']}/{parts[p]['total']}")
    for c in checks:
        print(f"  [{'PASS' if c['passed'] else 'FAIL'}] {c['id']}: {c['detail']}")


if __name__ == "__main__":
    main()
