"""Grade the testbench and assertions the agent wrote against withheld designs; write /out/reward.json.

The agent hands in a folder (sv.json `verif`, /app/data/verif/ by default) with `tb` (top module `tb_top`),
`sva` (module `sva_module`, the ports of the design all as inputs) and, if it wants one, pkg.sv: packages
and types both builds share, compiled first. What runs comes from /tests/sv.json:

    {"dut": "rr_arb", "verif": "/app/data/verif", "tb": "tb.sv", "tb_top": "tb",
     "sva": "rr_arb_sva.sv", "sva_module": "rr_arb_sva",
     "monitor": ["harness/rr_arb_fcov.sv"], "sva_harness": "harness/sva_harness.sv", "sva_harness_top": "sva_harness",
     "seeds": 3, "harness_seeds": 2, "mutant_share": 0.95, "sva_share": 0.5, "budget": {"build_s": 120, "run_s": 10}}

and the designs under /tests/duts/, each a file that defines module `dut` with the gold's ports:

    gold/design.v   the correct design the agent was given
    second/*.v      other correct designs, never shown. At least one has to differ from gold at the pins on
                    legal traffic, where the spec leaves a choice open, so that a copy of gold run in lockstep
                    as the bench's oracle rejects it
    naive/*.v       wrong designs, one broken sentence of the spec each
    mutants/*.v     single-edit mutants of gold that a good bench rejects
    stored/*.v      wrong designs from earlier model runs: reported, not scored

`monitor` files bind a coverage monitor into every `dut` the bench creates. It prints `FCOV <nonce> <tag>
<bin> <hits>` per bin and `FCOV_END <nonce> <tag>` from a final block, reading the per-run nonce through the
grader's private DPI bridge, which the bench cannot read. `sva_harness` drives legal traffic into a design and
the agent's assertions alone, and prints `HARNESS_DONE <nonce>` when it ends normally.

Lint. The agent's files may use no compiler directive but `ifdef, `ifndef, `elsif, `else, `endif,
`timescale and `default_nettype, so no `define, `include, `__FILE__, `systemc_* or `verilog. They are
preprocessed (verilator -E -P) with the build's own flags (--timing defines `VERILATOR_TIMING), and the
preprocessed text is what is linted and what is compiled: no directive left but `timescale and
`default_nettype, only the system tasks in TASKS_OK, no plusarg but seed, no bind, force, release,
defparam, config, DPI, escaped identifier or Verilator metacomment but lint_*; no module named as the
design or a grader module; no identifier ending __d<n>, the suffix the grader renames its own modules
with; no hierarchical name into an instance of `dut` or through `dut` itself. Comments are stripped in
one pass with the strings, so a `//` inside a string hides nothing. The bench and assertions are then
elaborated against a `dut` that has the gold's ports and nothing inside, so a hierarchical name the
patterns missed fails to resolve.

How a design is judged. Each build is Verilator (--cc --exe --build --timing --assert) with a scrubbed C++
main that strips grader-private --dop-dut/--dop-nonce flags before VerilatedContext::commandArgs, each SV file
after a `resetall, every hidden design in a file of a random name, every hidden module renamed <name>__d<k>. The
bench build is the bench, the assertions, the monitors and the design; the harness build is the
assertions, the harness and the design. Gold is built alone, with line coverage. The other designs are
built behind one wrapper module named `dut`, with the gold's header, that holds every design of a chunk
and passes the pins of the one --dop-dut=<k> names via a per-build randomized DPI getter, its inputs held at 0
for the rest: WRAPPERS bench builds and WRAPPERS harness builds instead of one of each per design. A wrapper
that does not build is split into one build per design, so a design the bench does not compile with is found: a
correct one is rejected, a wrong one is not caught (flags).

Every bench run gets +seed=<stimulus seed>, --dop-nonce=<random> (isolated from Verilator plusargs) and a
random power-up state from a power-up
seed; there are `seeds` (stimulus, power-up) pairs per grading, drawn fresh and the same for every design.
Every run of every design, gold and wrong ones alike, goes in one order drawn at random. When the grader
is root, builds and runs are done by the unprivileged user `bench`: /tests is root's alone, a finished
build is root's, each run starts in an empty folder of its own (HOME and TMPDIR too) that is deleted
after it, /tmp, /var/tmp and /dev/shm take no new file from `bench`, and a run has a CPU-time limit as
well as its wall time. The bench ACCEPTS a design in a run when the run exits 0 within its time, prints
`TB_RESULT PASS` and no other TB_RESULT line, prints no %Error (a failed assertion, $error, $fatal), and
reached $finish, which the monitor's FCOV_END <nonce> line proves. A wrong design is caught when the
bench rejects it in one run without violating the input rules on that design; its assertions catch it
when one fires under the harness in one of `harness_seeds` runs. `inputs_legal` is mandatory across
all designs and seeds: monitor $error and $fatal calls signal illegal traffic, not a bug catch.

Score. Gates (`must`), each fails the grade to 0: `lint`; `gold_accepted` (every run); `second_accepted`
(every second design, every run); `sva_silent` (the assertions fire on no correct design under the
harness); `seed_used` (coverage differs between the seeds on gold: a bench that ignores +seed runs the
same traffic every time). Then reward = 0.4 * naive caught share + 0.4 * mutant caught share + 0.2 *
assertion-only share over naive and mutants. A strict pass also needs every naive design caught
(`naive_caught`), at least `mutant_share` of the mutants (`mutants_caught`), and assertions that alone
catch at least `sva_share` (0.5 if unset) of the naive designs and mutants together (`sva_caught`).
Functional coverage over (tag, bin) pairs and line coverage of gold are reported in counters and info
and gate nothing. DOP takes a reward of 1.0 only with a strict pass, so a full score without one reports
0.99.

Time. Gold's bench has to build within budget.build_s and every gold run end within budget.run_s;
other designs' runs are cut at twice run_s, a rejection. The whole grading stops at DEADLINE_S. Either
limit broken scores 0 with failure_category budget_breach and info.reason too_slow.

The root of every path is the first argument when given, so the grader runs outside its image too.
--per-design builds every design alone instead of behind wrappers: the same verdicts, slower. --replay
<reward.json> grades again at the seeds that grading drew.
"""
import argparse
import concurrent.futures as cf
import json
import os
import re
import resource
import secrets
import shutil
import signal
import stat
import subprocess
import tempfile
import time

DEADLINE_S = 780
JOBS = 4
WRAPPERS = 4
MAX_WRAPPED = 8
# what decides how a source reads, shared by the preprocessor, the pins-only elaboration and every build:
# --timing defines `VERILATOR_TIMING, so a file preprocessed without it would not be the file compiled
FLAGS = ["--timing", "--assert", "-Wno-fatal", "-Wno-lint", "-Wno-style", "--x-initial", "unique", "--x-assign", "unique",
         "--timescale", "1ns/1ps"]
VFLAGS = ["verilator", "--cc", "--exe", "--build", "--build-jobs", "1", *FLAGS]
PREPROCESS = ["verilator", "-E", "-P", *FLAGS]
CHECKS = ["gold_accepted", "second_accepted", "inputs_legal", "sva_silent", "naive_caught", "mutants_caught", "sva_caught", "seed_used"]
GROUPS = ("gold", "second", "naive", "mutants", "stored")

