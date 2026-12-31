# Title
Hash console lines with the NUCLEO-H503RB's HASH peripheral

# Context
You are writing STM32CubeH5 firmware for the ST NUCLEO-H503RB (STM32H503RB, Cortex-M33). /app/data/README.md describes this box: how to build, and where the board's console is.

# Prompt
Write an STM32CubeH5 project in /app/digest/ that computes SHA-256 with the chip's HASH peripheral.

When the board starts, print "ready" on the console, the ST-LINK's virtual COM port (USART3, 115200 baud, 8N1). Then read lines from the console. Each is 1 to 100 characters of ASCII text and ends with a newline (\n), which is not part of the text. For each line, print the SHA-256 digest of the text as 64 lowercase hex digits, on a line of its own.

Lines can arrive back to back, up to 500 characters in all, without waiting for your replies: answer every one, in order. Print nothing else.

Build it with:

stm32h5-build /app/digest
