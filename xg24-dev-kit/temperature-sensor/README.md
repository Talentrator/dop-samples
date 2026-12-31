# Read the xG24 Dev Kit's temperature and humidity sensor

**Shows:** a sensor on the board. The firmware reads temperature and humidity. The grader checks the unit and the scale, as ranges a room allows.

The bench is in a room, not a climate chamber, so the checks are ranges: right unit, right scale, and five readings that agree with each other.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | Never turns the sensor's power on, so every reading fails. | lower |
| `mistake_b/` | Takes the readings to be in hundredths. They are in thousandths, so every value is ten times too big. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
