# Title
Talk to the nRF9151 DK's LTE modem with AT commands

# Context
You are writing nRF Connect SDK (Zephyr) firmware for the Nordic nRF9151 DK. /app/data/README.md describes this box: how to build, what a project that uses the modem needs, and where the console goes. There is no mobile network.

# Prompt
Write a Zephyr application in /app/modem/ that passes AT commands from the console (UART0, 115200 baud, 8N1) to the LTE modem.

When the board starts, start the modem library and then print "ready", within 3 seconds. Then read AT commands from the console, one per line, each ending with a newline (\n), and send each to the modem. Print everything the modem answers: any information lines first, then the final OK or ERROR.

Commands can arrive back to back, up to 200 characters in all: answer every one, in order. Print nothing else of your own.

Build it with:

ncs-build /app/modem
