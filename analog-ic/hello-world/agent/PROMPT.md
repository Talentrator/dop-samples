The driver in /app/data/design.spice was sized for a load of 20 fF. It now has to drive 200 fF. Change it so that it switches fast enough, and save it in the same file.

The circuit is one subcircuit, `.subckt dut vdd vss in out`. `out` has to follow `in`, not invert it.

How it is tested (tb_drive.spice): `vss` is ground. The input comes from a 0 V to VDD source through 1 kohm. It rises at 2 ns and falls at 6 ns, each in 40 ps. 200 fF hang on `out`. There are three cases: tt, 27 C, 1.8 V; ss, 125 C, 1.62 V; ff, -40 C, 1.9 V. `make spice` runs the first of them.

In every case:

- **Both edges arrive.** Within 2 ns after `in` crosses half of VDD, `out` is above 80 % of VDD (rising) or below 20 % (falling). It stays there until 3 ns after that crossing.
- **Energy.** The supply and the input together deliver at most 1.6 pJ over the 10 ns.
- **Size.** At most 8 transistors, 32 um of total width and 6 um2 of total gate area. No capacitors and no resistors.

The score is the slowest of these delays, over both edges and all three cases: at most 0.9 ns, at most 0.6 ns and at most 0.4 ns, a third each. A design that misses any limit above scores 0.

Use only the 1.8 V transistors sky130_fd_pr__nfet_01v8 and sky130_fd_pr__pfet_01v8, one X card each with `w=` and `l=` in micrometres (w from 0.42 to 100, l from 0.15 to 2). Tie the NMOS bodies to vss and the PMOS bodies to vdd.
