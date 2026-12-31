# Blink the ESP32-C5-DevKitC-1's RGB LED for 10 seconds and say hello

**Shows:** console and timing. The firmware prints and blinks the RGB LED for 10 s. The grader checks the text, and that the run takes 10 s.

Nobody watches the LED while grading. What is checked is what the firmware says and WHEN: the 0.5 s steps show up as the time the whole run takes.

| Folder | What it is | Score |
|---|---|---|
| `solution/` | The correct answer. | 1.00 |
| `mistake_a/` | The half period in the wrong unit: esp_rom_delay_us(500) waits 0.5 ms, so the 10 s of blinking is over at once. | lower |
| `mistake_b/` | 1 s in each half instead of 0.5 s, so the blinking takes 20 s. | lower |

The prompt is in [`PROMPT.md`](PROMPT.md), and the checks are in [`verifier/test_outputs.py`](verifier/test_outputs.py).
