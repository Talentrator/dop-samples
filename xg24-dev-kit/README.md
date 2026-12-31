# Silicon Labs xG24 Dev Kit

| Sample | Shows | The firmware | The grader checks |
|---|---|---|---|
| [`hello-world`](hello-world) | Console and timing | prints and cycles the RGB LED for 10 s | the text, the order of the colors, and the time |
| [`temperature-sensor`](temperature-sensor) | A sensor on the board | reads temperature and humidity | the unit and the scale, as ranges a room allows |

`environment/` is the box the model works in, and `grader.Dockerfile` is the box that grades. Both start from the same pinned image.
