# Espressif ESP32-S3-BOX-3

| Sample | Shows | The firmware | The grader checks |
|---|---|---|---|
| [`hello-world`](hello-world) | Console and timing | prints and blinks the RGB LED for 10 s | the text, and that the run takes 10 s |
| [`rgb-led`](rgb-led) | LED brightness, measured | dims the RGB LED and measures its own pins | the measured duty of each color |
| [`speaker-microphone`](speaker-microphone) | Sound, there and back | plays a tone and says what the microphones heard | the pitch heard, and silence when nothing plays |
| [`lcd-display`](lcd-display) | LCD that can't be read back | draws from a frame buffer and answers from it | the bytes sent to the LCD for any pixel |

## Good to know

The LCD can't be read back, so its sample trusts the frame buffer. Don't use deep sleep: it switches off the USB port the board is graded through. ESP-IDF builds are slow; `MINIMAL_BUILD` in the samples' CMakeLists.txt cuts most of that.

`environment/` is the box the model works in, and `grader.Dockerfile` is the box that grades. Both start from the same pinned image.
