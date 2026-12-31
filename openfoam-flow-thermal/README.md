# Simulation with OpenFOAM: flow or thermal design

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | A case that is run again | `/app/answer.txt`, `/app/cfd/` |

## hello-world

**Find the pressure drop of oil flowing between two plates**

The grader checks the pressure drop, measured by running the handed-in case again.

Theory gives 12 μ U L / H² = 104.4 Pa. The pressure is read on two planes, not on patches, so it doesn't matter what the model calls its patches. The planes sit a micrometre off round numbers, so they cut cells and not faces.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Four cells across the gap: 92.8 Pa | 0.83 |
| `naive_b.py` | simpleFoam's pressure as it stands, which is p divided by density | 0.83 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)
