# Zephyr on Renode, a simulated board

| Sample | Shows | The firmware | The grader checks |
|---|---|---|---|
| [`hello-world`](hello-world) | Seeing the LED itself | prints and blinks for 10 s | every change of the LED's pin, to 5 ms of simulated time |

## Good to know

Check that Renode keeps the right time for your board before you grade timing. In this image, STM32F4 Discovery firmware runs 2.33 times too slowly, because Renode's system timer is set to 72 MHz and Zephyr's to 168 MHz. The nRF52840 DK is exact.

`environment/` is the box the model works in, and `grader.Dockerfile` is the box that grades. Both start from the same pinned image.
