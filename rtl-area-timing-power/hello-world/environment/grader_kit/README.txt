Grader kit for "RTL area, timing and power" tasks
=================================================

What grades your task
---------------------
  report.py     the grader. Runs your benches on Icarus Verilog 13 and Verilator 5.048 at random power-up states,
                synthesizes the design to sky130hd, simulates the synthesized netlist on the same benches, checks it
                for latches and unclocked registers, measures area, timing and (optionally) power, and scores the
                checks your rtl.json and ppa.json name. Read its docstring for every rule.
  ppa_flow.py   the measurement: Yosys synthesis to sky130hd (typical corner), OpenSTA timing under your SDC, and
                power from a gate-level run of your power testbench. The box already holds the same file at
                /app/data/ppa/ppa_flow.py, which the solver's `make ppa` runs.

The grader box is the brief's: do not upload a verifier/Dockerfile.

Files you upload into verifier/ (flat names, no folders)
--------------------------------------------------------
  report.py, ppa_flow.py   copied from here, unedited
  rtl.json                 the design files, each bench with its parameters and checks, and `must`
                           (see rtl.example.json)
  ppa.json                 the parameters to synthesize at, your SDC, the ABC delay target, the PPA checks and, if
                           you measure power, the power block with the GRADER's seed (see ppa.example.json)
  your SDC                 the file ppa.json names, e.g. constraint.sdc
  your testbenches         each reads +nonce and +seed and prints `CHECK <nonce> <name> PASS|FAIL ...`, then
                           `DONE <nonce>`, as in the RTL design changes brief. They see only the design's ports.
  tb_power.v               if you measure power (see tb_power.example.v): reads SEED, instantiates the top with no
                           parameter override, dumps the design's switching to power.vcd, prints POWER_DONE.
  alt_b.py                 your second correct design, kept for review. Verify scores only the Correct answer, so
                           put alt_b there for one Verify, note its score, and put gold back.

Files the solver gets (under task/, which arrive in /app/data after hooks/setup.sh)
-----------------------------------------------------------------------------------
  task/<design>.v          the starter
  task/tb_smoke.v          a short smoke test
  task/Makefile            from Makefile.template
  task/ppa/ppa.json        your ppa.json WITHOUT "checks", with the PUBLIC power seed (a different number)
  task/ppa/<your SDC>      the same SDC as in verifier/
  task/ppa/tb_power.v      the same power testbench as in verifier/, if you measure power
  hooks/setup.sh           setup.sh from here, unchanged

The answer path
---------------
  A new draft's Correct answer is /app/answer.txt. Set it in the builder's Correct answer step to the design file
  as the solver sees it, /app/data/<design>.v (not /app/data/task/...: setup.sh has moved it there), and add any
  other file the solver may change as a further answer. Only those files reach the grader; rtl.json's "dut" names
  the same paths.

Checks and score
----------------
  must checks (fail one and the score is 0; they pay nothing):
    lint, elaborates, synthesizes, no_latch, fully_timed, netlist_sim, and everything in rtl.json's "must".
  Put every check the starter already passes in "must", PPA checks included: the untouched starter scores 0.00.
  The score is the share of the other checks that pass. Several thresholds on one metric give partial credit.

PPA metrics a check can name
----------------------------
  area_um2, cells, flops                         after mapping to sky130hd
  wns_ns, tns_ns                                 setup slack under your SDC, before placement, ideal clocks
  power_uw, power_internal_uw, power_switching_uw, power_leakage_uw    with a power block

Before you hand in
------------------
  1. In Try the box: `make` and `make ppa` on the starter (make ppa under 60 s).
  2. `make ppa` on gold, alt_b and each wrong design, and on both power seeds if you measure power; put the table
     in references/steps.md. Keep every threshold 3 % or more away from gold's and alt_b's numbers.
  3. Verify: gold 1.00, every wrong design below 1.00, the untouched starter 0.00; alt_b 1.00 from its own Verify
     in the Correct answer (the brief's Designs section).
