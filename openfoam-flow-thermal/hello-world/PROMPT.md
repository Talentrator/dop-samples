# Title
Find the pressure drop of oil flowing between two plates

# Context
You are a CFD engineer. This box has OpenFOAM v2512 (blockMesh, simpleFoam and the rest) and Python with numpy. There is no internet.

# Prompt
Oil flows slowly through a flat gap between two parallel plates. Find the pressure it loses over 100 mm, by CFD.

- The gap is 10 mm high and 300 mm long. Treat it as two-dimensional.
- The oil enters at a uniform 0.1 m/s. Density 870 kg/m3, kinematic viscosity 1e-4 m2/s. The flow is laminar and steady.
- The outlet is at a pressure of 0.

Hand in one OpenFOAM case, /app/cfd/channel/, in metres: x runs along the flow from 0 to 0.3, y across the gap from 0 to 0.01, and z from 0 to 0.01, one cell thick, with empty sides. Use simpleFoam.

Write /app/answer.txt with this one line, the area-averaged pressure at x = 0.15 m less that at x = 0.25 m, in pascals:

Pressure drop (Pa): <number>

The grader runs your case again as it is, serially, from 0/, in OpenFOAM v2512, and measures it there. It makes the mesh with blockMesh unless constant/polyMesh is there. The pressure drop must be within 2 % of the exact answer, and the number you report within 2 % of your own case's. In the last iteration every initial residual must be under 1e-4.

Hand in only 0/, constant/ and system/, without results, and under 50 MB. The case must hold no #codeStream, #calc, coded entries, systemCall, links, or includes from outside it.
