"""The game's arithmetic answers the same on every system that runs it, so far as the
game can see to it (package 128, step 3; carried fault 74).

A long day was sailed otherwise on a newer Linux than on an older one, to a brig aground
on the one and brought in on the other. Traced, one call the game made parted them: the
modulus of a complex number in the tide, `abs(z)`, which is the C library's `hypot`, and
which two versions of one library (glibc 2.39 and 2.43) answer differently in the last
place at about one argument in eight. `math.hypot` is Python's own code and answers alike
everywhere. With the tide's amplitude made by it the two systems sail every day sailed on
both to the last bit (docs/design/Report-Package128-Step3.md; the tables in
docs/dev/census/step3/).

Truth 7-840 guards against the C library's `hypot` coming back by two roads: the game's
code read, each name by what its file's imports and assignments say it stands for, and
`abs` watched while the tide is worked. What the reading cannot see is said at `_read`.
It says nothing of `sin`, `cos` and
the rest, which Windows' library answers differently from Linux's and no patch of a line
or two can make one (carried fault 77).
"""

from __future__ import annotations

import ast
import builtins
import cmath
from datetime import datetime, timedelta
from pathlib import Path

import freesail
import freesail.world.tide as T
from freesail.world.geo import Position

GAME = Path(freesail.__file__).resolve().parent

# In a module that works in complex numbers every `abs(` is read and listed here by its
# line's own text when it is of a real number; one not listed fails the truth, so that a
# modulus cannot be written beside them unread.
ABS_OF_A_REAL = {
    "world/tide.py": {
        "return abs(d) < 90.0",
        "offset = 0.5 * (a - c) / denom if abs(denom) > 1e-12 else 0.0",
    },
}

# The `hypot` that is not `math.hypot` and is carried, by its line's own text: numpy's is
# the C library's. Two in the search for a berth (package 90's laying of a hull afloat),
# which order the places of a grid by their distance; they did not part the two Linux
# systems on any day the step's probe sailed, and are not the tide's: found by this truth's
# reading and carried as fault 91, not mended (the lead, 10 December: mending them would
# move the berth search in the last place for no day that needs it). Whoever mends one
# strikes it from here.
CARRIED_HYPOT = {
    "world/regimes.py": [
        "off = np.hypot(east_m, north_m)",
        "near = (np.hypot(east_m, north_m) <= limit + BERTH_GRID_M) & ~np.isnan(depth)",
    ],
}


