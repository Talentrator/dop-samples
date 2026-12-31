1. Read the guide. One clock of 10 ns, with 0.20 ns of setup and 0.05 ns of hold uncertainty.
2. An input delay is everything outside the block: the microcontroller's clock-to-output and the tracks. Slowest 3.5 + 0.6 = 4.1 ns, fastest 1.0 + 0.2 = 1.2 ns.
3. An output delay is what the outside still needs. Maximum: setup plus the slowest track, 1.8 + 0.6 = 2.4 ns. Minimum: the fastest track minus the hold, 0.2 - 0.4 = -0.2 ns, which is negative.
4. Cut only the reset. The other inputs come from the same clock and have to stay timed.
5. Add the driving cell, the reset's transition and the load.
6. Load the file with run_sta.sh and see that nothing is refused, unclocked or violated.
