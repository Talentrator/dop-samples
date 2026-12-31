# Draw on the ESP32-S3-BOX-3's LCD from a frame buffer

**Shows:** LCD that can't be read back. The firmware draws from a frame buffer and answers from it. The grader checks the bytes sent to the LCD for any pixel.

The BOX-3's LCD has no data line back to the chip, so what is on the glass can't be checked. The next best thing is the frame buffer, byte for byte as it was sent, which also catches swapped colors. If your board's LCD can be read, do that instead: see nucleo-u385rg-q/lcd-display.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | Passes the right and bottom edges where its fill() takes a width and a height, so the rectangles are too big. | lower |
| `mistake_b/` | Forgets that the LCD takes the high byte first, so every color is wrong on the screen. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
