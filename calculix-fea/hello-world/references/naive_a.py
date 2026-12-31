"""naive_a: a coarse mesh of linear elements, one through the thickness. It is too stiff in bending, so the bar deflects too little."""
import pathlib
import subprocess

L, B, H, F, E, NU = 200.0, 20.0, 10.0, 100.0, 210000.0, 0.3     # mm, N, MPa
NX, NY, NZ = 20, 2, 1                                       # elements along x, y, z
fea = pathlib.Path("/app/fea/bar"); fea.mkdir(parents=True, exist_ok=True)
QUAD = False                                                   # C3D20R, or the linear C3D8

s = 2 if QUAD else 1                                            # grid points per element
num, nodes = dict(), []
for i in range(s * NX + 1):
    for j in range(s * NY + 1):
        for k in range(s * NZ + 1):
            if (i % s) + (j % s) + (k % s) <= 1:                # corners and mid-edges only
                num[i, j, k] = len(num) + 1
                nodes.append(f"{num[i, j, k]}, {L * i / s / NX:.6f}, {B * j / s / NY:.6f}, {H * k / s / NZ:.6f}")
corner = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
edge = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)]
elements = []
for i in range(NX):
    for j in range(NY):
        for k in range(NZ):
            at = [tuple(s * (b + c) for b, c in zip((i, j, k), p)) for p in corner]
            if QUAD:
                at += [tuple((p + q) // 2 for p, q in zip(at[a], at[b])) for a, b in edge]
            ids = [str(num[p]) for p in at]
            elements.append(f"{len(elements) + 1}, " + ", ".join(ids[:10]) + (",\n" + ", ".join(ids[10:]) if QUAD else ""))
held = [n for (i, j, k), n in num.items() if i == 0]
tip = [n for (i, j, k), n in num.items() if i == s * NX]
deck = ["*NODE, NSET=ALL", *nodes, f"*ELEMENT, TYPE={'C3D20R' if QUAD else 'C3D8'}, ELSET=BAR", *elements,
        "*NSET, NSET=HELD", *(f"{n}," for n in held), "*MATERIAL, NAME=STEEL", "*ELASTIC", f"{E}, {NU}",
        "*SOLID SECTION, ELSET=BAR, MATERIAL=STEEL", "*BOUNDARY", "HELD, 1, 3", "*STEP", "*STATIC", "*CLOAD",
        *(f"{n}, 3, {-F / len(tip):.8f}" for n in tip), "*NODE FILE", "U", "*NODE PRINT, NSET=ALL", "U", "*END STEP"]
(fea / "bar.inp").write_text("\n".join(deck) + "\n")

# Solve in a scratch folder, so that no results are handed in
work = pathlib.Path("/tmp/bar"); work.mkdir(exist_ok=True)
(work / "bar.inp").write_text((fea / "bar.inp").read_text())
subprocess.run(["ccx", "-i", "bar"], cwd=work, check=True, stdout=subprocess.DEVNULL)
u = {int(l.split()[0]): float(l.split()[3]) for l in (work / "bar.dat").read_text().splitlines() if len(l.split()) == 4}
deflection = max(abs(u[n]) for n in tip)
pathlib.Path("/app/answer.txt").write_text(f"Tip deflection (mm): {deflection:.4f}\n")
