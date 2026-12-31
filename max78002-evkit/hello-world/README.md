# Blink the MAX78002 EV Kit's LED for 10 seconds and say hello

**Shows:** console and timing. The firmware prints and blinks for 10 s. The grader checks the text, and that the run takes 10 s.

Nobody watches the LED while grading. What is checked is what the firmware says and WHEN: the 0.5 s steps show up as the time the whole run takes.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | Takes MXC_Delay() to be in milliseconds. It is in microseconds, so the ten blinks are over in 10 ms. | lower |
| `mistake_b/` | Reads the ten blinks as 1 s on and 1 s off, so the blinking takes 20 s, not 10. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
