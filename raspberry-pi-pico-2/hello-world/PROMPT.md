# Title
Blink the Raspberry Pi Pico 2's LED for 10 seconds and say hello

# Context
You are writing pico-sdk firmware for the Raspberry Pi Pico 2 (RP2350). /app/data/README.md describes this box: how to build, where the board's LED is, and where the console goes.

# Prompt
Write a pico-sdk project in /app/blinky/ that, each time the board starts:

- prints "hello world" on the console;
- then blinks the board's user LED for 10 seconds: on for 0.5 s, off for 0.5 s, ten times, printing "LED on" each time it turns the LED on and "LED off" each time it turns it off;
- then leaves the LED off, prints "done", and stays running, printing nothing more.

The console is the board's USB port (USB serial). Print exactly these lines and nothing else of your own:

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

pico-build /app/blinky