def _works_in_complex(tree: ast.Module) -> bool:
    """Whether a file works in complex numbers, by any sign of them: `cmath` brought in, a
    complex constant, the name `complex` (called, or given as a `dtype`), numpy's complex
    types, or an imaginary part read."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Import) and any(a.name == "cmath" for a in node.names):
            return True
        if isinstance(node, ast.ImportFrom) and node.module == "cmath":
            return True
        if isinstance(node, ast.Constant) and isinstance(node.value, complex):
            return True
        if isinstance(node, ast.Name) and node.id == "complex":
            return True
        if isinstance(node, ast.Attribute) and node.attr in ("complex64", "complex128", "imag"):
            return True
    return False


def _names(tree: ast.Module) -> dict[str, str]:
    """What each name of a file stands for, as far as its imports and its plain
    assignments of one name to another say: `import numpy as N` gives N for numpy,
    `from numpy import hypot as nh` gives nh for numpy.hypot, `_abs = abs` gives _abs
    for abs."""
    names: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                names[a.asname or a.name.split(".")[0]] = (
                    a.name if a.asname else a.name.split(".")[0]
                )
        elif isinstance(node, ast.ImportFrom) and node.module:
            for a in node.names:
                names[a.asname or a.name] = f"{node.module}.{a.name}"
    for _ in range(2):  # a name given another name's, once removed
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Name | ast.Attribute):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        names[target.id] = _whole(node.value, names)
    return names


def _whole(node: ast.expr, names: dict[str, str]) -> str:
    """A name or a dotted name by what it stands for."""
    if isinstance(node, ast.Name):
        return names.get(node.id, node.id)
    if isinstance(node, ast.Attribute):
        return f"{_whole(node.value, names)}.{node.attr}"
    return ast.unparse(node)


def _read(path: Path) -> tuple[bool, list[str], list[str]]:
    """A file of the game read: whether it works in complex numbers, the lines that take
    `abs(` there, and the lines that reach a modulus or a C `hypot` by another road. A
    name is read by what it stands for (`_names`), so an import under another name or
    `_abs = abs` does not hide a call. The other roads: any `hypot` that is not
    `math.hypot`; `cmath.polar`; a norm of numpy's `linalg`; anything brought in from
    `cmath` by name; and, in a file that works in complex numbers, numpy's `abs` and
    `absolute`, `operator.abs`, a call of `__abs__`, and `abs` given to another name or
    passed on uncalled.

    Not read, and said so: a modulus worked out by hand (`(re**2 + im**2) ** 0.5` is not
    the C library's `hypot`, and answers alike everywhere), a function reached through
    `getattr` or a name made at run time, and a complex number handed to a file that shows
    no sign of them. The watched test beside this one is the second road's guard for the
    tide itself."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    tree = ast.parse(text)
    in_complex = _works_in_complex(tree)
    names = _names(tree)
    absolutes: list[str] = []
    other: list[str] = []
    called = {id(node.func) for node in ast.walk(tree) if isinstance(node, ast.Call)}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "cmath":
            other.append(lines[node.lineno - 1].strip())
        if (
            in_complex
            and isinstance(node, ast.Name)
            and node.id == "abs"
            and isinstance(node.ctx, ast.Load)
            and id(node) not in called
        ):
            other.append(lines[node.lineno - 1].strip())  # `abs` under another name
        if not isinstance(node, ast.Call):
            continue
        line = lines[node.lineno - 1].strip()
        f = node.func
        whole = _whole(f, names)
        last = whole.rsplit(".", 1)[-1]
        if whole == "abs" and isinstance(f, ast.Name) and f.id == "abs":
            if in_complex:
                absolutes.append(line)
        elif whole in ("abs", "operator.abs", "builtins.abs") and in_complex:
            other.append(line)
        if last == "hypot" and whole != "math.hypot":
            other.append(line)  # numpy's, or a bare name whose owner cannot be read
        if whole == "cmath.polar":
            other.append(line)
        if last == "norm" and "linalg" in whole:
            other.append(line)
        if whole in ("numpy.abs", "numpy.absolute") and in_complex:
            other.append(line)
        if last == "__abs__" and in_complex:
            other.append(line)
    return in_complex, absolutes, other


def _the_game_read() -> tuple[list[str], dict[str, list[str]], dict[str, list[str]]]:
    """Every file of the game read: the files that work in complex numbers, their `abs(`
    not listed as of a real number, and every other road to a modulus or a `hypot`."""
    files = sorted(p for p in GAME.rglob("*.py") if "__pycache__" not in p.parts)
    assert len(files) > 100
    complex_files = []
    unread: dict[str, list[str]] = {}
    hypots: dict[str, list[str]] = {}
    for path in files:
        name = path.relative_to(GAME).as_posix()
        in_complex, absolutes, other = _read(path)
        if in_complex:
            complex_files.append(name)
            real = ABS_OF_A_REAL.get(name, set())
            extra = [line for line in absolutes if line not in real]
            if extra:
                unread[name] = extra
            # a line listed as real is still there: the list is not left to rot
            assert real <= set(absolutes), (name, sorted(real - set(absolutes)))
        if other:
            hypots[name] = other
    return complex_files, unread, hypots


def test_truth_7_840_the_game_reaches_no_hypot_but_pythons_save_the_berth_searchs_two():
    """Truth 7-840, read, the part that holds today: one file of the game works in complex
    numbers, the tide; no file reaches `cmath.polar`, a name brought in from `cmath`, a norm
    of numpy's, or a `hypot` that is not `math.hypot`, save the two of the berth search
    carried by name (carried fault 91)."""
    complex_files, _unread, hypots = _the_game_read()
    assert complex_files == ["world/tide.py"]  # there is something read, and it is known
    assert hypots == CARRIED_HYPOT, hypots


def test_truth_7_840_a_no_modulus_of_a_complex_number_is_written_in_the_game():
    """Truth 7-840, read: in a module of the game that works in complex numbers, no `abs(`
    but those listed as of a real number, each by its line's own text."""
    _complex_files, unread, _hypots = _the_game_read()
    assert unread == {}, unread


def test_truth_7_840_b_the_tide_worked_takes_no_modulus_of_a_complex_number(monkeypatch):
    """Truth 7-840, watched: the tide worked at fresh places outside every block, within a
    block and in the seam's band where the taper mixes two waters, its heights, streams and
    high waters read, with `abs` watched for a complex number: none is taken, while the
    complex sums are made (the tide's `cmath.rect` is called) and the taper is reached."""
    seen: list[str] = []
    plain_abs = builtins.abs

    def watched_abs(x):
        if isinstance(x, complex):
            seen.append(repr(x))
        return plain_abs(x)

    made = {"rect": 0, "taper": 0}
    plain_rect, plain_taper = cmath.rect, T._taper

    def rect(r, phi):
        made["rect"] += 1
        return plain_rect(r, phi)

    def taper(eleven, block, weight):
        made["taper"] += 1
        return plain_taper(eleven, block, weight)

    monkeypatch.setattr(builtins, "abs", watched_abs)
    monkeypatch.setattr(cmath, "rect", rect)
    monkeypatch.setattr(T, "_taper", taper)
    tide = T.load_tide()
    assert tide.block_bounds and tide.band_nm > 0.0
    # a place in a block's seam, found by the tide's own weight: strictly between the
    # block's water whole and the eleven's alone
    places = [Position(49.9, -5.2), Position(49.0, -6.5)]
    in_the_seam = None
    for south, north, west, east in tide.block_bounds.values():
        for i in range(40):
            for j in range(40):
                pos = Position(
                    south + (north - south) * (i + 0.5) / 40, west + (east - west) * (j + 0.5) / 40
                )
                if in_the_seam is None and 0.05 < tide.taper_at(pos) < 0.95:
                    level, consts, _, far = T.Tide.constants_about(tide, pos)
                    if made["taper"]:
                        in_the_seam = pos
        places.append(Position((south + north) / 2, (west + east) / 2))
    assert in_the_seam is not None and made["taper"] > 0
    places.append(in_the_seam)
    when = datetime(1805, 6, 12, 5, 0)
    for pos in places:
        tide.constants_about(pos)
        for hour in range(0, 26, 5):
            state = tide.at(pos, when + timedelta(hours=hour))
            assert state.amplitude_m >= 0.0
        tide.high_waters(pos, when, hours=13.0)
    assert made["rect"] > 1000
    assert seen == [], seen[:3]
