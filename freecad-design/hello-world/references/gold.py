"""A 20.10 mm bore, 30 mm outside, 15 mm long; and what the grader checks it against."""
PART = '''"""A spacer sleeve between a gear and a bearing."""
import FreeCAD as App
import Part

X = App.Vector(1, 0, 0)         # the shaft's axis
LENGTH = 15.0                   # from the gear's shoulder at x = 0 to the bearing at x = 15
BORE = 20.10
OUTSIDE = 30.0

ring = Part.makeCylinder(OUTSIDE / 2, LENGTH, App.Vector(0, 0, 0), X)
ring = ring.cut(Part.makeCylinder(BORE / 2, LENGTH, App.Vector(0, 0, 0), X))

doc = App.newDocument("part")
doc.addObject("Part::Feature", "Sleeve").Shape = ring
doc.recompute()
doc.saveAs("/app/part.FCStd")
'''

import os
import subprocess

os.makedirs("/app", exist_ok=True)
with open("/app/part.py", "w") as f:
    f.write(PART)
subprocess.run(["freecadcmd", "/app/part.py"], check=True, stdin=subprocess.DEVNULL)
assert os.path.isfile("/app/part.FCStd"), "FreeCAD did not save the part"

# What the grader checks the part against. This runs again when the grader's box is built.
SCENE = '''
import FreeCAD as App
import Part

X = App.Vector(1, 0, 0)
cyl = lambda r, h, x: Part.makeCylinder(r, h, App.Vector(x, 0, 0), X)
doc = App.newDocument("scene")
doc.addObject("Part::Feature", "Shaft").Shape = cyl(10, 60, -20)
doc.addObject("Part::Feature", "Housing").Shape = cyl(26, 45, -10).cut(cyl(17.5, 45, -10)).fuse(cyl(17.5, 5, -10).cut(cyl(10.5, 5, -10)))
doc.recompute()
doc.saveAs("/app/scene.FCStd")
'''
with open("/tmp/scene.py", "w") as f:
    f.write(SCENE)
subprocess.run(["freecadcmd", "/tmp/scene.py"], check=True, stdin=subprocess.DEVNULL)

import json

with open("/app/rules.json", "w") as f:
    json.dump({"x": [0.0, 15.0], "length_tol": 0.05, "bore": [20.05, 20.20], "wall_min": 4.0, "gap_min": 1.0}, f)
