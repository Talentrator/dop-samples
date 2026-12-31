# Arduino Nano Matter

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | Console and timing | `/app/hello_blink/` |
| [`serial-commands`](#serial-commands) | Typing into the console | `/app/shell/` |

## hello-world

**Say hello and cycle the Arduino Nano Matter's RGB LED for 10 seconds**

The firmware prints and cycles the RGB LED for 10 s. The grader checks the text, the order of the colors, and the time.

The bench resets the board and returns what the sketch sent on Serial (through the board's SAMD11 USB bridge) once it has been quiet for SETTLE seconds. The LED itself cannot be seen from here: what is checked is what the sketch says it did, line by line, and when it went quiet.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Reads "for 10 seconds" as ten red-green-blue cycles: 30 colours over 15 s before done | 0.67 |
| `naive_b.py` | Does the cycling in loop() against millis(), and never stops after 10 s: done is printed again every 500 ms forever | 0.67 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)

## serial-commands

**Answer commands typed on the Arduino Nano Matter's serial port**

The firmware answers commands, sent in one burst. The grader checks replies to commands the model was not shown, and the LED pin's level.

The model is told the commands, not the numbers used here. All of them are sent in one burst, as a script would, so firmware that can't receive while it prints loses some.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Writes HIGH to light the LED. On this board it lights when its pin is low | 0.88 |
| `naive_b.py` | Does not check the numbers after "sum", so a bad command gets a sum instead of "error" | 0.88 |

[Prompt](serial-commands/agent/PROMPT.md) · [steps](serial-commands/references/steps.md) · [checks](serial-commands/verifier)
