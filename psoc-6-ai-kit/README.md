# Infineon PSoC 6 AI Kit (CY8CKIT-062S2-AI)

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | Console and timing | `/app/blinky/` |
| [`pressure-sensor`](#pressure-sensor) | A sensor without a driver | `/app/barometer/` |

## hello-world

**Hello World and alternating LEDs on the CY8CKIT-062S2-AI**

The firmware prints and alternates two LEDs for 10 s. The grader checks the text, and that the run takes 10 s.

The LEDs themselves cannot be seen from here: a person can watch them while the console is read. What is checked is what the firmware says: "Hello World" first, then LED1/LED2 alternating, 20 lines in all (one every 500 ms for 10 s), then "Done", and nothing more; and that "Done" arrives about 10 s after reset.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Forgets cy_retarget_io_init, so printf never reaches the KitProg3 UART: the LEDs blink but the console is silent | 0.33 |
| `naive_b.py` | Alternates the LEDs forever instead of stopping after 10 s, so there is no Done and the LED lines never end | 0.50 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)

## pressure-sensor

**Read the air pressure with the PSoC 6 AI Kit**

The firmware reads the DPS368 over I2C and compensates it. The grader checks air pressure, as a range any weather allows.

Nobody knows today's pressure in advance, so the check is a range that covers any weather and any altitude up to about 1500 m. A slip in the unit or in the compensation lands far outside it.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Reads the calibration values as unsigned. They are signed, so the pressure comes out far off | 0.50 |
| `naive_b.py` | Prints pascals where hectopascals are asked for: 100 times too much | 0.67 |

[Prompt](pressure-sensor/agent/PROMPT.md) · [steps](pressure-sensor/references/steps.md) · [checks](pressure-sensor/verifier)
