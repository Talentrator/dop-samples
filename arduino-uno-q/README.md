# Arduino UNO Q

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | Console and timing | `/app/blinky/` |
| [`led-matrix`](#led-matrix) | LED matrix | `/app/hashlist/` |

## hello-world

**Blink the Arduino UNO Q's LED for 10 seconds and say hello**

The firmware prints and blinks for 10 s. The grader checks the text, and that the run takes 10 s.

Nobody watches the LED while grading. What is checked is what the firmware says and WHEN: the 0.5 s steps show up as the time the whole run takes.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | 1 s in each half instead of 0.5 s, so the blinking takes 20 s | 0.83 |
| `naive_b.py` | Blinks in loop(), so it never stops and never prints done | 0.50 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)

## led-matrix

**Scroll HASHLIST across the Arduino UNO Q's LED matrix**

The firmware scrolls HASHLIST and prints every frame. The grader checks the letters, the movement and the timing of the printed frames.

The bench resets the board and returns what the sketch sent on its Monitor (through the board's arduino-router to its USB serial port) once it has been quiet for SETTLE seconds. The matrix itself cannot be seen from here: what is checked is the frames the sketch says it showed, as 8 rows of 13 '#'/'.' characters each: that they are well formed, start and end blank, move one column left at a time, spell HASHLIST in that order, and come 100 ms apart.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | ArduinoGraphics text drawn from x = 0, so the text is already on the matrix in FRAME 0 and only scrolls off: the first frame is not blank | 0.86 |
| `naive_b.py` | The scroll is in loop(), so the text goes round and round: FRAME numbers start over at 0 and END never comes | 0.29 |

[Prompt](led-matrix/agent/PROMPT.md) · [steps](led-matrix/references/steps.md) · [checks](led-matrix/verifier)

## Good to know

The LED matrix can't be read back, so its sample checks the frames the sketch prints.
