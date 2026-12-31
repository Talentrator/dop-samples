# Mechanical design in FreeCAD

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | A part, measured against its neighbours | `/app/part.FCStd`, `/app/part.py` |

## hello-world

**Design a spacer sleeve in FreeCAD**

The answer is a spacer sleeve between a gear and a bearing. The grader opens the saved part in FreeCAD and measures its length, bore, wall and distance to the housing, so any shape that fits is accepted.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | The bore is the shaft's own size, so the sleeve can't be slid on | 0.80 |
| `naive_b.py` | The outside is the housing's bore size, so the turning sleeve rubs on the housing | 0.80 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)
