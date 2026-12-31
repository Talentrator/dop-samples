"""naive_a: the outer boundary is only 3 diameters away. The flow is squeezed past the cylinder, and the drag comes out too high."""
import pathlib
import re
import shutil
import subprocess

RHO, NU = 870.0, 1e-4                      # the oil: kg/m3, m2/s


def case(path, files):
    """Write an OpenFOAM case; each file gets its header."""
    for name, body in files.items():
        kind = {"U": "volVectorField", "p": "volScalarField"}.get(name.split("/")[1], "dictionary")
        f = pathlib.Path(path, name); f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(f"FoamFile {{ version 2.0; format ascii; class {kind}; object {f.name}; }}\n{body}\n")


def solve(path):
    """Mesh and run a copy, so that no results are handed in; returns the copy."""
    work = pathlib.Path("/tmp/work", pathlib.Path(path).name)
    shutil.rmtree(work, ignore_errors=True); shutil.copytree(path, work)
    for tool in ("blockMesh", "simpleFoam"):
        subprocess.run([tool, "-case", str(work)], check=True, stdout=subprocess.DEVNULL)
    return work


def last(work, name, file="surfaceFieldValue.dat"):
    """The last line of numbers a function object wrote."""
    f = next(work.glob(f"postProcessing/{name}/*/{file}"))
    return [float(x) for x in re.findall(r"[-+.\deE]+", [l for l in f.read_text().splitlines() if l[0] != "#"][-1])]


SCHEMES = """ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; }
divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes { default corrected; }"""
SOLUTION = """solvers
{
    p { solver GAMG; smoother GaussSeidel; tolerance 1e-9; relTol 0.05; }
    U { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-10; relTol 0.1; }
}
SIMPLE { consistent yes; pRefCell 0; pRefValue 0; residualControl { p 1e-6; U 1e-7; } }
relaxationFactors { equations { U 0.9; } }"""
CONTROL = """application simpleFoam; startFrom startTime; startTime 0; stopAt endTime; endTime 3000; deltaT 1;
writeControl timeStep; writeInterval 3000; purgeWrite 1; writePrecision 8;
functions { %s }"""
TRANSPORT = "transportModel Newtonian; nu 1e-4;"
LAMINAR = "simulationType laminar;"

D, U, FAR = 0.02, 0.1, 3                 # cylinder, stream, and the outer boundary's radius in diameters
R, RO, S = D / 2, FAR * D, 0.5 ** 0.5
NR, NT = 60, 40                              # cells outwards, and around each quarter
GROW = 12                               # last cell's size over the first's
pt = [(r * a, r * b, z) for z in (0, 1) for r in (R, RO) for a, b in ((S, S), (-S, S), (-S, -S), (S, -S))]
hexes = "\n".join(f"hex ({i} {i + 4} {j + 4} {j} {i + 8} {i + 12} {j + 12} {j + 8}) ({NR} {NT} 1) simpleGrading ({GROW} 1 1)"
                  for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)))
arcs = "\n".join(f"arc {i + o} {j + o} ({r * a} {r * b} {z})" for o, r, z in ((0, R, 0), (4, RO, 0), (8, R, 1), (12, RO, 1))
                 for (i, j), (a, b) in zip(((0, 1), (1, 2), (2, 3), (3, 0)), ((0, 1), (-1, 0), (0, -1), (1, 0))))
quarters = ((0, 1), (1, 2), (2, 3), (3, 0))
faces = lambda o: " ".join(f"({i + o} {j + o} {j + o + 8} {i + o + 8})" for i, j in quarters)
sides = " ".join(f"({i + z} {i + 4 + z} {j + 4 + z} {j + z})" for z in (0, 8) for i, j in quarters)
case("/app/cfd/cylinder", {
    "system/blockMeshDict": f"""scale 1;
vertices ( {" ".join(f"({x} {y} {z})" for x, y, z in pt)} );
blocks ( {hexes} );
edges ( {arcs} );
boundary
(
    cylinder {{ type wall; faces ({faces(0)}); }}
    farfield {{ type patch; faces ({faces(4)}); }}
    sides {{ type empty; faces ({sides}); }}
);""",
    "0/U": f"""dimensions [0 1 -1 0 0 0 0]; internalField uniform ({U} 0 0);
boundaryField {{ cylinder {{ type noSlip; }} farfield {{ type freestreamVelocity; freestreamValue uniform ({U} 0 0); value uniform ({U} 0 0); }}
sides {{ type empty; }} }}""",
    "0/p": """dimensions [0 2 -2 0 0 0 0]; internalField uniform 0;
boundaryField { cylinder { type zeroGradient; } farfield { type freestreamPressure; freestreamValue uniform 0; value uniform 0; }
sides { type empty; } }""",
    "constant/transportProperties": TRANSPORT, "constant/turbulenceProperties": LAMINAR,
    "system/fvSchemes": SCHEMES, "system/fvSolution": SOLUTION,
    "system/controlDict": CONTROL % """drag { type forces; libs (forces); writeControl timeStep; writeInterval 1;
    patches (cylinder); rho rhoInf; rhoInf 870; CofR (0 0 0); }""",
})
work = solve("/app/cfd/cylinder")
drag = last(work, "drag", "force.dat")[1]                                   # the x component of the total force, N
pathlib.Path("/app/answer.txt").write_text(f"Drag per metre (N/m): {drag:.4f}\n")
