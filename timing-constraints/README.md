# Timing constraints (SDC)

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | Constraints, judged by the paths they time | `/app/pwm/constraints/pwm_top.sdc` |

## hello-world

**Write the timing constraints of a small PWM block**

The answer is one SDC file for a small PWM block. The grader loads it with the netlist in OpenSTA, compares each delay with the integration guide, and checks that no path the reference times has gone untimed.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Takes the delays from the data sheets and forgets the board's tracks | 0.64 |
| `naive_b.py` | Cuts the input paths too, which hides every path from the microcontroller | 0.79 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)
