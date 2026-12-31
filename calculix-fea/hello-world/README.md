# Find how far a steel bar bends under a load at its tip

**Shows:** a deck that is run again. The grader checks the bar's deflection, measured by running the handed-in deck again.

Beam theory gives F L³ / (3 E I) = 0.762 mm. The band is 2 % either side, wide enough for any sound mesh and too narrow for the coarse one. Two more checks pin the inputs: the wall must carry 100 N, and nothing but the wall may hold the bar. Without them, a deck with half the load could still agree with its own answer.

| Script | What it is | Score |
|---|---|---|
| [`gold.py`](references/gold.py) | The correct answer | 1.00 |
| [`naive_a.py`](references/naive_a.py) | One layer of linear elements: far too stiff, so the bar bends 0.49 mm | 0.80 |
| [`naive_b.py`](references/naive_b.py) | The right number from the beam formula, with no deck behind it | 0.00 |

On the builder's Correct answer screen, add `/app/fea/` next to `/app/answer.txt`. Without it the grader gets no case to run.

The prompt is in [`PROMPT.md`](PROMPT.md).
