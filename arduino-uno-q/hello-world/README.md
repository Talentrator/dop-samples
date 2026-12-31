# Blink the Arduino UNO Q's LED for 10 seconds and say hello

**Shows:** console and timing. The firmware prints and blinks for 10 s. The grader checks the text, and that the run takes 10 s.

Nobody watches the LED while grading. What is checked is what the firmware says and WHEN: the 0.5 s steps show up as the time the whole run takes.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | 1 s in each half instead of 0.5 s, so the blinking takes 20 s. | lower |
| `mistake_b/` | Blinks in loop(), so it never stops and never prints done. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
