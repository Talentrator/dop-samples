# Blink the Raspberry Pi Pico 2's LED for 10 seconds and say hello

**Shows:** console and timing. The firmware prints and blinks for 10 s. The grader checks the text, and that the run takes 10 s.

Nobody watches the LED while grading. What is checked is what the firmware says and WHEN: the 0.5 s steps show up as the time the whole run takes.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | Prints at once on boot without waiting for the host to open the USB serial port, so hello world and the first LED lines are sent before anyone is listening and are lost. | lower |
| `mistake_b/` | Reads the 10 s as ten 1 s on / 1 s off blinks: the right lines, but the blinking takes 20 s. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
