# Nordic nRF52840 DK

| Sample | Shows | The firmware | The grader checks |
|---|---|---|---|
| [`hello-world`](hello-world) | Console and timing | prints and blinks for 10 s | the text, and that the run takes 10 s |
| [`flash-storage`](flash-storage) | Several resets in one grade | keeps a boot count and a word in flash | what the board remembers after each of four resets |

## Good to know

There is no other radio near the board, so a Bluetooth task can only check what the firmware reports.

`environment/` is the box the model works in, and `grader.Dockerfile` is the box that grades. Both start from the same pinned image.
