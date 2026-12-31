1. Receive the console's bytes in the UART interrupt, into a ring buffer, so that none are lost while a reply is printed.
2. In the main loop, take whole lines out of the buffer and match the command.
3. Read numbers with strtol, as signed values. sscanf needs more than the 1 KB stack ST's startup code sets.
4. Answer each line with exactly one line, and unknown input with "error".
