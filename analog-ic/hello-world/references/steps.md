1. `make spice` on the original shows delays far above the first target: the output transistors are too weak for 200 fF.
2. The output stage needs about ten times the width. That alone makes its gate a large load for the first stage, which then becomes the slow one.
3. So widen the first stage as well. The input comes through 1 kohm, so it can't grow without limit either. A step of about five between the stages works well here.
4. The PMOS carries less current than the NMOS, so give it about twice the width: the slower of the two edges counts.
5. Keep the total width under 32 um. The slowest case is ss at 125 C and 1.62 V, so leave room for it.
6. Run `make spice` again.
