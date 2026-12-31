# Hello World and an RGB color cycle on the xG24 Dev Kit

**Shows:** console and timing. The firmware prints and cycles the RGB LED for 10 s. The grader checks the text, the order of the colors, and the time.

The bench resets the kit and returns what it sent on VCOM (115200 8N1) once it has been quiet for SETTLE seconds. The LED itself cannot be seen from here: what is checked is what the firmware says it lit, in what order, and that Done comes after 10 s and is the end.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | Lights each color for 1 s instead of 0.5 s, so the 20 colors take 20 s instead of 10. | lower |
| `mistake_b/` | Prints Done after 10 s but never stops the timer, so the colors go on forever. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
