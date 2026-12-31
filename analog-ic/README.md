# Analog IC design (SPICE, sky130)

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | A circuit, simulated at its corners | `/app/data/design.spice` |

## hello-world

**Size a two-stage driver for a load ten times larger**

The answer is a two-stage driver, sized for a load ten times larger. The grader simulates it with ngspice at three corners and pays for each of three delay targets, as long as the transistors stay within the allowed width.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Enlarges only the output stage, so the first stage becomes the slow one. It meets one target of three | 0.33 |
| `naive_b.py` | Large everywhere: fast, but far over the allowed width, so it earns nothing | 0.00 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)
