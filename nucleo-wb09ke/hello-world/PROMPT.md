# Title
Blink the NUCLEO-WB09KE's LED for 10 seconds and say hello

# Context
You are writing STM32CubeWB0 firmware for the ST NUCLEO-WB09KE (STM32WB09KE, Cortex-M0+). /app/data/README.md describes this box: how to build, and where the board's console, LEDs and buttons are.

# Prompt
Write an STM32CubeWB0 project in /app/blinky/ that, each time the board starts:

- prints "hello world" on the console;
- then blinks the board's blue user LED (LD1) for 10 seconds: on for 0.5 s, off for 0.5 s, ten times, printing "LED on" each time it turns the LED on and "LED off" each time it turns it off;
- then leaves the LED off, prints "done", and stays running, printing nothing more.

The console is the ST-LINK's virtual COM port (USART1, 115200 baud, 8N1). Print exactly these lines and nothing else of your own:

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

stm32wb0-build /app/blinky
