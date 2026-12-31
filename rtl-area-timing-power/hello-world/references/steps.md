1. `make ppa` on the original gives the area to beat. Almost all of it is the two 8 by 8 multipliers.
2. Only one product is used in a clock, so choose the two numbers first and multiply once: 16 small multiplexers replace a multiplier.
3. The choice now comes before the multiplier, so the path gets a little longer. `make ppa` shows the slack is still well above 0.
4. Don't put a register between the choice and the multiplier: the answer would come a clock late.
5. Run `make` again to see that the products are still right.
