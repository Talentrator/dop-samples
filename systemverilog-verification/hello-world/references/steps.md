1. Read the specification for what is fixed (one clock of `done`, the sum, the reset) and what is left open (which of six edges answers, and what `sum` shows while `done` is 0).
2. Keep an account beside the design: is an addition pending, for how many edges, and what should the sum be. Compare the pins with it in every clock.
3. Don't require three clocks because this design takes three. Another correct design may take one or six.
4. Drive what breaks a careless design: sums above 255, equal numbers, a `start` in the clock of `done`, a reset in the middle, and `a` and `b` changing right after they are taken.
5. Never raise `start` while `busy` is 1.
6. Write the same account into the assertion module, so that the assertions work without the testbench.
7. Run `make grade-local`, then break a copy of the design in one place at a time and see that each break is caught.
