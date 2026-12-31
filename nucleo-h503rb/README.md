# ST NUCLEO-H503RB

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | Console and timing | `/app/blinky/` |
| [`hardware-hash`](#hardware-hash) | A chip peripheral | `/app/digest/` |

## hello-world

**Blink the NUCLEO-H503RB's LED for 10 seconds and say hello**

The firmware prints and blinks for 10 s. The grader checks the text, and that the run takes 10 s.

Nobody watches the LED while grading. What is checked is what the firmware says and WHEN: the 0.5 s steps show up as the time the whole run takes.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Reads "blink ten times" as 1 s on, 1 s off, so the 20 lines take 20 s instead of 10. Everything else is right | 0.83 |
| `naive_b.py` | Never stops: prints done after 10 s but keeps blinking and printing LED on / LED off forever | 0.50 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)

## hardware-hash

**Hash console lines with the NUCLEO-H503RB's HASH peripheral**

The firmware hashes typed lines with the HASH peripheral. The grader checks digests of unseen lines, against Python's own SHA-256.

What this can't tell is whether the peripheral or C code did the work, so one check reads the source.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Hashes the newline too, so no digest matches | 0.71 |
| `naive_b.py` | A 64-byte line buffer, so longer lines are cut short before they are hashed | 0.86 |

[Prompt](hardware-hash/agent/PROMPT.md) · [steps](hardware-hash/references/steps.md) · [checks](hardware-hash/verifier)
