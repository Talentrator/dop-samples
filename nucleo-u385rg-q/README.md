# ST NUCLEO-U385RG-Q with an X-NUCLEO-GFX01M2 display

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | Console and timing | `/app/blinky/` |
| [`lcd-display`](#lcd-display) | LCD, read back | `/app/picture/` |
| [`serial-commands`](#serial-commands) | Typing into the console | `/app/shell/` |

## hello-world

**Blink the NUCLEO-U385RG-Q's LED for 10 seconds and say hello**

The firmware prints and blinks for 10 s. The grader checks the text, and that the run takes 10 s.

Nobody watches the LED while grading. What is checked is what the firmware says and WHEN: the 0.5 s steps show up as the time the whole run takes.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Reads "blink ten times" as 1 s on, 1 s off, so the run takes 20 s instead of 10 | 0.83 |
| `naive_b.py` | Never stops: prints done after 10 s but keeps blinking and printing | 0.50 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)

## lcd-display

**Draw on the NUCLEO-U385RG-Q's LCD and read the pixels back**

The firmware draws rectangles and answers for any pixel. The grader checks pixels read out of the LCD's own memory, just inside and outside each edge.

The grader can't see the screen, but this LCD's controller can be read over SPI. The model isn't told which pixels are asked for: the points sit just inside and just outside every edge.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | Passes the right and bottom edges where the driver takes a width and a height, so the rectangles are too big | 0.71 |
| `naive_b.py` | Takes the colors for BGR, so red and blue are swapped | 0.57 |

[Prompt](lcd-display/agent/PROMPT.md) · [steps](lcd-display/references/steps.md) · [checks](lcd-display/verifier)

## serial-commands

**Answer commands typed on the NUCLEO-U385RG-Q's console**

The firmware answers commands, in any order, sent in one burst. The grader checks replies to commands and numbers the model was not shown.

The model is told the commands, not the numbers used here. All of them are sent in one burst, as a script would, so firmware that can't receive while it prints loses some.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer: an interrupt receives, so no byte is lost while a reply is sent | 1.00 |
| `naive_a.py` | Polls for input, so bytes that arrive while it prints a reply are lost | 0.38 |
| `naive_b.py` | Treats the numbers as unsigned, so negative sums come out wrong | 0.88 |

[Prompt](serial-commands/agent/PROMPT.md) · [steps](serial-commands/references/steps.md) · [checks](serial-commands/verifier)

## Good to know

ST's startup code gives the main stack 1 KB and enforces it. `sscanf` needs more, so the chip faults: use `strtol`, or raise the limit.
