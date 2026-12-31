# Silicon Labs xG24 Dev Kit

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | Console and timing | `/app/blinky/` |
| [`temperature-sensor`](#temperature-sensor) | A sensor on the board | `/app/climate/` |

## hello-world

**Hello World and an RGB color cycle on the xG24 Dev Kit**

The firmware prints and cycles the RGB LED for 10 s. The grader checks the text, the order of the colors, and the time.

The bench resets the kit and returns what it sent on VCOM (115200 8N1) once it has been quiet for SETTLE seconds. The LED itself cannot be seen from here: what is checked is what the firmware says it lit, in what order, and that Done comes after 10 s and is the end.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Lights each color for 1 s instead of 0.5 s, so the 20 colors take 20 s instead of 10 | 0.83 |
| `naive_b.py` | Prints Done after 10 s but never stops the timer, so the colors go on forever | 0.50 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)

## temperature-sensor

**Read the xG24 Dev Kit's temperature and humidity sensor**

The firmware reads temperature and humidity. The grader checks the unit and the scale, as ranges a room allows.

The bench is in a room, not a climate chamber, so the checks are ranges: right unit, right scale, and five readings that agree with each other.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Never turns the sensor's power on, so every reading fails | 0.43 |
| `naive_b.py` | Takes the readings to be in hundredths. They are in thousandths, so every value is ten times too big | 0.71 |

[Prompt](temperature-sensor/agent/PROMPT.md) · [steps](temperature-sensor/references/steps.md) · [checks](temperature-sensor/verifier)

## Good to know

The LED's pins and the sensor's supply are set up by components in the `.slcp` file. The context names them, because a model can't look them up without the internet.
