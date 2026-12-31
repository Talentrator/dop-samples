# Title
Draw on the NUCLEO-U385RG-Q's LCD and read the pixels back

# Context
You are writing STM32CubeU3 firmware for the ST NUCLEO-U385RG-Q (STM32U385RG, Cortex-M33) with an X-NUCLEO-GFX01M2 display shield. /app/data/README.md describes this box: how to build, the LCD's pins, and the display driver.

# Prompt
Write an STM32CubeU3 project in /app/picture/ that, when the board starts, draws this on the 240x320 LCD, with (0,0) at the top left and the joystick below the screen:

- a pure blue background over the whole screen;
- a pure red rectangle, 120 pixels wide and 60 tall, with its top left pixel at (20,40);
- a pure green rectangle, 50 pixels wide and 100 tall, with its top left pixel at (100,200).

Within 2 seconds of the start, once the picture is complete, print "ready" on the console (USART1, 115200 baud, 8N1).

Then answer pixel requests from the console. Each is a line "X Y" that ends with a newline (\n). For each, read that pixel back from the LCD controller's own memory and print "X Y CCCC", where CCCC is its RGB565 color as 4 uppercase hex digits. Requests can arrive back to back: answer every one, in order. Print nothing else.

Build it with:

stm32u3-build /app/picture
