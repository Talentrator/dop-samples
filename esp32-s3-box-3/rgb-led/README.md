# Dim the ESP32-S3-BOX-3's RGB LED and measure the pins

**Shows:** LED brightness, measured. The firmware dims the RGB LED and measures its own pins. The grader checks the measured duty of each color.

Nobody watches the LED while grading, so the firmware reads its own output pins back. The measurement is a sample, so the checks allow a few percent.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | Takes the LED for common anode and inverts the duty, so 0 is full on. | lower |
| `mistake_b/` | Scales the percentage to 8 bits, but the PWM has 10, so the LED never gets past a quarter. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
