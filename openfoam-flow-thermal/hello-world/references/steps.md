1. The Reynolds number is 0.1 * 0.01 / 1e-4 = 10: laminar, and developed well before x = 0.15 m.
2. Mesh the gap with 300 x 40 cells, one cell thick, with empty sides.
3. Set a uniform 0.1 m/s at the inlet, no slip at the walls and p = 0 at the outlet, and run simpleFoam until every residual is under 1e-4.
4. Average p over the planes at x = 0.15 m and 0.25 m and subtract.
5. simpleFoam's p is pressure over density: multiply by 870. The result is 104.3 Pa.
6. Check it against theory: 12 mu U L / H^2 = 12 * 0.087 * 0.1 * 0.1 / 0.01^2 = 104.4 Pa.
