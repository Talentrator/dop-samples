# ST NUCLEO-WB09KE

| Sample | Shows | The firmware | The grader checks |
|---|---|---|---|
| [`hello-world`](hello-world) | Console and timing | prints and blinks for 10 s | the text, and that the run takes 10 s |
| [`led-control`](led-control) | LEDs, read back | sets three LEDs from a number and reads the pins | pin levels, which catch a wrong polarity or swapped LEDs |

## Good to know

The grader can't receive Bluetooth, so a radio task can only check what the firmware reports. Never use PA2 or PA3: they are the debug pins, and firmware that takes them over puts the board out of reach.

`environment/` is the box the model works in, and `grader.Dockerfile` is the box that grades. Both start from the same pinned image.
