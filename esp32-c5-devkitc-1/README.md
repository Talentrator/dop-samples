# Espressif ESP32-C5-DevKitC-1

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | Console and timing | `/app/blinky/` |
| [`rgb-led`](#rgb-led) | LED signal, recorded | `/app/color/` |

## hello-world

**Blink the ESP32-C5-DevKitC-1's RGB LED for 10 seconds and say hello**

The firmware prints and blinks the RGB LED for 10 s. The grader checks the text, and that the run takes 10 s.

Nobody watches the LED while grading. What is checked is what the firmware says and WHEN: the 0.5 s steps show up as the time the whole run takes.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | The half period in the wrong unit: esp_rom_delay_us(500) waits 0.5 ms, so the 10 s of blinking is over at once | 0.86 |
| `naive_b.py` | 1 s in each half instead of 0.5 s, so the blinking takes 20 s | 0.86 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)

## rgb-led

**Set the ESP32-C5's RGB LED and prove which color it was sent**

The firmware sets the WS2812 LED and records its pin. The grader checks the color decoded from the signal itself.

Nobody watches the LED while grading. A chip that can record its own output pin is the next best thing.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Reads the recorded bits as red, green, blue. A WS2812 takes green first, so red and green are swapped | 0.57 |
| `naive_b.py` | Sends the color twice as dark, to be easy on the eyes, so the LED does not get the color that was asked for | 0.57 |

[Prompt](rgb-led/agent/PROMPT.md) · [steps](rgb-led/references/steps.md) · [checks](rgb-led/verifier)

## Good to know

Don't use deep sleep: it switches off the USB port the board is graded through. There is no Wi-Fi network.
