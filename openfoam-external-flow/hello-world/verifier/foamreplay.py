"""Run a handed-in OpenFOAM case again, from 0/, with the grader's own function objects.

Only 0/, constant/ and system/ are copied, so nothing the model computed is read. A dictionary can
run code while OpenFOAM reads it, so a case that has such an entry is refused before anything starts.
"""

import pathlib
import re
import shutil
import subprocess

FORBIDDEN = re.compile(r"#\s*[A-Za-z]|\bcoded\w*|\bsystemCall\b|\bdynamicCode\b|\blibs\s*\([^)]*[/.][^)]*\)", re.I)


def _nobody(work, *cmd, timeout):
    return subprocess.run(["runuser", "-u", "nobody", "--", *cmd], cwd=work, capture_output=True, text=True, timeout=timeout)


def replay(case, functions, work, timeout=900):
    """The finished run, in ``work``, and the solver's log."""
    case, work = pathlib.Path(case), pathlib.Path(work)
    assert (case / "system/controlDict").is_file(), f"there is no OpenFOAM case in {case}"
    for part in ("0", "constant", "system"):
        for f in sorted((case / part).rglob("*")):
            assert not f.is_symlink(), f"{f} is a link"
            if not f.is_file():
                continue
            text = f.read_text(errors="replace")
            bad = None if "polyMesh" in f.parts else FORBIDDEN.search(re.sub(r"//.*|/\*.*?\*/", "", text))
            assert not bad, f"{f} has {bad[0]!r}, which the prompt forbids"
            to = work / f.relative_to(case)
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, to)
    subprocess.run(["chown", "-R", "nobody", str(work)], check=True)
    for up in work.parents:                     # pytest's folders are root's alone
        if str(up).startswith("/tmp/"):
            up.chmod(0o755)
    r = _nobody(work, "foamDictionary", "system/controlDict", "-entry", "functions", "-set", "{ %s }" % functions, timeout=60)
    assert r.returncode == 0, f"system/controlDict can't be read:\n{(r.stdout + r.stderr)[-1000:]}"
    if not (work / "constant/polyMesh/points").exists():
        r = _nobody(work, "blockMesh", timeout=300)
        assert r.returncode == 0, f"blockMesh stopped:\n{(r.stdout + r.stderr)[-1500:]}"
    r = _nobody(work, "simpleFoam", timeout=timeout)
    assert r.returncode == 0, f"simpleFoam stopped:\n{(r.stdout + r.stderr)[-1500:]}"
    return work, r.stdout


def last(work, name, file="surfaceFieldValue.dat"):
    """The last line of numbers a function object wrote."""
    f = next(pathlib.Path(work).glob(f"postProcessing/{name}/*/{file}"))
    line = [l for l in f.read_text().splitlines() if l.strip() and l[0] != "#"][-1]
    return [float(x) for x in re.findall(r"[-+]?\d[\d.]*(?:e[-+]?\d+)?", line)]


def residuals(log):
    """Every initial residual of the last iteration, by field."""
    return {f: float(v) for f, v in re.findall(r"Solving for (\w+), Initial residual = ([-+.\de]+)", log.rsplit("\nTime = ", 1)[-1])}


def reported(answer, label):
    with open(answer, errors="replace") as f:
        said = re.search(rf"^{re.escape(label)}:\s*([-+.\deE]+)\s*$", f.read(), re.M)
    assert said, f'the answer file has no line "{label}: <number>"'
    return float(said[1])
