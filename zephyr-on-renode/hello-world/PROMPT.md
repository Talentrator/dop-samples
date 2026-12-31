# Title
Blink the nRF52840 DK's LED1 for 10 seconds and say hello

# Context
You are writing Zephyr firmware for the Nordic nRF52840 DK (nrf52840dk/nrf52840), which is simulated by Renode. /app/data/README.md describes this box: how to build, and how to run the simulation.

# Prompt
Write a Zephyr application in /app/blinky/ that, when the board starts:

- prints "hello world" on the console;
- then blinks LED1 (P0.13) for 10 seconds: on for 0.5 s, off for 0.5 s, ten times, starting with on;
- then leaves the LED off, prints "done", and prints nothing more.

Zephyr's own boot banner is fine. Print nothing else.

Build it with:

west build -b nrf52840dk/nrf52840 -d /tmp/build /app/blinky
