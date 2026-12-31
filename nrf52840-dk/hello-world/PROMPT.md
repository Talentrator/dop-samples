# Title
Blink the nRF52840 DK's LED for 10 seconds and say hello

# Context
You are writing nRF Connect SDK (Zephyr) firmware for the Nordic nRF52840 DK. /app/data/README.md describes this box: how to build, where the board's LEDs are, and where the console goes.

# Prompt
Write a Zephyr application in /app/blinky/ that, each time the board starts:

- prints "hello world" on the console;
- then blinks LED1 (Zephyr's led0) for 10 seconds: on for 0.5 s, off for 0.5 s, ten times, printing "LED on" each time it turns the LED on and "LED off" each time it turns it off;
- then leaves the LED off, prints "done", and prints nothing more.

The console is UART0 at 115200 8N1. Zephyr's own boot banner before "hello world" is fine. After it, print exactly these lines and nothing else:

hello world
LED on
LED off
LED on
LED off
...
LED on
LED off
done

That is "hello world", then "LED on" and "LED off" alternating, 20 lines in all, then "done".

Build it with:

ncs-build /app/blinky
