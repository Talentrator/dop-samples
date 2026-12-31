The block in /app/data/mult_pick.v works, and it is too large. Make it smaller without changing what it does, and save it in the same file.

What has to stay:

- With `in_valid` 1 at a rising clock edge, `y` is `c * d` if `sel` is 1 and `a * b` if it is 0, all 16 bits, right after that edge, and `out_valid` is 1. It takes new numbers in every clock.
- With `in_valid` 0, `out_valid` goes to 0 and `y` keeps its value.
- `rst` is synchronous and clears `out_valid`.
- Setup timing is met (`wns_ns` at least 0) with /app/data/ppa/constraint.sdc: a 10 ns clock, with 2 ns of input delay and 2 ns of output delay.
- The module's name and ports.

The score is the total cell area `make ppa` prints, in three steps: at most 4000 um2, at most 3200 um2 and at most 2700 um2, a third each. Timing is measured after synthesis, before placement, at the typical corner: it is a target beside the original, not a sign-off.

Keep the design synthesizable, with no initial blocks, delays, latches, attributes, synthesis directives or sky130 cells placed by hand.
