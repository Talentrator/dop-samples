# Raspberry Pi Pico 2

| Sample | Shows | The firmware | The grader checks |
|---|---|---|---|
| [`hello-world`](hello-world) | Console and timing | prints and blinks for 10 s | the text, and that the run takes 10 s |

## Good to know

**The board is not connected to the bench at the moment, so tasks on it can't be graded.** The three answers build, but were not run on the board for this repo. The console is the firmware's own USB port, so firmware without it can't be flashed or graded.

`environment/` is the box the model works in, and `grader.Dockerfile` is the box that grades. Both start from the same pinned image.
