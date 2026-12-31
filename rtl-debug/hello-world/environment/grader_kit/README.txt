Grader kit for "RTL debug" tasks
================================

What grades your task
---------------------
  report.py   the grader. Lints the design, runs your benches on Icarus Verilog 13 and on Verilator 5.048 at random
              power-up states, synthesizes the design with Yosys (generic gates), checks it for latches, simulates
              the synthesized netlist on the same benches, and scores the checks your rtl.json names. Read its
              docstring for every rule.
  seeds.py    replays every bench over a fixed range of stimulus seeds (default 0..199) on the RTL (Icarus and
              Verilator) and on the synthesized netlist (Verilator), for the seed log in references/steps.md. Same
              layout as report.py: python3 seeds.py <root> [first] [last].

The grader box is the brief's: do not upload a verifier/Dockerfile.

Files you upload into verifier/ (flat names, no folders)
--------------------------------------------------------
  report.py         copied from here, unedited
  rtl.json          the design files ("dut"), the top module, each bench with its parameters and checks, and "must"
                    (see rtl.example.json)
  your testbenches  each reads +nonce and +seed and prints `CHECK <nonce> <name> PASS|FAIL ...`, then `DONE <nonce>`,
                    as in the RTL design changes brief. They see only the top module's ports, and every scored event
                    is forced by a directed case, not left to random traffic.

Files the solver gets (under task/, which arrive in /app/data after hooks/setup.sh)
-----------------------------------------------------------------------------------
  task/rtl/<module>.v   the starter, one module per file, at least three modules; no comment in it may state the
                        wrong assumption behind the bug
  task/tb_smoke.v       the reproduction: on the starter it prints the failure, on a fix it passes
  task/Makefile         from Makefile.template (`make` runs the reproduction, `make check` lint and synthesis)
  hooks/setup.sh        setup.sh from here, unchanged

The answer paths
----------------
  A new draft's Correct answer is /app/answer.txt. In the builder's Correct answer step, set it to the first design
  file as the solver sees it (/app/data/rtl/<file>.v, not /app/data/task/...: setup.sh has moved it there) and add
  every other design file as a further answer. Only those files reach the grader; rtl.json's "dut" names the same
  paths. Do not add tb_smoke.v or the Makefile.

Checks and score
----------------
  must checks (fail one and the score is 0; they pay nothing):
    lint, elaborates, synthesizes, no_latch, netlist_sim, and everything in rtl.json's "must".
  For a debug task "must" holds what the starter already does right and must not lose, the check for the
  reproduction you hand the solver, and every throughput or latency promise of the text. This differs from the RTL
  design changes brief, where "must" only holds what the starter passes: here the starter fails the reproduction
  check, which is how the untouched starter scores 0.00.
  The other checks pay, one share each: the same root cause seen in other situations your text already covers,
  each one failing on the starter. You need at least 3 of them, and the grader refuses an rtl.json without them.

Time
----
  A bench run that hangs or crashes ends that bench's remaining runs. The whole grade stops at 780 s and writes the
  score of what ran. Keep one full grade of gold under half of that.

Before you hand in
------------------
  1. In Try the box: `make` on the starter shows the failure; `make check` passes on the starter. Use `make check` as
     the toolchain check command: on the starter `make` prints the failure on purpose.
  2. seeds.py on gold and on alt_b: zero failures over seeds 0..199, netlist included; put the table in
     references/steps.md.
  The builder has no slot for a second correct design: write alt_b like gold.py, upload it on screen 5.4 as
  verifier/alt_b.py, and put the score it got in the Correct answer slot in your note. Common mistakes are only
  for designs that score below 1.00.
  3. Verify: gold and alt_b 1.00; naive_a (the patch where the symptom shows) at most 0.25; any slower or
     serialized design that dodges the bug 0.00 on the throughput check in "must"; the untouched starter 0.00.
