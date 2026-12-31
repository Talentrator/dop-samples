# Title
Find how far a steel bar bends under a load at its tip

# Context
You are a structural analyst. This box has CalculiX 2.23 (ccx), Gmsh and Python with numpy. There is no internet.

# Prompt
A flat steel bar sticks out of a wall. Find how far its tip moves down under a load.

- The bar is 200 mm long, 20 mm wide and 10 mm thick.
- Steel: E = 210000 MPa, Poisson's ratio 0.3. Linear static analysis; ignore the bar's own weight.
- One end is fully fixed over its whole face. The other end carries 100 N, spread over its face, pressing in the direction of the 10 mm thickness.

Write one CalculiX input deck, /app/fea/bar/bar.inp, in mm, N and MPa, with solid elements. Put one corner of the fixed face at the origin: x runs along the bar from 0 to 200, y across the width from 0 to 20, z through the thickness from 0 to 10. The load acts in -z.

Write /app/answer.txt with this one line, the largest deflection of the loaded face, in millimetres:

Tip deflection (mm): <number>

The grader runs your deck again in CalculiX 2.23 and measures it there. The deflection must be within 2 % of the exact answer, and the number you report within 2 % of your own deck's. Keep solver results (.frd, .dat) out of /app/fea/.
