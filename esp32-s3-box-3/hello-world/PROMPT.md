# Title
Blink the ESP32-S3-BOX-3's RGB LED for 10 seconds and say hello

# Context
You are writing ESP-IDF v5.5.6 firmware for the Espressif ESP32-S3-BOX-3. /app/data/README.md describes this box: how to build, what is on which pin, and where the console goes.

# Prompt
Write an ESP-IDF project in /app/blinky/ that, each time the board starts:

- prints "hello world" on the console;
- then blinks the external RGB LED (all three colors, so white) for 10 seconds: on for 0.5 s, off for 0.5 s, ten times, printing "LED on" each time it turns it on and "LED off" each time it turns it off;
- then leaves it off, prints "done", and prints nothing more.

The console is the USB Serial/JTAG port. The chip's boot messages and ESP-IDF's own log lines ("I (123) main_task: ...") are fine. Besides those, print exactly these lines and nothing else:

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

box3-build /app/blinky
