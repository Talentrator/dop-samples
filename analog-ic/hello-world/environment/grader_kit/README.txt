Analog IC design changes | kit v2 | SKY130 / ngspice 47
========================================================

Build a circuit change, two working solutions and controls. Start with a
working original, retain measurable obligations, and write down which new
condition breaks it. Use one idea and one starting design per task.

Layout
------
* In the builder's task/ folder put design.spice, Makefile (rename
  Makefile.template), the public spice.json and matching tb_NAME.spice
  files. Use flat text filenames. No duplicate copies of tool scripts.
  Put setup.sh at hooks/setup.sh unchanged. In a locked box /app/data/task
  is staged into /app/data. Set the only answer to /app/data/design.spice.
* The solver has the tools under /app/data/spice/. From /app/data or /app
  use make for a smoke run, make spice for the public cases.
* The verifier upload is flat: report.py unchanged, the full spice.json,
  every tb_NAME.spice, and alt_b.py. No Dockerfile upload once locked.
  Use the correct-answer and common-mistake fields for gold.py and naive_*.py.
  Each answer script has exactly one statement, for example
      open("/app/data/design.spice","w").write("""<entire subcircuit>""")
  Include only the netlist between the triple quotes. Provide steps.md in
  references/. Do not include an answer under task/.
* For an author directory use environment/data/task/, references/,
  verifier/, hooks/ and agent/PROMPT.md. With the installed simulator and
  kit, run python3 verify_task.py --full TASK --search 20 --out audit.json.
  --full needs both public and private files. In the box use make spice.
  If working in the builder alone, verify alt_b once in the correct-answer
  field and restore gold before the final Verify. The reviewer repeats the
  full checks. For the built-in optional two-baseline sweep, supply a
  naive_template reference as appropriate (see below).

DUT
---
Use the flat .subckt dut ... format detailed in the brief, X devices only.
Four supported suffixes on the sky130_fd_pr__ prefix:
  nfet_01v8, pfet_01v8    D G S B, B tied to vss or vdd respectively
  cap_mim_m3_1           two plate pins
  res_high_po_0p35       terminals and body vss
Always give w= and l= (spaces around = are accepted). Geometry is in um when bare.
Use explicit single instances. See validate.py for the exact input grammar.

Fixture text
------------
Use spice.example.json with tb_demo.spice as a field example. The example
contains one cycle to illustrate syntax and is not an acceptable task alone.
A fixture name maps to tb_NAME.spice, a body fragment with no title, .end
or DUT call. The grader inserts one DUT, ideal 0 V pin ammeters and analysis
controls. Use the same external node names as DUT ports except vss = node 0.
Allowed cards:
  Vname node 0 positive_or_zero_value
  Vname node 0 PWL(0 value time value ... time value)
  Iname vdd bias_pin value
  Rname node node ohms
  Cname node node farads
Element and node names use letters, digits and underscore, letter first.
Reserve vs_ and d_. Use {rail} for VDD and rail-valued waveform levels.
No expressions, parameters, .control, internal probes or .meas. Bench
numbers use SPICE SI suffixes (m is milli, meg is mega). Voltage sources
other than VDD drive separate source nodes. Give each input exactly one
series resistance >=10 ohm from its ideal source. Baseline maps an input
to that source node. Every output needs a load capacitor to ground.
The allowed fixture ranges are 1 ohm..1 Gohm, 0.1 fF..1 uF, 0..1.95 V,
and up to 1 mA per bias source. Document each connection and load. A wire
or fixture that implements the requested function invalidates the task.

Specification
-------------
List every non-rail port exactly once in roles. Use distinct lowercase
identifiers. List every port except vss and outputs in power_pins. Specify
all six size limits, including explicit zeros. Each case selects one
fixture and one MOS corner (tt/ss/ff/sf/fs), temperature (-40..125 C)
and supply (1.62..1.90 V). No random mismatch. At most 64 cases and 200
checks per fixture. step_ns = tmax; stop_ns / step_ns <= 200000.
Use finite JSON numbers in the units below, no expressions or unit strings.

Each check names id, op, ns:[start,end] and one inclusive max or min.
Times are ns from simulation start or the optional event. An event names
a pin, edge (rise/fall) and 1-based index at half the case VDD. Use a
clean clock and test actual transition quality. For repeated clocks add
at_ns and radius_ns to event. Each event is anchored to its own nominal
time. Select the last crossing in that window, requiring the correct
starting and ending sides. This overrides global edge counting; index
then labels the cycle. Use both fields or neither. Windows are inclusive.
Signal names: PIN (V), i_PIN (A entering), p_PIN (W entering), err_PIN
(V relative to the source named in baseline), diff_P_Q (V, declare
"diff":[["P","Q"]] using actual lowercase pins), supply (W, sum of the
positive contributions from power_pins). Use no arbitrary expressions.

  hold_logic       high and low pin lists use 80% / 20% VDD. Returns the
                   start of the final sustained interval in ns from
                   window start. Require hold_ns and max. max=0 requires
                   validity for the whole window.
  settle_and_stay  signal, target_v, band_v, hold_ns and max. Same time
                   convention. The target must be an external obligation.
  window_extrema   signal, mode absmax (default), min or max. In the
                   signal's units. Use min with a lower bound for a floor.
  integral         supply or p_PIN, output in nJ. With mean:true returns W.
                   Trapezoidal integral using actual time steps.
                   For idle_supply require mean:true and a maximum in W.
                   Sum max(0, signed mean power) over all power_pins.
                   This idle check cannot earn tiers.

  oscillate        Signal is an output. See EXAMPLES.txt for enable, period,
                   duty and restart rules. Returns start delay in ns.

Every check is mandatory. Set goal:true on one or more measurements of
the same physical objective. The maximum over them gives the scored value.
Use exactly one set of three strictly decreasing, positive thresholds.
  tiers_ns                       hold_logic, settle_and_stay, oscillate
  objective.unit nJ              integral of supply
  objective.unit W               integral of supply with mean:true
  objective.unit V               window_extrema, mode absmax, using err_PIN,
                                 diff_P_Q or an output with target_v.
For output target_v use a constant between 0 and 1.95 V. The measured
quantity is max absolute deviation from that target over the entire window.
Use V, not mV. Voltage error tiers must be at most 1.95 V.
Name the objective tiers as shown in EXAMPLES.txt. Each earns one third
if all mandatory checks pass. Never mix quantities across fixtures.
Use a hard maximum no tighter than the first tier. All other checks,
including every regression, only gate the reward. Use the same check ID
in different fixtures only for the same obligation. Never count cases as
votes. The official command grades the final circuit, not local logs.

Write a single full specification first. For the public copy keep a
nonempty subset of cases, remove fixtures not referenced by it, and keep
all shared records and bench files identical. State all other conditions,
limits and measurements in the prompt so they can be independently run.
For internal sizing comparisons provide the original as naive_b, and one
conventional replacement as naive_template. A negative search
result only describes that run. Preserve diagnostic output for review.
