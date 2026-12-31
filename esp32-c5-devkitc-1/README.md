# Espressif ESP32-C5-DevKitC-1

| Sample | Shows | The firmware | The grader checks |
|---|---|---|---|
| [`hello-world`](hello-world) | Console and timing | prints and blinks the RGB LED for 10 s | the text, and that the run takes 10 s |
| [`rgb-led`](rgb-led) | LED signal, recorded | sets the WS2812 LED and records its pin | the color decoded from the signal itself |

## Good to know

Don't use deep sleep: it switches off the USB port the board is graded through. There is no Wi-Fi network.

`environment/` is the box the model works in, and `grader.Dockerfile` is the box that grades. Both start from the same pinned image.
