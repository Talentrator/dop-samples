# Draw on the NUCLEO-U385RG-Q's LCD and read the pixels back

**Shows:** LCD, read back. The firmware draws rectangles and answers for any pixel. The grader checks pixels read out of the LCD's own memory, just inside and outside each edge.

The grader can't see the screen, but this LCD's controller can be read over SPI. The model isn't told which pixels are asked for: the points sit just inside and just outside every edge.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | Passes the right and bottom edges where the driver takes a width and a height, so the rectangles are too big. | lower |
| `mistake_b/` | Takes the colors for BGR, so red and blue are swapped. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
