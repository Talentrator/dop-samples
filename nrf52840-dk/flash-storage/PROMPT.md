# Title
Remember a word on the nRF52840 DK across resets

# Context
You are writing nRF Connect SDK (Zephyr) firmware for the Nordic nRF52840 DK. /app/data/README.md describes this box: how to build, and where the console goes.

# Prompt
Write a Zephyr application in /app/memory/ that keeps two values in the chip's flash, so that they survive a reset: how many times the board has started, and a word.

Each time the board starts, print these two lines on the console (UART0, 115200 baud, 8N1):

boots N
word W

N counts the starts, this one included: it goes up by 1 each time. W is the last word saved, or "none" if no word was ever saved.

Then read lines from the console, each ending with a newline (\n). For "save W", where W is 1 to 20 letters and digits, store the word in flash and then print "saved". A reset can come any time after "saved". Print nothing else.

Build it with:

ncs-build /app/memory
