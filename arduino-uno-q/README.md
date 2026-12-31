# Arduino UNO Q

| Sample | Shows | The firmware | The grader checks |
|---|---|---|---|
| [`hello-world`](hello-world) | Console and timing | prints and blinks for 10 s | the text, and that the run takes 10 s |
| [`led-matrix`](led-matrix) | LED matrix | scrolls HASHLIST and prints every frame | the letters, the movement and the timing of the printed frames |

## Good to know

The LED matrix can't be read back. Its sample checks the frames the sketch prints.

`environment/` is the box the model works in, and `grader.Dockerfile` is the box that grades. Both start from the same pinned image.
