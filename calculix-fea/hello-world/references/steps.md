1. Mesh the bar, 200 x 20 x 10 mm, with 20 x 2 x 2 quadratic bricks (C3D20R). Linear bricks are too stiff in bending.
2. Hold every node of the face x = 0 in x, y and z.
3. Spread 100 N in -z over the nodes of the face x = 200.
4. Solve, and take the largest z displacement of that face: 0.76 mm.
5. Check it against beam theory: F L^3 / (3 E I) = 100 * 200^3 / (3 * 210000 * 1666.7) = 0.762 mm.
