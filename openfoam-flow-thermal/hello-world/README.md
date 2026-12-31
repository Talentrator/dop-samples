# Find the pressure drop of oil flowing between two plates

**Shows:** a case that is run again. The grader checks the pressure drop, measured by running the handed-in case again.

Theory gives 12 μ U L / H² = 104.4 Pa. The pressure is read on two planes, not on patches, so it doesn't matter what the model calls its patches. The planes sit a micrometre off round numbers, so they cut cells and not faces.

| Script | What it is | Score |
|---|---|---|
| [`gold.py`](references/gold.py) | The correct answer | 1.00 |
| [`naive_a.py`](references/naive_a.py) | Four cells across the gap: 92.8 Pa | 0.83 |
| [`naive_b.py`](references/naive_b.py) | simpleFoam's pressure as it stands, which is p divided by density | 0.83 |

On the builder's Correct answer screen, add `/app/cfd/` next to `/app/answer.txt`. Without it the grader gets no case to run.

The prompt is in [`PROMPT.md`](PROMPT.md).
