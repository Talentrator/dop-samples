# Nordic nRF52840 DK

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | Console and timing | `/app/blinky/` |
| [`flash-storage`](#flash-storage) | Several resets in one grade | `/app/memory/` |

## hello-world

**Blink the nRF52840 DK's LED for 10 seconds and say hello**

The firmware prints and blinks for 10 s. The grader checks the text, and that the run takes 10 s.

Nobody watches the LED while grading. What is checked is what the firmware says and WHEN: the 0.5 s steps show up as the time the whole run takes.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | The half period in the wrong unit: k_usleep(500) waits 0.5 ms, so the 10 s of blinking is over at once | 0.83 |
| `naive_b.py` | 1 s in each half instead of 0.5 s, so the blinking takes 20 s | 0.83 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)

## flash-storage

**Remember a word on the nRF52840 DK across resets**

The firmware keeps a boot count and a word in flash. The grader checks what the board remembers after each of four resets.

Every bench.console() call resets the board first, so four calls are four starts. The flash is erased before the firmware goes in, so nothing is left from another answer.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Keeps both values in RAM only, so every reset starts again | 0.71 |
| `naive_b.py` | Says "saved" but only updates the word in RAM. The boot count is kept, the word is not | 0.86 |

[Prompt](flash-storage/agent/PROMPT.md) · [steps](flash-storage/references/steps.md) · [checks](flash-storage/verifier)

## Good to know

There is no other radio near the board, so a Bluetooth task can only check what the firmware reports.
