Grader kit for "Timing constraints · OpenSTA (sky130)" tasks
=============================================================

Put these in your task's verifier/ folder, beside your plan.json, netlist/, reference/ and probes/:
  sdcgrade.py     the grader: runs OpenSTA on your netlists with the hand-in SDC and scores the checks in plan.json
  sdcg.tcl        the SDC reader (Tcl safe interpreter, allow list) and the measurements
  report.py       calls sdcgrade.py on the hand-in and writes /out/reward.json (set the SDC path); DOP fixes that
                  file name and its "reward" field, which holds the score
  verifier.Dockerfile   use it as verifier/Dockerfile

Tools for building the task (run them inside the environment's image):
  synth.sh <rtl dir> <top> <out.v> [abc delay target ps]
                  Yosys synthesis to sky130_fd_sc_hd with the hierarchy kept, then readable names
                  (rename_netlist.py: flops named after their register, cnt_q_reg_3_).
  make_probe.py <netlist.v> <out.v> <module> <in|out> <instance> <pin> <ncells>
                  a probe netlist: a chain of sky130_fd_sc_hd__dlygate4sd3_1 (about 0.54 ns each at tt) inserted
                  in front of one input pin ("in") or after one output pin ("out"). Only that connection changes.
  refcheck.py <plan.json> <sdc dir> <out.csv>
                  grades every *.sdc in a folder (your gold, alternatives and wrong answers) and prints a table.

plan.json (see plan.example.json, an illustration for a made-up UART block)
------------------------------------------------------------------------------
top, netlist, reference_sdc     your design and your reference SDC
families                        a name and a period (ns) for each clock family; clocks are matched by period
                                within 15 %, so name them by what they are, not by SDC name
ports                           timed_inputs, timed_outputs, untimed_inputs, untimed_outputs, clock_outputs
checks                          each with id, part (complete | accurate | safe | over), kind and an "about" line
Check kinds:
  loads_clean, clocked, endpoints, io_complete, untimed, env_present      completeness
                  loads_clean fails when the reader refused or could not run any command (one outside the allow
                  list, such as set_disable_timing, or an exception with no -from, -through or -to, which OpenSTA
                  would only warn about and ignore). A hand-in that fails loads_clean scores 0, whatever else
                  passes: a constraint file the flow only partly reads is not a sign-off.
  clock_set       pins, expect [[period, rise, fall], ...], tol, generated: the clocks reaching those registers
  budget          spec (find_timing_paths arguments), tol: setup and hold budget against the reference's
  io              side in | out | path, family, ports or spec, minmax, ref, band, what: the effective external
                  delay (or path-delay bound), worked back from the budget the SDC gives, inside the band
  env_value       ports, tol_rel: input slews and output loads against the reference's
  probe           netlist, spec, what: on the probe netlist the hand-in must report a violation at the endpoint
  timed_pairs     tol (0.15), allow_relax ([{"from": glob, "to": glob}]): no_hidden_paths, every startpoint-to-
                  endpoint path the reference SDC times, per launch and capture clock family, for setup and for hold,
                  stays timed under the hand-in, and no internal path is relaxed beyond the reference by more than
                  tol. The grader adds it after your last safe check if your plan does not name it.
  no_false_violations                    the delivered netlist meets every check under the hand-in
  not_edge_timed  spec: paths between unrelated clocks are cut or bounded, never timed against clock edges
  forbidden_pairs spec, pairs, need_families: no path timed between two clock families that never coexist

The score is the share of checks passed, or 0 if loads_clean fails; strict_pass is every check passed. Every
OpenSTA run is on the grader's own netlists, as user nobody, with a CPU limit; results are read from a file
the SDC cannot name.

What the grader catches, and what it does not
---------------------------------------------
An unjustified exception (a false path, clock group, case analysis, multicycle or max delay where the hardware
does not allow one) is caught by:
  - no_hidden_paths, on the whole design. From every register and input port, the worst path to each endpoint under
    each capture clock is taken with its launch and capture clock and its budget (required time minus launch time).
    Every (startpoint, endpoint, launch family, capture family) path the reference SDC times, for setup and for hold,
    must stay timed under the hand-in: a false path, clock group or case analysis that removes one fails, unless the
    reference leaves it untimed too, and so does a cut under one clock of a path another clock still times (one side
    of a clock mux). On internal paths the budget is checked one-sided: the hand-in's setup budget may not exceed the
    reference's by more than 0.15 ns, nor its hold budget fall below it by more than that, so a multicycle or max
    delay that gives an internal path more than the reference does fails too; tighter is allowed. Paths from or to a
    port are checked for presence only: every port's delay is already judged by the io checks, whose bands are as
    wide as your documents allow (where two readings are defensible, both are in the band), and a second port-budget
    test would fail answers those bands accept and count one port fault twice. In our own tasks,
    each of these fails it: a false path vcnt_reg_3_ -> vcnt_reg_4_, a 2-cycle multicycle with its hold adjustment
    on the same path, a false path from pix_b to vcnt_reg_4_/D, and a case analysis that signs off one panel only;
  - your probe netlists, on the paths you name (probe checks): the hand-in must still report each probe's violation;
  - the I/O budgets on every timed port (io checks): the worst paths from each timed input to the registers it
    reaches (up to 10,000 paths per input and clock) and to each timed output must keep their budget in the band;
  - the violations an exception creates anywhere on the delivered netlist (no_false_violations).
Not caught: a relaxation of an internal path under 0.15 ns; a relaxation of a port path inside its band; and, where
one startpoint reaches an endpoint from two launch clocks under the same capture clock, a cut of the less critical
launch clock (only the worst path per startpoint, endpoint and capture clock is compared).

allow_relax: if a valid hand-in may relax an internal path beyond your reference (an enable-qualified datapath a
multicycle may cover, where your reference times it single-cycle), list it in the check's allow_relax as
{"from": "<start glob>", "to": "<end glob>"}. Better still, write the reference with that multicycle.

Your reference SDC defines what is justified: every path it leaves untimed is one the hand-in may leave untimed
too, and every internal budget it gives is the most a hand-in may give, so cut and relax nothing in the reference
that the hardware does not allow. Probes are still worth adding on the paths your task turns on (a register the
old SDC cut that is now live, each crossing that needs a bound, the scope and length of each multicycle): their
failure names the path in the report, and they catch relaxations under the tolerance and on port paths. Probe a
multicycle path beyond its correct multiple, and never probe a path a valid multicycle could cover.
