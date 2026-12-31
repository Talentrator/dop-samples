1. The Reynolds number is 0.1 * 0.02 / 1e-4 = 20: laminar and steady, with two eddies behind the rod.
2. Mesh a ring around the rod, fine at its surface, with the outer boundary 50 diameters away.
3. Set the free stream on the outer boundary and no slip on the rod, and run simpleFoam until every residual is under 1e-4.
4. Integrate pressure and friction over the rod with the forces function object, at 870 kg/m3: 0.176 N for the 1 m deep mesh.
5. Check it: the drag coefficient is 0.176 / (0.5 * 870 * 0.1^2 * 0.02) = 2.02, and published values are 2.0 to 2.05.
