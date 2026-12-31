A gear and a bearing sit on the same shaft and have to be held 15 mm apart. Design the plain spacer sleeve that goes between them, in code, with FreeCAD's Python.

The parts around it are in /app/data/task as STEP files, in one coordinate system in millimetres. The shaft's axis is the x axis.

- shaft.step: the shaft, 20.00 mm in diameter.
- housing.step: the housing round the shaft. Its bore is 35 mm in diameter. It doesn't turn, and the sleeve turns with the shaft.

What the sleeve has to do:

- It fills the space from the gear's shoulder at x = 0 to the bearing at x = 15. Its length may be off by 0.05 mm.
- It is slid on by hand and mustn't rattle: its bore is 0.05 to 0.20 mm larger in diameter than the shaft.
- Its wall is at least 4 mm thick everywhere.
- It stays at least 1 mm away from the housing.
- It is one solid.

Everything else is yours to choose.

Save the part as /app/part.FCStd, in the coordinates of the STEP files. Only visible solids count. Save the script that makes it as /app/part.py. `freecadcmd /app/part.py` runs it.
