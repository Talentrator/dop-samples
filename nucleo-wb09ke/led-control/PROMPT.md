# Title
Control the NUCLEO-WB09KE's three LEDs and read their pins

# Context
You are writing STM32CubeWB0 firmware for the ST NUCLEO-WB09KE (STM32WB09KE, Cortex-M0+). /app/data/README.md describes this box: how to build, where the board's LEDs are, and where the console goes.

# Prompt
Write an STM32CubeWB0 project in /app/leds/ that controls the board's three user LEDs from the console, the ST-LINK's virtual COM port (USART1, 115200 baud, 8N1).

When the board starts, turn all three LEDs off and print "ready". Then read lines "leds N" from the console, each ending with a newline (\n). N is from 0 to 7: bit 0 is LD1, bit 1 is LD2 and bit 2 is LD3, and a LED is lit where its bit is 1. For each line, set the LEDs, then read the pins' levels back and print

PB1=a PB2=b PB4=c

where a, b and c are 1 for a high pin and 0 for a low one.

Lines can arrive back to back: answer every one, in order. Print nothing else.

Build it with:

stm32wb0-build /app/leds
