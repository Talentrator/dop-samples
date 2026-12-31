# Find the drag of a slow oil stream on a cylinder

**Shows:** a force, against a published value. The grader checks the drag, measured by running the handed-in case again.

There is no formula for this flow, so the band rests on published drag coefficients at Reynolds number 20, about 2.0 to 2.05. This sample's own run gives 2.02. The prompt fixes the depth of the mesh and the name of the wall patch, because the grader needs both.

| Script | What it is | Score |
|---|---|---|
| [`gold.py`](references/gold.py) | The correct answer | 1.00 |
| [`naive_a.py`](references/naive_a.py) | The outer boundary is 3 diameters away, which squeezes the flow: the drag is 37 % too high | 0.75 |
| [`naive_b.py`](references/naive_b.py) | Reports the drag coefficient instead of the force | 0.75 |

On the builder's Correct answer screen, add `/app/cfd/` next to `/app/answer.txt`. Without it the grader gets no case to run.

The prompt is in [`PROMPT.md`](PROMPT.md).
