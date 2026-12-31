# Simulation with OpenFOAM: external flow

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | A force, against a published value | `/app/answer.txt`, `/app/cfd/` |

## hello-world

**Find the drag of a slow oil stream on a cylinder**

The grader checks the drag, measured by running the handed-in case again.

There is no formula for this flow, so the band rests on published drag coefficients at Reynolds number 20, about 2.0 to 2.05. This sample's own run gives 2.02. The prompt fixes the depth of the mesh and the name of the wall patch, because the grader needs both.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | The outer boundary is 3 diameters away, which squeezes the flow: the drag is 37 % too high | 0.80 |
| `naive_b.py` | Reports the drag coefficient instead of the force | 0.80 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)
