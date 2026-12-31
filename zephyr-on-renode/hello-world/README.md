# Blink the nRF52840 DK's LED1 for 10 seconds and say hello

**Shows:** seeing the led itself. The firmware prints and blinks for 10 s. The grader checks every change of the LED's pin, to 5 ms of simulated time.

A simulator shows what a bench can't: the LED itself. Its changes are timed in simulated time, which does not depend on how fast this machine is, so the timing checks can be tight and never flake.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | 1 s in each half instead of 0.5 s, so the LED blinks at half the speed. | lower |
| `mistake_b/` | Uses led1 because the board calls it LED1. Zephyr counts from led0, so LED2 blinks. The console output is perfect; only the pin shows it. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
