# Drawing to 3D

This brief takes a package of files instead of a task folder: a drawing, the model it describes, and two near misses. DOP writes the task from them.

| Sample | Shows |
|---|---|
| [`hello-world`](#hello-world) | The five files of a package, and what a complete sheet has on it |

## hello-world

**A bracket with a boss**

| File | What it is |
|---|---|
| `drawing.pdf` | One sheet: a plan, a section, three datums, two GD&T frames, tolerances, the projection symbol and units. Every feature is dimensioned |
| `gold.step` | The part: one solid at true size |
| `wrong_1.step` | One of the two Ø6.6 holes is missing |
| `wrong_2.step` | The boss is 22 mm high instead of 25 mm |
| `trace.md` | The three features that are hardest to read, each with its sheet, view and callout |

The near misses each change one thing the drawing dimensions. A mirrored or moved copy isn't accepted.

## Good to know

**This package shows the format only, and would be turned down.** A script made it, and the brief asks for a part you modelled and detailed yourself in a CAD tool. It is also far too easy: models already read simple brackets. Sections that belong together with other views, inclined faces, castings and several sheets are what they find hard.
