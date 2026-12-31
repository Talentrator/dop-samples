# Title
Answer commands typed on the Arduino Nano Matter's serial port

# Context
You are writing an Arduino sketch for the Arduino Nano Matter (Silicon Labs MGM240S). /app/data/README.md describes this box: how to build, the board's RGB LED, and the Serial console.

# Prompt
Write a sketch in /app/shell/ (main file /app/shell/shell.ino) that answers commands on Serial at 115200 baud.

When the board starts, turn the red LED (LEDR) off and print "ready". Then read commands, one per line, each ending with a newline (\n), and print exactly one line for each:

- led on: lights the red LED and prints "ok".
- led off: turns it off and prints "ok".
- pin?: reads the level of the red LED's pin, and prints "pin 1" if it is high or "pin 0" if it is low.
- sum A B: prints "sum N", where N is A plus B. A and B are signed whole numbers, and N fits in 32 bits.
- anything else, including a sum without two numbers, prints "error".

Commands can arrive back to back, up to 200 characters in all, without waiting for your replies: answer every one, in order. Print nothing else.

Build it with:

nano-matter-build /app/shell