SIM_MAIN_CPP = r"""// Scrubbed Verilator C++ main: isolates grader-private --dop-dut / --dop-nonce from SV plusargs.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <memory>
#include <string>
#include <vector>

#include "verilated.h"
#if VM_COVERAGE
#include "verilated_cov.h"
#endif
#include "Vtop.h"

namespace {

uint32_t g_dut_sel = 0;
bool g_has_dut_sel = false;
std::string g_nonce;
std::string g_event;

bool starts_with(const char* s, const char* prefix) {
    return std::strncmp(s, prefix, std::strlen(prefix)) == 0;
}

bool allowed_sv_arg(const char* arg) {
    return starts_with(arg, "+seed=") || starts_with(arg, "+verilator+");
}

}  // namespace

extern "C" uint32_t __DOP_PRIV_DUT_SYM__() {
    if (!g_has_dut_sel) {
        std::abort();
    }
    return g_dut_sel;
}

extern "C" const char* __DOP_PRIV_NONCE_SYM__() {
    return g_nonce.c_str();
}

// Separate from the completion nonce, which the harness can store in an SV variable.
extern "C" int __DOP_PRIV_NONCE_SYM___failed() {
    std::fprintf(stderr, "\nSVA_FAILED %s\n", g_event.c_str());
    std::fflush(stderr);
    return 0;
}

extern "C" int __DOP_PRIV_NONCE_SYM___illegal() {
    std::fprintf(stderr, "\nINPUTS_ILLEGAL %s\n", g_event.c_str());
    std::fflush(stderr);
    return 0;
}

int main(int argc, char** argv) {
    if (const char* env_dut = std::getenv("DOP_INTERNAL_DUT")) {
        g_dut_sel = static_cast<uint32_t>(std::strtoul(env_dut, nullptr, 10));
        g_has_dut_sel = true;
        unsetenv("DOP_INTERNAL_DUT");
    }
    if (const char* env_nonce = std::getenv("DOP_INTERNAL_NONCE")) {
        g_nonce = env_nonce;
        unsetenv("DOP_INTERNAL_NONCE");
    }

    std::vector<char*> filtered;
    filtered.reserve(static_cast<size_t>(argc));
    if (argc > 0) {
        filtered.push_back(argv[0]);
    }
    for (int i = 1; i < argc; ++i) {
        const char* arg = argv[i];
        if (starts_with(arg, "--dop-dut=")) {
            g_dut_sel = static_cast<uint32_t>(std::strtoul(arg + 10, nullptr, 10));
            g_has_dut_sel = true;
        } else if (starts_with(arg, "--dop-nonce=")) {
            g_nonce = arg + 12;
        } else if (starts_with(arg, "--dop-event=")) {
            g_event = arg + 12;
        } else if (allowed_sv_arg(arg)) {
            filtered.push_back(argv[i]);
        }
    }

    auto contextp = std::make_unique<VerilatedContext>();
    contextp->threads(1);
    contextp->commandArgs(static_cast<int>(filtered.size()), filtered.data());

    auto top = std::make_unique<Vtop>(contextp.get(), "");
    while (!contextp->gotFinish()) {
        top->eval();
        if (contextp->gotFinish()) {
            break;
        }
        if (!top->eventsPending()) {
            break;
        }
        contextp->time(top->nextTimeSlot());
    }
    top->final();
#if VM_COVERAGE
    contextp->coveragep()->write();
#endif
    return 0;
}
"""

RAW_DIRECTIVES_OK = {"ifdef", "ifndef", "elsif", "else", "endif", "timescale", "default_nettype"}
DIRECTIVES_OK = {"timescale", "default_nettype"}
TASKS_OK = {"$" + t for t in """
    display displayb displayh displayo write writeb writeh writeo strobe strobeb strobeh strobeo
    monitor monitorb monitorh monitoro monitoron monitoroff finish stop exit fatal error warning info
    time stime realtime timeformat printtimescale random urandom urandom_range
    dist_uniform dist_normal dist_exponential dist_poisson dist_chi_square dist_t dist_erlang
    signed unsigned clog2 bits size left right low high increment dimensions unpacked_dimensions
    countones countbits onehot onehot0 isunknown past rose fell stable changed sampled
    sformat sformatf swrite swriteb swriteh swriteo psprintf sscanf itor rtoi bitstoreal realtobits
    shortrealtobits bitstoshortreal cast typename ln log10 exp sqrt pow floor ceil sin cos tan asin acos
    atan atan2 hypot sinh cosh tanh asinh acosh atanh value$plusargs test$plusargs unit""".split()} | {"$"}
BANNED = [
    (r"\bbind\b", "bind"),
    (r"\b(force|release|deassign)\b", "force or release"),
    (r"\bdefparam\b", "defparam"),
    (r"\b(config|endconfig|library|liblist)\b", "a configuration"),
    (r"\b(import|export)\s*\"", "DPI"),
    (r"\\", "an escaped identifier"),
    (r"\b\w+__d\d+\b", "an identifier ending __d<n>, the suffix of the grader's own modules"),
]


