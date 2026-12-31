"""The checks, run inside FreeCAD: freecadcmd /tests/grade.py. Writes /tmp/checks.json."""
import json
import math

import FreeCAD as App
import Part

EPS = 0.005                 # mm, allowed on every measured size
RULES = json.load(open("/tests/hidden/rules.json"))
X0, X1 = RULES["x"]
checks = {}


def solids(path):
    doc = App.openDocument(path, True)
    found = [s for o in doc.Objects if o.Visibility and hasattr(o, "Shape") and not o.InListRecursive for s in o.Shape.Solids]
    return doc, found


def rays(part):
    """(inner radius, thickness) of the part along 72 directions from the axis, at five places on its length."""
    out = []
    for i in range(5):
        x = X0 + (X1 - X0) * (0.1 + 0.2 * i)
        for k in range(72):
            a = math.radians(5 * k + 1)
            far = App.Vector(x, 100 * math.cos(a), 100 * math.sin(a))
            hit = part.common(Part.makeLine(App.Vector(x, 0, 0), far))
            ends = [math.hypot(v.Y, v.Z) for v in hit.Vertexes]
            out.append((min(ends), hit.Length) if ends else (float("inf"), 0.0))
    return out


def run():
    doc, found = solids("/app/part.FCStd")
    ok = len(found) == 1 and found[0].isValid() and found[0].isClosed()
    checks["one_solid"] = [ok, f"{len(found)} visible solids"]
    if not found:
        return
    part = found[0]
    box = part.BoundBox
    tol = RULES["length_tol"] + EPS
    checks["length"] = [abs(box.XMin - X0) <= tol and abs(box.XMax - X1) <= tol, f"it runs from x = {box.XMin:.3f} to {box.XMax:.3f}, want {X0:g} to {X1:g}"]
    r = rays(part)
    lo, hi = min(a for a, _ in r) * 2, max(a for a, _ in r) * 2
    a, b = RULES["bore"]
    checks["slides_on_the_shaft"] = [lo >= a - EPS and hi <= b + EPS, f"the bore measures {lo:.3f} to {hi:.3f} mm round the axis, want {a} to {b}"]
    wall = min(t for _, t in r)
    checks["wall"] = [wall >= RULES["wall_min"] - EPS, f"the thinnest wall is {wall:.3f} mm, want {RULES['wall_min']}"]
    scene = App.openDocument("/tests/hidden/scene.FCStd", True)
    gap = part.distToShape(scene.getObject("Housing").Shape)[0]
    checks["clear_of_the_housing"] = [gap >= RULES["gap_min"] - EPS, f"it comes within {gap:.3f} mm of the housing, want {RULES['gap_min']}"]


try:
    run()
finally:
    with open("/tmp/checks.json", "w") as f:
        json.dump(checks, f)
