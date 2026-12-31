# Scroll HASHLIST across the Arduino UNO Q's LED matrix

**Shows:** LED matrix. The firmware scrolls HASHLIST and prints every frame. The grader checks the letters, the movement and the timing of the printed frames.

The bench resets the board and returns what the sketch sent on its Monitor (through the board's arduino-router to its USB serial port) once it has been quiet for SETTLE seconds. The matrix itself cannot be seen from here: what is checked is the frames the sketch says it showed, as 8 rows of 13 '#'/'.' characters each: that they are well formed, start and end blank, move one column left at a time, spell HASHLIST in that order, and come 100 ms apart.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | ArduinoGraphics text drawn from x = 0, so the text is already on the matrix in FRAME 0 and only scrolls off: the first frame is not blank. | lower |
| `mistake_b/` | The scroll is in loop(), so the text goes round and round: FRAME numbers start over at 0 and END never comes. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
