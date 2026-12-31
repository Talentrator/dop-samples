# Answer commands typed on the Arduino Nano Matter's serial port

**Shows:** typing into the console. The firmware answers commands, sent in one burst. The grader checks replies to commands the model was not shown, and the LED pin's level.

The model is told the commands, not the numbers used here. All of them are sent in one burst, as a script would, so firmware that can't receive while it prints loses some.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | Writes HIGH to light the LED. On this board it lights when its pin is low. | lower |
| `mistake_b/` | Does not check the numbers after "sum", so a bad command gets a sum instead of "error". | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
