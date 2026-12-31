"""The outside is the housing's bore size, so the turning sleeve rubs on the housing."""
PART = '''"""A spacer sleeve between a gear and a bearing."""
import FreeCAD as App
import Part

X = App.Vector(1, 0, 0)         # the shaft's axis
LENGTH = 15.0                   # from the gear's shoulder at x = 0 to the bearing at x = 15
BORE = 20.10
OUTSIDE = 35.0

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
