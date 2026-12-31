# Set the ESP32-C5's RGB LED and prove which color it was sent

**Shows:** LED signal, recorded. The firmware sets the WS2812 LED and records its pin. The grader checks the color decoded from the signal itself.

Nobody watches the LED while grading. A chip that can record its own output pin is the next best thing.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | Reads the recorded bits as red, green, blue. A WS2812 takes green first, so red and green are swapped. | lower |
| `mistake_b/` | Sends the color twice as dark, to be easy on the eyes, so the LED does not get the color that was asked for. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
