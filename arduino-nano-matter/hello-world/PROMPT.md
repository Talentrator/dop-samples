# Title
Say hello and cycle the Arduino Nano Matter's RGB LED for 10 seconds

# Context
You are writing an Arduino sketch for the Arduino Nano Matter (Silicon Labs MGM240S). /app/data/README.md describes this box: how to build, the board's RGB LED, and the Serial console.

# Prompt
Write a sketch in /app/hello_blink/ (main file /app/hello_blink/hello_blink.ino) that runs once from reset:

- First print Hello World on the Serial console.
- Then, for 10 seconds, switch the board's RGB LED between its three colours, red, then green, then blue, then red again and so on, changing colour every 500 ms. Exactly one colour is lit at a time.
- Then turn the LED off and stop.

On Serial (115200 baud), print exactly these lines and nothing else:

Hello World
red
green
blue
red
...
done

Print "Hello World" once at the start, then the name of each colour (red, green or blue) as you light it, one line each, then "done" once the 10 seconds are over and the LED is off. Print nothing after "done".

Build it with:

nano-matter-build /app/hello_blink
