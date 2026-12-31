# Zephyr on Renode, a simulated board

| Sample | Shows | Answer |
|---|---|---|
| [`hello-world`](#hello-world) | Seeing the LED itself | `/app/blinky/` |

## hello-world

**Blink the nRF52840 DK's LED1 for 10 seconds and say hello**

The firmware prints and blinks for 10 s. The grader checks every change of the LED's pin, to 5 ms of simulated time.

A simulator shows what a bench can't: the LED itself. Its changes are timed in simulated time, which does not depend on how fast this machine is, so the timing checks can be tight and never flake.

| Answer | What it does | Score |
|---|---|---|
| `gold.py` | The correct answer | 1.00 |
| `naive_a.py` | 1 s in each half instead of 0.5 s, so the LED blinks at half the speed | 0.33 |
| `naive_b.py` | Uses led1 because the board calls it LED1. Zephyr counts from led0, so LED2 blinks. The console output is perfect; only the pin shows it | 0.50 |

[Prompt](hello-world/agent/PROMPT.md) · [steps](hello-world/references/steps.md) · [checks](hello-world/verifier)

## Good to know

Check that Renode keeps the right time for your board before you grade timing. In this image, STM32F4 Discovery firmware runs 2.33 times too slowly, because Renode's system timer is set to 72 MHz and Zephyr's to 168 MHz. The nRF52840 DK is exact.
