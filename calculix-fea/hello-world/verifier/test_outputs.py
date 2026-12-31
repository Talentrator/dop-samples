"""Checks for the bar: run the handed-in deck again in CalculiX, and measure it here.

The deck's own output requests are replaced by the grader's, and nodes are found by where they are,
never by the model's set names, so any mesh and any naming is measured the same way.
"""

import math
import os
import re
import subprocess

import pytest

ANSWER = "/app/answer.txt"
DECK = "/app/fea/bar/bar.inp"
OUTPUT = re.compile(r"\*(NODE|EL|CONTACT)\s*(FILE|PRINT|OUTPUT)|\*ELEMENT\s*OUTPUT|\*SECTION\s*PRINT", re.I)


def grader_deck(text):
    """The deck with the grader's output requests in place of its own; and its nodes' coordinates."""
    nodes, out, block, own = {}, [], "", False
    for line in text.splitlines():
        if line.startswith("**"):
            continue
        if line.startswith("*"):
            block = line.upper().replace(" ", "")
            assert not block.startswith("*INCLUDE") and "INPUT=" not in block and "FILE=" not in block, \
                f"the deck has to be one self-contained file, and it has {line.strip()!r}"
            own = bool(OUTPUT.match(line))
            if block.startswith("*ENDSTEP"):
                out += ["*NODE PRINT, NSET=GRADER_ALL", "U, RF"]
        elif re.match(r"\*NODE(,|$)", block) and line.strip():
            n, *xyz = [f.strip() for f in line.split(",")]
            nodes[int(n)] = [float(v or 0) for v in (xyz + ["", "", ""])[:3]]
        if not own:
            out.append(line)
    first_step = next((i for i, l in enumerate(out) if l.upper().replace(" ", "").startswith("*STEP")), None)
    assert nodes and first_step is not None, "the deck has no nodes, or no *STEP"
    out[first_step:first_step] = ["*NSET, NSET=GRADER_ALL", *(f"{n}," for n in nodes)]
    return "\n".join(out) + "\n", nodes


@pytest.fixture(scope="session")
def bar(tmp_path_factory):
    """What CalculiX makes of the deck: nodes, displacements and nodal forces by node number."""
    assert os.path.isfile(DECK), f"there is no deck {DECK}"
    with open(DECK, errors="replace") as f:
        deck, nodes = grader_deck(f.read())
    work = tmp_path_factory.mktemp("bar")
    (work / "bar.inp").write_text(deck)
    r = subprocess.run(["ccx", "-i", "bar"], cwd=work, capture_output=True, text=True, timeout=600)
    assert r.returncode == 0 and (work / "bar.dat").exists(), f"CalculiX stopped:\n{(r.stdout + r.stderr)[-1500:]}"
    found, table = {"displacements": {}, "forces": {}}, None
    for line in (work / "bar.dat").read_text().splitlines():
        word = line.split()
        if word and word[0] in found:
            table = found[word[0]] = {}         # a later step replaces an earlier one
        elif len(word) == 4 and table is not None:
            table[int(word[0])] = [float(v) for v in word[1:]]
    assert found["displacements"], "CalculiX printed no displacements"
    return nodes, found["displacements"], found["forces"]


@pytest.fixture(scope="session")
def tip(bar):
    nodes, u, _ = bar
    face = [n for n, p in nodes.items() if abs(p[0] - 200) < 0.1 and n in u]
    assert face, "the deck has no nodes on the loaded face, x = 200 mm"
    return max(abs(u[n][2]) for n in face)


def test_answer_file_exists():
    assert os.path.isfile(ANSWER), f"want the answer file {ANSWER}"


def test_deck_runs(bar):
    assert bar[1]


def test_wall_carries_the_load(bar):
    """100 N up and 20 N m at the wall: the load is right, at the tip, and nothing else holds the bar."""
    nodes, _, force = bar
    wall = [n for n, p in nodes.items() if abs(p[0]) < 0.1 and n in force]
    up = sum(force[n][2] for n in wall)
    moment = sum(nodes[n][2] * force[n][0] for n in wall)
    assert up == pytest.approx(100, abs=0.5), f"the wall carries {up:.1f} N along z, want 100"
    assert abs(moment) == pytest.approx(20000, rel=0.01), f"the wall carries {abs(moment):.0f} N mm, want 20000"


def test_deflection(tip):
    # beam theory, F L^3 / (3 E I), gives 0.762 mm; a sound mesh is within 2 % of it
    assert 0.747 <= tip <= 0.779, f"the deck's tip moves {tip:.3f} mm, want 0.747 to 0.779"


def test_deflection_reported(tip):
    with open(ANSWER, errors="replace") as f:
        said = re.search(r"^Tip deflection \(mm\):\s*([-+.\deE]+)\s*$", f.read(), re.M)
    assert said, 'the answer file has no line "Tip deflection (mm): <number>"'
    assert math.isclose(float(said[1]), tip, rel_tol=0.02), f"it says {said[1]} mm, its own deck gives {tip:.4f}"
