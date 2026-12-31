# ST NUCLEO-WB09KE

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | Console and timing | `/app/blinky/` |
| [`led-control`](#led-control) | LEDs, read back | `/app/leds/` |

## hello-world

**Blink the NUCLEO-WB09KE's LED for 10 seconds and say hello**

The firmware prints and blinks for 10 s. The grader checks the text, and that the run takes 10 s.

Nobody watches the LED while grading. What is checked is what the firmware says and WHEN: the 0.5 s steps show up as the time the whole run takes.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Reads "blink ten times" as 1 s on, 1 s off, so the 20 lines take 20 s instead of 10. Everything else is right | 0.83 |
| `naive_b.py` | Never stops: prints done after 10 s but keeps blinking and printing LED on / LED off forever | 0.50 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)

## led-control

**Control the NUCLEO-WB09KE's three LEDs and read their pins**

The firmware sets three LEDs from a number and reads the pins. The grader checks pin levels, which catch a wrong polarity or swapped LEDs.

Nobody watches the LEDs while grading. The reply names pins and levels, not LEDs, so that firmware which has the wiring wrong can't report itself right.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Drives the pins high to light the LEDs. On this board they light when the pin is low | 0.50 |
| `naive_b.py` | Takes the LEDs to be on PB1, PB2 and PB4 in that order, so LD2 and LD3 are swapped | 0.67 |

[Prompt](led-control/agent/PROMPT.md) · [steps](led-control/references/steps.md) · [checks](led-control/verifier)

## Good to know

The grader can't receive Bluetooth, so a radio task can only check what the firmware reports. Never use PA2 or PA3: they are the debug pins, and firmware that takes them over puts the board out of reach.
