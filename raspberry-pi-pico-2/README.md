# Raspberry Pi Pico 2

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | Console and timing | `/app/blinky/` |

## hello-world

**Blink the Raspberry Pi Pico 2's LED for 10 seconds and say hello**

The firmware prints and blinks for 10 s. The grader checks the text, and that the run takes 10 s.

Nobody watches the LED while grading. What is checked is what the firmware says and WHEN: the 0.5 s steps show up as the time the whole run takes.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | not graded |
| `naive_a.py` | Prints at once on boot without waiting for the host to open the USB serial port, so hello world and the first LED lines are sent before anyone is listening and are lost | not graded |
| `naive_b.py` | Reads the 10 s as ten 1 s on / 1 s off blinks: the right lines, but the blinking takes 20 s | not graded |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)

## Good to know

**The board is not connected to the bench at the moment, so tasks on it can't be graded.** The three answers build, but were not run on the board for this repo.

The console is the firmware's own USB port, so firmware without it can't be flashed or graded.