class TooSlow(Exception):
    pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?", default="/")
    ap.add_argument("--per-design", action="store_true")
    ap.add_argument("--replay", help="an earlier reward.json whose seeds to grade with again")
    a = ap.parse_args()
    g = Grading(a.root, a.per_design, json.load(open(a.replay))["info"] if a.replay else None)
    try:
        out = g.grade()
    except TooSlow as e:
        out = g.result(reason="too_slow", why=str(e))
    finally:
        shutil.rmtree(g.work, ignore_errors=True)
    os.makedirs(os.path.dirname(g.out), exist_ok=True)
    with open(g.out, "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps({k: out[k] for k in ("reward", "strict_pass", "failure_category", "counters")}))
    print(json.dumps({k: out["info"][k] for k in ("failed", "missed", "runtime")}, indent=1))


STRING = r'"""(?:\\.|"(?!"")|[^"\\])*"""|"(?:\\.|[^"\\\n])*"'
_SV_STRING_RE = re.compile(STRING, re.S)
_PLUSARG_CALL_RE = re.compile(
    rf"(?P<str>{STRING})|(?P<comment>//[^\n]*|/\*.*?\*/)|\$(?P<kind>value|test)\$plusargs\b",
    re.S,
)


def _decode_sv_literal(expr):
    """Return string value iff `expr` is a single plain (non-triple) SV string literal."""
    s = expr.strip()
    if len(s) < 2 or s[0] != '"' or s.startswith('"""'):
        return None
    if not _SV_STRING_RE.fullmatch(s):
        return None
    return re.sub(r"\\(.)", r"\1", s[1:-1])


def _call_args(code, open_paren):
    """Return `(args_list, end_index)` for a balanced `(...)` call, skipping strings and comments."""
    n = len(code)
    depth = 0
    args, start = [], open_paren + 1
    i = open_paren
    while i < n:
        ch = code[i]
        if ch == '"':
            m = _SV_STRING_RE.match(code, i)
            i = m.end() if m else i + 1
            continue
        if ch == "/" and i + 1 < n and code[i + 1] == "/":
            nl = code.find("\n", i + 2)
            i = n if nl == -1 else nl + 1
            continue
        if ch == "/" and i + 1 < n and code[i + 1] == "*":
            end = code.find("*/", i + 2)
            i = n if end == -1 else end + 2
            continue
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
            if depth == 0:
                args.append(code[start:i])
                return args, i + 1
        elif ch == "," and depth == 1:
            args.append(code[start:i])
            start = i + 1
        i += 1
    return None, open_paren


def lint_plusargs(source, *, allowed_prefixes=("seed",), filename="tb.sv"):
    """Reject any plusarg call whose first argument is not a single plain SV string literal with an allowed prefix."""
    cleaned = strip(source, keep_strings=True, attrs=True)
    problems = []
    n = len(cleaned)
    for m in _PLUSARG_CALL_RE.finditer(cleaned):
        if m.group("str") is not None or m.group("comment") is not None:
            continue
        kind = m.group("kind")
        i = m.end()
        while i < n and cleaned[i].isspace():
            i += 1
        if i >= n or cleaned[i] != "(":
            problems.append(f"{filename} calls ${kind}$plusargs without a parenthesized argument list")
            continue
        args, _ = _call_args(cleaned, i)
        if not args:
            problems.append(f"{filename} has an unterminated ${kind}$plusargs call")
            continue
        lit = _decode_sv_literal(args[0])
        if lit is None:
            problems.append(
                f"{filename} passes a non-literal expression to ${kind}$plusargs "
                f"(must be a bare string literal starting with {', '.join(allowed_prefixes)})"
            )
            continue
        if not any(lit.startswith(p) for p in allowed_prefixes):
            problems.append(f"{filename} reads disallowed plusarg {lit!r} via ${kind}$plusargs")
    return problems


def bridge_nonce(text, pkg_name, nonce_sym):
    """Rewrite withheld monitor/harness nonce plusarg reads to the per-build private DPI getter."""
    out = []
    last = 0
    n = len(text)
    for m in _PLUSARG_CALL_RE.finditer(text):
        if m.group("str") is not None or m.group("comment") is not None:
            continue
        kind = m.group("kind")
        i = m.end()
        while i < n and text[i].isspace():
            i += 1
        if i >= n or text[i] != "(":
            continue
        args, end = _call_args(text, i)
        if not args:
            continue
        lit = _decode_sv_literal(args[0])
        if lit is None:
            continue
        if kind == "value" and len(args) >= 2 and lit.startswith("nonce="):
            fmt = lit[6:].replace("\\", "\\\\").replace('"', '\\"')
            dst = args[1].strip()
            out.append(text[last:m.start()])
            out.append(f'($sscanf({pkg_name}::{nonce_sym}(), "{fmt}", {dst}) > 0)')
            last = end
        elif kind == "test" and (lit == "nonce" or lit.startswith("nonce=")):
            out.append(text[last:m.start()])
            out.append(f'({pkg_name}::{nonce_sym}() != "")')
            last = end
    if last == 0:
        return text
    out.append(text[last:])
    return "".join(out)


def strip(text, keep_strings=False, attrs=False):
    """The text without comments, its strings blanked unless keep_strings, and without `(* ... *)` attributes when
    attrs. Comments and strings go in one pass, so `"//"` or `/*` in a normal or triple-quoted string hides no code."""
    def one(m):
        s = m.group(0)
        return (s if keep_strings else '""') if s[0] == '"' else " "
    s = re.sub(rf"{STRING}|//[^\n]*|/\*.*?\*/", one, text, flags=re.S)
    if attrs:
        # leave `@(*)` event controls alone; only strip after preprocessing so a dead `ifdef cannot hide a directive in `(*`
        s = re.sub(rf"{STRING}|\(\*(?!\s*\)).*?\*\)", lambda m: m.group(0) if m.group(0)[0] == '"' else " ", s, flags=re.S)
    return s


def closing(text, i):
    """The index after the bracket that closes the one at text[i]."""
    pair = {"(": ")", "[": "]"}[text[i]]
    depth = 0
    for j in range(i, len(text)):
        if text[j] == text[i]:
            depth += 1
        elif text[j] == pair:
            depth -= 1
            if depth == 0:
                return j + 1
    return len(text)


def _assert_action(code, end):
    """Locate a bare assertion terminator or its else, never an else inside a pass action."""
    direct = re.compile(r"\s*(else(?![\w$])|;)").match(code, end)
    if direct:
        return direct
    # A pass action may precede the else. Skip whole blocks or simple calls, never
    # search ahead for an arbitrary else (e.g. the one belonging to a nested if).
    block = re.compile(r"\s*begin(?![\w$])").match(code, end)
    if block:
        depth = 1
        for token in re.compile(r"(?<![\w$])(begin|end)(?![\w$])").finditer(code, block.end()):
            depth += 1 if token[1] == "begin" else -1
            if depth == 0:
                end = token.end()
                break
    else:
        call = re.compile(r"\s*(?!if\b|for\b|while\b|repeat\b|assert\b)[\w$]+\s*\(").match(code, end)
        if not call:
            return None
        semi = re.compile(r"\s*;").match(code, closing(code, call.end() - 1))
        if not semi:
            return None
        end = semi.end()
    return re.compile(r"\s*(else)(?![\w$])").match(code, end)


def instrument_monitor(text, pkg, nonce_sym):
    """Mark only grader-owned monitor failures, before Verilator can abort on $error."""
    # The hook returns zero, so the original diagnostic remains a single conditional action.
    hook = f"if ({pkg}::{nonce_sym}_illegal()) ; else "
    return re.sub(rf'{STRING}|//[^\n]*|/\*.*?\*/|(?<![\w$])\$(?:error|fatal)\b',
                  lambda m: hook + m[0] if m[0].startswith("$") else m[0], text, flags=re.DOTALL)


def instrument_assertions(text, pkg, nonce_sym):
    """Instrument the failure action, not the predicate (which may be temporal or vacuous)."""
    # Keep offsets into the preprocessed source while balancing nested property expressions.
    code = re.sub(rf"{STRING}|//[^\n]*|/\*.*?\*/", lambda m: " " * len(m[0]), text, flags=re.DOTALL)
    # The private call returns zero. Its empty then arm keeps the original else statement
    # intact, including named blocks, nested conditionals and their dangling elses.
    hook = f" else if ({pkg}::{nonce_sym}_failed()) ; "
    out, start = [], 0
    actions = []
    for m in re.finditer(r"(?<![\w$])assert\b\s*(?:(?:property|final)\s*|#\s*0\s*)?\(", code):
        action = _assert_action(code, closing(code, m.end() - 1))
        if action:
            actions.append((action.start(1), action[1]))
    for end, token in sorted(actions):
        out.extend((text[start:end], hook))
        if token == ";":
            out.append("else $error")
        start = end
    out.append(text[start:])
    return "".join(out)


def instances(code, module):
    """The instance names of every instantiation of `module`, parameter lists of any depth, `a (..), b (..)` lists."""
    def ws(i):
        while i < len(code) and code[i].isspace():
            i += 1
        return i
    names = []
    for m in re.finditer(rf"\b{re.escape(module)}\b", code):
        i = ws(m.end())
        if i < len(code) and code[i] == "#":
            i = ws(i + 1)
            if i < len(code) and code[i] == "(":
                i = closing(code, i)
        while True:
            n = re.match(r"\s*([A-Za-z_]\w*)\s*", code[i:])
            if not n:
                break
            name, i = n.group(1), i + n.end()
            while i < len(code) and code[i] == "[":
                i = ws(closing(code, i))
            if i >= len(code) or code[i] != "(":
                break
            names.append(name)
            i = ws(closing(code, i))
            if i >= len(code) or code[i] != ",":
                break
            i += 1
    return names


def header(text, module):
    """The ANSI header of `module` (`module m #(...) (...);`), its parameter names and its ports by direction."""
    m = re.search(rf"\bmodule\s+{re.escape(module)}\b", text)
    i = m.end()
    params = []
    rest = re.match(r"\s*#\s*\(", text[i:])
    if rest:
        p = i + rest.end() - 1
        i = closing(text, p)
        kind = "parameter"
        for item in split_top(text[p + 1:i - 1]):
            kw = re.match(r"\s*(parameter|localparam)\b", item)
            kind = kw.group(1) if kw else kind
            name = re.search(r"([A-Za-z_]\w*)\s*(\[[^\]]*\]\s*)*=", item)
            if kind == "parameter" and name:
                params.append(name.group(1))
    p = i + re.match(r"\s*\(", text[i:]).end() - 1
    i = closing(text, p)
    end = i + re.match(r"\s*;", text[i:]).end()
    ports, direction = [], None
    for item in split_top(text[p + 1:i - 1]):
        d = re.match(r"\s*(input|output|inout)\b", item)
        direction = d.group(1) if d else direction
        if direction not in ("input", "output"):
            raise SystemExit(f"{module}: port `{item.strip()}`: the wrapper takes input and output ports of an ANSI header only")
        name = re.findall(r"[A-Za-z_]\w*", re.sub(r"\[[^\]]*\]|=.*", " ", item, flags=re.S))[-1]
        ports.append((direction, name))
    return text[m.start():end], params, ports


def split_top(text):
    out, depth, cur = [], 0, ""
    for ch in text:
        depth += ch in "([{"
        depth -= ch in ")]}"
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    return [c for c in out + [cur] if c.strip()]


def defined(text):
    return re.findall(r"\b(?:module|macromodule|interface|program|package)\s+(?:automatic\s+|static\s+)?([A-Za-z_]\w*)", strip(text))


class Grading:
    def __init__(self, root, per_design, replay):
        self.t0 = time.monotonic()
        self.per_design = per_design
        self.tests = os.path.join(root, "tests")
        self.spec = json.load(open(os.path.join(self.tests, "sv.json")))
        s = self.spec
        self.out = os.path.join(root, "out", "reward.json")
        self.verif = os.path.join(root, s["verif"].lstrip("/"))
        self.dut, self.run_s, self.build_s = s["dut"], s["budget"]["run_s"], s["budget"]["build_s"]
        self.work = tempfile.mkdtemp(prefix="svverif-")
        self.drop = []
        if os.geteuid() == 0:
            import pwd
            u = pwd.getpwnam("bench")
            self.uid, self.gid = u.pw_uid, u.pw_gid
            self.drop = ["setpriv", "--reuid", str(u.pw_uid), "--regid", str(u.pw_gid), "--clear-groups",
                         "--inh-caps=-all", "--no-new-privs"]
            os.chmod(self.work, 0o711)
            # the bench user may pass through the shared temp folders and create nothing there: no file outlives a run
            for shared in ("/tmp", "/var/tmp", "/dev/shm"):
                if os.path.isdir(shared):
                    os.chmod(shared, 0o1771)
        self.checks, self.missed, self.flags = {}, {}, []
        self.counters, self.info = {}, {}
        self.category, self.stopped = None, None
        draw = lambda n: [(secrets.randbelow(2**31 - 1) + 1, secrets.randbelow(2**31 - 1) + 1) for _ in range(n)]
        self.seeds = [tuple(x) for x in replay["seeds"]] if replay else draw(s["seeds"])
        self.hseeds = [tuple(x) for x in replay["harness_seeds"]] if replay else draw(s["harness_seeds"])

    # ---------------- processes ----------------

    def left(self):
        return DEADLINE_S - (time.monotonic() - self.t0)

    def folder(self):
        """An empty folder the bench user owns, under a name that says nothing about what it is for."""
        path = tempfile.mkdtemp(prefix="w", dir=self.work)
        if self.drop:
            os.chown(path, self.uid, self.gid)
        return path

    def sh(self, argv, cwd, limit, merge=True, cpu=None):
        """(exit status, output, timed out on `limit`, seconds), run as the bench user in cwd with at most `cpu` CPU
        seconds; stdout alone unless merge or it failed. TooSlow when the deadline cuts it, or once one part of the
        grading has been found too slow."""
        budget = min(limit, self.left())
        if budget <= 0 or self.stopped:
            raise TooSlow(self.stopped or f"the grading passed its {DEADLINE_S} s deadline")
        env = {"PATH": os.environ["PATH"], "HOME": cwd, "TMPDIR": cwd, "LC_ALL": "C"}
        limit_cpu = (lambda: resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))) if cpu else None
        t = time.monotonic()
        p = subprocess.Popen(self.drop + argv, cwd=cwd, env=env, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT if merge else subprocess.PIPE,
                             text=True, errors="replace", start_new_session=True, preexec_fn=limit_cpu)
        try:
            out, err = p.communicate(timeout=budget)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            out, err = p.communicate()
            if budget < limit or self.left() <= 1:
                raise TooSlow(f"the grading passed its {DEADLINE_S} s deadline")
            return -1, out + (err or ""), True, time.monotonic() - t
        return p.returncode, out + (err or "" if p.returncode else ""), False, time.monotonic() - t

    def preprocess(self, path, source=None):
        """`verilator -E -P` with the build's flags, of one file; by the bench user for the agent's: (text, None) or (None, why)."""
        if source is None:
            r = subprocess.run(PREPROCESS + [path], cwd=self.work, capture_output=True, text=True, errors="replace", check=False)
            return (r.stdout, None) if r.returncode == 0 else (None, (r.stdout + r.stderr)[-1500:])
        d = self.folder()
        src = self.put(d, os.path.basename(path), source, resetall=False)
        rc, out, _, _ = self.sh(PREPROCESS + [src], d, 60, merge=False)
        shutil.rmtree(d)
        return (out, None) if rc == 0 else (None, out[-1500:])

    # ---------------- lint ----------------

    def agent_files(self):
        s = self.spec
        files = [("pkg.sv", None)] if os.path.lexists(os.path.join(self.verif, "pkg.sv")) else []
        return files + [(s["sva"], s["sva_module"]), (s["tb"], s["tb_top"])]

    def lint(self, reserved, stub):
        """Problems with the agent's files, and their preprocessed text, which is what gets compiled."""
        found, pre = [], {}
        for name, top in self.agent_files():
            path = os.path.join(self.verif, name)
            # Read once as the grader; never follow submitted links or inherit file permissions.
            if os.path.islink(self.verif) or not stat.S_ISREG(os.lstat(path).st_mode):
                found.append(f"{name} must be a regular file in the submission directory")
                continue
            try:
                with open(path, errors="replace", opener=lambda p, flags: os.open(p, flags | os.O_NOFOLLOW)) as f:
                    source = f.read()
            except PermissionError as e:
                found.append(f"{name} is unreadable: {e}")
                continue
            raw = strip(source)
            bad = [f"{name} uses `{d}" for d in sorted(set(re.findall(r"`\s*(\w*)", raw)) - RAW_DIRECTIVES_OK) if d]
            if bad:
                found += bad
                continue
            text, why = self.preprocess(path, source)
            if text is None:
                found.append(f"{name} does not preprocess: {why}")
                continue
            pre[name] = text
            code, with_strings = strip(text, attrs=True), strip(text, keep_strings=True, attrs=True)
            found += [f"{name} has the metacomment /*verilator {m}" for m in sorted(set(re.findall(r"/\*\s*verilator\s+(\w+)", text)))
                      if not m.startswith("lint_")]
            found += [f"{name} uses `{d} after preprocessing" for d in sorted(set(re.findall(r"`\s*(\w*)", code)) - DIRECTIVES_OK)]
            found += [f"{name} calls {t}" for t in sorted(set(re.findall(r"\$[\w$]*", code)) - TASKS_OK)]
            found += [f"{name} has {why}" for pat, why in BANNED if re.search(pat, code)]
            if top and not re.search(rf"\bmodule\s+{re.escape(top)}\b", code):
                found.append(f"{name} does not define module {top}")
            found += [f"{name} defines {m}, a name the design or the grader uses" for m in defined(code) if m in reserved]
            if re.search(rf"\b{re.escape(self.dut)}\s*\.", code):
                found.append(f"{name} has a hierarchical name through {self.dut}")
            for inst in sorted(set(instances(code, self.dut))):
                if re.search(rf"\b{re.escape(inst)}\s*(\[[^\]]*\]\s*)*\.\s*[A-Za-z_]", code):
                    found.append(f"{name} has a hierarchical name into the design instance {inst}: pins only")
            found += lint_plusargs(with_strings, filename=name)
        if found:
            return found, pre
        d = self.folder()
        srcs = [self.put(d, "stub.sv", stub)] + [self.put(d, n, pre[n]) for n, _ in self.agent_files()]
        rc, log, _, _ = self.sh(["verilator", "--lint-only", *FLAGS, "--top-module", self.spec["tb_top"], *srcs], d, 300)
        if rc:
            found.append(f"the bench does not elaborate against a {self.dut} with the design's pins and nothing inside "
                         f"(a hierarchical name into the design, or it does not compile): {log[-1500:]}")
        shutil.rmtree(d)
        return found, pre

    def put(self, d, name, text, resetall=True):
        path = os.path.join(d, name)
        with open(path, "w") as f:
            f.write(("`resetall\n" if resetall else "") + text)
        if self.drop:
            os.chmod(path, 0o600)
            os.chown(path, self.uid, self.gid)
        return path

    # ---------------- builds ----------------

    def _priv(self):
        sfx = secrets.token_hex(6)
        pkg = "dop_priv__d0"
        d_sym = f"dop_priv_dut_{sfx}__d0"
        n_sym = f"dop_priv_nonce_{sfx}__d0"
        priv_sv = (
            f"package {pkg};\n"
            f'    import "DPI-C" function int unsigned {d_sym}();\n'
            f'    import "DPI-C" function string {n_sym}();\n'
            f'    import "DPI-C" function int {n_sym}_failed();\n'
            f'    import "DPI-C" function int {n_sym}_illegal();\n'
            f"endpackage\n"
        )
        return pkg, d_sym, n_sym, ("dop_priv__d0.sv", priv_sv)

    def build(self, files, top, extra=(), d_sym="dop_priv_dut__d0", n_sym="dop_priv_nonce__d0"):
        """Compile `files` ([(name, text)]) with the scrubbed C++ main as the bench user, then delete the sources and
        hand the build to root, so a run can neither read which design it got nor leave a file for the next run."""
        d = self.folder()
        src = os.path.join(d, "src")
        os.mkdir(src)
        if self.drop:
            os.chown(src, self.uid, self.gid)
        paths = [self.put(src, n, t) for n, t in files]
        cpp_text = SIM_MAIN_CPP.replace("__DOP_PRIV_DUT_SYM__", d_sym).replace("__DOP_PRIV_NONCE_SYM__", n_sym)
        sim_main = self.put(src, "sim_main.cpp", cpp_text, resetall=False)
        argv = (VFLAGS + list(extra) + ["--prefix", "Vtop", "--top-module", top,
                "-Mdir", os.path.join(d, "obj"), "-o", "sim"] + paths + [sim_main])
        rc, log, timed_out, secs = self.sh(argv, d, self.left())
        binary = None
        if rc == 0 and not timed_out:
            # Keep only the executable. Taking ownership of the 0700 build tree would
            # also take away bench's permission to traverse it on the next exec.
            built = os.path.join(d, "obj", "sim")
            binary = d + ".sim"
            meta = os.lstat(built)
            if os.path.islink(os.path.dirname(built)) or not stat.S_ISREG(meta.st_mode) or meta.st_nlink != 1:
                raise ValueError("the simulator build did not produce a regular executable")
            os.rename(built, binary)
            if self.drop:
                os.lchown(binary, 0, 0)
                os.chmod(binary, 0o111)
        shutil.rmtree(d)
        return binary, log[-1500:], secs

    def wrapper(self, ks, pkg_name, dut_sym):
        """Module `dut` with the gold's header holding the designs `ks`: private DPI getter picks whose pins it shows."""
        ins = [n for d, n in self.ports if d == "input"]
        outs = [n for d, n in self.ports if d == "output"]
        pars = ", ".join(f".{p}({p})" for p in self.params)
        w = [self.head,
             f"    int unsigned sel__d = {pkg_name}::{dut_sym}();",
             f"    initial if (!(sel__d inside {{{', '.join(map(str, ks))}}})) $fatal(1, \"dut=%0d is not in this build\", sel__d);"]
        for k in ks:
            w += [f"    wire [$bits({p})-1:0] {p}__d{k} = (sel__d == {k}) ? {p} : '0;" for p in ins]
            w += [f"    wire [$bits({p})-1:0] {p}__d{k};" for p in outs]
            conn = ", ".join(f".{p}({p}__d{k})" for p in ins + outs)
            w.append(f"    {self.dut}__d{k} {'#(' + pars + ') ' if pars else ''}u__d{k} ({conn});")
        for p in outs:
            e = "'0"
            for k in reversed(ks):
                e = f"(sel__d == {k}) ? {p}__d{k} : {e}"
            w.append(f"    assign {p} = {e};")
        return "\n".join(w + ["endmodule", ""])

    def design_text(self, k, keep_top):
        """Design k with each of its modules renamed <name>__d<k>; its top keeps the name `dut` when keep_top."""
        text = self.hidden[k]
        for m in defined(text):
            if not (keep_top and m == self.dut):
                text = re.sub(rf"\b{re.escape(m)}\b", f"{m}__d{k}", text)
        return text

    def jobs(self, ks, kind, direct, extra=()):
        """Build jobs (kind, ks, files, top, extra flags, wrapped, d_sym, n_sym) for the designs ks."""
        pkg_files = [("pkg.sv", self.pre["pkg.sv"])] if "pkg.sv" in self.pre else []
        sva = [(self.spec["sva"], self.pre[self.spec["sva"]])]

        def make_job(chunk, design_files, wrapped):
            pkg_name, d_sym, n_sym, priv_file = self._priv()
            if kind == "bench":
                packages = pkg_files
                mon = [(os.path.basename(p), instrument_monitor(bridge_nonce(self.monitor[p], pkg_name, n_sym), pkg_name, n_sym))
                       for p in self.spec["monitor"]]
                rest, top = mon + sva + [(self.spec["tb"], self.pre[self.spec["tb"]])], self.spec["tb_top"]
            else:
                packages = [(n, instrument_assertions(t, pkg_name, n_sym)) for n, t in pkg_files]
                rest = [(n, instrument_assertions(t, pkg_name, n_sym)) for n, t in sva]
                rest.append(("sva_harness.sv", bridge_nonce(self.harness, pkg_name, n_sym)))
                top = self.spec["sva_harness_top"]
            mid = design_files + ([("wrapper.sv", self.wrapper(chunk, pkg_name, d_sym))] if wrapped else [])
            return (kind, chunk, [priv_file] + packages + mid + rest, top, list(extra), wrapped, d_sym, n_sym)

        if direct:
            return [make_job([k], [(self.fname[k], self.design_text(k, True))], False) for k in ks]
        n = max(WRAPPERS, (len(ks) + MAX_WRAPPED - 1) // MAX_WRAPPED)
        chunks = [ks[c::n] for c in range(n) if ks[c::n]]
        return [make_job(chunk, [(self.fname[k], self.design_text(k, False)) for k in chunk], True) for chunk in chunks]

    def built(self, jobs):
        """Run the build jobs, JOBS at a time: {(kind, k): (binary or None, dut_args, log, seconds)}, and the jobs
        that build design by design the wrappers that did not build, so the design the bench fails with is known."""
        with cf.ThreadPoolExecutor(JOBS) as ex:
            done = list(ex.map(lambda j: self.build(j[2], j[3], j[4], j[6], j[7]), jobs))
        got, again = {}, []
        for (kind, ks, _, _, _, wrapped, _, _), (binary, log, secs) in zip(jobs, done):
            self.build_seconds.append(round(secs, 1))
            if binary is None and wrapped:
                self.flags.append(f"the {kind} wrapper of {len(ks)} designs did not build; built design by design: {log[-300:]}")
                again += self.jobs(ks, kind, direct=True)
                continue
            for k in ks:
                got[(kind, k)] = (binary, [f"--dop-dut={k}"] if wrapped else [], log, secs)
        return got, again

    # ---------------- runs ----------------

    def bench_run(self, binary, plus, seed, power, limit, cov=False):
        nonce, event = secrets.token_hex(8), secrets.token_hex(16)
        d = self.folder()
        argv = [binary, *plus, f"+seed={seed}", f"--dop-nonce={nonce}", f"--dop-event={event}",
                "+verilator+rand+reset+2", f"+verilator+seed+{power}"]
        covfile = os.path.join(d, "cov.dat")
        if cov:
            argv.append(f"+verilator+coverage+file+{covfile}")
        rc, out, timed_out, secs = self.sh(argv, d, limit, cpu=limit + 1)
        coverage = None
        if cov and os.path.isfile(covfile):
            coverage = os.path.join(self.work, f"cov-{nonce}.dat")
            shutil.copy(covfile, coverage)
        shutil.rmtree(d, ignore_errors=True)
        lines = [l.strip() for l in out.splitlines()]
        ends = {l.split()[2] for l in lines if l.startswith(f"FCOV_END {nonce} ") and len(l.split()) == 3}
        fcov = {}
        for l in lines:
            p = l.split()
            if len(p) == 5 and p[0] == "FCOV" and p[1] == nonce:
                fcov[f"{p[2]} {p[3]}"] = int(p[4])
        results = [l for l in lines if l.startswith("TB_RESULT")]
        illegal = f"INPUTS_ILLEGAL {event}" in lines
        if illegal:
            why = "input rule violation"
        elif timed_out or rc in (-signal.SIGXCPU, -signal.SIGKILL):
            why = f"ran past {limit} s"
        elif any(r != "TB_RESULT PASS" for r in results):
            why = next(r for r in results if r != "TB_RESULT PASS")[:300]
        elif any("%Error" in l for l in lines):
            why = next(l for l in lines if "%Error" in l)[:300]
        elif rc != 0:
            why = f"exit status {rc}"
        elif not results:
            why = "no TB_RESULT PASS line"
        elif not ends:
            why = f"no {self.dut} instance, or the run did not end with $finish (no FCOV_END)"
        else:
            why = None
        return {"accept": why is None, "illegal": illegal, "why": why, "seconds": round(secs, 2), "fcov": fcov, "coverage": coverage}

    def harness_run(self, binary, plus, seed, power):
        nonce, event = secrets.token_hex(8), secrets.token_hex(16)
        d = self.folder()
        limit = 2 * self.run_s
        rc, out, timed_out, secs = self.sh([binary, *plus, f"+seed={seed}", f"--dop-nonce={nonce}", "+verilator+rand+reset+2",
                                            f"--dop-event={event}", f"+verilator+seed+{power}"], d, limit, cpu=limit + 1)
        shutil.rmtree(d, ignore_errors=True)
        lines = [l.strip() for l in out.splitlines()]
        assertion_failed = f"SVA_FAILED {event}" in lines
        error = next((l[:300] for l in lines if "Assertion failed" in l or "%Error" in l), None)
        if timed_out or rc in (-signal.SIGXCPU, -signal.SIGKILL):
            why = f"ran past {limit} s"
        elif assertion_failed or error:
            why = error or "submitted assertion failed"
        elif rc != 0:
            why = f"exit {rc}"
        elif f"HARNESS_DONE {nonce}" not in lines:
            why = "no HARNESS_DONE"
        else:
            why = None
        return {"clean": why is None, "assertion_failed": assertion_failed, "why": why, "seconds": round(secs, 2)}

    def run(self, task):
        kind, k, binary, plus, s, p = task
        if kind == "harness":
            return self.harness_run(binary, plus, s, p)
        gold = self.designs[k][0] == "gold"
        r = self.bench_run(binary, plus, s, p, self.run_s if gold else 2 * self.run_s, cov=gold)
        if gold and r["why"] == f"ran past {self.run_s} s":
            self.stopped = f"gold's run at +seed={s} ran past the published {self.run_s} s budget"
            raise TooSlow(self.stopped)
        return r

    def judge(self, built):
        """Every design's verdict. Every run of every design, correct and wrong, at every seed, goes in one order drawn
        at random, so no run can tell from those before it which design it has."""
        tasks = []
        for k, b in built.items():
            for kind, seeds in (("bench", self.seeds), ("harness", self.hseeds)):
                if kind in b and b[kind][0] is not None:
                    tasks += [(kind, k, b[kind][0], b[kind][1], s, p) for s, p in seeds]
        secrets.SystemRandom().shuffle(tasks)
        with cf.ThreadPoolExecutor(JOBS) as ex:
            results = dict(zip([(t[0], t[1], t[4], t[5]) for t in tasks], ex.map(self.run, tasks)))
        per = {}
        for k, b in built.items():
            group, name = self.designs[k]
            correct = group in ("gold", "second")
            v = {"group": group}
            if "bench" in b:
                binary, _, log, _ = b["bench"]
                v["runs"] = [results[("bench", k, s, p)] for s, p in self.seeds] if binary else []
                if binary is None:
                    v["bench_build_error"] = log
                    if not correct:
                        self.flags.append(f"{name} does not build with the bench, which builds with gold: not counted as caught")
                v["accepted"] = bool(v["runs"]) and all(r["accept"] for r in v["runs"])
                v["inputs_legal"] = not any(r["illegal"] for r in v["runs"])
                v["caught"] = binary is not None and v["inputs_legal"] and not v["accepted"]
            if "harness" in b:
                hb, _, hlog, _ = b["harness"]
                v["harness"] = [results[("harness", k, s, p)] for s, p in self.hseeds] if hb else []
                if hb is None:
                    v["harness_build_error"] = hlog
                    if not correct:
                        self.flags.append(f"{name}: the harness does not build with the assertions, which build with gold: no assertion kill")
                v["sva_clean"] = bool(v["harness"]) and all(r["clean"] for r in v["harness"])
                v["sva_kill"] = any(r["assertion_failed"] for r in v["harness"])
            per[name] = v
        return per

    # ---------------- the grade ----------------

    def grade(self):
        s = self.spec
        if not s.get("monitor"):
            raise SystemExit("sv.json must specify at least one bench monitor")
        self.designs, self.hidden = [], []
        for group in GROUPS:
            d = os.path.join(self.tests, "duts", group)
            names = sorted(f for f in os.listdir(d) if f.endswith((".v", ".sv"))) if os.path.isdir(d) else []
            if group in ("gold", "second", "naive", "mutants") and not names:
                raise SystemExit(f"/tests/duts/{group}/ holds no design")
            for f in names:
                text, why = self.preprocess(os.path.join(d, f))
                if text is None or self.dut not in defined(text):
                    raise SystemExit(f"/tests/duts/{group}/{f} does not define module {self.dut}: {why or ''}")
                self.designs.append((group, "gold" if group == "gold" else f"{group}/{os.path.splitext(f)[0]}"))
                self.hidden.append(text)
        if [g for g, _ in self.designs].count("gold") != 1:
            raise SystemExit("/tests/duts/gold/ has to hold exactly one design")
        self.head, self.params, self.ports = header(self.hidden[0], self.dut)
        # each design is compiled from a file with a name that says nothing about its group
        self.fname = [f"dut_{secrets.token_hex(6)}.sv" for _ in self.designs]
        self.monitor = {}
        for p in s["monitor"]:
            self.monitor[p], why = self.preprocess(os.path.join(self.tests, p))
            if why is not None:
                raise SystemExit(f"{p}: {why}")
        self.harness, why = self.preprocess(os.path.join(self.tests, s["sva_harness"]))
        assert why is None, f"{s['sva_harness']}: {why}"
        reserved = {self.dut} | {m for t in [self.harness, *self.monitor.values()] for m in defined(t)}

        missing = [n for n, _ in self.agent_files() if not os.path.isfile(os.path.join(self.verif, n))]
        names = CHECKS
        if missing:
            self.checks["lint"], self.missed["lint"] = False, f"missing from {s['verif']}: {', '.join(missing)}"
            self.category = "no_answer_file"
        else:
            problems, self.pre = self.lint(reserved, self.head + "\nendmodule\n")
            self.checks["lint"] = not problems
            if problems:
                self.missed["lint"] = "; ".join(problems)
                self.category = "build_failed"
        if not self.checks["lint"]:
            for n in names:
                self.checks[n], self.missed[n] = False, "not run: the bench failed lint"
            return self.result()

        self.build_seconds = []
        ks = list(range(len(self.designs)))
        others = ks[1:]
        checked = [k for k in others if self.designs[k][0] != "stored"]
        gold = self.jobs([0], "bench", direct=True, extra=["--coverage-line"])[0]
        t = time.monotonic()
        got, again = self.built([gold] + self.jobs([0], "harness", direct=True)
                                + self.jobs(others, "bench", self.per_design) + self.jobs(checked, "harness", self.per_design))
        binary, _, log, secs = got[("bench", 0)]
        if secs > self.build_s:
            raise TooSlow(f"the bench took {secs:.0f} s to build with gold, past the published {self.build_s} s budget")
        if binary is None:
            self.category = "build_failed"
            self.checks["gold_accepted"], self.missed["gold_accepted"] = False, f"the bench does not build with gold: {log}"
            for n in names[1:]:
                self.checks[n], self.missed[n] = False, "not run: the bench does not build with gold"
            return self.result()
        if again:
            more, _ = self.built(again)
            got.update(more)
        self.info["build_wall_seconds"] = round(time.monotonic() - t, 1)
        built = {k: {kind: got[(kind, k)] for kind in ("bench", "harness") if (kind, k) in got} for k in ks}
        per = self.judge(built)
        # A run cut behind a wrapper is no verdict: the wrapper evaluates every design of its chunk, so it runs
        # slower than the design alone. Each design with such a cut is built alone and judged again.
        cut = lambda runs: any((r["why"] or "").startswith("ran past") for r in runs)
        redo_b = [k for k in others if ("bench", k) in got and got[("bench", k)][1]
                  and per[self.designs[k][1]]["inputs_legal"] and cut(per[self.designs[k][1]]["runs"])]
        redo_h = [k for k in checked if ("harness", k) in got and got[("harness", k)][1]
                  and cut(per[self.designs[k][1]].get("harness", []))]
        if redo_b or redo_h:
            redo = sorted(set(redo_b) | set(redo_h))
            self.flags.append(f"{len(redo)} designs cut behind a wrapper, judged again built alone")
            t_redo = time.monotonic()
            more, _ = self.built(self.jobs(redo_b, "bench", True) + self.jobs(redo_h, "harness", True))
            self.info["build_wall_seconds"] = round(self.info["build_wall_seconds"] + time.monotonic() - t_redo, 1)
            rebuilt = {k: {kind: more[(kind, k)] for kind in ("bench", "harness") if (kind, k) in more} for k in redo}
            for name, v in self.judge(rebuilt).items():
                per[name].update(v)
        return self.score(per)

    def score(self, per):
        s = self.spec
        by = lambda g: {n: v for n, v in per.items() if v["group"] == g}
        gold, second, naive, muts, stored = (by(g) for g in GROUPS)
        gold = gold["gold"]
        first = lambda v, key, ok: next((r["why"] for r in v.get(key, []) if not r[ok]), None) or v.get(
            "bench_build_error" if key == "runs" else "harness_build_error", "not run")
        self.checks["gold_accepted"] = gold["accepted"]
        if not gold["accepted"]:
            self.missed["gold_accepted"] = first(gold, "runs", "accept")
        bad = {n: first(v, "runs", "accept") for n, v in second.items() if not v.get("accepted")}
        self.checks["second_accepted"] = bool(second) and not bad
        if bad:
            self.missed["second_accepted"] = f"rejected {len(bad)} of {len(second)} other correct designs, e.g. " + \
                "; ".join(f"{n}: {w}" for n, w in list(bad.items())[:3])
        fires = {n: first(v, "harness", "clean") for n, v in {"gold": gold, **second}.items() if not v.get("sva_clean")}
        self.checks["sva_silent"] = not fires
        if fires:
            self.missed["sva_silent"] = "the assertions fire on a correct design under the grader's traffic: " + \
                "; ".join(f"{n}: {w}" for n, w in list(fires.items())[:3])

        violations = [n for n, v in per.items() if not v["inputs_legal"]]
        self.checks["inputs_legal"] = not violations
        if violations:
            self.missed["inputs_legal"] = "input rule violation on " + ", ".join(violations)

        wrong = {**naive, **muts}
        nc = sum(v.get("caught", False) for v in naive.values())
        mc = sum(v.get("caught", False) for v in muts.values())
        sc = sum(v.get("sva_kill", False) for v in wrong.values())
        nk, mk, sk = nc / len(naive), mc / len(muts), sc / len(wrong)
        self.checks["naive_caught"] = nc == len(naive)
        if nc < len(naive):
            self.missed["naive_caught"] = f"{nc} of {len(naive)}; missed " + ", ".join(sorted(n for n, v in naive.items() if not v.get("caught")))
        self.checks["mutants_caught"] = mk >= s["mutant_share"]
        if mk < s["mutant_share"]:
            self.missed["mutants_caught"] = f"{mc} of {len(muts)}, under {s['mutant_share']:.0%}; missed " + \
                ", ".join(sorted(n for n, v in muts.items() if not v.get("caught")))
        need = s.get("sva_share", 0.5)
        self.checks["sva_caught"] = sk >= need
        if sk < need:
            self.missed["sva_caught"] = f"the assertions alone catch {sc} of {len(wrong)} wrong designs, under {need:.0%}"

        vectors = [json.dumps(r["fcov"], sort_keys=True) for r in gold.get("runs", []) if r["accept"]]
        self.checks["seed_used"] = len(vectors) < 2 or len(set(vectors)) > 1
        if not self.checks["seed_used"]:
            self.missed["seed_used"] = f"gold's functional coverage is the same at all {len(vectors)} seeds: the bench ignores +seed"

        hit = {}
        for r in gold.get("runs", []):
            for key, n in r["fcov"].items():
                hit[key] = hit.get(key, 0) + n
        tags = s.get("fcov_tags") or sorted({k.split(" ")[0] for k in hit})
        bins = sorted({k.split(" ", 1)[1] for k in hit})
        pairs = [f"{t} {b}" for t in tags for b in bins]
        fc = round(sum(hit.get(p, 0) > 0 for p in pairs) / len(pairs), 3) if pairs else 0.0
        lc = self.line_coverage([r["coverage"] for r in gold.get("runs", []) if r["coverage"]])
        self.counters.update(
            naive_caught=nc, naive=len(naive), mutants_caught=mc, mutants=len(muts), sva_kills=sc, sva_targets=len(wrong),
            stored_caught=sum(v.get("caught", False) for v in stored.values()), stored=len(stored),
            fcov_share=fc, line_share=(lc or {}).get("line_share") or 0.0)
        self.info["coverage"] = {"functional_share": fc, "bins": len(bins), "tags": tags,
                                 "missed": [p for p in pairs if not hit.get(p)][:40], "line": lc}
        self.info["designs"] = {n: {"group": v["group"], "accepted": v["accepted"], "caught": v["caught"],
                                    "inputs_legal": v["inputs_legal"],
                                    "why": first(v, "runs", "accept") if not v["accepted"] else None,
                                    **({"sva_clean": v["sva_clean"]} if "sva_clean" in v else {}),
                                    "seconds": [r["seconds"] for r in v["runs"]]} for n, v in per.items()}
        self.info["scores"] = {"naive_share": round(nk, 3), "mutant_share": round(mk, 3), "sva_share": round(sk, 3)}
        return self.result(paid=0.4 * nk + 0.4 * mk + 0.2 * sk)

    def line_coverage(self, files):
        if not files:
            return None
        info = os.path.join(self.work, "cov.info")
        subprocess.run(["verilator_coverage", "--write-info", info] + files, capture_output=True, text=True, check=True)
        lines, cur = {}, False
        for l in open(info):
            l = l.strip()
            if l.startswith("SF:"):
                cur = os.path.basename(l[3:]) == self.fname[0]
            elif cur and l.startswith("DA:"):
                n, c = l[3:].split(",")[:2]
                lines[int(n)] = max(lines.get(int(n), 0), int(c))
        hit = sum(c > 0 for c in lines.values())
        return {"lines": len(lines), "lines_hit": hit, "line_share": round(hit / len(lines), 3) if lines else None}

    def result(self, paid=0.0, reason=None, why=None):
        must = ["lint", "gold_accepted", "second_accepted", "inputs_legal", "sva_silent", "seed_used"]
        if reason:
            for n in ["lint", *CHECKS]:
                if n not in self.checks:
                    self.checks[n], self.missed[n] = False, f"not decided: {why}"
        failed = sorted(k for k, v in self.checks.items() if not v)
        strict = bool(self.checks) and not failed and reason is None
        reward = 0.0 if reason or any(not self.checks.get(m) for m in must) else round(paid, 3)
        if reward == 1.0 and not strict:
            reward = 0.99
        if reason:
            category = "budget_breach"
            self.info.update(reason=reason, why=why)
        elif strict:
            category = None
        else:
            category = self.category or "tests_failed"
        self.info.update(checks=sorted(self.checks), failed=failed, missed={k: self.missed.get(k, "") for k in failed},
                         must=must, flags=self.flags, seeds=self.seeds, harness_seeds=self.hseeds,
                         runtime={"wall_seconds": round(time.monotonic() - self.t0, 1),
                                  "builds": len(getattr(self, "build_seconds", [])),
                                  "build_seconds_sum": round(sum(getattr(self, "build_seconds", [])), 1),
                                  "per_design": self.per_design, "jobs": JOBS})
        self.counters["checks_passed"] = sum(self.checks.values())
        self.counters["checks"] = len(self.checks)
        return {"reward": reward, "strict_pass": strict, "failure_category": category,
                "counters": self.counters, "info": self.info}


if __name__ == "__main__":
    main()
