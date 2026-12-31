**Idea:** the sleeve's sizes come from its neighbours. The bore needs a clearance on the shaft, and the outside a gap to the housing.

**Requirements**

| The brief | Check | Wrong design that breaks only it |
|---|---|---|
| from x = 0 to x = 15, within 0.05 mm | `length` | |
| bore 0.05 to 0.20 mm larger than the shaft | `slides_on_the_shaft` | `naive_a`, 0.80 |
| wall at least 4 mm | `wall` | |
| at least 1 mm from the housing | `clear_of_the_housing` | `naive_b`, 0.80 |
| one solid | `one_solid` | |

**Steps**

1. Measure the STEP files: the shaft is 20.00 mm, the housing's bore 35 mm.
2. Bore: 20.00 plus 0.05 to 0.20, so 20.10 mm.
3. Outside: at most 35 - 2 x 1 = 33 mm, and at least 20.10 + 2 x 4 = 28.10 mm. Take 30 mm.
4. Cut one cylinder from the other along x, from 0 to 15, and save the document.

**The reference's margins:** bore 0.05 mm inside its lower limit and 0.10 mm inside its upper one, wall 4.95 mm of 4, gap 2.5 mm of 1.
