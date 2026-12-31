# Title
Count primes on the MAX78002's RISC-V core while the Arm core answers

# Context
You are writing MSDK firmware for the Analog Devices MAX78002 EV Kit. /app/data/README.md describes this box: how to build, how a project uses both cores, and where the console goes.

# Prompt
Write an MSDK project in /app/primes/ that uses both cores of the MAX78002. The Arm core handles the console (UART0, 115200 baud, 8N1), and the RISC-V core does the counting.

When the board starts, print "ready". Then answer these commands, one per line, each ending with a newline (\n):

- primes N: count the primes from 2 up to and including N (N is at most 60000), and print "primes C", where C is the count. It must be finished within 10 seconds.
- ping: print "pong" at once, within 0.2 seconds, even while a count is running.

A new primes command is only sent once the last one is answered. Print nothing else.

Build it with:

max78002-build /app/primes
