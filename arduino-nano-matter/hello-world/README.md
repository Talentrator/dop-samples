# Say hello and cycle the Arduino Nano Matter's RGB LED for 10 seconds

**Shows:** console and timing. The firmware prints and cycles the RGB LED for 10 s. The grader checks the text, the order of the colors, and the time.

The bench resets the board and returns what the sketch sent on Serial (through the board's SAMD11 USB bridge) once it has been quiet for SETTLE seconds. The LED itself cannot be seen from here: what is checked is what the sketch says it did, line by line, and when it went quiet.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | Reads "for 10 seconds" as ten red-green-blue cycles: 30 colours over 15 s before done. | lower |
| `mistake_b/` | Does the cycling in loop() against millis(), and never stops after 10 s: done is printed again every 500 ms forever. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
