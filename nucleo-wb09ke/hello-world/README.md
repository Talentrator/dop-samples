# Blink the NUCLEO-WB09KE's LED for 10 seconds and say hello

**Shows:** console and timing. The firmware prints and blinks for 10 s. The grader checks the text, and that the run takes 10 s.

Nobody watches the LED while grading. What is checked is what the firmware says and WHEN: the 0.5 s steps show up as the time the whole run takes.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | Reads "blink ten times" as 1 s on, 1 s off, so the 20 lines take 20 s instead of 10. Everything else is right. | lower |
| `mistake_b/` | Never stops: prints done after 10 s but keeps blinking and printing LED on / LED off forever. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
