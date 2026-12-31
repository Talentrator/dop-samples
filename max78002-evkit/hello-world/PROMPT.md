# Title
Blink the MAX78002 EV Kit's LED for 10 seconds and say hello

# Context
You are writing MSDK firmware for the Analog Devices MAX78002 EV Kit. /app/data/README.md describes this box: how to build, where the board's LEDs are, and where the console goes.

# Prompt
Write an MSDK project in /app/blinky/ that, each time the board starts:

- prints "hello world" on the console;
- then blinks LED1 for 10 seconds: on for 0.5 s, off for 0.5 s, ten times, printing "LED on" each time it turns the LED on and "LED off" each time it turns it off;
- then leaves the LED off, prints "done", and stays running, printing nothing more.

The console is UART0 at 115200 8N1. Print exactly these lines and nothing else of your own:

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

max78002-build /app/blinky
