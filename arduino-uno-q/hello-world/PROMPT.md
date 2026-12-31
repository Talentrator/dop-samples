# Title
Blink the Arduino UNO Q's LED for 10 seconds and say hello

# Context
You are writing an Arduino sketch for the Arduino UNO Q's STM32U585 microcontroller. /app/data/README.md describes this box: how to build, and the Monitor console.

# Prompt
Write a sketch in /app/blinky/ (main file /app/blinky/blinky.ino) that, once from each reset:

- prints "hello world" on the Monitor console (Arduino_RouterBridge);
- then blinks the built-in LED (LED_BUILTIN, which lights when its pin is low) for 10 seconds: on for 0.5 s, off for 0.5 s, ten times, printing "LED on" each time it turns the LED on and "LED off" each time it turns it off;
- then leaves the LED off and prints "done", and nothing more.

Print exactly these lines: "hello world", then "LED on" and "LED off" alternating, 20 lines in all, then "done".

Build it with:

unoq-build /app/blinky
