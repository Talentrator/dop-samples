# Arduino Nano Matter

| Sample | Shows | The firmware | The grader checks |
|---|---|---|---|
| [`hello-world`](hello-world) | Console and timing | prints and cycles the RGB LED for 10 s | the text, the order of the colors, and the time |
| [`serial-commands`](serial-commands) | Typing into the console | answers commands, sent in one burst | replies to commands the model was not shown, and the LED pin's level |

`environment/` is the box the model works in, and `grader.Dockerfile` is the box that grades. Both start from the same pinned image.
