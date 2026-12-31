# Title
Blink the NUCLEO-U385RG-Q's LED for 10 seconds and say hello

# Context
You are writing STM32CubeU3 firmware for the ST NUCLEO-U385RG-Q (STM32U385RG, Cortex-M33). /app/data/README.md describes this box: how to build, and where the board's console, LED and button are.

# Prompt
Write an STM32CubeU3 project in /app/blinky/ that, each time the board starts:

- prints "hello world" on the console;
- then blinks the board's green user LED (LD2) for 10 seconds: on for 0.5 s, off for 0.5 s, ten times, printing "LED on" each time it turns the LED on and "LED off" each time it turns it off;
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

stm32u3-build /app/blinky
