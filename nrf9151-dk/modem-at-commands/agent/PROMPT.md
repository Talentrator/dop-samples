Write a Zephyr application in /app/modem/ that passes AT commands from the console (UART0, 115200 baud, 8N1) to the LTE modem.

When the board starts, start the modem library and then print "ready", within 3 seconds. Then read AT commands from the console, one per line, each ending with a newline (\n), and send each to the modem. Print everything the modem answers: any information lines first, then the final OK or ERROR.

Commands can arrive back to back, up to 200 characters in all: answer every one, in order. Print nothing else of your own.

Build it with:

ncs-build /app/modem
