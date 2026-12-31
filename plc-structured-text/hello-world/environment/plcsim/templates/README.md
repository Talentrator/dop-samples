Templates for a PLC · ST task.

In the agent's box (environment/data/task/):
- `IO.st`: the CONFIGURATION with every input and output as a located global, and one cyclic task running Main.
- `sim/cell.py`: the plant only. A `plcsim.cell.CellBase` subclass with `JUDGED = False`: it moves the machines and
  the parts, runs the scenario's faults and the operator, emits plant events, and returns its state from `state()`
  for the trace. No rule checks and no verdict: plcsim then prints only how a run ended and writes the trace, and
  the model checks its program against the rules your prompt states.
- `scenarios/`: two to four public scenarios.

In the grader (verifier/), never in the box:
- `report.py` (this template) and `Dockerfile` (verifier.Dockerfile here);
- your own copies of `IO.st` and `sim/cell.py`, and `sim/monitors.py`: a subclass of your plant (load cell.py from
  the same folder with importlib) with `JUDGED = True`, which compares the plant's state before and after each step,
  records each broken rule with `self.violate(t, rule, text)`, and returns the task result from `verdict()`
  (`{"task_success": bool, "violations": [...], "failures": [...], "detail": {...}}`);
- `scenarios/`: the hidden scenario files plus `index.json`: `[{"name": "H_nom_1", "group": "nominal"}, ...]`.

report.py makes one check per group, `test_outputs.py::test_<group>`, plus `test_outputs.py::test_build`; name those
in task.json's criteria. Every rule monitors.py checks must be stated in words in agent/PROMPT.md.
