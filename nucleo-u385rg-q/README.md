# ST NUCLEO-U385RG-Q with an X-NUCLEO-GFX01M2 display

| Sample | Shows | The firmware | The grader checks |
|---|---|---|---|
| [`hello-world`](hello-world) | Console and timing | prints and blinks for 10 s | the text, and that the run takes 10 s |
| [`serial-commands`](serial-commands) | Typing into the console | answers commands, in any order, sent in one burst | replies to commands and numbers the model was not shown |
| [`lcd-display`](lcd-display) | LCD, read back | draws rectangles and answers for any pixel | pixels read out of the LCD's own memory, just inside and outside each edge |

## Good to know

ST's startup code gives the main stack 1 KB and enforces it. `sscanf` needs more, so the chip faults: use `strtol`, or raise the limit.

`environment/` is the box the model works in, and `grader.Dockerfile` is the box that grades. Both start from the same pinned image.
