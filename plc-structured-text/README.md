# PLC programming (Structured Text)

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | Scenarios the solver has not seen | `/app/plc/` |

## hello-world

**Start, stop and guard a small conveyor in Structured Text**

The answer is a program that starts, stops and guards a conveyor. The grader plays eight timelines of button presses, jams and power failures, and looks at the motor and the lamp at set times.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | The textbook seal-in rung reads Start as a level, so a held button restarts the belt after a stop, a jam or a power failure | 0.60 |
| `naive_b.py` | Nothing is remembered: the belt runs only while Start is held | 0.20 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)
