# Title
Hello World and alternating LEDs on the CY8CKIT-062S2-AI

# Context
You are writing firmware for the Infineon CY8CKIT-062S2-AI (PSoC 62S2 AI Evaluation Kit). /app/data/README.md describes this box: the ModusToolbox libraries in it, how to build, the board's LEDs, and where the console goes.

# Prompt
Write a ModusToolbox application in /app/blinky/ for the CY8CKIT-062S2-AI that, after reset:

- prints "Hello World" on the console (KitProg3's USB-UART, 115200 8N1);
- then for 10 seconds switches between the board's two user LEDs, LED1 and LED2: LED1 lit alone for 500 ms, then LED2 lit alone for 500 ms, and so on, starting with LED1;
- each time it switches, prints the name of the LED it has just lit;
- after the 10 seconds, turns both LEDs off, prints "Done" and does nothing more.

The console must show exactly these lines and nothing else:

Hello World
LED1
LED2
LED1
...
LED2
Done

Build it with:

psoc6-build /app/blinky
