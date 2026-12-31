# Infineon PSoC 6 AI Kit (CY8CKIT-062S2-AI)

| Sample | Shows | The firmware | The grader checks |
|---|---|---|---|
| [`hello-world`](hello-world) | Console and timing | prints and alternates two LEDs for 10 s | the text, and that the run takes 10 s |
| [`pressure-sensor`](pressure-sensor) | A sensor without a driver | reads the DPS368 over I2C and compensates it | air pressure, as a range any weather allows |

`environment/` is the box the model works in, and `grader.Dockerfile` is the box that grades. Both start from the same pinned image.
