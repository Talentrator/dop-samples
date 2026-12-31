# Control the NUCLEO-WB09KE's three LEDs and read their pins

**Shows:** LEDs, read back. The firmware sets three LEDs from a number and reads the pins. The grader checks pin levels, which catch a wrong polarity or swapped LEDs.

Nobody watches the LEDs while grading. The reply names pins and levels, not LEDs, so that firmware which has the wiring wrong can't report itself right.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | Drives the pins high to light the LEDs. On this board they light when the pin is low. | lower |
| `mistake_b/` | Takes the LEDs to be on PB1, PB2 and PB4 in that order, so LD2 and LD3 are swapped. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
