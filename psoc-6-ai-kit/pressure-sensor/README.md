# Read the air pressure with the PSoC 6 AI Kit

**Shows:** a sensor without a driver. The firmware reads the DPS368 over I2C and compensates it. The grader checks air pressure, as a range any weather allows.

Nobody knows today's pressure in advance, so the check is a range that covers any weather and any altitude up to about 1500 m. A slip in the unit or in the compensation lands far outside it.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | Reads the calibration values as unsigned. They are signed, so the pressure comes out far off. | lower |
| `mistake_b/` | Prints pascals where hectopascals are asked for: 100 times too much. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
