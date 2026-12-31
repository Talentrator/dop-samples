# Title
Find the drag of a slow oil stream on a cylinder

# Context
You are a CFD engineer. This box has OpenFOAM v2512 (blockMesh, simpleFoam and the rest) and Python with numpy. There is no internet.

# Prompt
A long round rod, 20 mm in diameter, stands across a wide, slow stream of oil. Find the drag on each metre of the rod, by CFD.

- The stream flows in +x at 0.1 m/s, far from any wall.
- Oil: density 870 kg/m3, kinematic viscosity 1e-4 m2/s. At this Reynolds number, 20, the flow is laminar and steady.

Hand in one OpenFOAM case, /app/cfd/cylinder/, in metres. Treat the flow as two-dimensional: the rod's axis is the z axis, through the origin, and the mesh is 1 m deep in z, one cell thick, with empty sides. Name the rod's wall patch "cylinder". Use simpleFoam, and put the outer boundary far enough away that it does not change the drag.

Write /app/answer.txt with this one line, the force on the rod along x, pressure and friction together, for 1 m of its length, in newtons:

Drag per metre (N/m): <number>

The grader runs your case again as it is, serially, from 0/, in OpenFOAM v2512, and measures it there. It makes the mesh with blockMesh unless constant/polyMesh is there. The drag must be within 4 % of the published value for a cylinder in an unbounded stream, and the number you report within 2 % of your own case's. In the last iteration every initial residual must be under 1e-4.

Hand in only 0/, constant/ and system/, without results, and under 50 MB. The case must hold no #codeStream, #calc, coded entries, systemCall, links, or includes from outside it.
