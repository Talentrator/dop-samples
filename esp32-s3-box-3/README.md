# Espressif ESP32-S3-BOX-3

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | Console and timing | `/app/blinky/` |
| [`lcd-display`](#lcd-display) | LCD that can't be read back | `/app/picture/` |
| [`rgb-led`](#rgb-led) | LED brightness, measured | `/app/dimmer/` |
| [`speaker-microphone`](#speaker-microphone) | Sound, there and back | `/app/echo/` |

## hello-world

**Blink the ESP32-S3-BOX-3's RGB LED for 10 seconds and say hello**

The firmware prints and blinks the RGB LED for 10 s. The grader checks the text, and that the run takes 10 s.

Nobody watches the LED while grading. What is checked is what the firmware says and WHEN: the 0.5 s steps show up as the time the whole run takes.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | The half period in the wrong unit: esp_rom_delay_us(500) waits 0.5 ms, so the 10 s of blinking is over at once | 0.86 |
| `naive_b.py` | 1 s in each half instead of 0.5 s, so the blinking takes 20 s | 0.86 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)

## lcd-display

**Draw on the ESP32-S3-BOX-3's LCD from a frame buffer**

The firmware draws from a frame buffer and answers from it. The grader checks the bytes sent to the LCD for any pixel.

The BOX-3's LCD has no data line back to the chip, so what is on the glass can't be checked. The next best thing is the frame buffer, byte for byte as it was sent, which also catches swapped colors. If your board's LCD can be read, do that instead: see nucleo-u385rg-q/lcd-display.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Passes the right and bottom edges where its fill() takes a width and a height, so the rectangles are too big | 0.71 |
| `naive_b.py` | Forgets that the LCD takes the high byte first, so every color is wrong on the screen | 0.43 |

[Prompt](lcd-display/agent/PROMPT.md) · [steps](lcd-display/references/steps.md) · [checks](lcd-display/verifier)

## rgb-led

**Dim the ESP32-S3-BOX-3's RGB LED and measure the pins**

The firmware dims the RGB LED and measures its own pins. The grader checks the measured duty of each color.

Nobody watches the LED while grading, so the firmware reads its own output pins back. The measurement is a sample, so the checks allow a few percent.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Takes the LED for common anode and inverts the duty, so 0 is full on | 0.57 |
| `naive_b.py` | Scales the percentage to 8 bits, but the PWM has 10, so the LED never gets past a quarter | 0.57 |

[Prompt](rgb-led/agent/PROMPT.md) · [steps](rgb-led/references/steps.md) · [checks](rgb-led/verifier)

## speaker-microphone

**Play a tone on the ESP32-S3-BOX-3 and hear it back**

The firmware plays a tone and says what the microphones heard. The grader checks the pitch heard, and silence when nothing plays.

The speaker and the microphones are on the same board, so the sound itself closes the loop. Silence is asked for between tones: firmware that repeats the number it was given, or guesses, trips on it.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Treats the recording as mono. It is stereo, so every pitch comes out at half its frequency | 0.71 |
| `naive_b.py` | Always names the strongest frequency, even when nothing is playing, so silence has a pitch | 0.86 |

[Prompt](speaker-microphone/agent/PROMPT.md) · [steps](speaker-microphone/references/steps.md) · [checks](speaker-microphone/verifier)

## Good to know

The LCD can't be read back, so its sample trusts the frame buffer. Don't use deep sleep: it switches off the USB port the board is graded through. ESP-IDF builds are slow; `MINIMAL_BUILD` in the samples' CMakeLists.txt cuts most of that.
