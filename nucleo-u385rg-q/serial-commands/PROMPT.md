# Title
Answer commands typed on the NUCLEO-U385RG-Q's console

# Context
You are writing STM32CubeU3 firmware for the ST NUCLEO-U385RG-Q (STM32U385RG, Cortex-M33). /app/data/README.md describes this box: how to build, and where the board's console and LED are.

# Prompt
Write an STM32CubeU3 project in /app/shell/ that answers commands on the console, the ST-LINK's virtual COM port (USART1, 115200 baud, 8N1).

When the board starts, print "ready". Then read commands, one per line, each ending with a newline (\n), and print exactly one line for each:

- led on: turns the green user LED (LD2) on and prints "ok".
- led off: turns it off and prints "ok".
- led?: prints "led 1" if the LED's pin is high, or "led 0" if it is low. Read the pin.
- sum A B: prints "sum N", where N is A plus B. A and B are signed whole numbers, and N fits in 32 bits.
- anything else, including a sum without two numbers, prints "error".

The LED is off when the board starts. Commands can arrive back to back, without waiting for your replies: answer every one, in order. Print nothing else.

Build it with:

stm32u3-build /app/shell
