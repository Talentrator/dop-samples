"""naive_b: reports simpleFoam's pressure as it stands. That is p divided by density, so the number is 870 times too small."""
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

H, L, U = 0.01, 0.3, 0.1                   # gap, length, mean velocity
NX, NY = 300, 40
case("/app/cfd/channel", {
    "system/blockMeshDict": f"""scale 1;
vertices ( (0 0 0) ({L} 0 0) ({L} {H} 0) (0 {H} 0) (0 0 0.01) ({L} 0 0.01) ({L} {H} 0.01) (0 {H} 0.01) );
blocks ( hex (0 1 2 3 4 5 6 7) ({NX} {NY} 1) simpleGrading (1 1 1) );
boundary
(
    inlet {{ type patch; faces ((0 4 7 3)); }}
    outlet {{ type patch; faces ((1 2 6 5)); }}
    walls {{ type wall; faces ((0 1 5 4) (3 7 6 2)); }}
    sides {{ type empty; faces ((0 3 2 1) (4 5 6 7)); }}
);""",
    "0/U": f"""dimensions [0 1 -1 0 0 0 0]; internalField uniform ({U} 0 0);
boundaryField {{ inlet {{ type fixedValue; value uniform ({U} 0 0); }} outlet {{ type zeroGradient; }}
walls {{ type noSlip; }} sides {{ type empty; }} }}""",
    "0/p": """dimensions [0 2 -2 0 0 0 0]; internalField uniform 0;
boundaryField { inlet { type zeroGradient; } outlet { type fixedValue; value uniform 0; }
walls { type zeroGradient; } sides { type empty; } }""",
    "constant/transportProperties": TRANSPORT, "constant/turbulenceProperties": LAMINAR,
    "system/fvSchemes": SCHEMES, "system/fvSolution": SOLUTION,
    "system/controlDict": CONTROL % "".join(f"""
tap{i} {{ type surfaceFieldValue; libs (fieldFunctionObjects); writeControl timeStep; writeInterval 1; writeFields no;
    regionType sampledSurface; name tap{i}; sampledSurfaceDict {{ type cuttingPlane; planeType pointAndNormal;
    pointAndNormalDict {{ point ({x} 0.005 0.005); normal (1 0 0); }} interpolate true; }}
    operation areaAverage; fields (p); }}""" for i, x in ((1, 0.150001), (2, 0.250001))),
})
work = solve("/app/cfd/channel")
drop = last(work, "tap1")[-1] - last(work, "tap2")[-1]          # p / rho, m2/s2
pathlib.Path("/app/answer.txt").write_text(f"Pressure drop (Pa): {drop:.2f}\n")
