"""Package 90, A1a and A1b: the whole lateen, its side and its going about.

A whole lateen (a sail of class `lateen` not cut at the mast, carrying `dipping`) keeps the side of
its mast its yard hangs on (`Sail.lug_side`), found once as it is first set; on the weather side it
lies against its mast and draws with the lug's two-thirds; its yard is shifted round the mast by
itself (`shift`, `change` or `dip`: `change_lateen`), peaked and never lowered; the watch says when
a gybe or a shift of wind through the bow has left it on its mast; and a rig of whole lateens with
no head sail and no braced yard will not lie to. No committed file carries one (the 64's and the
74's mizzen course are lateens cut at the mast and go about as a ship's mizen, every order of
theirs as before). docs/design/Design-Package90-Engine.md §2.3, §2.3a, §2.4.4; the lead's
rulings, docs/design/Plan-Package90.md §13.1; docs/dev/TuningNotes.md, "Package 90, A1a".

Each test enters by the door the behaviour is met at: a ship file loaded as the game loads it (the
probes of `tests/rig_fixtures.py`, written with `dipping` on each whole lateen) and an order given
as a player gives it, from a settle on the starboard tack (seed 7, 15 knots from the north, her head
292.5 degrees, plain sail trimmed).
"""

from __future__ import annotations

import ast
import io
import math
import re
from datetime import datetime
from pathlib import Path

import pytest
from rig_fixtures import (
    brig_with_settee_doc,
    polacre_probe_doc,
    tartane_probe_doc,
    write_ship,
    xebec_probe_doc,
)

from freesail import units
from freesail.api import queries
from freesail.api.session import make_world
from freesail.core import replay
from freesail.core.world import Scenario
from freesail.evolutions import scripts
from freesail.evolutions import trim as yard_trim
from freesail.orders import navigation
from freesail.physics import sails as P
from freesail.physics import strain
from freesail.physics.sails import against_the_mast, compute_sail_forces
from freesail.ship.loader import load_ship
from freesail.ship.parts import HelmMode, LineState, SailState
from freesail.standing.runtime import contrary
from freesail.world import captains as C

XEBEC_LATEENS = ("fore.lateen", "main.lateen", "mizzen.lateen")
# The committed files with a whole lateen, and its sails (package 90: the tartane's two files,
# her builder's, her great lateen, her mizen and her bouffette dipping; the polacre's two, her
# builder's, her fore lateen and her mizen dipping; the xebec's two, her builder's, her three
# lateens and her three small lateens; old: the tartane's alone, and before them none, every guard
# below over every committed file). The guards of "a ship with no whole lateen" range over the
# rest, `NO_WHOLE_LATEEN`; their own cases are theirs (`tests/test_tartane.py`,
# `tests/test_polacre.py`, `tests/test_xebec.py`).
WHOLE_LATEENS_OF = {
    **{
        stem: {"main.lateen", "mizzen.lateen", "main.bouffette"}
        for stem in ("coastguard-tartane", "tartane")
    },
    **{stem: {"fore.lateen", "mizzen.lateen"} for stem in ("polacre", "polacre-of-war")},
    **{
        stem: {*XEBEC_LATEENS, *(f"{m}.small_lateen" for m in ("fore", "main", "mizzen"))}
        for stem in ("merchant-xebec", "xebec")
    },
}
NO_WHOLE_LATEEN = [
    str(p) for p in sorted(Path("data/ships").glob("*.yaml")) if p.stem not in WHOLE_LATEENS_OF
]
# the trunk's answer to words that begin with no verb of hers (nudge 46, item 4)
NOT_HERS = (
    "is not an order this ship understands. An order begins with a verb such as set, take in, "
    "furl, reef, shake out, brace, trim or haul."
)


def test_each_committed_files_whole_lateens_are_its_row_and_no_other():
    """The table both ways: each committed file's whole lateens (`scripts.is_whole_lateen`) are its
    row of `WHOLE_LATEENS_OF`, and a file with no row has none (package 90, the tartane's builder;
    old: no committed file carried one). The polacre's two files have rows since her builder's.
    Its name lists no hull (the lead's nudge 177), its entry in `tests/conftest.py` moved by name
    with it; old:
    `test_the_committed_files_with_a_whole_lateen_are_the_tartanes_and_no_other`."""
    for path in sorted(Path("data/ships").glob("*.yaml")):
        whole = {sl.id for sl in load_ship(path).sails.values() if scripts.is_whole_lateen(sl)}
        assert whole == WHOLE_LATEENS_OF.get(path.stem, set()), path


def _dipping(doc: dict) -> dict:
    """The document with `dipping: true` on each of its whole lateens (stage 0L's key)."""
    for s in doc["sails"]:
        if s.get("class") == "lateen" and not s.get("cut_at_mast"):
            s["dipping"] = True
    return doc


def _settle(path, heading: float = 292.5, seconds: int = 900) -> bytes:
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=15.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=heading,
        ship_speed_kn=5.0,
    )
    world = make_world(7, path, scenario)
    world.submit("set plain sail")
    for i in range(seconds):
        if i % 120 == 0 and i > 300:
            world.submit("trim sails")
        world.tick()
    return replay.checkpoint_bytes(world)


def _from(settled: bytes):
    world = replay._Unpickler(io.BytesIO(settled)).load()
    replay._rebind(world)
    return world


# The air each probe lies to in, hove to, in knots (the lead's nudge 132, item 3: an all-lateen
# hull, `scripts.all_lateen`, is said hove to only lying to, her way under `way_off_kn`, a knot and
# a half). The xebec's is 3.89 knots, the 2 m/s her tests were measured in: the figure was handed to
# `wind.follow` as metres a second where its name said knots, and is filed as the wind it gave (the
# lead's nudge 235; old: 2.0, read as knots and given as 2 m/s). From her settle in 15 knots, the
# wind eased a minute before `heave to`, she is said hove to and lies 42.8 to 52.4 degrees off at
# 1.20 to 1.69 knots, 200 to 400 s after the order; as she does in 2, 3 and 4 knots. From 6 knots
# she forereaches (1.7 to 3.9 knots in 6 to 15) and is told so at the heave-to's 600 s ("Could not
# heave to: she would not lie to on the starboard tack; ... she forereaches at a knot and a half"),
# measured (docs/dev/TuningNotes.md). The polacre, her square main course set, is not all-lateen
# and heaves to as before.
LIES_TO_KN = {"xebec": 3.89}

# The air the polacre probe lies to in, hove to (the lead's nudge 232, rule 1: "Hove to" is said of
# her rig only in her band, under 1.6 knots and 45 to 65 degrees off, held a minute;
# `scripts.HOVE_TO_BAND_KN`). From her settle in 15 knots, the wind eased a minute before the
# order: in 8 to 13 knots she is said hove to (in 12, at 673 s, 52 to 59 degrees off and never
# over 1.41 knots); in 15 knots she forereaches at a knot and a half five points off, and at the
# heave-to's limit its line says so and names `wear ship`. Before, she was said hove to in the
# 15 knots she was settled in, under her lying-to canvas, 986 s after the order.
POLACRE_LIES_TO_KN = 12.0


def _eased_to_her_air(world, probe: str, knots: float | None = None) -> None:
    """The wind eased, a minute before `heave to`, to the air she lies to in, in knots, where it is
    given (`knots`, else `POLACRE_LIES_TO_KN` and `LIES_TO_KN`, the xebec's); else as she was
    settled. Every probe's air reaches the wind by `units.knots_to_ms` (the lead's nudge 235:
    the xebec's, merged with the polacre's road, was handed on as metres a second)."""
    if knots is None:
        knots = POLACRE_LIES_TO_KN if probe == "polacre" else LIES_TO_KN.get(probe)
    if knots is None:
        return
    wind = world.wind
    wind.follow(wind.base_direction, units.knots_to_ms(knots))
    world.scenario.wind_speed_kn = knots
    world.run(60)


def _hove_to_in_her_air(world, probe: str, seconds: int = 400, knots: float | None = None) -> None:
    """`heave to` in the air she lies to in (`_eased_to_her_air`; `knots` where given): the polacre
    until she lies to and has lain to 218 s (`_lain_to`), any other for `seconds` from the order,
    as before."""
    if probe == "polacre":
        _lain_to(world, knots=knots)
        return
    _eased_to_her_air(world, probe, knots)
    world.submit("heave to")
    world.run(seconds)


# What a speed given to a wind is, as far as its source tells (`_WindSpeeds.kind`)
_MS, _KNOTS, _FIGURE, _TWICE = "metres a second", "knots", "a bare figure", "converted twice"
_FORM = (
    "a wind's speed is metres a second: give it by units.knots_to_ms(<knots>), or as the wind's "
    "own speed"
)


class _WindSpeeds(ast.NodeVisitor):
    """The speeds a source gives a wind, each with what is wrong with it, or None (`given`): its
    line, its words and the fault. Read: the second argument (or `speed=`) of `follow` on a wind,
    and what is set on a wind's `speed` or `base_speed` by `=`, an annotated or a paired
    assignment, `+=`, `-=` or `setattr`. A wind is a name or an attribute ending in "wind", a
    `Wind(...)`, or a name bound to one of these.

    Wrong, and nothing else is: a figure other than 0 given as it stands, or added to a speed; a
    speed whose name says knots (`..._kn`, `knots`), or that `ms_to_knots` gave, not converted;
    and a speed converted twice. A name is read by what it is bound to in its function or its
    module, and where that does not tell, by its own ending. Everything else passes, for the
    reading does not guess: a parameter, a name bound to a figure with no unit in the name, what a
    helper returns, a `max(...)` with a figure in it."""

    def __init__(self, source: str) -> None:
        self.source = source
        self.given: list[tuple[int, str, str | None]] = []
        self.scopes: list[dict[str, list[ast.AST | None]]] = []
        self.reading: set[str] = set()
        tree = ast.parse(source)
        imports = [n for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
        self.imported = {a.asname or a.name: a.name for n in imports for a in n.names}
        self._in_scope(tree)

    # -- the names a function or the module binds

    def _in_scope(self, node: ast.AST) -> None:
        bound: dict[str, list[ast.AST | None]] = {}

        def bind(target: ast.AST, value: ast.AST | None) -> None:
            if isinstance(target, ast.Name):
                bound.setdefault(target.id, []).append(value)
            elif isinstance(target, ast.Tuple | ast.List):
                pair = isinstance(value, ast.Tuple | ast.List) and len(value.elts) == len(
                    target.elts
                )
                for k, t in enumerate(target.elts):
                    bind(t, value.elts[k] if pair else None)

        args = getattr(node, "args", None)
        if isinstance(args, ast.arguments):
            for a in (*args.posonlyargs, *args.args, *args.kwonlyargs, args.vararg, args.kwarg):
                if a is not None:
                    bound[a.arg] = [None]
        todo = list(ast.iter_child_nodes(node))
        while todo:
            n = todo.pop()
            if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef | ast.Lambda | ast.ClassDef):
                continue  # its names are its own
            if isinstance(n, ast.Assign):
                for t in n.targets:
                    bind(t, n.value)
            elif isinstance(n, ast.AnnAssign | ast.NamedExpr):
                bind(n.target, n.value)
            elif isinstance(n, ast.AugAssign | ast.For | ast.AsyncFor | ast.comprehension):
                bind(n.target, None)
            elif isinstance(n, ast.withitem) and n.optional_vars is not None:
                bind(n.optional_vars, None)
            todo.extend(ast.iter_child_nodes(n))
        self.scopes.append(bound)
        self.generic_visit(node)
        self.scopes.pop()

    visit_FunctionDef = visit_AsyncFunctionDef = visit_Lambda = _in_scope

    def _bound(self, name: str) -> list[ast.AST | None]:
        return next((b[name] for b in reversed(self.scopes) if name in b), [])

    # -- what an expression is

    def is_wind(self, node: ast.AST | None) -> bool:
        if isinstance(node, ast.Call):
            called = node.func
            return getattr(called, "attr", getattr(called, "id", "")) == "Wind"
        if isinstance(node, ast.Attribute):
            return node.attr.endswith("wind")
        if not isinstance(node, ast.Name):
            return False
        values = self._bound(node.id)
        if not values or None in values or node.id in self.reading:
            return node.id.endswith("wind")
        self.reading.add(node.id)
        try:
            return all(self.is_wind(v) for v in values)
        finally:
            self.reading.discard(node.id)

    @staticmethod
    def _by_name(name: str) -> str | None:
        ending = name.lower().rsplit("_", 1)[-1]
        return {"kn": _KNOTS, "knots": _KNOTS, "ms": _MS}.get(ending)

    def _called(self, func: ast.AST) -> str:
        """The function's own name, whatever its module is called or it is imported as."""
        if isinstance(func, ast.Attribute):
            return func.attr
        name = getattr(func, "id", "")
        return self.imported.get(name, name)

    def kind(self, node: ast.AST | None) -> str | None:
        """`_MS`, `_KNOTS`, `_FIGURE` or `_TWICE`; 0 for nought, which is every unit's; None where
        the source does not tell."""
        if isinstance(node, ast.Constant):
            if isinstance(node.value, bool) or not isinstance(node.value, int | float):
                return None
            return _FIGURE if node.value else 0
        if isinstance(node, ast.UnaryOp):
            return self.kind(node.operand)
        if isinstance(node, ast.Name):
            values = self._bound(node.id)
            if values and None not in values and node.id not in self.reading:
                self.reading.add(node.id)
                kinds = {self.kind(v) for v in values}
                self.reading.discard(node.id)
                if len(kinds) == 1 and (kind := kinds.pop()) not in (None, _FIGURE):
                    return kind
                if _MS in kinds:
                    return None  # now one thing and now another: the source does not tell which
            return self._by_name(node.id)
        if isinstance(node, ast.Attribute):
            if node.attr in ("speed", "base_speed") and self.is_wind(node.value):
                return _MS
            return self._by_name(node.attr)
        if isinstance(node, ast.Subscript):
            return self.kind(node.value) if isinstance(node.value, ast.Name) else None
        if isinstance(node, ast.IfExp):
            return self._worst(node.body, node.orelse)
        if isinstance(node, ast.BinOp):
            return self._sum_or_product(node)
        if isinstance(node, ast.Call):
            called = self._called(node.func)
            if called == "knots_to_ms":
                inner = self.kind(node.args[0]) if node.args else None
                return _TWICE if inner in (_MS, _TWICE) else _MS
            if called == "ms_to_knots":
                return _KNOTS
            if called in ("max", "min"):
                kinds = {self.kind(a) for a in node.args} - {0, _FIGURE}
                return kinds.pop() if len(kinds) == 1 else None
            if called == "get" and isinstance(node.func, ast.Attribute):
                return self.kind(node.func.value)  # LIES_TO_KN.get(probe)
        return None

    def _worst(self, *nodes: ast.AST) -> str | None:
        kinds = [self.kind(n) for n in nodes]
        for bad in (_TWICE, _KNOTS, _FIGURE):
            if bad in kinds:
                return bad
        return None if None in kinds else max(kinds, key=str)

    def _sum_or_product(self, node: ast.BinOp) -> str | None:
        a, b = self.kind(node.left), self.kind(node.right)
        if isinstance(node.op, ast.Add | ast.Sub):
            return self._worst(node.left, node.right)
        if _TWICE in (a, b):
            return _TWICE
        if isinstance(node.op, ast.Mult) and {a, b} <= {_FIGURE, _MS, _KNOTS}:
            speeds = {a, b} - {_FIGURE}
            if speeds == {_KNOTS}:
                return self._by_hand(node, 0.51, 0.52)
            return speeds.pop() if len(speeds) == 1 else _FIGURE if not speeds else None
        if isinstance(node.op, ast.Mult) and _MS in (a, b):
            return _MS  # a speed by a factor the source does not tell
        if isinstance(node.op, ast.Div) and b == _FIGURE:
            return self._by_hand(node, 1.9, 2.0) if a == _KNOTS else a
        return None

    @staticmethod
    def _by_hand(node: ast.BinOp, low: float, high: float) -> str:
        """Knots by a figure: metres a second where the figure is the knot's own (0.5144, or
        divided by 1.944), else knots still."""
        figures = [n.value for n in (node.left, node.right) if isinstance(n, ast.Constant)]
        return _MS if any(low < f < high for f in figures) else _KNOTS

    # -- the speeds given

    def _give(self, line: int, value: ast.AST) -> None:
        kind = self.kind(value)
        words = ast.get_source_segment(self.source, value) or ""
        self.given.append((line, words, kind if kind in (_KNOTS, _FIGURE, _TWICE) else None))

    def _a_winds_speed(self, target: ast.AST) -> bool:
        return (
            isinstance(target, ast.Attribute)
            and target.attr in ("speed", "base_speed")
            and self.is_wind(target.value)
        )

    def _set(self, target: ast.AST, value: ast.AST | None) -> None:
        if isinstance(target, ast.Tuple) and isinstance(value, ast.Tuple):
            for t, v in zip(target.elts, value.elts, strict=False):
                self._set(t, v)
        elif value is not None and self._a_winds_speed(target):
            self._give(target.lineno, value)

    def visit_Assign(self, node: ast.Assign) -> None:
        for t in node.targets[:1] if len(node.targets) > 1 else node.targets:
            self._set(t, node.value)
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        self._set(node.target, node.value)
        self.generic_visit(node)

    def visit_AugAssign(self, node: ast.AugAssign) -> None:
        if isinstance(node.op, ast.Add | ast.Sub):  # by a factor, it is still the wind's own
            self._set(node.target, node.value)
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        func, args = node.func, node.args
        if isinstance(func, ast.Attribute) and func.attr == "follow" and self.is_wind(func.value):
            speed = next((k.value for k in node.keywords if k.arg == "speed"), None)
            speed = args[1] if len(args) > 1 else speed
            if speed is not None:
                self._give(node.lineno, speed)
        elif getattr(func, "id", "") == "setattr" and len(args) == 3 and self.is_wind(args[0]):
            if getattr(args[1], "value", None) in ("speed", "base_speed"):
                self._give(node.lineno, args[2])
        self.generic_visit(node)


# Code that gives a wind its speed rightly, or of which the source does not tell (the lead's nudge
# 311: each failed the guard as first written, but the first three and the last)
HONEST_WIND_SPEEDS = {
    "by the units' function": "world.wind.follow(d, speed=units.knots_to_ms(6.0))",
    "the wind's own": "wind.follow(d, wind.base_speed)",
    "a part of the wind's own": "w.wind.speed = w.wind.base_speed = w.wind.speed * 0.6",
    "a name for a conversion": "ms = units.knots_to_ms(12)\nwind.follow(d, ms)",
    "a name for the wind's own": "s0 = wind.speed\nwind.follow(d, s0)",
    "a name bound outside": "AIR = units.knots_to_ms(12)\ndef f(wind):\n    wind.follow(d, AIR)",
    "imported by name": "from freesail.units import knots_to_ms\nwind.follow(d, knots_to_ms(6))",
    "imported as another": "from freesail.units import knots_to_ms as k\nwind.follow(d, k(6))",
    "units by another name": "from freesail import units as u\nwind.follow(d, u.knots_to_ms(6))",
    "a factor of a conversion": "wind.follow(d, 1.2 * units.knots_to_ms(6))",
    "the greater of two": "wind.follow(d, max(units.knots_to_ms(6), wind.speed))",
    "a floor in metres a second": "wind.follow(d, max(wind.speed, 0.5))",
    "a flat calm": "wind.speed = 0.0",
    "a calm by follow": "wind.follow(d, 0)",
    "one or the other": "wind.follow(d, units.knots_to_ms(8) if gale else wind.speed)",
    "more wind": "wind.speed += units.knots_to_ms(6.0)",
    "half as much again": "wind.speed *= 1.5",
    "knots in its name, converted": "kn = 6.0\nkn = units.knots_to_ms(kn)\nwind.follow(d, kn)",
    "converted by hand": "wind.follow(d, HER_AIR_KN * 0.514444)",
    "metres a second in its name": "AIR_MS = 3.0\nwind.follow(d, AIR_MS)",
    "a parameter": "def f(wind, speed):\n    wind.follow(d, speed)",
    "a figure of no named unit": "breeze = 3.0\nwind.follow(d, breeze)",
    "a helper's": "wind.follow(d, gale_speed(world))",
    "a paired assignment": "wind.speed, wind.base_speed = s, units.knots_to_ms(6)",
    "a captain's follow": "captain.follow(chase, 6.0)",
    "a ship's own speed": "boat.speed = 6.0",
    "in a comment or a string": "# wind.speed = 6.0\nx = 'wind.follow(d, 6.0)'",
    "the drivers' follow": "world.follow('the brig')",
}
# The slip nudge 235 found (`LIES_TO_KN`, 2 knots given as 2 m/s) and its kin: the source, the
# words named and what is said to be wrong with them
WIND_SPEED_SLIPS = {
    "a table in knots": ("wind.follow(d, LIES_TO_KN[probe])", "LIES_TO_KN[probe]", _KNOTS),
    "the same, got": ("wind.follow(d, LIES_TO_KN.get(p))", "LIES_TO_KN.get(p)", _KNOTS),
    "a name in knots": ("def f(wind, knots):\n    wind.follow(d, knots)", "knots", _KNOTS),
    "the scenario's": ("wind.follow(d, sc.wind_speed_kn)", "sc.wind_speed_kn", _KNOTS),
    "a part of knots": ("wind.follow(d, 0.6 * HER_AIR_KN)", "0.6 * HER_AIR_KN", _KNOTS),
    "turned to knots": ("wind.follow(d, units.ms_to_knots(v))", "units.ms_to_knots(v)", _KNOTS),
    "a bare figure": ("w.wind.follow(d, 6.0)", "6.0", _FIGURE),
    "both speeds set": ("w.wind.speed = w.wind.base_speed = 6.0", "6.0", _FIGURE),
    "the wind by another name": (
        "air = world.wind\nair.follow(d, HER_AIR_KN)",
        "HER_AIR_KN",
        _KNOTS,
    ),
    "set by another name": ("air = world.wind\nair.speed = 6.0", "6.0", _FIGURE),
    "a wind made here": ("w = Wind(d, s)\nw.follow(d, 6.0)", "6.0", _FIGURE),
    "a figure more": ("wind.speed += 6.0", "6.0", _FIGURE),
    "a figure added": ("wind.follow(d, wind.speed + 6.0)", "wind.speed + 6.0", _FIGURE),
    "by setattr": ("setattr(wind, 'speed', 6.0)", "6.0", _FIGURE),
    "annotated": ("wind.speed: float = 6.0", "6.0", _FIGURE),
    "in a pair": ("wind.speed, x = 6.0, 1", "6.0", _FIGURE),
    "the wind's own converted": (
        "wind.follow(d, units.knots_to_ms(wind.base_speed))",
        "units.knots_to_ms(wind.base_speed)",
        _TWICE,
    ),
    "a figure converted twice": (
        "wind.follow(d, units.knots_to_ms(units.knots_to_ms(6)))",
        "units.knots_to_ms(units.knots_to_ms(6))",
        _TWICE,
    ),
    "a name converted twice": (
        "ms = units.knots_to_ms(6)\nwind.follow(d, units.knots_to_ms(ms))",
        "units.knots_to_ms(ms)",
        _TWICE,
    ),
}


@pytest.mark.parametrize("form", list(HONEST_WIND_SPEEDS))
def test_the_guard_on_a_winds_speed_passes_honest_code(form):
    """The lead's nudge 311: the guard reads every file under tests/, so it is no later builder's
    trap. Each of these is right, or the source does not tell, and passes."""
    given = _WindSpeeds(HONEST_WIND_SPEEDS[form]).given
    assert not [g for g in given if g[2]], given


@pytest.mark.parametrize("slip", list(WIND_SPEED_SLIPS))
def test_the_guard_on_a_winds_speed_names_the_slip(slip):
    """Each slip the guard is for, with the words it names and what it says of them."""
    source, words, wrong = WIND_SPEED_SLIPS[slip]
    assert [g[1:] for g in _WindSpeeds(source).given if g[2]] == [(words, wrong)], source


def test_every_test_gives_a_wind_its_speed_through_the_units_function():
    """The lead's nudges 235 and 311: a wind's speed is metres a second (`Wind.follow`, its `.speed`
    and `.base_speed`), and no Python file under tests/ gives it one that its source shows to be
    knots, a bare figure other than 0, or a speed converted twice (`WIND_SPEED_SLIPS`; `LIES_TO_KN`
    was given so, 2 knots as 2 m/s). What the source does not tell passes (`HONEST_WIND_SPEEDS`).
    A slip is named with its file, its line and the form that is wanted. Old: any speed not
    written in one of two forms failed, right or wrong."""
    here = Path(__file__).parent
    read = {
        path.relative_to(here).as_posix(): _WindSpeeds(source).given
        for path in sorted(here.rglob("*.py"))
        if re.search(
            r"\.follow\(|\.(base_)?speed\b|['\"](base_)?speed['\"]",
            source := path.read_text(encoding="utf-8"),
        )
    }
    wrong = [
        f"tests/{name}:{line}: `{words}` is {kind}; {_FORM}"
        for name, given in read.items()
        for line, words, kind in given
        if kind
    ]
    assert not wrong, "\n".join(wrong)
    # not blind: it reads the speeds given by the suite's own helpers
    assert len(read[Path(__file__).name]) >= 4 and sum(map(len, read.values())) >= 25, read


def _lain_to(world, most: int = 1800, knots: float | None = None) -> None:
    """The polacre probe: `heave to` in her air (`POLACRE_LIES_TO_KN`), and run until she lies to
    and has lain to 218 s. She is a ship of the lying-to canvas's rule (the lead's nudge 188): in
    12 kn `heave to` takes her canvas in first, her main topsail close reefed. Before nudge 232,
    in the 15 kn she was settled in, she lay to 986 s after the order; before nudge 188, at
    182 s, and a test ran 400 s from the order."""
    _eased_to_her_air(world, "polacre", knots)
    world.submit("heave to")
    for _ in range(most):
        world.tick()
        if world.ship.extra.get("hove_to"):
            break
    else:
        raise AssertionError(f"not hove to in {most} s")
    world.run(218)


def _after(world, n0: int) -> list:
    return [e for e in world.log.all()[n0:] if e.kind not in ("ship.leeway", "clock.bell")]


def _shift_the_wind(world, points: float) -> None:
    """The wind shifted `points` at a stroke (`tests/test_settee.py`'s, a squall's front)."""
    wind = world.wind
    wind.follow(units.wrap_2pi(wind.base_direction + points * units.POINT), wind.base_speed)
    world.scenario.wind_from_deg = math.degrees(wind.base_direction)


@pytest.fixture(scope="module")
def xebec_file(tmp_path_factory):
    return write_ship(_dipping(xebec_probe_doc()), tmp_path_factory.mktemp("xebec"), "xebec")


@pytest.fixture(scope="module")
def xebec(xebec_file) -> bytes:
    return _settle(xebec_file)


@pytest.fixture(scope="module")
def polacre(tmp_path_factory) -> bytes:
    """The polacre probe settled: a whole lateen on her fore and her mizen, a square main."""
    return _settle(write_ship(_dipping(polacre_probe_doc()), tmp_path_factory.mktemp("p"), "pol"))


# ---------------------------------------------------------------------------
# The side (A1a)
# ---------------------------------------------------------------------------


def test_a_whole_lateen_is_set_on_the_lee_side_and_keeps_it_brailed_and_furled(xebec):
    """`set_lateen` finds a whole lateen's side once (its nought-second step), to leeward of the
    wind as she was settled on the starboard tack; brailed up and furled it keeps it, its yard
    aloft; set again after the wind has come to the other side, it is set where its yard hangs and
    the line says it lies on the mast."""
    world = _from(xebec)
    ship = world.ship
    assert {sid: ship.sails[sid].lug_side for sid in XEBEC_LATEENS} == dict.fromkeys(
        XEBEC_LATEENS, "larboard"
    )
    world.submit("take in the mainsail")
    world.run(120)
    main = ship.sails["main.lateen"]
    assert main.state is SailState.IN_THE_GEAR and main.lug_side == "larboard"
    world.submit("tack ship")
    world.run(300)
    assert ship.dyn.tack == "larboard"
    n0 = len(world.log.all())
    world.submit("set the mainsail")
    world.run(120)
    set_lines = [e.text for e in _after(world, n0) if e.kind == "sail.set"]
    assert set_lines == ["Set the mainsail; it lies on the mast."]
    assert main.lug_side == "larboard" and main.state is SailState.SET


def test_the_mizzen_course_of_a_ship_is_set_as_before_with_no_side():
    """The 74's mizzen course, a lateen cut at the mast: no `dipping`, no side, its set's line as
    it was."""
    ship = load_ship("data/ships/seventy-four.yaml")
    course = ship.sails["mizzen.course"]
    assert course.cls == "lateen" and course.cut_at_mast and not course.dipping
    assert not scripts.is_whole_lateen(course)


def test_a_tack_that_leaves_the_lateens_leaves_the_yards_on_the_old_side_against_their_masts(xebec):
    """Said "and leave the lateens" (A1b's clause), the tack does nothing to a whole lateen's yard,
    so after it every lateen hangs on the new weather side, against its mast. (A1a's test of the
    tack before its change was built, the order given the clause at A1b.)"""
    world = _from(xebec)
    ship = world.ship
    world.submit("tack ship and leave the lateens")
    world.run(300)
    assert ship.dyn.tack == "larboard"
    lee = "starboard"
    assert all(ship.sails[sid].lug_side not in (None, lee) for sid in XEBEC_LATEENS)


# ---------------------------------------------------------------------------
# The shift by itself, and its routing (A1a)
# ---------------------------------------------------------------------------


def test_shift_the_mainsail_shifts_its_yard_round_the_mast_by_the_yards_length(xebec):
    """`shift the mainsail`, its yard 19 m: all hands called, its party eight able hands (one for
    each 2½ m, the lead's ruling), its seconds 19 m at the lugger's 14.6 a metre, about 277 s by
    the weather and the hands (her company of 121 more than its party, so no longer for it); the
    sail in its gear meanwhile, then set on the new lee with the line."""
    world = _from(xebec)
    ship = world.ship
    world.submit("tack ship and leave the lateens")
    world.run(300)
    n0 = len(world.log.all())
    reply = world.submit("shift the mainsail")
    assert reply.kind == "order.accepted", reply.text
    runner = ship.extra["evolutions"]
    (inst,) = [i for i in runner.instances if i.evo.id == "change_lateen"]
    assert inst.subject_id == "main.lateen" and runner._want(inst).all_hands
    assert scripts.lateen_party(ship, ship.sails["main.lateen"]) == 8
    world.run(2)
    main = ship.sails["main.lateen"]
    assert main.state is SailState.IN_THE_GEAR
    world.run(600)
    lines = [(e.tick - n0, e.kind, e.text) for e in _after(world, n0)]
    started = [t for t, k, x in lines if x.startswith("Shift the mainsail: ease the parrel")]
    shifted = [t for t, k, x in lines if k == "sail.dipped"]
    assert started and shifted, lines
    assert any(x == "Shifted the mainsail; it stands to leeward of the mast." for _, _, x in lines)
    assert 19 * scripts.LATEEN_SHIFT_ALONE_S_PER_M <= shifted[0] - started[0] <= 600
    assert main.state is SailState.SET and main.lug_side == "starboard"


@pytest.mark.parametrize("order", ["dip the mizen", "change the mizen", "shift the mizen"])
def test_dip_and_change_shift_a_whole_lateen_as_shift_does(xebec, order):
    world = _from(xebec)
    world.submit("tack ship and leave the lateens")
    world.run(300)
    reply = world.submit(order)
    assert reply.kind == "order.accepted", reply.text
    runner = world.ship.extra["evolutions"]
    assert [(i.evo.id, i.subject_id) for i in runner.instances] == [
        ("change_lateen", "mizzen.lateen")
    ]
    mizen = world.ship.sails["mizzen.lateen"]
    assert scripts.lateen_party(world.ship, mizen) == 4  # its 10-m yard: the least party


def test_shift_for_a_new_one_goes_to_the_sail_room_and_the_good_hand_is_refused(xebec):
    """Said "for" a sail, the sail room's (`shift_sail`, as every lateen's before: the probe's sail
    room is empty); a whole lateen to leeward of its mast is not shifted."""
    world = _from(xebec)
    for text in ("shift the mainsail for a new one", "shift the mainsail for a spare"):
        reply = world.submit(text)
        assert reply.kind == "order.rejected" and "no spare sail left" in reply.text, reply.text
    reply = world.submit("shift the mainsail")
    assert reply.kind == "order.rejected"
    assert reply.text.endswith("The mainsail lies to leeward of its mast already.")


def test_a_whole_lateen_blown_out_has_no_yard_to_shift_round(xebec):
    world = _from(xebec)
    world.ship.sails["main.lateen"].state = SailState.BLOWN_OUT
    reply = world.submit("shift the mainsail")
    assert reply.kind == "order.rejected"
    assert reply.text.endswith(
        "The mainsail is blown out; there is no yard to shift round. Shift it for a new one."
    )


def test_the_mizzen_course_of_the_74_is_shifted_for_a_spare_and_not_dipped_as_before():
    """Every order of the committed ships as it was: `shift the mizen` on the 74 is the sail
    room's, and `dip the mizen` is refused in its old words."""
    world = make_world(7, "data/ships/seventy-four.yaml", Scenario())
    reply = world.submit("dip the mizen")
    assert reply.kind == "order.rejected"
    assert reply.text.endswith("'dip' has no meaning for a lateen sail.")
    reply = world.submit("shift the mizen")
    assert reply.kind == "order.accepted", reply.text
    runner = world.ship.extra["evolutions"]
    assert [i.evo.id for i in runner.instances] == ["shift_sail"]


def test_the_shift_waits_for_a_manoeuvre_in_hand(xebec):
    """A manoeuvre holds the whole lateens from the order (`lateens_held`, as a settee is held),
    so the shift ordered meanwhile follows it."""
    world = _from(xebec)
    world.submit("tack ship and leave the lateens")
    world.run(2)
    n0 = len(world.log.all())
    assert world.submit("shift the mainsail").kind == "order.accepted"
    runner = world.ship.extra["evolutions"]
    assert [(i.evo.id, i.waiting) for i in runner.instances] == [
        ("tack", False),
        ("change_lateen", True),
    ]
    world.run(600)
    lines = _after(world, n0)
    tacked = [e.tick for e in lines if e.kind == "ship.tacked"]
    begun = [e.tick for e in lines if e.text.startswith("Shift the mainsail: ease the parrel")]
    assert tacked and begun and tacked[0] <= begun[0], [e.text for e in lines]


# ---------------------------------------------------------------------------
# The watch: the stern and the bow (A1a)
# ---------------------------------------------------------------------------


def test_the_stern_watch_says_a_lateen_left_on_its_mast_by_a_gybe(xebec):
    world = _from(xebec)
    n0 = len(world.log.all())
    world.submit("steer 135")  # across the wind by the stern: she gybes by the helm
    world.run(240)
    said = [e for e in _after(world, n0) if e.kind == "sail.across_the_stern"]
    assert [e.text for e in said] == [
        "The wind has come across the stern to the larboard quarter: the foresail, the mainsail "
        "and the mizen lie on their masts; shift the foresail, the mainsail and the mizen when "
        "you will; and her head sheets are held to windward; trim the sheets when you will."
        # was "the foresail and the mizen and the mainsail ...; shift them when you will.": the
        # sails in their order, the order as she takes it (nudge 77, item 5); and nothing of her
        # head sheets till carried fault 571
    ]
    assert said[0].data["lateens"] == ["fore.lateen", "mizzen.lateen", "main.lateen"]


def test_the_bow_watch_says_a_lateen_left_on_its_mast_by_a_shift_of_wind_through_the_bow(xebec):
    """A shift of wind through her bow outside a manoeuvre: one line, once, a point past dead
    ahead (the stern watch heard only a gybe). Since A1d the lateens are held aback there, their
    cloth on the side the wind has come round onto (Design-Package90-Engine.md §2.4.3a's words);
    A1a's line said "lie on their masts", the cloth then blown over to the deck's lee. Since
    nudge 60 (item 3) it names only what is measured to ease them in the orders she will take:
    the xebec, with no head yards to brace abox, is not offered "box her off", nor any lateen
    "let fly their sheets" (was "... aback against their masts; let fly their sheets, shift them
    or box her off.")."""
    world = _from(xebec)
    n0 = len(world.log.all())
    _shift_the_wind(world, -8.0)
    world.run(240)
    said = [e for e in _after(world, n0) if e.kind == "sail.across_the_bow"]
    assert [e.text for e in said] == [
        "The wind has come round ahead to the larboard bow: the foresail, the mainsail and the "
        "mizen are aback against their masts; shift the foresail, the mainsail and the mizen."
    ]  # was "...; shift them.", which she refused as worded (nudge 76, item 2), then "the
    # foresail and the mizen and the mainsail ...": in their order, a seaman's list (nudge 77)


def test_the_bow_watch_says_a_luggers_lugs_left_on_their_masts_at_the_same_cause():
    """Mended at its cause (the card names it): the lugger's dipping lugs, left on their masts by a
    shift of wind through her bow, are said as the stern watch says them after a gybe. The
    bilander's settee, which the box-off changes, is not said by the bow."""
    lugger = _from(_settle("data/ships/lugger.yaml"))
    n0 = len(lugger.log.all())
    _shift_the_wind(lugger, -8.0)
    lugger.run(240)
    assert [e.text for e in _after(lugger, n0) if e.kind == "sail.across_the_bow"] == [
        "The wind has come round ahead to the larboard bow: the foresail and the mainsail are "
        "against their masts; dip them when you will."
    ]
    bilander = _from(_settle("data/ships/bilander.yaml"))
    _shift_the_wind(bilander, -8.0)
    bilander.run(240)
    assert not [e for e in bilander.log.all() if e.kind == "sail.across_the_bow"]


def test_the_bow_watch_says_nothing_in_a_tack_nor_of_a_ship_with_no_lateen_or_lug(xebec):
    world = _from(xebec)
    n0 = len(world.log.all())
    world.submit("tack ship")
    world.run(300)
    assert not [e for e in _after(world, n0) if e.kind == "sail.across_the_bow"]
    brig = make_world(
        7,
        "data/ships/brig.yaml",
        Scenario(wind_from_deg=0.0, wind_speed_kn=15.0, ship_heading_deg=292.5),
    )
    brig.submit("set plain sail")
    brig.run(300)
    _shift_the_wind(brig, -8.0)
    brig.run(120)
    assert not [e for e in brig.log.all() if e.kind == "sail.across_the_bow"]


# ---------------------------------------------------------------------------
# Hove to (A1a)
# ---------------------------------------------------------------------------


def test_a_rig_of_lateens_with_no_head_sail_nor_braced_yard_aboard_will_not_lie_to(xebec):
    """No head sail she can set and no braced yard aboard, her lateens set: refused in the
    xebec's words. A boat with no head sail is refused as before. (Nudge 46, item 3, the pin
    moved: with her jibs furled, as this test had it, she carries head sails and is told what is
    not set, `test_a_rig_of_lateens_with_a_head_sail_or_a_yard_not_set_is_told_what_is_not_set`;
    here they are blown out.)"""
    world = _from(xebec)
    for sail in world.ship.sails.values():
        if sail.cls == "jibheaded":
            sail.state = SailState.BLOWN_OUT
    reply = world.submit("heave to")
    assert reply.kind == "order.rejected"
    assert reply.text.endswith(scripts.LATEENS_WILL_NOT_LIE_TO)
    boat = make_world(7, "data/ships/boat-launch-31.yaml", Scenario())
    reply = boat.submit("heave to")
    assert reply.text.endswith(
        "No head sail is set to haul to windward, nor a topsail to lay aback."
    )


@pytest.mark.parametrize("path", sorted(str(p) for p in Path("data/ships").glob("*.yaml")))
def test_no_whole_lateen_is_ever_a_driver_hove_to(path):
    """The driver rule (`after_gaff_sails`) never takes a whole lateen, every sail set: a lateen
    mizen is kept set hove to (Design-Package90-Engine.md §2.3 item 5). Over every committed file
    as filed (none carries one) and as each would be with every lateen not cut at the mast whole."""
    for ship in (load_ship(path), _keyed(path)):
        for sail in ship.sails.values():
            sail.state = SailState.SET
        assert not [s.id for s in scripts.after_gaff_sails(ship) if scripts.is_whole_lateen(s)]


def test_the_xebec_probes_lateen_mizen_is_no_driver(xebec_file):
    ship = load_ship(xebec_file)
    for sail in ship.sails.values():
        sail.state = SailState.SET
    assert [s.id for s in ship.sails.values() if scripts.is_whole_lateen(s)] == list(
        (*XEBEC_LATEENS[:1], "mizzen.lateen", "main.lateen")
    )
    assert scripts.after_gaff_sails(ship) == []


def _keyed(path: str):
    """The committed file loaded, every lateen of it not cut at the mast given `dipping` in the
    loaded parts (none is: the 64's and the 74's are cut at the mast)."""
    ship = load_ship(path)
    for sail in ship.sails.values():
        if sail.cls == "lateen" and not sail.cut_at_mast:
            sail.dipping = True
    return ship


def test_a_small_company_takes_the_longer_for_a_party_she_cannot_give():
    """The party's numbers term (`scripts.party_term`): the party over the hands her company can
    give (the posts at the conn never counted), never less than 1, as the crew's own rule has it.
    The bilander's company (nine aboard, her master and mate at the conn) against the tartane's
    ten for a 24-m main yard, and against the least party, four."""
    world = make_world(7, "data/ships/bilander.yaml", Scenario())
    have = scripts.hands_to_give(world.ship)
    assert have is not None and 0 < have < 10
    assert scripts.party_term(world.ship, 10) == pytest.approx(10 / have)
    assert scripts.party_term(world.ship, 4) == 1.0
    assert scripts.party_term(load_ship("data/ships/bilander.yaml"), 10) == 1.0  # no company


# ---------------------------------------------------------------------------
# Going about with the yard's change (A1b)
# ---------------------------------------------------------------------------

SHIFT_ALL = (
    "Shift the mainsail and the foresail and the mizen: ease the parrels, cast off the runners, "
    "peak up the yards and pass the cars round."
)


def _sides(world, ids=XEBEC_LATEENS) -> dict[str, str | None]:
    return {sid: world.ship.sails[sid].lug_side for sid in ids}


def _texts(world, n0: int, kinds=("helm.order", "evolution.step", "ship.tacked", "ship.wore")):
    return [
        (e.tick - world.log.all()[n0].tick, e.kind, e.text)
        for e in _after(world, n0)
        if e.kind in kinds
    ]


def test_a_tack_shifts_every_lateen_in_stays_by_default_and_is_tacked_when_they_are_over(xebec):
    """The ship's practice by default, "shift" in stays (the owner's "preferred"): the log says so
    at helm's a-lee; once her head is through the wind and her head sheets drawn the three yards
    are peaked up and their cars passed round together (her company serves all three parties), each
    yard its length at 8.7 s a metre (the ruling) by the crew's factor, the shortest over first; she
    is tacked once the last is, every lateen to leeward of its mast, and the end says nothing of a
    mast. Measured, seed 7: the change begun at +44 s, the mizen over at +151, the foresail at +227,
    the mainsail at +248, tacked at +344 (her steady time)."""
    world = _from(xebec)
    n0 = len(world.log.all())
    world.submit("tack ship")
    world.run(600)
    lines = _texts(world, n0)
    assert lines[0][2] == (
        "Ready about. Helm's a-lee; ease off the head sheets; haul aft the mizen sheet; the "
        "lateens to be shifted in stays."
    )
    begun = [t for t, _, x in lines if x == SHIFT_ALL]
    over = [(t, x.split(";")[0]) for t, k, x in lines if x.endswith("leeward of the mast.")]
    tacked = [(t, x) for t, k, x in lines if k == "ship.tacked"]
    assert begun and [x for _, x in over] == [
        "Shifted the mizen",
        "Shifted the foresail",
        "Shifted the mainsail",
    ]
    assert begun[0] < over[0][0] and len(tacked) == 1 and tacked[0][0] >= over[-1][0]
    assert tacked[0][1] == "Tacked; full and by on the larboard tack, heading E by N (77°)."
    assert world.ship.dyn.tack == "larboard"
    assert _sides(world) == dict.fromkeys(XEBEC_LATEENS, "starboard")
    main = world.ship.sails["main.lateen"]
    seconds = scripts.lateen_yard_m(world.ship, main) * scripts.LATEEN_CHANGE_S_PER_M
    assert over[-1][0] - begun[0] >= seconds  # never quicker than the yard's own seconds


@pytest.mark.parametrize(
    "order, left, end",
    [
        ("tack ship and leave the mizen", ["mizzen.lateen"], ", the mizen on the mast."),
        (
            "tack ship and leave the lateens on the mast",
            list(XEBEC_LATEENS),
            ", the lateens on their masts.",
        ),
        ("tack ship and change the lateens", [], "."),
        (
            "put her about and leave the lateens",
            list(XEBEC_LATEENS),
            ", the lateens on their masts.",
        ),
    ],
)
def test_the_orders_clause_says_which_lateens_are_left_and_the_end_says_where_they_lie(
    xebec, order, left, end
):
    """`tack ship`, `wear ship` and `put her about` take the clause after the order (Eng §2.3 item
    3): "and shift" ("and change") or "and leave", the lateens or one named, "on the mast" the
    words' own. A lateen left keeps its yard on the old side, against its mast on the new tack,
    and the tack's last line names it; the rest are shifted. `put her about` gives the clause to
    the tack it chooses."""
    world = _from(xebec)
    n0 = len(world.log.all())
    assert world.submit(order).kind == "order.accepted"
    world.run(600)
    sides = _sides(world)
    assert [sid for sid in XEBEC_LATEENS if sides[sid] == "larboard"] == left
    assert all(sides[sid] == "starboard" for sid in XEBEC_LATEENS if sid not in left)
    (tacked,) = [e.text for e in _after(world, n0) if e.kind == "ship.tacked"]
    assert tacked.endswith(f"heading E by N (77°){end}") or tacked.endswith(end), tacked
    if order.startswith("put her about"):
        assert [e.kind for e in _after(world, n0)].count("ship.put_about") == 1


def test_the_practice_is_ordered_answered_read_and_kept_with_her(xebec):
    """`leave the lateens in stays`, `shift the lateens in wearing`, "in going about" for both (the
    verb first and no comma: Eng §2.3 item 3), answered with the practice whole and read in the
    readings as a model at the conn reads them; kept on her as a plain dict of strings, which a
    checkpoint carries; the next tack reads it."""
    world = _from(xebec)
    reply = world.submit("leave the lateens in stays")
    assert reply.kind == "ship.lateen_practice"
    assert reply.text == "Her practice: the lateens left on the mast in stays, shifted in wearing."
    assert world.ship.extra[scripts.LATEEN_PRACTICE] == {"stays": "leave", "wearing": "shift"}
    assert world.readings.words("lateen_practice") == (
        "the lateens left on the mast in stays, shifted in wearing"
    )
    reply = world.submit("change the lateens in going about")
    assert reply.text == "Her practice: the lateens shifted in stays and in wearing."
    reply = world.submit("leave the lateens on the mast in going about")
    assert reply.text == "Her practice: the lateens left on the mast in stays and in wearing."
    reply = world.submit("shift the lateens in wearing")
    assert reply.text == "Her practice: the lateens left on the mast in stays, shifted in wearing."
    again = _from(replay.checkpoint_bytes(world))
    assert scripts.lateen_practice(again.ship) == {"stays": "leave", "wearing": "shift"}
    n0 = len(again.log.all())
    again.submit("tack ship")
    again.run(600)
    assert _sides(again) == dict.fromkeys(XEBEC_LATEENS, "larboard")
    (ready,) = [e.text for e in _after(again, n0) if e.kind == "helm.order"][:1]
    assert ready.endswith("; the lateens left on their masts.")


def test_a_standing_order_sets_the_practice_as_any_order(xebec):
    """The plan's A1b, "a standing order sets it as any order": entered, its order read whole as
    the book reads it (`orders.read_whole`: "the lateens" is a mark of the practice and no part
    sought by that name, which a hull's file without the group would refuse), and given at the
    glass. Built first with "the lateens" as the order's object, the book refused it ("There is
    no such part as the the lateens in this ship")."""
    world = _from(xebec)
    reply = world.submit('standing order "lateens": every glass then leave the lateens in wearing')
    assert reply.kind == "standing.given", reply.text
    n0 = len(world.log.all())
    world.run(1900)
    assert scripts.lateen_practice(world.ship) == {"stays": "shift", "wearing": "leave"}
    said = [
        e.text for e in _after(world, n0) if e.kind in ("order.accepted", "ship.lateen_practice")
    ]
    assert "By standing order 'lateens': leaving the lateens in wearing." in said
    assert "Her practice: the lateens shifted in stays, left on the mast in wearing." in said


def test_a_practice_set_in_stays_before_the_change_is_the_one_the_tack_reads(xebec):
    """Given while a tack is in hand and before its change has begun (Eng §2.3 item 3), the
    practice set is the one that tack reads: the plan is read again as the change would begin."""
    world = _from(xebec)
    world.submit("tack ship")
    world.run(5)
    assert world.submit("leave the lateens in stays").kind == "ship.lateen_practice"
    world.run(600)
    assert world.ship.dyn.tack == "larboard"
    assert _sides(world) == dict.fromkeys(XEBEC_LATEENS, "larboard")


@pytest.mark.parametrize(
    "order, said",
    [
        (
            "leave the lateens",
            "Leave the lateens when? Say 'leave the lateens in stays', 'in "
            "wearing' or 'in going about'; or, for one going about, 'tack ship and leave the "
            "lateens'.",
        ),
        (
            "leave the mizen in stays",
            "The practice is the lateens' together, not the mizen's: "
            "'leave the lateens in stays', 'shift the lateens in wearing'. To leave one in a "
            "single going about, say it after the order: 'tack ship and leave the mizen'.",
        ),
        (
            "leave the lateens in stays in wearing",
            "Two occasions were given; say one, or 'in going about' for both.",
        ),
        (
            "tack ship and leave the jib",
            "The jib is no whole lateen: a going about shifts round "
            "their masts, or leaves on them, the lateens alone (the fore lateen, the mizzen lateen "
            "or the main lateen).",
        ),
        (
            "tack ship and leave",
            "'and leave' what? Name the lateens after it: 'and leave the "
            "lateens', 'and shift the mizen'.",
        ),
        (
            "tack ship and shift the mizen and leave the mizen",
            "The order says both to shift and to leave the mizen; say one.",
        ),
        (
            "put her about and leave the jib",
            "The jib is no whole lateen: a going about shifts "
            "round their masts, or leaves on them, the lateens alone (the fore lateen, the mizzen "
            "lateen or the main lateen).",
        ),
    ],
)
def test_the_practice_and_the_clause_are_refused_in_their_own_words(xebec, order, said):
    """Each refused at once, and a `put her about` whose clause is refused says nothing of its
    choice."""
    world = _from(xebec)
    n0 = len(world.log.all())
    reply = world.submit(order)
    assert reply.kind == "order.rejected" and reply.text.endswith(said), reply.text
    assert not [e for e in _after(world, n0) if e.kind == "ship.put_about"]
    assert scripts.LATEEN_PRACTICE not in world.ship.extra


def test_a_hull_with_no_whole_lateen_answers_every_word_as_before():
    """On a hull with no whole lateen (the cutter) the clause is answered as it was (measured at
    the base, 00382c4: the same sentence, its hints included), `put her about` passes over the
    words after it as it always did, the practice's verb is no order of hers (nudge 46, item 4,
    the two pins moved: "She carries no whole lateen; ..." and "but not 'stays'" before, the
    trunk's answer now), and the reading says she has no whole lateen."""
    world = make_world(
        7,
        "data/ships/cutter.yaml",
        Scenario(wind_from_deg=0.0, wind_speed_kn=15.0, ship_heading_deg=292.5, ship_speed_kn=5.0),
    )
    reply = world.submit("tack ship and leave the lateens")
    assert reply.kind == "order.rejected"
    assert reply.text.endswith(
        "'tack ship' was understood, but not 'and leave the lateens'; did you mean 'hand', 'leave "
        "the pumps', 'either' or 'the lanterns'? (Punctuation and 'the' are ignored; the rest must "
        "be a part, a side, a heading or a modifier such as 'sharp up', 'one reef' or 'a fathom'.)"
    )
    for order in ("leave the mainsail", "leave the mainsail in stays"):
        reply = world.submit(order)
        assert reply.kind == "order.rejected"
        assert reply.text.endswith(f"'{order}' {NOT_HERS}"), reply.text
    assert world.readings.words("lateen_practice") == "no whole lateen aboard"
    assert world.readings.value("lateen_practice") is None
    assert scripts.LATEEN_PRACTICE not in world.ship.extra
    assert world.submit("put her about and leave the lateens").kind == "order.accepted"


def test_a_wear_shifts_the_lateens_with_the_wind_aft_and_wears_when_they_are_over(xebec):
    """In the wear at its own point, "wind aft" (the settee's is lowered at "up helm"): the
    aftermost lateen eased at "up helm" and the log saying which are to be shifted; the three
    begun together as the wind comes aft; she is worn once the last is over. Measured: wind aft
    and the change begun at +55 s, the mainsail over at +258, worn at +309."""
    world = _from(xebec)
    n0 = len(world.log.all())
    world.submit("wear ship")
    world.run(600)
    lines = _texts(world, n0)
    assert lines[0][2] == (
        "Stand by to wear ship. Up helm; ease off the mizen sheet; the lateens to be shifted with "
        "the wind aft."
    )
    aft = [t for t, _, x in lines if x.startswith("Wind aft")]
    begun = [t for t, _, x in lines if x == SHIFT_ALL]
    over = [t for t, _, x in lines if x.endswith("leeward of the mast.")]
    worn = [(t, x) for t, k, x in lines if k == "ship.wore"]
    assert aft and begun == aft[:1] and len(over) == 3 and worn and worn[0][0] >= over[-1]
    assert worn[0][1] == "Wore ship; full and by on the larboard tack, heading ENE (68°)."
    assert _sides(world) == dict.fromkeys(XEBEC_LATEENS, "starboard")


@pytest.mark.parametrize("have, together", [(None, True), (60, True), (12, False)])
def test_the_yards_are_shifted_together_where_the_hands_serve_all_else_the_main_first(
    xebec, monkeypatch, have, together
):
    """`LateenChange` (a plain class beside `SetteeChange`, built only when a lateen is to be
    changed): each yard's seconds its length at 8.7 a metre, its party one able hand for each 2½ m,
    at least four; together where the hands her company can give serve every party, the change
    done when the longest is; one after another, the main (the longest yard) first, each by its
    party's numbers term over the hands, where they do not."""
    world = _from(xebec)
    ship = world.ship
    monkeypatch.setattr(scripts, "hands_to_give", lambda _ship: have)
    for sid in XEBEC_LATEENS:
        ship.sails[sid].lug_side = "starboard"
    change = scripts.LateenChange(ship, list(XEBEC_LATEENS), "larboard")
    yard = {sid: scripts.lateen_yard_m(ship, ship.sails[sid]) for sid in XEBEC_LATEENS}
    assert change.ids == sorted(XEBEC_LATEENS, key=lambda sid: -yard[sid])
    assert change.ids[0] == "main.lateen"
    said = change.begin(scripts.LATEEN_CHANGE_S_PER_M)
    parties = {sid: scripts.lateen_party(ship, ship.sails[sid]) for sid in XEBEC_LATEENS}
    assert sum(parties.values()) <= 60 and sum(parties.values()) > 12
    if together:
        assert said == SHIFT_ALL and change.active == change.ids and change.queue == []
        assert change.left_s() == pytest.approx(yard["main.lateen"] * 8.7)
    else:
        assert said.startswith("Shift the mainsail: ease the parrel,") and change.queue
        assert change.active == ["main.lateen"]
        assert change.left["main.lateen"] == pytest.approx(
            yard["main.lateen"] * 8.7 * max(1.0, parties["main.lateen"] / 12)
        )
        assert change.left_s() == pytest.approx(sum(change.left.values()))
    ticks = 0
    while not change.advance(1.0, 1.0) and ticks < 2000:
        ticks += 1
    assert _sides(world) == dict.fromkeys(XEBEC_LATEENS, "larboard")
    assert all(ship.sails[sid].state is SailState.SET for sid in XEBEC_LATEENS)
    assert ticks + 1 == pytest.approx(math.ceil(change_seconds(yard, parties, have)), abs=2)


def change_seconds(yard, parties, have) -> float:
    if have is None or sum(parties.values()) <= have:
        return max(yard.values()) * 8.7
    return sum(yard[sid] * 8.7 * max(1.0, parties[sid] / have) for sid in yard)


def test_a_rig_of_lateens_alone_waits_past_its_timeout_for_her_head_to_pay_off(xebec):
    """The ruling (§2.3 item 5): a tack's end waits for her to pay off on a rig with a whole
    lateen set and no square sail. The bare xebec (her head sails furled) is not within ten
    degrees of full and by at the tack's own timeout (300 s steady): she is tacked when she is,
    31 s after it, and the line says nothing of her not having paid off. Measured, seed 7."""
    world = _from(xebec)
    for sail in world.ship.sails.values():
        if sail.cls == "jibheaded" and sail.is_set:
            sail.state = SailState.FURLED
    world.run(300)
    n0 = len(world.log.all())
    world.submit("tack ship")
    (inst,) = [i for i in world.ship.extra["evolutions"].instances if i.evo.id == "tack"]
    tack = inst.script
    for _ in range(900):
        world.tick()
        if any(e.kind == "ship.tacked" for e in world.log.all()[n0:]):
            break
    (tacked,) = [e.text for e in _after(world, n0) if e.kind == "ship.tacked"]
    assert tack._lateen_rig() and tack.t_steady > tack.timing_value("steady_timeout_s", 120.0)
    assert "paid off" not in tacked and tack.not_paid_off == ""


def test_at_fill_away_a_lateen_on_her_weather_side_is_shifted_first_as_she_lies(polacre):
    """Hove to with a lateen on her weather side (as a forced round can leave one), "fill away"
    shifts it first as she lies, the fill away holding it and counting it, and lets her fall off
    when it is over; one on her lee is let be."""
    world = _from(polacre)
    _lain_to(world)
    assert world.ship.extra.get("hove_to") and world.ship.dyn.tack == "starboard"
    world.ship.sails["fore.lateen"].lug_side = "starboard"  # her weather side
    n0 = len(world.log.all())
    assert world.submit("fill away").kind == "order.accepted"
    world.tick()
    (inst,) = [i for i in world.ship.extra["evolutions"].instances if i.evo.id == "fill_away"]
    assert inst.script.lateen_change.ids == ["fore.lateen"]
    assert "fore.lateen" in inst.script.holds()
    world.run(600)
    lines = _texts(world, n0, ("evolution.step", "helm.order", "ship.filled_away"))
    texts = [x for _, _, x in lines]
    assert texts[:3] == [
        "Shift the foresail: ease the parrel, cast off the runners, peak up the yard and pass "
        "the car round.",
        "Shifted the foresail; it stands to leeward of the mast.",
        "Hauled aft the head sheets; kept the helm a-lee to let her fall off.",
    ]
    assert texts[-1] == (
        "Filled away on the starboard tack; braced full and steering WNW (292°); her lying-to "
        "canvas still on her, main topsail close reefed and main staysail set."
    )
    assert _sides(world, ("fore.lateen", "mizzen.lateen")) == dict.fromkeys(
        ("fore.lateen", "mizzen.lateen"), "larboard"
    )


def test_forced_round_hove_to_with_nothing_aback_the_watch_shifts_the_lateens(xebec):
    """The hove-to watch's forced round (Eng §2.3a, row 7; without it B3.3b's silent bad hand
    comes back): forced through the wind with nothing aback, hove to no longer, the watch calls
    all hands to shift the lateens lying on their masts, the main first, and the line says so;
    each is shifted in its turn, and at the end every lateen stands to leeward of its mast."""
    world = _from(xebec)
    _hove_to_in_her_air(world, "xebec")
    n0 = len(world.log.all())
    _shift_the_wind(world, -8.0)
    world.run(900)
    (filled,) = [e for e in _after(world, n0) if e.kind == "ship.filled"]
    assert filled.text.endswith(
        "The watch calls all hands to shift the mainsail, lying on its mast. The foresail and the "
        "mizen, lying on their masts, are to be shifted."
    )
    assert filled.data["lateens_shifted"] and filled.data["lateens_to_be_shifted"]
    assert world.ship.dyn.tack == "larboard"
    assert _sides(world) == dict.fromkeys(XEBEC_LATEENS, "starboard")


@pytest.mark.parametrize(
    "order, end", [("box haul", "ship.box_hauled"), ("wear short round", "ship.wore")]
)
def test_box_hauled_or_worn_short_round_the_lateens_are_shifted_with_the_wind_aft(
    polacre, order, end
):
    """The box-haul and the wear short round shift the lateens as the wear does, with the wind aft
    (the practice in wearing), and end once they are over."""
    world = _from(polacre)
    n0 = len(world.log.all())
    assert world.submit(order).kind == "order.accepted"
    world.run(900)
    lines = _texts(world, n0, ("evolution.step", end))
    aft = [t for t, _, x in lines if x.startswith("Wind aft")]
    begun = [t for t, _, x in lines if x.startswith("Shift the foresail and the mizen:")]
    over = [t for t, _, x in lines if x.endswith("leeward of the mast.")]
    ended = [t for t, k, _ in lines if k == end]
    assert aft and begun == aft[:1] and len(over) == 2 and ended and ended[0] >= over[-1]
    assert world.ship.dyn.tack == "larboard"
    assert _sides(world, ("fore.lateen", "mizzen.lateen")) == dict.fromkeys(
        ("fore.lateen", "mizzen.lateen"), "starboard"
    )


def test_the_change_is_built_only_when_a_lateen_is_to_be_shifted(xebec):
    """`LateenChange` is built only when a lateen is to be shifted (Eng §2.3 item 2). A tack that
    leaves the lateens builds none, nor one of a ship with no whole lateen; its field the class's
    own default. A checkpoint taken while one is in hand holds it and is read (carried fault 204;
    it was refused until then), as truth 7-999 proves second by second."""
    world = _from(xebec)
    world.submit("tack ship and leave the lateens")
    (inst,) = [i for i in world.ship.extra["evolutions"].instances if i.evo.id == "tack"]
    world.run(600)
    assert "lateen_change" not in vars(inst.script) and inst.script.lateen_change is None
    cutter = _from(_settle("data/ships/cutter.yaml"))
    assert cutter.submit("tack ship").kind == "order.accepted"
    (inst,) = [i for i in cutter.ship.extra["evolutions"].instances if i.evo.id == "tack"]
    cutter.run(300)
    assert not {"lateen_change", "lateen_plan", "mizen_eased", "not_paid_off"} & set(
        vars(inst.script)
    )
    busy = _from(xebec)
    busy.submit("tack ship")
    busy.run(100)
    back = _from(replay.checkpoint_bytes(busy))  # loaded with the change in hand
    (change, again) = (
        next(
            i for i in w.ship.extra["evolutions"].instances if i.evo.id == "tack"
        ).script.lateen_change
        for w in (busy, back)
    )
    assert type(again) is scripts.LateenChange and not change.done
    for held in ("ids", "left", "side", "active", "queue"):
        assert getattr(again, held) == getattr(change, held), held


def test_the_reading_and_the_verb_are_named_in_the_going_about_chapter():
    """The practice's verb and its reading named in the primer's going-about chapter, for
    `tests/test_grammar_book.py`'s two primer tests (Eng §2.3 item 3)."""
    chapter = Path("docs/primer/05-going-about.md").read_text(encoding="utf-8")
    assert "`leave the lateens in stays`" in chapter and "`the lateen practice`" in chapter


# ---------------------------------------------------------------------------
# The rules captain and `put her about` (A1c)
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def xebec_in_a_breeze(xebec_file) -> bytes:
    """The xebec probe settled as the rest, in a strong breeze of 25 kn."""
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=25.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
    )
    world = make_world(7, xebec_file, scenario)
    world.submit("set plain sail")
    for i in range(900):
        if i % 120 == 0 and i > 300:
            world.submit("trim sails")
        world.tick()
    return replay.checkpoint_bytes(world)


def test_over_22_knots_put_her_about_wears_a_lateen_and_says_why(xebec_in_a_breeze, xebec):
    """Package 45's choice gains one reason to wear (Eng §2.3 item 6; the lead's ruling): a whole
    lateen set and the mean true wind over `LATEEN_TACK_KN`, a module constant beside
    `WEAR_WIND_KN`, read for every voice; said in Forfait's reason. In 15 kn she tacks."""
    assert navigation.LATEEN_TACK_KN == 22.0 < navigation.WEAR_WIND_KN
    world = _from(xebec_in_a_breeze)
    assert navigation.put_about_choice(world.ship) == (
        "wear ship",
        "the wind 25 knots: a lateen is not put in stays in a strong wind",
    )
    n0 = len(world.log.all())
    assert world.submit("put her about").kind == "order.accepted"
    world.run(2)
    (said,) = [e.text for e in _after(world, n0) if e.kind == "ship.put_about"]
    assert (
        said
        == "Put about: wearing, the wind 25 knots: a lateen is not put in stays in a strong wind."
    )
    assert [i.evo.id for i in world.ship.extra["evolutions"].instances] == ["wear"]
    assert navigation.put_about_choice(_from(xebec).ship)[0] == "tack ship"


def test_an_ordered_tack_over_22_knots_is_obeyed_and_warned_once(xebec_in_a_breeze, xebec):
    """`tack ship` is never turned into a wear: obeyed, and warned once in words, a note of the
    ship's (the lead's ruling). In 15 kn, or with no whole lateen set, no warning. The order shifts
    her lateens in stays, so the one warning says the cause of her slow tack and the order that
    serves, and the line at "ready about" is not said after it (the lead's nudges 286 and 287:
    the xebec's finding 1). Old, on the words' hash (b9e0762d): "The wind 25 knots: a lateen is
    not put in stays in a strong wind; she is put in stays as ordered.", the cause and the order
    that serves said nowhere."""
    world = _from(xebec_in_a_breeze)
    n0 = len(world.log.all())
    assert world.submit("tack ship").kind == "order.accepted"
    world.run(120)
    assert [i.evo.id for i in world.ship.extra["evolutions"].instances] == ["tack"]
    warned = [e for e in _after(world, n0) if e.kind == "ship.tack_warned"]
    assert [e.text for e in warned] == [
        "The wind 25 knots: a lateen is not put in stays in a strong wind; she is put in stays as "
        f"ordered; {scripts.LATEENS_SHIFTED_WORDS}; {scripts.LEAVE_LATEENS_SERVES}."
    ]
    calm = _from(xebec)
    n1 = len(calm.log.all())
    calm.submit("tack ship")
    calm.run(2)
    assert not [e for e in _after(calm, n1) if e.kind == "ship.tack_warned"]


@pytest.mark.parametrize("order", ["steer 45", "steer north-east"])
def test_the_courses_judgement_wears_a_lateen_over_22_knots_across_the_eye(
    xebec_in_a_breeze, order
):
    """A course across the wind's eye comes to `judge_course`'s eye branch (the road of `steer`,
    `shape a course` and the captains' hourly leg): over 22 kn with a whole lateen set she is worn
    for it, in the choice's words (ruled)."""
    world = _from(xebec_in_a_breeze)
    reply = world.submit(order)
    assert "the wind 25 knots: a lateen is not put in stays in a strong wind, and she is worn " in (
        reply.text
    ), reply.text
    world.run(2)
    assert [i.evo.id for i in world.ship.extra["evolutions"].instances] == ["wear"]


def test_with_no_room_to_wear_the_courses_judgement_tacks_a_lateen_regardless(
    xebec_in_a_breeze, monkeypatch
):
    """Where there is no room to wear (`no_room_to_wear`), the course's judgement tacks her
    regardless, as `put_about_choice` does with the land to leeward (ruled), and says why."""
    world = _from(xebec_in_a_breeze)
    monkeypatch.setattr(navigation, "no_room_to_wear", lambda _s: "the land a mile under her lee")
    course = math.radians(45.0)
    judged = navigation.judge_course(world.ship, course, helm_order=False)
    assert judged.branch == "tack"
    assert judged.words.endswith(
        "lies too near the wind to be laid; the wind 25 knots, but there is no room to wear with "
        "the land a mile under her lee: she is put about and kept full and by on the larboard tack"
    ), judged.words


def _recording(world):
    """The rules captain of `world`, his orders recorded and not given."""
    cap = world.captain
    given: list[tuple[str, str]] = []

    def give(text: str, why: str = ""):
        given.append((text, why))
        return type("E", (), {"kind": "order.accepted", "data": {}})()

    cap.give = give
    return cap, given


def test_the_rules_captain_sets_the_practice_by_the_wind_once_at_each_crossing(xebec):
    """From his book with its defaults (`lateen_leave_kn`, 12 kn): `leave the lateens in stays` as
    the mean true wind falls under it and `shift the lateens in stays` as it rises over it, each
    once at the crossing and only where the practice differs, so that every tack by any road reads
    it; nothing on a hull with no whole lateen, and nothing kept there."""
    world = _from(xebec)
    cap, given = _recording(world)
    p = C.Perception.read(world)
    p.wind_kn = 15.0
    cap._lateen_work(p)
    assert given == []  # the practice "shift" already: nothing at the first reading
    p.wind_kn = 9.0
    cap._lateen_work(p)
    assert given == [("leave the lateens in stays", "the wind under 12 knots")]
    cap._lateen_work(p)
    assert len(given) == 1  # once, at the crossing
    scripts.set_lateen_practice(world.ship, "leave", ("stays",))
    p.wind_kn = 16.0
    cap._lateen_work(p)
    assert given[1] == ("shift the lateens in stays", "the wind over 12 knots")
    cutter = _from(_settle("data/ships/cutter.yaml"))
    other, said = _recording(cutter)
    q = C.Perception.read(cutter)
    q.wind_kn = 9.0
    other._lateen_work(q)
    assert said == [] and not {"lateen_light", "bad_hand_since"} & set(other._business)


def test_the_rules_captain_shifts_a_yard_after_a_board_on_the_bad_hand(xebec):
    """A board of `bad_hand_s` (1,800 s, his book's default) with yards left on the bad hand and
    no manoeuvre in hand: each shifted by its own order, its why the board's minutes; and at once
    as the wind rises over `lateen_leave_kn`."""
    world = _from(xebec)
    world.submit("tack ship and leave the lateens")
    world.run(600)
    assert scripts.lateens_on_their_masts(world.ship)
    saved = replay.checkpoint_bytes(world)
    cap, given = _recording(world)
    p = C.Perception.read(world)
    assert p.manoeuvre == "none"
    p.wind_kn = 15.0
    cap._lateen_work(p)
    p.tick += 1799
    cap._lateen_work(p)
    assert given == []
    p.tick += 1
    cap._lateen_work(p)
    assert sorted(given) == sorted(
        (f"shift the {name}", "30 minutes on the bad hand")
        for name in ("mainsail", "foresail", "mizen")
    )
    risen, said = _recording(_from(saved))
    q = C.Perception.read(risen.world)
    q.wind_kn = 9.0
    risen._lateen_work(q)
    q.wind_kn = 14.0
    risen._lateen_work(q)
    assert ("shift the mainsail", "the wind risen over 12 knots") in said


def test_the_rules_captain_shifts_a_lateen_the_bow_or_the_stern_left_on_its_mast(xebec):
    """After the wind has crossed the stern, or come round ahead through the bow (A1a's lines),
    he shifts each lateen the line named, as he dips a lug; the lugger's lugs the bow names are
    not his to dip here."""
    world = _from(xebec)
    n0 = len(world.log.all())
    _shift_the_wind(world, -8.0)
    world.run(240)
    events = _after(world, n0)
    assert [e.kind for e in events].count("sail.across_the_bow") == 1
    cap, given = _recording(world)
    cap._across_the_bow(events)
    assert given == [
        (f"shift the {name}", "the wind round ahead through the bow")
        for name in ("foresail", "mizen", "mainsail")
    ]
    stern = _from(xebec)
    n1 = len(stern.log.all())
    stern.submit("steer 135")
    stern.run(240)
    crossed = _after(stern, n1)
    cap, given = _recording(stern)
    cap._across_the_stern(crossed)
    assert [t for t, _ in given][:3] == [
        f"shift the {n}" for n in ("foresail", "mizen", "mainsail")
    ]
    lugger = _from(_settle("data/ships/lugger.yaml"))
    n2 = len(lugger.log.all())
    _shift_the_wind(lugger, -8.0)
    lugger.run(240)
    cap, given = _recording(lugger)
    cap._across_the_bow(_after(lugger, n2))
    assert given == []


@pytest.mark.parametrize("path", sorted(str(p) for p in Path("data/captains").glob("*.yaml")))
def test_the_rules_captains_lateen_keys_are_in_no_committed_book(path):
    """`lateen_leave_kn` and `bad_hand_s` are read with their defaults and written in no committed
    book (ruled): a key in one would move `tests/test_subtypes.py`'s pairs of books."""
    text = Path(path).read_text(encoding="utf-8")
    assert "lateen_leave_kn" not in text and "bad_hand_s" not in text
    assert (C.LATEEN_LEAVE_KN, C.BAD_HAND_S) == (12.0, 1800)


# ---------------------------------------------------------------------------
# Taken aback, and the bad hand, in a breeze (A1d)
# ---------------------------------------------------------------------------


def _lateen_loads(world, sid: str) -> tuple[float, float, float]:
    """A lateen's own pull (its cloth's load), and its yard's and its mast's loads, this tick."""
    ship = world.ship
    sail = ship.sails[sid]
    return sail.load_kn, ship.yard_of(sail).load_kn, ship.mast_of(sail).load_kn


def test_a_lateen_is_held_aback_by_a_shift_through_the_bow_and_strains_its_yard_two_and_a_half_fold(
    xebec,
):
    """The rule of force (Eng §2.4.3): the wind come round ahead onto the side its cloth lies on,
    its sheet's side is the weather side and it stands aback against its mast; its pull on its
    yard is `LATEEN_ABACK_LOAD` (2.5) times its own, its cloth and lines the plain pull. The
    mizen's mast carries only its lateen, so its load is the yard's."""
    world = _from(xebec)
    _shift_the_wind(world, -8.0)
    world.run(30)
    ship = world.ship
    mizen = ship.sails["mizzen.lateen"]
    assert yard_trim.read_sheet(ship, mizen).held_to_windward and mizen.backed
    cloth, yard, mast = _lateen_loads(world, "mizzen.lateen")
    assert cloth > 0.5
    assert yard == pytest.approx(P.LATEEN_ABACK_LOAD * cloth, rel=1e-9)
    assert mast == pytest.approx(yard, rel=1e-9)
    assert P.LATEEN_ABACK_LOAD == 2.5 and P.LATEEN_BAD_HAND_LOAD == 2.5


def test_in_the_luffing_band_a_lateen_shakes_and_is_not_held(xebec):
    """With her head luffed inside its sheet's angle and the wind still on the far bow, a lateen
    lifts and shakes, as before A1d, and is not held: it is pressed only once the wind has
    crossed (Eng §2.4.3)."""
    world = _from(xebec)
    world.submit("steer 330")  # luffed to within a point and a half of the wind, not through it
    world.run(60)
    ship = world.ship
    assert ship.dyn.apparent_wind_angle > 0.0  # the wind still on her starboard bow
    for sid in XEBEC_LATEENS:
        assert not yard_trim.read_sheet(ship, ship.sails[sid]).held_to_windward
        cloth, yard, _mast = _lateen_loads(world, sid)
        assert yard == pytest.approx(cloth, rel=1e-9)  # no factor: on the good hand, not held


def test_through_the_stern_the_cloth_goes_over_against_its_mast_on_the_bad_hand(xebec):
    """Abaft the beam the wind carries the cloth over to leeward against its mast, its sheet with
    it, as a gybe does (Eng §2.4.3): the bad hand of A1a, not aback; its pull on its yard
    `LATEEN_BAD_HAND_LOAD` times its own, at the lug's two-thirds of its cloth."""
    world = _from(xebec)
    world.submit("steer 135")  # across the wind by the stern: she gybes by the helm
    world.run(240)
    ship = world.ship
    lee = "starboard" if ship.dyn.apparent_wind_angle < 0.0 else "larboard"
    for sid in XEBEC_LATEENS:
        sail = ship.sails[sid]
        reading = yard_trim.read_sheet(ship, sail)
        assert not reading.held_to_windward and not sail.backed
        assert sail.lug_side != lee and P.against_the_mast(sail, reading.side)
        (sheet,) = ship.sheets_of(sail)
        assert sheet.held_side == lee
        cloth, yard, _mast = _lateen_loads(world, sid)
        assert yard == pytest.approx(P.LATEEN_BAD_HAND_LOAD * cloth, rel=1e-9)


def test_a_whole_lateens_sheet_keeps_the_side_it_is_drawn_to_and_no_other_sail_does(xebec):
    """`set_sheet_angle` keeps a whole lateen's drawn side, the lee included (Eng §2.4.3), so
    that the wind come round ahead holds it there; a jib-headed sail's single sheet is held only
    off the lee, as it always was. No sail of a committed file keeps its side but a whole
    lateen's (`WHOLE_LATEENS_OF`: the tartane's and the polacre's; old: the tartane's, and before
    them none)."""
    world = _from(xebec)
    ship = world.ship
    main = ship.sails["main.lateen"]
    yard_trim.set_sheet_angle(ship, main, main.sheet_angle, None)
    (sheet,) = ship.sheets_of(main)
    assert sheet.held_side == "larboard"  # the lee, kept
    jib = ship.sails["jib"]
    yard_trim.set_sheet_angle(ship, jib, jib.sheet_angle, None)
    assert all(ln.held_side is None for ln in ship.sheets_of(jib))
    for path in sorted(Path("data/ships").glob("*.yaml")):
        kept = {sl.id for sl in load_ship(path).sails.values() if yard_trim.keeps_its_side(sl)}
        assert kept == WHOLE_LATEENS_OF.get(path.stem, set()), path


def test_at_let_go_and_haul_the_lateens_left_are_drawn_over_and_filled_on_the_bad_hand(xebec):
    """The evolution's part (Eng §2.4.3a): through the wind her lateens lie aback against their
    masts; at "let go and haul" each still set is drawn over to the new lee with the head
    sheets, and those left fill on the bad hand, the line saying so; none is aback after."""
    world = _from(xebec)
    n0 = len(world.log.all())
    world.submit("tack ship and leave the lateens")
    world.run(300)
    ship = world.ship
    steps = [e.text for e in _after(world, n0) if e.kind == "evolution.step"]
    assert "Draw jib; trim aft the head sheets; draw the lateens on their masts." in steps
    assert ship.dyn.tack == "larboard"
    for sid in XEBEC_LATEENS:
        sail = ship.sails[sid]
        reading = yard_trim.read_sheet(ship, sail)
        assert not reading.held_to_windward and not sail.backed
        assert P.against_the_mast(sail, reading.side)


def test_with_the_wind_aft_the_lateens_left_go_over_against_their_masts_and_none_is_aback(xebec):
    """In the wear, at "wind aft", each lateen left goes over against its mast with the other
    sheets, and the line says so; a wear never holds one aback (Eng §2.4.3a)."""
    world = _from(xebec)
    n0 = len(world.log.all())
    world.submit("wear ship and leave the lateens")
    backed = 0
    for _ in range(600):
        world.tick()
        backed += any(world.ship.sails[sid].backed for sid in XEBEC_LATEENS)
    lines = [e.text for e in _after(world, n0) if e.kind == "evolution.step"]
    assert any(
        x.startswith("Wind aft. Shifted over the sheets; the lateens over against their masts")
        for x in lines
    ), lines
    assert backed == 0 and world.ship.dyn.tack == "larboard"


def test_a_take_in_waits_while_the_lateen_is_aback_in_a_strong_wind(xebec_in_a_breeze):
    """`take in the mainsail` begun while it is aback over `LATEEN_TACK_KN` waits, said once in
    Forfait's words, and goes on when it fills (Eng §2.4.3): she pays off, her head falls away
    till the wind is abaft the beam, and the cloth goes over; brailed up then, in its gear.
    Measured, seed 7, 25 kn: aback at the order, filled and begun 35 s after it."""
    world = _from(xebec_in_a_breeze)
    _shift_the_wind(world, -8.0)
    world.run(30)
    ship = world.ship
    main = ship.sails["main.lateen"]
    assert scripts.lateen_aback(ship, main)
    n0 = len(world.log.all())
    assert world.submit("take in the mainsail").kind == "order.accepted"
    world.run(3)
    (inst,) = [i for i in ship.extra["evolutions"].instances if i.evo.id == "take_in_lateen"]
    assert inst.waiting and main.is_set
    waited = [e.text for e in _after(world, n0) if e.kind == "evolution.waiting"]
    assert waited == [
        "The mainsail is aback against the mast; it will not come in till she pays off."
    ]
    for _ in range(300):
        world.tick()
        if not inst.waiting:
            break
    assert not inst.waiting and not scripts.lateen_aback(ship, main)
    world.run(200)
    assert main.state is SailState.IN_THE_GEAR
    assert [e.text for e in _after(world, n0) if e.kind == "evolution.waiting"] == waited


def test_hung_in_stays_the_aftermost_lateen_is_hauled_to_windward_with_the_booms(xebec):
    """Hung in stays (`_hang`), a whole lateen on her aftermost mast is hauled to windward as a
    boom is, held aback against its mast at the stern, and the line names no boom (the lead's nudge
    53, item 5: A1d's ease on the old lee put back, measured). Before, "...; the mizen sheet
    eased."."""
    world = _from(xebec)
    world.submit("tack ship")
    (inst,) = [i for i in world.ship.extra["evolutions"].instances if i.evo.id == "tack"]
    world.tick()
    tack = inst.script
    tack._hang()
    ship = world.ship
    mizen = ship.sails["mizzen.lateen"]
    (sheet,) = ship.sheets_of(mizen)
    assert sheet.held_side == tack.old_side(weather=True)
    said = [n[2] for n in ship.notes if n[1] == "helm.order"][-1]
    assert "the mizen hauled over to windward" in said, said
    assert "sheet eased" not in said and "boom" not in said, said


def _polacre_tack(seed: int, knots: float, tmp_path) -> tuple[list[str], float]:
    """The polacre probe settled close-hauled (her head 292.5, the wind's gusts and shifts as the
    scenario's defaults), tacked: the hang's, the tack's and the miss's lines, and her ground to
    windward in 900 s."""
    path = write_ship(_dipping(polacre_probe_doc()), tmp_path, f"pol-{seed}")
    scenario = Scenario(
        wind_from_deg=0.0, wind_speed_kn=knots, ship_heading_deg=292.5, ship_speed_kn=5.0
    )
    world = make_world(seed, path, scenario)
    world.submit("set plain sail")
    for i in range(600):
        if i % 120 == 0 and i > 240:
            world.submit("trim sails")
        world.tick()
    n0 = len(world.log.all())
    y0 = world.ship.dyn.y
    world.submit("tack ship")
    world.run(900)
    kinds = ("helm.order", "ship.tack_warned", "ship.tacked", "ship.missed_stays")
    return [e.text for e in _after(world, n0) if e.kind in kinds], world.ship.dyn.y - y0


@pytest.mark.parametrize(
    "seed, knots, read",
    [(24, 12.0, True), (36, 15.0, True), (13, 25.0, False)],
)
def test_the_polacre_hung_in_stays_comes_round_with_her_mizen_hauled_to_windward(
    seed, knots, read, tmp_path, monkeypatch
):
    """Nudge 53, item 5, at the door it was found at: of the three probes' 1,536 tacks measured
    (12 to 25 kn, close-hauled, a point free and a beam reach, 64 seeds a set), 22 hung in stays,
    all the polacre's; with her mizen eased on the old lee (A1d) each missed stays and fell off on
    the old tack, with it hauled to windward each comes round, her mizen's yard at 0.03 to 0.17 of
    its rating either way. Moved (the lead's nudge 114): her square main is trimmed sharp by the
    wind now, and her settled tacks hang the less (40 seeds in 12, 15, 20 and 25 kn: 4 hung where
    14 did, 2 missed where 7 did); seed 24 in 12 kn and seed 36 in 20 kn, which hung, did not. Two
    that hung then, in 25 kn, came round: 590 m and 665 m to windward in 900 s.

    Moved again (the lead's nudge 177, her tack read by her build): her main's yards, her head
    yards behind her lateen fore, swing with her after yards at "mainsail haul", and nothing is
    held aback. The same 40 seeds a wind, before and after (docs/dev/TuningNotes.md, "the
    polacre's tack read by her build"): hung 0, 0, 0 and 3 before, 2, 2, 3 and 23 after; missed
    stays 1, 1, 0 and 0 before, 0, 0, 1 and 23 after. Over the lateen's tack line
    (`LATEEN_TACK_KN`, 22 kn; "a lateen is not put in stays in a strong wind", said at the
    order) she hangs and falls off on the old tack: seeds 13 and 36 in 25 kn, both lost to
    leeward (1,031 m and 1,118 m in 900 s). Under it, three that hang now come round: seed 24 in
    12 kn, 36 in 15 kn and 39 in 20 kn, 492 m, 602 m and 872 m to windward in 900 s. Seed 13 in
    25 kn is pinned as it was, with the reading taken away. Seed 36 in 25 kn is not: with the
    reading taken away she comes round by the same road (665 m), and that road was by the stern,
    so fault 85's word tells it now, "Missed stays and wore round" where it said "Tacked".

    Moved (the lead's nudge 204, her build read under a fresh breeze alone, `READING_TACK_KN`):
    seed 39 in 20 kn (the mean wind at the order 19.4 kn) is no longer read and no longer hangs;
    her main yards held aback, she wears round by the stern, 538 m to windward where it was 872 m,
    and is pinned so in the test after this one. Seed 13 in 25 kn is the same with the reading
    taken away and without it, the wind a strong breeze, and keeps its monkeypatch, as it was."""
    if not read:
        monkeypatch.setattr(scripts, "head_yards_abaft_a_bare_mast", lambda ship, head: False)
    said, ground = _polacre_tack(seed, knots, tmp_path)
    assert any("she hangs in stays" in x for x in said), said
    assert any(x.startswith("Tacked; braced up on the larboard tack") for x in said), said
    assert not any(x.startswith("Missed stays") for x in said), said
    assert ground > 0.0, ground


HELD_ABACK = "she may miss stays in it, and missing them she most often comes round by the stern."
# The order given shifting her lateens in stays, the one that leaves them named after it (the
# lead's nudge 263, from her builder's measure; `scripts.LEAVE_LATEENS_SERVES`). Moved (the words'
# follow-up, its reader's finding 6): the practice order that leaves them in the tack in hand;
# old, "'tack ship and leave the lateens' brings her round as often and sooner, her lateens left
# on the bad hand", which given then was a second tack behind the first
LEAVE_LATEENS = (
    "'leave the lateens in stays', given now, leaves them on the bad hand from this tack on and "
    "brings her round as often and sooner"
)


@pytest.mark.parametrize(
    "seed, knots, wind, end, hangs, ground_m",
    [
        (
            39,
            20.0,
            "19 knots, a fresh breeze",
            "Missed stays and wore round; braced up on the larboard tack, heading NE by E (55°).",
            False,
            538.0,
        ),
        (
            13,
            25.0,
            "25 knots, a strong breeze",
            "Tacked; braced up on the larboard tack, heading ENE (65°).",
            True,
            590.0,
        ),
        (
            36,
            25.0,
            "26 knots, a strong breeze",
            "Missed stays and wore round; braced up on the larboard tack, heading ENE (67°).",
            True,
            665.0,
        ),
    ],
)
def test_from_a_fresh_breeze_the_polacre_is_put_in_stays_as_a_ship_and_told_so(
    seed, knots, wind, end, hangs, ground_m, tmp_path
):
    """The lead's nudge 204: from a fresh breeze (`scripts.READING_TACK_KN`, 17 kn, of the mean
    wind her people feel), her build is not read; her main yards are held aback in stays as a
    ship's head yards are, the trunk's tack, and she is told at "ready about", in a seaman's words,
    what she will do: "The wind 19 knots, a fresh breeze: she will hardly stay in it, ...". Never
    "she is put in stays as ordered", the lateen's line at the order over 22 kn, which is not
    said of her. Seed 39 in 20 kn, read before and hung and came round (872 m, the test before
    this one), now wears round by the stern, 538 m to windward; seed 13 in 25 kn hangs and comes
    round by the head as she did with the reading taken away (590 m).

    Moved (the lead's nudge 240, B5): the words at "ready about" say what the tables show and
    promise nothing, "she may miss stays in it, and missing them she most often comes round by the
    stern."; they were "she will hardly stay in it, and missing stays she is brought round by the
    stern onto the new tack; the order is carried out so.", and seed 13 hangs and comes round by
    the head. Pinned again (B1): seed 36 in 25 kn, the one tack at 25 kn that goes round by the
    stern, dropped from the test before this one when her build was read and declared there; she
    hangs and wears round, "Missed stays and wore round; braced up on the larboard tack, heading
    ENE (67°).", 665 m to windward, the mean wind at the order said "26 knots" (rounded, as
    `TackScript._say_held_aback` says it). The ends of seeds 39 and 13 pinned whole with it, as
    measured on this tree.

    Moved (the lead's nudge 263): `tack ship` shifting her lateens in stays, the line names after
    it the order that leaves them, "...; 'tack ship and leave the lateens' brings her round as
    often and sooner, her lateens left on the bad hand." where it ended "... by the stern."; every
    tick, end and ground as before."""
    said, ground = _polacre_tack(seed, knots, tmp_path)
    assert said[:2] == [
        "Ready about. Helm's a-lee; ease off the head sheets; haul aft the mizen sheet; the "
        "lateens to be shifted in stays.",
        f"The wind {wind}: {HELD_ABACK[:-1]}; {LEAVE_LATEENS}.",
    ], said
    assert scripts.HELD_ABACK_WORDS == HELD_ABACK
    assert scripts.LEAVE_LATEENS_SERVES == LEAVE_LATEENS
    assert not any("put in stays as ordered" in x for x in said), said
    assert said[-1] == end, said
    assert ("she hangs in stays" in " ".join(said)) is hangs, said
    assert ground == pytest.approx(ground_m, abs=5.0), ground


# ---------------------------------------------------------------------------
# The second pass (the lead's nudge 46): each mend at the door it was found at
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def tartane(tmp_path_factory) -> bytes:
    """The tartane probe settled: a whole lateen on her main under her square topsail, a small
    whole lateen on her mizen (a 7-m yard), her jibs."""
    return _settle(write_ship(_dipping(tartane_probe_doc()), tmp_path_factory.mktemp("t"), "tar"))


def _blow_out(ship, sail) -> None:
    sail.state = SailState.BLOWN_OUT


def _carry_away_the_yard(ship, sail) -> None:
    ship.yard_of(sail).wrecked = True


def _carry_away_the_mast(ship, sail) -> None:
    ship.mast_of(sail).wrecked = True


def _part_the_jeers(ship, sail) -> None:
    ship.halyard_of(sail).state = LineState.PARTED


def _part_its(cls: str):
    def part(ship, sail) -> None:
        (line,) = [ln for ln in ship.lines_of(sail) if ln.cls == cls]
        line.state = LineState.PARTED

    return part


# what befalls the main lateen while its yard is shifted; the line's reason; the sail as left
CASUALTIES = {
    "blown out": (
        _blow_out,
        "it blew out of the bolt-ropes while it was being shifted",
        SailState.BLOWN_OUT,
    ),
    "yard": (
        _carry_away_the_yard,
        "the main lateen yard was carried away while it was being shifted",
        SailState.IN_THE_GEAR,
    ),
    "mast": (
        _carry_away_the_mast,
        "the main mast was carried away while it was being shifted",
        SailState.IN_THE_GEAR,
    ),
    "jeers": (
        _part_the_jeers,
        "the main lateen yard jeers parted while it was being shifted; the yard came down and the "
        "sail hangs in its gear",
        SailState.IN_THE_GEAR,
    ),
    # nudge 48, item 2: before, each ended "Shifted the mainsail" set and drawing
    "sheet": (
        _part_its("sheet"),
        "the main lateen sheet parted while it was being shifted; the sail hangs in its gear, "
        "not set, till its sheet is rove afresh",
        SailState.IN_THE_GEAR,
    ),
    "tack": (
        _part_its("tack"),
        "the main lateen tack parted while it was being shifted; the sail hangs in its gear, not "
        "set, till its tack is rove afresh",
        SailState.IN_THE_GEAR,
    ),
}


@pytest.mark.parametrize("what", sorted(CASUALTIES))
def test_a_casualty_while_the_shift_by_itself_is_in_hand_ends_it_in_true_words(xebec, what):
    """Nudge 46, item 1: the sail blown out, its yard or mast carried away, or its jeers parted
    while `shift the mainsail` is in hand ends the work in its own words, the sail left as the
    casualty left it, on its old side. Before, each ended "Shifted the mainsail; it stands to
    leeward of the mast." with the sail set and drawing (`ChangeLateenScript.tick`)."""
    world = _from(xebec)
    ship = world.ship
    world.submit("tack ship and leave the lateens")
    world.run(300)
    main = ship.sails["main.lateen"]
    side = main.lug_side
    n0 = len(world.log.all())
    assert world.submit("shift the mainsail").kind == "order.accepted"
    world.run(60)
    assert main.state is SailState.IN_THE_GEAR
    befall, said, state = CASUALTIES[what]
    befall(ship, main)
    world.run(400)
    lines = [(e.kind, e.text) for e in _after(world, n0)]
    assert ("evolution.failed", f"Could not shift the mainsail: {said}.") in lines, lines
    assert not [x for k, x in lines if k == "sail.dipped"]
    assert main.state is state and main.lug_side == side
    assert not [i for i in ship.extra["evolutions"].instances if i.evo.id == "change_lateen"]


@pytest.mark.parametrize("what", ["blown out", "jeers", "sheet", "tack"])
def test_a_casualty_in_stays_lets_the_yard_be_as_it_left_it_and_says_so(xebec, what):
    """Nudge 46, item 1, in stays: the main lateen blown out or its jeers parted while the tack
    shifts the lateens is let be as the casualty left it, on its old side, and said; the others are
    shifted and she is tacked. Before, a parted halyard ended "Shifted the mainsail" and set."""
    world = _from(xebec)
    ship = world.ship
    main = ship.sails["main.lateen"]
    n0 = len(world.log.all())
    world.submit("tack ship")
    for _ in range(600):
        world.tick()
        if main.state is SailState.IN_THE_GEAR:
            break
    assert main.state is SailState.IN_THE_GEAR
    side = main.lug_side
    befall, said, state = CASUALTIES[what]
    befall(ship, main)
    world.run(600)
    lines = [(e.kind, e.text) for e in _after(world, n0)]
    texts = [x for _, x in lines]
    assert ("evolution.step", f"Could not shift the mainsail: {said}.") in lines, texts
    assert "Shifted the mainsail; it stands to leeward of the mast." not in texts
    assert "Shifted the foresail; it stands to leeward of the mast." in texts
    assert main.state is state and main.lug_side == side
    assert any(k == "ship.tacked" for k, _ in lines)


def _in_their_gear(world, order: str, ids) -> object:
    """The order given and run until each of `ids` is in its gear, its change begun; the
    manoeuvre's script."""
    ship = world.ship
    assert world.submit(order).kind == "order.accepted"
    for _ in range(1500):
        world.tick()
        if all(ship.sails[i].state is SailState.IN_THE_GEAR for i in ids):
            break
    world.run(5)
    assert all(ship.sails[i].state is SailState.IN_THE_GEAR for i in ids)
    runner = ship.extra["evolutions"]
    (inst,) = [i for i in runner.instances if i.script is not None and hasattr(i.script, "phase")]
    return inst.script


def _in_hand(world) -> list:
    """The `change_lateen` works in hand."""
    runner = world.ship.extra["evolutions"]
    return [i for i in runner.instances if i.evo.id == "change_lateen"]


@pytest.mark.parametrize(
    "order, doing",
    [("tack ship", "tacking ship"), ("wear ship", "wearing ship")],
)
def test_a_going_about_belayed_mid_change_finishes_each_yard_begun_and_says_so(xebec, order, doing):
    """Nudges 46 and 48, item 2 and item 1: hands do not walk away from a yard peaked half round
    its mast, and a yard begun is finished in its time. Belayed while the lateens are shifted, the
    manoeuvre ends; each yard whose change is begun goes on as work in hand, named in the belay's
    line, and is said when it is set on the side it was going. Before nudge 46: "Belayed tacking
    ship; the helm and the yards left as they stand at steady.", and three dead lateens; before
    nudge 48, "... shifted round to the starboard side." and all three set in one tick."""
    world = _from(xebec)
    ship = world.ship
    script = _in_their_gear(world, order, XEBEC_LATEENS)
    side = script.lateen_change.side
    n0 = len(world.log.all())
    reply = world.submit("belay that")
    assert reply.kind == "work.belayed"
    assert reply.text.startswith(f"Belayed {doing}; the helm and the yards left as they stand")
    assert reply.text.endswith(
        "; the mainsail and the foresail and the mizen, their change begun, still being shifted "
        f"round to the {side} side."
    ), reply.text
    (work,) = _in_hand(world)
    assert work.subject_id == "main.lateen" and set(XEBEC_LATEENS) <= work.holds
    assert all(ship.sails[i].state is SailState.IN_THE_GEAR for i in XEBEC_LATEENS)
    world.run(600)
    shifted = [e.text for e in _after(world, n0) if e.kind == "sail.dipped"]
    assert sorted(shifted) == sorted(
        f"Shifted the {n}; it stands to leeward of the mast."
        for n in ("mainsail", "foresail", "mizen")
    ), shifted
    assert not [e for e in _after(world, n0) if e.text.startswith("Shift the mainsail: ease")]
    assert _sides(world) == dict.fromkeys(XEBEC_LATEENS, side)
    assert all(ship.sails[i].state is SailState.SET for i in XEBEC_LATEENS)
    assert not _in_hand(world)


def test_belayed_with_yards_waiting_their_turn_those_are_left_on_their_masts_and_said(
    xebec, monkeypatch
):
    """Nudges 46 and 48: with too few hands for every yard at once (twelve, the main first), the
    main goes on in hand to the side it was going and the foresail and the mizen, not yet begun,
    are left set on their masts, each named."""
    world = _from(xebec)
    ship = world.ship
    monkeypatch.setattr(scripts, "hands_to_give", lambda _ship: 12)
    old = _sides(world)
    script = _in_their_gear(world, "tack ship", ("main.lateen",))
    change = script.lateen_change
    assert change.active == ["main.lateen"] and change.queue == ["fore.lateen", "mizzen.lateen"]
    reply = world.submit("belay that")
    assert reply.text.endswith(
        f"; the mainsail, its change begun, still being shifted round to the {change.side} side; "
        "the foresail and the mizen left on their masts, not yet shifted."
    ), reply.text
    assert _sides(world) == old
    assert ship.sails["main.lateen"].state is SailState.IN_THE_GEAR
    assert all(ship.sails[i].state is SailState.SET for i in ("fore.lateen", "mizzen.lateen"))
    world.run(600)
    assert _sides(world) == {**old, "main.lateen": change.side}
    assert all(ship.sails[i].state is SailState.SET for i in XEBEC_LATEENS)


@pytest.mark.parametrize("order", ["box haul", "fill away"])
def test_the_box_haul_and_the_fill_away_belayed_mid_change_finish_the_yards_alike(polacre, order):
    """Nudges 46 and 48, at the other manoeuvres the change is woven into: the box-haul (as the
    wear) and the fill away (a lateen on her weather side shifted as she lies; before nudge 46,
    "... the foresail in its gear, not yet shifted round the mast", and left so)."""
    world = _from(polacre)
    ship = world.ship
    ids = ("fore.lateen", "mizzen.lateen")
    if order == "fill away":
        _lain_to(world)
        ship.sails["fore.lateen"].lug_side = "starboard"  # her weather side
        ids = ("fore.lateen",)
    script = _in_their_gear(world, order, ids)
    side = script.lateen_change.side
    reply = world.submit("belay that")
    names = "the foresail" if len(ids) == 1 else "the foresail and the mizen"
    its = "its" if len(ids) == 1 else "their"
    assert reply.text.endswith(
        f"; {names}, {its} change begun, still being shifted round to the {side} side."
    ), reply.text
    assert _in_hand(world)
    for _ in range(600):
        world.tick()
        if not _in_hand(world):
            break
    assert all(ship.sails[i].state is SailState.SET and ship.sails[i].lug_side == side for i in ids)


TIMED = {
    "xebec": XEBEC_LATEENS,
    "polacre": ("fore.lateen", "mizzen.lateen"),
    "tartane": ("main.lateen", "mizzen.lateen"),
}


def _drawing_on_the_new_hand(world, order: str, ids, belay: bool) -> int:
    """Seconds from the order until every one of `ids` is set and drawing on its new side; with
    `belay`, the order belayed as the change begins."""
    ship = world.ship
    old = {i: ship.sails[i].lug_side for i in ids}
    t0 = world.clock.tick
    assert world.submit(order).kind == "order.accepted"
    belayed = not belay
    for _ in range(2400):
        world.tick()
        if not belayed and any(ship.sails[i].state is SailState.IN_THE_GEAR for i in ids):
            assert world.submit("belay that").kind == "work.belayed"
            belayed = True
        sails = [ship.sails[i] for i in ids]
        if all(s.state is SailState.SET and s.lug_side != old[s.id] for s in sails):
            return world.clock.tick - t0
    raise AssertionError(f"{order}: not drawing on the new hand in 2,400 s")


@pytest.mark.parametrize(
    "probe, order",
    [
        ("xebec", "tack ship"),
        ("xebec", "wear ship"),
        ("tartane", "tack ship"),
        ("polacre", "tack ship"),
        ("polacre", "box haul"),
        ("polacre", "fill away"),
    ],
)
def test_a_belayed_going_about_is_never_sooner_on_the_new_hand_than_the_plain_one(
    xebec, polacre, tartane, probe, order
):
    """Nudge 48, item 1, the times pinned: a manoeuvre belayed as its change begins has its yards
    drawing on the new hand no sooner than the plain one, the yards begun finished in their time
    and at no lighter a rate than the manoeuvre's own (measured, seed 7: the xebec's tack 248 s
    beside 248; before, 44 s). Each probe settled as the rest; the fill away from hove to with a
    lateen on her weather side."""
    settled = {"xebec": xebec, "polacre": polacre, "tartane": tartane}[probe]
    ids = TIMED[probe]
    times = []
    for belay in (False, True):
        world = _from(settled)
        these = ids
        if order == "fill away":
            _lain_to(world)
            world.ship.sails["fore.lateen"].lug_side = "starboard"
            these = ("fore.lateen",)
        times.append(_drawing_on_the_new_hand(world, order, these, belay))
    plain, belayed = times
    assert belayed >= plain, (plain, belayed)


def test_the_work_handed_on_is_no_sooner_where_its_own_hands_would_work_lighter(
    tartane, monkeypatch
):
    """Nudge 48, item 1, the rate pinned: the work a belay hands on is worked at no lighter a rate
    than the manoeuvre's own at the belay, so that a lighter factor of its own (made so here, the
    shift by itself's hands at half the tack's) never makes the yards draw sooner than the plain
    tack has them."""
    from freesail.evolutions.runner import Runner

    crew_factor = Runner._crew_factor

    def lighter(self, inst, aloft):
        factor = crew_factor(self, inst, aloft)
        return factor * 0.5 if inst.evo.id == "change_lateen" else factor

    monkeypatch.setattr(Runner, "_crew_factor", lighter)
    ids = TIMED["tartane"]
    plain = _drawing_on_the_new_hand(_from(tartane), "tack ship", ids, False)
    belayed = _drawing_on_the_new_hand(_from(tartane), "tack ship", ids, True)
    assert belayed >= plain, (plain, belayed)


def test_a_save_taken_while_the_work_handed_on_is_in_hand_loads_and_sails_on_the_same(xebec):
    """Nudge 48, item 1: the work a belay hands on is a `change_lateen` with plain fields, so a
    save taken while it is in hand loads (a save while the manoeuvre's change is in hand is refused,
    as the second pass had it), and sails on as the world it was taken from."""
    world = _from(xebec)
    _in_their_gear(world, "tack ship", XEBEC_LATEENS)
    world.submit("belay that")
    world.run(20)
    again = _from(replay.checkpoint_bytes(world))
    (work,) = _in_hand(again)
    assert sorted(work.script.handed) == sorted(XEBEC_LATEENS)
    world.run(300)
    again.run(300)
    assert _sides(world) == _sides(again)
    assert [world.ship.sails[i].state for i in XEBEC_LATEENS] == [
        again.ship.sails[i].state for i in XEBEC_LATEENS
    ]


def test_the_work_handed_on_is_a_shift_by_itself_and_is_belayed_as_one(xebec):
    """Nudge 48, item 1: the work a belay hands on is a shift by itself, and belayed in its turn
    it is left in its gear and said (the second pass's unsure 2, allowed as built)."""
    world = _from(xebec)
    _in_their_gear(world, "tack ship", XEBEC_LATEENS)
    world.submit("belay that")
    assert _in_hand(world)
    reply = world.submit("belay that")
    assert reply.kind == "work.belayed"
    assert reply.text.endswith(
        "the mainsail and the foresail and the mizen in their gear, their yards not yet shifted "
        "round their masts."
    ), reply.text
    assert not _in_hand(world)


def test_a_going_about_belayed_while_the_settee_is_lowered_says_it_is_on_deck(tmp_path):
    """Nudge 46, item 2's question of the settee: on the trunk, a tack belayed while the settee
    lies lowered on deck said "the helm and the yards left as they stand at steady" and nothing
    of it (the bilander's the same: docs/dev/TuningNotes.md, "Package 90, A1a and A1b's second
    pass"). The one cause mended: the belay names it, in the fill away's words, and leaves it
    lowered on deck, as before."""
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=15.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
    )
    world = make_world(7, write_ship(brig_with_settee_doc(), tmp_path, "settee"), scenario)
    world.submit("set plain sail")
    world.submit("brace sharp up on the starboard tack")
    for i in range(2400):
        if i % 120 == 0 and i > 300:
            world.submit("trim sails")
        world.tick()
    settee = next(sl for sl in world.ship.sails.values() if sl.settee)
    assert world.submit("tack ship").kind == "order.accepted"
    for _ in range(1500):
        world.tick()
        if settee.yard_lowered:
            break
    world.run(5)
    assert settee.yard_lowered and settee.state is SailState.IN_THE_GEAR
    reply = world.submit("belay that")
    assert reply.text.endswith("; the mainsail lowered on deck, not yet dipped."), reply.text
    assert settee.yard_lowered and settee.state is SailState.IN_THE_GEAR


def test_a_rig_of_lateens_with_a_head_sail_or_a_yard_not_set_is_told_what_is_not_set(
    xebec, tartane
):
    """Nudge 46, item 3: what she carries, the yards and the head sails alike (the lead's nudge
    43). With a head sail or a braced yard aboard and none set she is told what is not set, in the
    trunk's words; the lateens' words only where she carries neither. Pinned both ways on the
    probes: the xebec with her jibs furled, and with them blown out; the tartane with her jibs
    blown out and her topsail furled (a yard aboard, not set), and with its yard sent down. With
    the yards' check read of what is set, or dropped, the tartane's first case fails; with the
    head sails' read of what is set, the xebec's."""
    told = "No head sail is set to haul to windward, nor a topsail to lay aback."
    for probe, head, yard, said in (
        (xebec, SailState.FURLED, None, told),
        (xebec, SailState.BLOWN_OUT, None, scripts.LATEENS_WILL_NOT_LIE_TO),
        (tartane, SailState.BLOWN_OUT, "furled", told),
        (tartane, SailState.BLOWN_OUT, "sent down", scripts.LATEENS_WILL_NOT_LIE_TO),
    ):
        world = _from(probe)
        ship = world.ship
        for sail in ship.sails.values():
            if sail.cls == "jibheaded":
                sail.state = head
        if yard is not None:
            topsail = ship.sails["topsail"]
            topsail.state = SailState.FURLED
            if yard == "sent down":
                ship.yard_of(topsail).sent_down = True
        reply = world.submit("heave to")
        assert reply.kind == "order.rejected" and reply.text.endswith(said), (head, yard, reply)


@pytest.mark.parametrize("path", NO_WHOLE_LATEEN)
def test_leave_is_no_order_of_a_ship_with_no_whole_lateen_and_answers_as_before(path):
    """Nudge 46, item 4: `leave` is an order only in the practice's forms, and only on a hull with
    a whole lateen. On every committed ship "leave port", "leave the ship" and a bare "leave" are
    answered as at the trunk; before, "There is no such part as the  in this ship." (an empty
    name), "... as the ship in this ship." and "Leave what?"."""
    world = make_world(7, path, Scenario())
    for order in ("leave port", "leave the ship", "leave", "leave the lateens in stays"):
        reply = world.submit(order)
        assert reply.kind == "order.rejected"
        assert reply.text.endswith(f"'{order}' {NOT_HERS}"), reply.text
        assert "the  " not in reply.text
    # nor is it hinted: at 0d5d2c56 "leav port" was answered "did you mean 'leave'?"
    for order in ("leav port", "leaves"):
        assert world.submit(order).text.endswith(f"'{order}' {NOT_HERS}")
    reply = world.submit("leeve the mizen")
    assert "understands; did you mean 'reeve'? An order" in reply.text, reply.text


def test_leave_on_a_hull_with_a_whole_lateen_is_the_practices_alone(xebec):
    """Nudge 46, item 4, on the xebec probe: the practice's forms are hers, each answered in its
    own words; any other form of `leave` is answered as at the trunk, and none with an empty
    name."""
    world = _from(xebec)
    for order in ("leave port", "leave the ship", "leave", "leave the jib", "leave her"):
        reply = world.submit(order)
        assert reply.text.endswith(f"'{order}' {NOT_HERS}"), reply.text
    for order, said in (
        ("leave the lateens", "Leave the lateens when?"),
        ("leave the mizen in stays", "The practice is the lateens' together, not the mizen's"),
        ("leave the jib in stays", "The practice is the lateens' together, not the jib's"),
    ):
        reply = world.submit(order)
        assert reply.kind == "order.rejected" and said in reply.text, reply.text
        assert "the  " not in reply.text
    reply = world.submit("leave the lateens in stays")
    assert reply.kind == "ship.lateen_practice", reply.text


def test_the_standing_orders_contraries_move_on_no_ship_with_no_whole_lateen():
    """Nudge 46, item 5: the sail room's mark ("for" said after a canvas verb) tells a shift round
    the mast from a shift for a new sail, and only of a whole lateen. On the cutter, old beside
    new: "shift the jib" beside "shift the jib for a new one" (and "bend the jib" beside "bend the
    jib for a new one") is a repetition, as at the trunk; at 0d5d2c56 the mark had entered the
    manner and each was a contrary on the jib."""
    ship = make_world(7, "data/ships/cutter.yaml", Scenario()).ship
    for verb in ("shift", "bend"):
        for words in ("for a new one", "for a spare"):
            assert contrary(ship, f"{verb} the jib", f"{verb} the jib {words}") == ""
    assert contrary(ship, "shift the jib", "shift the jib for the heavy one") == "the jib"


def test_a_whole_lateens_shift_and_its_shift_for_a_new_one_stay_contrary(xebec):
    """Nudge 46, item 5, the other way: on the xebec probe "shift the mainsail" (round its mast)
    and "shift the mainsail for a new one" (the sail room's) are two works on one sail; the jib's
    two shifts are one, as on every ship."""
    ship = _from(xebec).ship
    assert contrary(ship, "shift the mainsail", "shift the mainsail for a new one") != ""
    assert contrary(ship, "shift the jib", "shift the jib for a new one") == ""


@pytest.mark.parametrize("path", NO_WHOLE_LATEEN)
def test_the_practices_row_is_in_no_sample_of_a_ship_with_no_whole_lateen(path):
    """Nudge 46, item 6: "no whole lateen aboard" was in every station's sample on all eighteen
    ships. The row is left out of the sample where she carries no whole lateen
    (`readings.idle_lateen_rows`, read by `action_readings.idle_rows`, the sample's own road); the
    readings tool keeps it on every ship, as every reading is named in the primer."""
    from freesail.agents import tools
    from freesail.agents.harness import Harness

    world = make_world(7, path, Scenario())
    assert "lateen_practice" not in Harness._sample_readings(world)
    assert tools.readings_words(world)["lateen_practice"] == "no whole lateen aboard"


def test_the_practices_row_is_in_the_sample_of_a_hull_with_a_whole_lateen(xebec):
    """Nudge 46, item 6, the other way: on the xebec probe the row rides in the sample."""
    from freesail.agents.harness import Harness

    world = _from(xebec)
    assert Harness._sample_readings(world)["lateen_practice"] == (
        "the lateens shifted in stays and in wearing"
    )


def test_a_tack_ended_before_she_paid_off_says_her_sternway_and_not_full_and_by(tartane):
    """Nudge 46, item 7: the bare tartane probe (her topsail and head sails furled at once, plain
    sail settled) tacked: the end, before she has paid off, says she is through the wind and how
    she lies, her sternway named. Measured, seed 7: "Tacked; through the wind on the larboard
    tack, heading NE by N (38°), but she has not paid off: she lies 38° off the wind with a knot
    of sternway." Before: "Tacked; full and by ... with no way of way.", going astern at more
    than a knot."""
    world = _from(tartane)
    for sail in world.ship.sails.values():
        if sail.cls != "lateen":
            sail.state = SailState.FURLED
    n0 = len(world.log.all())
    world.submit("tack ship")
    world.run(900)
    (tacked,) = [e.text for e in _after(world, n0) if e.kind == "ship.tacked"]
    assert tacked.startswith("Tacked; through the wind on the larboard tack, heading "), tacked
    assert "but she has not paid off: she lies " in tacked and "full and by" not in tacked
    assert tacked.endswith(" of sternway.") and "of way of way" not in tacked


def test_the_clause_names_a_lateen_not_set_and_the_lateens_are_all_she_carries(xebec):
    """Nudge 46, item 7: `tack ship and leave the mizen` with the mizen taken in says so, where
    the clause was dropped without a word; and the two shifted are named, "the lateens" being all
    she carries."""
    world = _from(xebec)
    world.submit("take in the mizen")
    world.run(400)
    assert world.ship.sails["mizzen.lateen"].state is SailState.IN_THE_GEAR
    n0 = len(world.log.all())
    assert world.submit("tack ship and leave the mizen").kind == "order.accepted"
    world.run(60)
    (alee,) = [e.text for e in _after(world, n0) if e.kind == "helm.order"][:1]
    assert alee.endswith(
        "; the foresail and the mainsail to be shifted in stays; the mizen is not set and is let "
        "be."
    ), alee


def test_a_whole_lateen_on_the_bad_hand_draws_two_thirds_of_its_cloth(xebec):
    """Nudge 46, item 8, the two-thirds pinned at the door it is met at: tacked with the lateens
    left, each lies on its mast to windward and draws with two-thirds of its cloth
    (`LUG_AGAINST_MAST_AREA`), against what the same sail draws with its yard to leeward."""
    world = _from(xebec)
    world.submit("tack ship and leave the lateens")
    world.run(600)
    ship = world.ship
    assert ship.dyn.tack == "larboard"
    for sid in XEBEC_LATEENS:
        sail = ship.sails[sid]
        lies = 1.0  # her lee is the starboard side on the larboard tack
        assert sail.lug_side == "larboard" and against_the_mast(sail, lies)
        compute_sail_forces(ship, world.wind)
        against = sail.area_effective_m2
        sail.lug_side = "starboard"
        try:
            compute_sail_forces(ship, world.wind)
            clear = sail.area_effective_m2
        finally:
            sail.lug_side = "larboard"
        assert clear > 0.0
        # the figure itself, two-thirds, and not the constant (nudge 48, item 6: made 0.9, the
        # constant's own pin passed)
        assert against == pytest.approx(2.0 / 3.0 * clear, rel=0.02), sid


def test_the_least_party_of_four_is_met_at_the_tartanes_mizen(tartane, monkeypatch):
    """Nudge 46, item 8, the least party pinned: the tartane's mizen yard is 7 m, so its party by
    the yard is three (2½ m a hand) and the least party, four, stands. Shifted by itself with two
    hands to give, it takes four over two of its 7 m at 14.6 s a metre: 204 s, by the weather."""
    world = _from(tartane)
    ship = world.ship
    mizen = ship.sails["mizzen.lateen"]
    assert scripts.lateen_yard_m(ship, mizen) == pytest.approx(7.0)
    assert scripts.lateen_party(ship, mizen) == scripts.LATEEN_LEAST_PARTY == 4
    monkeypatch.setattr(scripts, "hands_to_give", lambda _ship: 2)
    world.submit("tack ship and leave the lateens")
    world.run(400)
    assert world.submit("shift the mizen").kind == "order.accepted"
    (inst,) = [i for i in ship.extra["evolutions"].instances if i.evo.id == "change_lateen"]
    assert inst.script.left_s == pytest.approx(7.0 * scripts.LATEEN_SHIFT_ALONE_S_PER_M * 4 / 2)


# ---------------------------------------------------------------------------
# The third pass (the lead's nudge 48)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("how", ["carried away", "shot away"])
def test_a_mast_gone_while_the_yard_is_shifted_is_named_as_it_went(xebec, how):
    """Nudge 48, item 5: the mast carried away (by the strain's own road, which wrecks its yard
    with it) is said as the mast, and "shot away" where a shot did it; before, "the main lateen
    yard was carried away" whatever went. The yard alone, as the yard."""
    from freesail.physics import strain as ST

    for spar_id, said in (("main.mast", "the main mast"), ("main.lateen_yard", None)):
        world = _from(xebec)
        ship = world.ship
        world.submit("tack ship and leave the lateens")
        world.run(300)
        n0 = len(world.log.all())
        assert world.submit("shift the mainsail").kind == "order.accepted"
        world.run(60)
        ST._wreck_spar(ship, ST.strain_state(ship), ship.spars[spar_id], 0.0, how=how)
        world.run(60)
        name = said or "the main lateen yard"
        fails = [e.text for e in _after(world, n0) if e.kind == "evolution.failed"]
        assert fails == [
            f"Could not shift the mainsail: {name} was {how} while it was being shifted."
        ]


PLACES_BELOW = ("cabin", "gunroom", "hold", "masthead", "shore", "boat")


def _senses_at(world, place: str):
    from freesail.world import knowledge as K

    spot = ("ashore", "", "") if place == "shore" else ("aboard", world.ship.name, place)
    return K.Senses(K.senses_of_place(place), spot, "" if place == "shore" else place)


def _both_doors(world, senses, monkeypatch) -> tuple[str | None, str]:
    """The line of the rows not to be had, at the stations' door and the player's."""
    from freesail.agents.harness import Harness
    from freesail.api import queries
    from freesail.world import knowledge as K

    monkeypatch.setattr(K, "players_senses", lambda _world: senses)
    return Harness._readings_elsewhere(world, senses), queries.knowledge_block(world)["words"]


@pytest.mark.parametrize("path", NO_WHOLE_LATEEN)
def test_the_rows_not_to_be_had_are_counted_as_at_the_trunk_on_a_ship_with_no_lateen(
    path, monkeypatch
):
    """Nudge 48, item 3: "Not to be had ...: ... and 18 more" had become "19 more" on every ship,
    the practice's row counted though it is no row of hers. At both doors, the stations' and the
    player's, the line is the one drawn from the rows less hers (`knowledge.rows_elsewhere` given
    the world): the trunk's to the byte, measured old beside new on the eighteen (the session's
    scratch, `n46/r3.py`)."""
    from freesail.world import knowledge as K

    world = make_world(7, path, Scenario())
    for place in PLACES_BELOW:
        senses = _senses_at(world, place)
        rows = [r for r in K.rows_elsewhere(senses) if r.id != "lateen_practice"]
        want = K.elsewhere_words(rows, senses)
        assert K.rows_elsewhere(senses, world) == rows
        station, player = _both_doors(world, senses, monkeypatch)
        assert station == want and player == (want or ""), (place, station)


def test_the_rows_not_to_be_had_still_count_the_practice_where_she_carries_a_lateen(
    xebec, monkeypatch
):
    """Nudge 48, item 3, the other way: on the xebec probe the practice's row is hers, and is
    counted at both doors where it is not to be had (in the cabin, on deck's rows)."""
    from freesail.world import knowledge as K

    world = _from(xebec)
    senses = _senses_at(world, "cabin")
    rows = K.rows_elsewhere(senses, world)
    assert "lateen_practice" in {r.id for r in rows}
    station, player = _both_doors(world, senses, monkeypatch)
    assert station == player == K.elsewhere_words(rows, senses)


@pytest.mark.parametrize(
    "order, said",
    [
        (
            "leave in stays",
            "Leave what in stays? Her practice is said of the lateens together: "
            "'leave the lateens in stays'.",
        ),
        (
            "leave port in stays",
            "Leave what in stays? Her practice is said of the lateens "
            "together: 'leave the lateens in stays'.",
        ),
        (
            "shift in wearing",
            "Shift what in wearing? Her practice is said of the lateens "
            "together: 'shift the lateens in wearing'.",
        ),
    ],
)
def test_an_occasion_with_no_sail_named_is_asked_of_in_the_practices_words(xebec, order, said):
    """Nudge 48, item 4: on a hull with a whole lateen, an occasion said with no sail of hers
    before it is asked of, and nothing is named that is not there; before, "There is no such
    part as the in stays in this ship; did you mean the main staysail ..."."""
    reply = _from(xebec).submit(order)
    assert reply.kind == "order.rejected" and reply.text.endswith(said), reply.text
    assert "no such part" not in reply.text


@pytest.mark.parametrize(
    "order, clause, said",
    [
        ("tack ship and leave the mizen", "Ready about.", "; the mizen is not set and is let be."),
        (
            "tack ship and leave the lateens",
            "Ready about.",
            "; the lateens are not set and are let be.",
        ),
        (
            "wear ship and leave the mizen",
            "Stand by to wear ship.",
            "; the mizen is not set and is let be.",
        ),
    ],
)
def test_the_clause_is_said_with_every_lateen_taken_in(xebec, order, clause, said):
    """Nudge 48, item 5: with every whole lateen taken in, the clause's lateens are said, not set
    and let be; before, nothing was said of the clause."""
    world = _from(xebec)
    for sid in XEBEC_LATEENS:
        world.ship.sails[sid].state = SailState.FURLED
    n0 = len(world.log.all())
    assert world.submit(order).kind == "order.accepted"
    world.run(5)
    (first,) = [e.text for e in _after(world, n0) if e.kind == "helm.order"][:1]
    assert first.startswith(clause) and first.endswith(said), first


def _tacked(world, n0: int) -> str:
    (line,) = [e.text for e in _after(world, n0) if e.kind == "ship.tacked"]
    return line


def test_the_tacks_end_says_she_has_not_paid_off_on_any_hull_with_a_lateen(polacre):
    """Nudge 48, item 5: the end's line says what she is on any hull that carries a whole lateen.
    The polacre probe with her jibs furled ended "Tacked; braced up on the larboard tack, heading
    NE (40°)." forty-odd degrees off with sternway; now, measured, seed 7: "..., heading NE (46°),
    but she has not paid off: she lies 46° off the wind with a knot of sternway." Her fore lateen,
    eased and drawn with the head sheets, is named for them, and no jib is drawn that is furled."""
    world = _from(polacre)
    for sail in world.ship.sails.values():
        if sail.cls == "jibheaded":
            sail.state = SailState.FURLED
    n0 = len(world.log.all())
    world.submit("tack ship")
    world.run(900)
    tacked = _tacked(world, n0)
    assert tacked.startswith("Tacked; braced up on the larboard tack, heading ")
    assert ", but she has not paid off: she lies " in tacked and tacked.endswith(" of sternway.")
    texts = [e.text for e in _after(world, n0)]
    assert not [x for x in texts if "Draw jib" in x or "head sheets" in x], texts
    assert any("; ease off the foresail sheet;" in x for x in texts)
    assert any("Draw the foresail; trim aft its sheet." in x for x in texts)


def test_the_tacks_end_says_she_has_fallen_off_past_full_and_by(xebec):
    """Nudge 48, item 5: the xebec probe with her mizen furled ended "Tacked; full and by on the
    larboard tack, heading E (95°)." ninety-five degrees off; now, measured, seed 7: "Tacked;
    through the wind on the larboard tack, heading E (95°), but she has fallen off: she lies 95°
    off the wind with three knots of way."."""
    world = _from(xebec)
    world.ship.sails["mizzen.lateen"].state = SailState.FURLED
    n0 = len(world.log.all())
    world.submit("tack ship")
    world.run(900)
    tacked = _tacked(world, n0)
    assert tacked.startswith("Tacked; through the wind on the larboard tack, heading "), tacked
    assert ", but she has fallen off: she lies " in tacked and "full and by" not in tacked


def test_under_half_a_knot_either_way_she_has_no_way_on_her(xebec):
    """Nudge 48, item 6, pinned: the end's words with under half a knot of way or sternway say "no
    way on her" (turned back to "no way of way", every file passed before)."""
    world = _from(xebec)
    world.submit("tack ship")
    (inst,) = [i for i in world.ship.extra["evolutions"].instances if i.evo.id == "tack"]
    for u_kn, said in (
        (0.3, "with no way on her"),
        (-0.4, "with no way on her"),
        (1.2, "with a knot of way"),
        (-1.4, "with a knot of sternway"),
    ):
        world.ship.dyn.u = units.knots_to_ms(u_kn)
        words = inst.script._not_paid_off_words(world.wind)
        assert words.endswith(said) and "of way of way" not in words, (u_kn, words)


def test_the_luggers_lugs_at_a_belay_are_named_and_left_as_they_were():
    """Nudge 48, ruled on the second pass's unsure 4: the lugger's dipping lugs lowered when her
    tack or wear is belayed are named, words alone, and left in their gear as before (a third move
    on a committed ship, declared: "Belayed tacking ship; the helm and the yards left as they
    stand at helm down." before)."""
    settled = _settle("data/ships/lugger.yaml", seconds=2400)
    for order, doing in (("tack ship", "tacking ship"), ("wear ship", "wearing ship")):
        world = _from(settled)
        ship = world.ship
        lugs = [i for i, sl in ship.sails.items() if sl.cls == "lug" and sl.dipping]
        assert world.submit(order).kind == "order.accepted"
        for _ in range(1500):
            world.tick()
            if any(ship.sails[i].state is SailState.IN_THE_GEAR for i in lugs):
                break
        world.run(3)
        reply = world.submit("belay that")
        assert reply.text.startswith(f"Belayed {doing}; the helm and the yards left as they stand")
        assert reply.text.endswith("; the foresail and the mainsail lowered, not yet dipped."), (
            reply
        )
        world.run(120)
        assert all(ship.sails[i].state is SailState.IN_THE_GEAR for i in lugs)


# ---------------------------------------------------------------------------
# The five that ride A1c's hash (the lead's nudge 49)
# ---------------------------------------------------------------------------


def _belayed_mid_change(world, order: str = "tack ship", ids=XEBEC_LATEENS, then: str = ""):
    """The order run until each of `ids` is in its gear, `then` given (an order to wait its
    turn), and the manoeuvre belayed by its name; the manoeuvre's instance, as it was at the
    belay, and the work handed on."""
    runner = world.ship.extra["evolutions"]
    _in_their_gear(world, order, ids)
    (inst,) = [i for i in runner.instances if i.script is not None and hasattr(i.script, "phase")]
    if then:
        assert world.submit(then).kind in ("order.accepted", "evolution.started")
    doing = runner.doing(inst)
    reply = world.submit(f"belay {doing}")
    assert reply.kind == "work.belayed" and reply.text.startswith(f"Belayed {doing};"), reply.text
    (work,) = [i for i in _in_hand(world) if i.params.get(scripts.HANDED_ON)]
    return inst, work


@pytest.mark.parametrize(
    "then, said",
    [
        ("take in the mainsail", ["Took in the mainsail; brailed up to its yard."]),
        (
            "take in all sail",
            [
                "Took in the mainsail; brailed up to its yard.",
                "Took in the foresail; brailed up to its yard.",
                "Took in the mizen; brailed up to its yard.",
            ],
        ),
        ("shift the mainsail", ["The mainsail lies to leeward of its mast already."]),
    ],
)
def test_an_order_waiting_behind_a_belayed_manoeuvre_waits_behind_the_work_handed_on(
    xebec, then, said
):
    """Nudge 49, item 1: the work a belay hands on keeps the manoeuvre's place in the order of
    work, so that what waited behind the manoeuvre waits behind it, and is done after it as after
    a plain tack. Before, the work handed on took a new and later number: "take in the mainsail"
    began at once against a yard in its gear ("The mainsail is in the gear; there is nothing to
    take in."), was dropped, and the work handed on set all three lateens; "shift the mainsail"
    failed ("... only a lateen that is set is shifted round its mast")."""
    world = _from(xebec)
    ship = world.ship
    n0 = len(world.log.all())
    inst, work = _belayed_mid_change(world, then=then)
    assert work.order == inst.order and work.given == inst.given
    runner = ship.extra["evolutions"]
    waiting = [i for i in runner.instances if i is not work]
    assert waiting and all(i.waiting and i.order > work.order for i in waiting), waiting
    for _ in range(900):
        world.tick()
        if not runner.instances:
            break
    texts = [e.text for e in _after(world, n0)]
    assert not [x for x in texts if "there is nothing to take in" in x or "is in the gear;" in x]
    assert not [x for x in texts if x.startswith("Could not")], texts
    last = max(i for i, x in enumerate(texts) if x.startswith("Shifted the "))
    for line in said:
        assert line in texts[last + 1 :], (line, texts)
    if then.startswith("take in"):
        taken = ("main.lateen",) if then == "take in the mainsail" else XEBEC_LATEENS
        assert all(ship.sails[i].state is SailState.IN_THE_GEAR for i in taken)


@pytest.mark.parametrize(
    "probe, furl, order, starts, says",
    [
        # her jibs furled, NE too near the wind: before, "..., heading NE (46°), full and by."
        (
            "polacre",
            "jibheaded",
            "steer north-east",
            "Tacked; braced up on the larboard tack, heading ",
            ", but she has not paid off: she lies ",
        ),
        # ENE steered as she lies: before, "..., the course ordered." nineteen degrees short
        (
            "polacre",
            "jibheaded",
            "steer east-north-east",
            "Tacked; braced up on the larboard tack, heading ",
            ", but she has not paid off: she lies ",
        ),
        # E paid off to: before, "Tacked; braced up for the course ordered ..., heading NE (49°)."
        (
            "polacre",
            "jibheaded",
            "steer east",
            "Tacked; braced up for the course ordered on the larboard tack, heading ",
            ", but she has not paid off to it: she lies ",
        ),
        # her mizen furled: before, "..., heading E (94°), full and by."
        (
            "xebec",
            "mizzen.lateen",
            "steer north-east",
            "Tacked; trimmed on the larboard tack, heading ",
            ", but she has fallen off: she lies ",
        ),
        (
            "xebec",
            "mizzen.lateen",
            "steer east-north-east",
            "Tacked; trimmed on the larboard tack, heading ",
            ", but she has fallen off: she lies ",
        ),
    ],
)
def test_the_tacks_end_where_a_course_was_given_says_how_she_lies(
    xebec, polacre, probe, furl, order, starts, says
):
    """Nudge 49, item 2: `steer` across the wind puts her about, and the end's line is held to her
    state as the plain order's is, on any hull that carries a whole lateen: "full and by" read
    against her close-hauled angle, "the course ordered" against the course, and "trimmed for the
    course ordered" against the course she paid off to. Measured, seed 7 (the session's scratch,
    `n49/r2.py`): the polacre with her jibs furled lay 49° off the wind with no way, or with a knot
    of sternway; the xebec with her mizen furled 94° off with three knots of way."""
    world = _from({"xebec": xebec, "polacre": polacre}[probe])
    for sail in world.ship.sails.values():
        if furl in (sail.cls, sail.id):
            sail.state = SailState.FURLED
    n0 = len(world.log.all())
    assert world.submit(order).kind == "helm.order"
    world.run(900)
    tacked = _tacked(world, n0)
    assert tacked.startswith(starts) and says in tacked, tacked
    assert "full and by" not in tacked and "the course ordered." not in tacked, tacked
    assert ", the course ordered" not in tacked, tacked


def test_the_tacks_end_on_the_course_ordered_is_said_as_before(xebec):
    """Nudge 49, item 2, the other way: where she lies on the course she paid off to, the line is
    as it was ("Tacked; trimmed for the course ordered on the larboard tack, heading E (93°).")."""
    world = _from(xebec)
    world.ship.sails["mizzen.lateen"].state = SailState.FURLED
    n0 = len(world.log.all())
    assert world.submit("steer east").kind == "helm.order"
    world.run(900)
    tacked = _tacked(world, n0)
    on = "Tacked; trimmed for the course ordered on the larboard tack, heading E"
    assert tacked.startswith(on), tacked
    assert "but she" not in tacked, tacked


def _main_last(world) -> None:
    """The work handed on finishes the yards shortest first (the mizen, the foresail, then the
    mainsail): each is to be read as left when it is."""
    ship = world.ship
    longest = max(XEBEC_LATEENS, key=lambda i: scripts.lateen_yard_m(ship, ship.sails[i]))
    assert longest == "main.lateen"


@pytest.mark.parametrize("what", ["blown out", "jeers", "sheet", "tack", "yard"])
def test_a_casualty_in_the_work_handed_on_ends_it_in_true_words(xebec, what):
    """Nudge 49, item 3: what befalls a yard while the work a belay handed on is in hand is said
    and the yard let be as it left it, on its old side; the yards still to come are finished. The
    mainsail is the last to be done, so its casualty ends the work in the file's words (`on_fail`);
    one that befalls the mizen, the first, is said of it, and the work goes on to the others.
    Before, no test held either: the casualty ignored in the work's tick, every test passed."""
    world = _from(xebec)
    ship = world.ship
    _main_last(world)
    _belayed_mid_change(world)
    main = ship.sails["main.lateen"]
    side = main.lug_side
    n0 = len(world.log.all())
    befall, said, state = CASUALTIES[what]
    befall(ship, main)
    world.run(400)
    lines = [(e.kind, e.text) for e in _after(world, n0)]
    assert ("evolution.failed", f"Could not shift the mainsail: {said}.") in lines, lines
    assert ("sail.dipped", "Shifted the foresail; it stands to leeward of the mast.") in lines
    assert ("sail.dipped", "Shifted the mizen; it stands to leeward of the mast.") in lines
    assert not [x for k, x in lines if x.startswith("Shifted the mainsail")]
    assert main.state is state and main.lug_side == side
    assert not _in_hand(world)


def test_a_casualty_to_a_yard_not_the_last_is_said_and_the_rest_are_finished(xebec):
    """Nudge 49, item 3: the mizen blown out while the work a belay handed on is in hand is said
    of it and let be; the foresail and the mainsail are finished and the work ends with them."""
    world = _from(xebec)
    ship = world.ship
    _belayed_mid_change(world)
    mizen = ship.sails["mizzen.lateen"]
    side = mizen.lug_side
    n0 = len(world.log.all())
    mizen.state = SailState.BLOWN_OUT
    world.run(400)
    lines = [(e.kind, e.text) for e in _after(world, n0)]
    said = "Could not shift the mizen: it blew out of the bolt-ropes while it was being shifted."
    assert ("evolution.failed", said) in lines, lines
    for name in ("foresail", "mainsail"):
        assert ("sail.dipped", f"Shifted the {name}; it stands to leeward of the mast.") in lines
    assert mizen.state is SailState.BLOWN_OUT and mizen.lug_side == side
    assert not _in_hand(world)


@pytest.mark.parametrize(
    "then, lies",
    [
        ("steer west-north-west", "it lies on the mast, to windward"),
        ("", "it stands to leeward of the mast"),
    ],
)
def test_a_wear_belayed_with_the_wind_aft_finishes_its_yards_and_says_where_they_lie(
    xebec, then, lies
):
    """Nudge 49, item 3 and its ruling: a wear belayed with the wind aft has its yards finished to
    the side they were going. Brought back to her old tack, that is the weather side, and each is
    said so ("it lies on the mast, to windward."): allowed as built, the hands finishing the yard
    they have half round and the player reading where it lies. Left to go on, each stands to
    leeward. Before, no test held the windward words: made always "to leeward", every test
    passed."""
    world = _from(xebec)
    _, work = _belayed_mid_change(world, "wear ship")
    side = work.script.side
    if then:
        assert world.submit(then).kind == "helm.order"
    n0 = len(world.log.all())
    world.run(600)
    shifted = sorted(e.text for e in _after(world, n0) if e.kind == "sail.dipped")
    assert shifted == sorted(
        f"Shifted the {n}; {lies}." for n in ("mainsail", "foresail", "mizen")
    ), shifted
    assert _sides(world) == dict.fromkeys(XEBEC_LATEENS, side)


def _hands(inst) -> list[str]:
    return sorted(s.id for s in inst.assignment.hands)


@pytest.mark.parametrize("order", ["tack ship", "fill away"])
def test_the_work_handed_on_takes_the_manoeuvres_hands_and_is_named_of_its_yards(
    xebec, polacre, order
):
    """Nudge 49, items 4 and 3: the work a belay hands on takes the hands the manoeuvre had, its
    request and its call, and begins at once in hand: it never waits for hands nor its turn, so
    no precondition of its beginning is read (the branch that skipped them for work handed on
    made to wait is taken out, nothing reaching it). All hands up for the tack stay up for it and
    are piped down as its last yard is set; the watch that was shifting the fill away's yard
    finishes it, and no call is made. It is named of every yard it shifts. Before, a fill-away
    belayed called "All hands! (to shift the foresail)" for work the watch was doing, and "the
    watch is shifting the mainsail" was said of three yards."""
    world = _from(xebec if order == "tack ship" else polacre)
    ship = world.ship
    ids = XEBEC_LATEENS
    if order == "fill away":
        _lain_to(world)
        ship.sails["fore.lateen"].lug_side = "starboard"  # her weather side
        ids = ("fore.lateen",)
    runner = ship.extra["evolutions"]
    _in_their_gear(world, order, ids)
    evolution = {"tack ship": "tack", "fill away": "fill_away"}[order]
    (inst,) = [i for i in runner.instances if i.evo.id == evolution]
    had, all_hands = _hands(inst), inst.all_hands
    n0 = len(world.log.all())
    assert world.submit("belay that").kind == "work.belayed"
    (work,) = _in_hand(world)
    assert not work.waiting and work.order == inst.order
    assert _hands(work) == had and work.all_hands is all_hands and work.want is inst.want
    crew = ship.extra["crew"]
    assert sorted(s.id for s in crew.sailors if s.at == work.inst_id) == had
    names = "the mainsail and the foresail and the mizen" if len(ids) == 3 else "the foresail"
    assert runner.doing(work) == f"shifting {names}"
    if order == "tack ship":
        reply = world.submit("take in the jib")
        assert reply.kind == "order.accepted"
        world.run(2)
        waits = [e.text for e in _after(world, n0) if e.kind == "evolution.waiting"]
        said = f"Not hands enough on deck to take in the jib; the watch is shifting {names}."
        assert waits == [said], waits
    for _ in range(600):
        world.tick()
        if not _in_hand(world):
            break
    lines = [(e.tick, e.kind, e.text) for e in _after(world, n0)]
    assert not [x for _, k, x in lines if x.startswith("All hands!")], lines
    piped = [t for t, k, _ in lines if k == "crew.piped_down"]
    last = max(t for t, k, _ in lines if k == "sail.dipped")
    assert piped == ([last] if all_hands else []), lines


def test_no_post_is_counted_for_a_manoeuvre_so_none_with_a_change_is_held(polacre, monkeypatch):
    """Nudge 49, item 5, shown not reached and pinned: `Runner._try_resume` fails held work whose
    world moved without handing on its yards, which would leave a manoeuvre's lateens in their
    gear with no work. It is not reached by a manoeuvre with a change in hand: work is held only
    by a manoeuvre's belay of the step-list work in hand (scripted work is not held) and by a post
    leaving work they hold (`_post_off`), and no post is counted a hand of a manoeuvre, nor of any
    work while one is in hand (`_working_posts`); and a save is refused while a manoeuvre's change
    is in hand (`test_the_change_is_built_only_when_a_lateen_is_to_be_shifted`), so none comes back
    held. Here the polacre's master heads the watch on deck, and the watch is counted too few:
    the master is counted for a numbered work alone, not for the fill away nor while it is in
    hand; gone below mid-change, the fill away goes on, never held, and its yard is shifted."""
    from freesail.evolutions import registry
    from freesail.evolutions.runner import Instance, Runner

    world = _from(polacre)
    ship = world.ship
    crew = ship.extra["crew"]
    runner = ship.extra["evolutions"]
    (master,) = [s for s in crew.sailors if s.post == "master"]
    crew.post_watches = {"master": "starboard"}
    monkeypatch.setattr(Runner, "_watch_whole", lambda self, crew, watch: 1)
    _lain_to(world)
    ship.sails["fore.lateen"].lug_side = "starboard"
    jib = ship.sails["jib"]
    take_in = Instance(registry.get("take_in_jibheaded"), jib, "jib", {})
    assert runner._working_posts(crew, take_in) == [master]
    _in_their_gear(world, "fill away", ("fore.lateen",))
    (inst,) = [i for i in runner.instances if i.evo.id == "fill_away"]
    assert runner._working_posts(crew, inst) == [] == runner._working_posts(crew, take_in)
    assert master.at is None and master not in inst.assignment.hands
    people = world.people
    monkeypatch.setattr(
        type(people), "off_the_deck", lambda self, s: "gone below" if s is master else None
    )
    for _ in range(600):
        world.tick()
        assert not inst.paused
        if inst not in runner.instances:
            break
    assert inst not in runner.instances and not _in_hand(world)
    assert ship.sails["fore.lateen"].lug_side == "larboard"


@pytest.mark.parametrize("past, lies", [(7.0, ""), (17.0, ", but she has fallen off: she lies ")])
def test_the_course_ordered_is_read_against_the_course_not_full_and_by(xebec, past, lies):
    """Nudge 49, item 2, the course's own measure: a course within half a point of her close-hauled
    angle is steered as she lies, and the line's "the course ordered" is read against the course,
    not against full and by. Her head twelve degrees past full and by is seven past a course
    five degrees free of it, and is on it; seventeen past, she has fallen off. (Read against full
    and by, the first was "fallen off" too: no end in play lies between the two.)"""
    world = _from(xebec)
    assert world.submit("steer east-north-east").kind == "helm.order"
    (inst,) = [i for i in world.ship.extra["evolutions"].instances if i.evo.id == "tack"]
    script = inst.script
    new_sign = -script.sign
    ch = scripts.close_hauled_true_angle(world.ship)
    wind_from = world.wind.direction_from
    script.steer.course = units.wrap_2pi(wind_from - new_sign * (ch + math.radians(5.0)))
    world.ship.dyn.heading = units.wrap_2pi(wind_from - new_sign * (ch + math.radians(past + 5.0)))
    script._to_the_course(world.wind)
    assert script.status == "done"
    assert script.not_paid_off.startswith(lies) and bool(script.not_paid_off) is bool(lies)


# ---------------------------------------------------------------------------
# The five that ride A1d's hash (the lead's nudge 51)
# ---------------------------------------------------------------------------


def _filled_and_ground(
    world, again: bool, probe: str, knots: float | None = None
) -> tuple[int, float, list]:
    """Hove to in her air (`knots`, else `LIES_TO_KN`), her fore lateen on her weather side:
    `fill away`, and with `again` belayed a second into its change and given again. The seconds
    from the first order to "Filled away", the ground made to windward (the wind from the north)
    by the same clock half an hour after it, and the lines."""
    ship = world.ship
    _hove_to_in_her_air(world, probe, knots=knots)
    ship.sails["fore.lateen"].lug_side = "starboard"  # her weather side
    t0, y0, n0 = world.clock.tick, float(ship.dyn.y), len(world.log.all())
    assert world.submit("fill away").kind == "order.accepted"
    belayed = not again
    while world.clock.tick - t0 < 1800:
        world.tick()
        if not belayed and ship.sails["fore.lateen"].state is SailState.IN_THE_GEAR:
            world.tick()  # a second into the change
            assert world.submit("belay that").kind == "work.belayed"
            assert world.submit("fill away").kind == "order.accepted"
            belayed = True
    events = _after(world, n0)
    filled = [e.tick - t0 for e in events if e.kind == "ship.filled_away"]
    return filled[0], float(ship.dyn.y) - y0, events


# "Gains nothing" by ground: the road of a fill-away belayed and given again is not ahead of the
# plain order's in the half hour. The polacre and the xebec, each in her own air, are held to that
# outright, as they always were: 0.202 m behind and 0.146 m behind (seed 7). The xebec in 2 knots,
# a case new with nudge 235, gains 0.180 m, and is held to a quarter of a metre: the game's
# tolerance and not the machine's, eighteen centimetres in half an hour of a two-knot air (the
# lead's nudge 311; from nudge 290 till then all three were held to half a metre). The fault the
# test is for, the second order begun at once, was 55 m ahead on the xebec and 544 m on the polacre
# when it was found; planted on 2026-12-18 it is caught on every case by time
# (`again_t >= plain_t`: 47 to 76 s against 217 to 231) and by the waiting line, and by ground on
# the polacre alone (98.5 m ahead; the xebec 23.5 m behind). No case of the tartane's is here: her
# probe has no fore lateen to shift.
GAINS_IN_2_KN_M = 0.25


@pytest.mark.parametrize(
    ("probe", "knots", "gains"),
    [("polacre", None, 0.0), ("xebec", None, 0.0), ("xebec", 2.0, GAINS_IN_2_KN_M)],
    ids=["polacre", "xebec", "xebec in 2 kn"],
)
def test_a_fill_away_belayed_and_given_again_waits_behind_the_work_handed_on_and_gains_nothing(
    polacre, xebec, probe, knots, gains
):
    """Nudge 51, item 1, pinned by time and by ground: no manoeuvre begins while a lateen of hers
    is in its gear in work a belay handed on, which holds the ship as the manoeuvre did; it waits
    behind that work and says so, and begins when the yard is set, and gains no ground (in 2 knots,
    no more than `GAINS_IN_2_KN_M`). Measured, seed 7: on the polacre, hove to in her air
    (`POLACRE_LIES_TO_KN`, the lead's nudge 232), "Filled away" at 231 s against the plain order's
    231, and 0.2 m less to
    windward in half an hour (hove to in 15 knots, before: 265 s against 254, and 26 m less; 267
    against 257 and 6.6 m less on the xebec's branch before the heave-to); on the xebec, hove to in
    her air (`LIES_TO_KN`, 3.89 knots), 218 s against 217 and 0.15 m less, and in 2.00 knots 228 s
    against 228 and 0.18 m more (in 15 knots, before nudge 132: 198 s against 196, half a metre
    less).
    Before, the second began at once: at 49 s and 544 m further on the polacre, at 14 s and 55 m
    on the xebec."""
    settled = {"polacre": polacre, "xebec": xebec}[probe]
    plain_t, plain_y, _ = _filled_and_ground(_from(settled), False, probe, knots)
    again_t, again_y, events = _filled_and_ground(_from(settled), True, probe, knots)
    assert again_t >= plain_t, (plain_t, again_t)
    assert again_y <= plain_y + gains, (plain_y, again_y)
    lines = [(e.kind, e.text) for e in events]
    waits = "'Fill away' will follow 'shift the foresail', which the hands are still at."
    assert ("evolution.waiting", waits) in lines, lines
    set_line = "Shifted the foresail; it stands to leeward of the mast."
    shifted = lines.index(("sail.dipped", set_line))
    begun = [i for i, (k, x) in enumerate(lines) if k == "evolution.started" and "Fill away" in x]
    assert len(begun) == 2 and begun[1] >= shifted


def _sheets_as_set(world, order: str, ids, belay: bool) -> dict[str, float]:
    """Each of `ids`'s sheet as the yard is set on its new side; with `belay`, the order belayed
    as the change begins and the yards set by the work handed on."""
    ship = world.ship
    old = {i: ship.sails[i].lug_side for i in ids}
    assert world.submit(order).kind == "order.accepted"
    out: dict[str, float] = {}
    belayed = not belay
    for _ in range(1500):
        world.tick()
        if not belayed and any(ship.sails[i].state is SailState.IN_THE_GEAR for i in ids):
            assert world.submit("belay that").kind == "work.belayed"
            belayed = True
        for i in ids:
            sl = ship.sails[i]
            if i not in out and sl.state is SailState.SET and sl.lug_side != old[i]:
                out[i] = ship.sheets_of(sl)[0].hauled
        if len(out) == len(ids):
            return out
    raise AssertionError(f"{order}: not set on the new hand in 1,500 s")


def _sheet_and_its_draw_as_set(world, sail_id: str, belay: bool) -> tuple[float, float]:
    """`fill away`, and the yard `sail_id` set on its new side (with `belay`, the order belayed as
    its change begins and the yard set by the work handed on): its sheet as set, and the sheet the
    fill away's rule draws for her way then (`Script.lateen_way` None, her way as the yard is set:
    `full_and_by_apparent` on her way as the tick it is set in begins)."""
    ship = world.ship
    sail = ship.sails[sail_id]
    old = sail.lug_side
    assert world.submit("fill away").kind == "order.accepted"
    belayed = not belay
    for _ in range(1500):
        way = ship.dyn.u
        world.tick()
        if not belayed and sail.state is SailState.IN_THE_GEAR:
            assert world.submit("belay that").kind == "work.belayed"
            belayed = True
        if sail.state is SailState.SET and sail.lug_side != old:
            got = ship.sheets_of(sail)[0].hauled
            awa = scripts.full_and_by_apparent(ship, world.wind, way)
            scripts.draw_sheets(ship, [sail], None, awa)
            return got, ship.sheets_of(sail)[0].hauled
    raise AssertionError("fill away: not set on the new hand in 1,500 s")


# The tolerance the two roads of a fill away from her lie are read to, the plain and the belayed
# (`test_each_yard_handed_on_is_set_with_its_sheet_as_the_manoeuvre_sets_it`), of the sheet's haul:
# brought to the lead with its measure, 7.1e-6 in her air, for a ruling (nudge 233, A1).
FILL_AWAY_ROADS_ABS = 1e-5


@pytest.mark.parametrize(
    "probe, order",
    [
        ("xebec", "tack ship"),
        ("xebec", "wear ship"),
        ("tartane", "tack ship"),
        ("polacre", "tack ship"),
        ("polacre", "box haul"),
        ("polacre", "fill away"),
    ],
)
def test_each_yard_handed_on_is_set_with_its_sheet_as_the_manoeuvre_sets_it(
    xebec, polacre, tartane, probe, order
):
    """Nudge 51, item 1, the cause of the ground: the work a belay hands on draws each yard's
    sheet for the wind the manoeuvre draws it for (`Script.lateen_way`, close-hauled on the way it
    reckons with), so that a belay leaves no sail trimmed otherwise. Before, the deck's reading as
    it was set: the xebec's tack belayed had her three lateens' sheets at 0.0, 0.0 and 0.11
    against 0.81, 0.80 and 0.83, and lost 1,539 m to windward in half an hour against the plain
    tack (now 0.8 m).

    The fill away from her lie (`_lain_to`, in her air): each road's sheet is its own rule's draw
    for her way as the yard is set, to 1e-9 (`_sheet_and_its_draw_as_set`), and the two roads'
    sheets, read by the test itself, are the same to `FILL_AWAY_ROADS_ABS`, the tolerance brought
    to the lead with its measure for a ruling (the lead's nudge 233, A1). The fill away steers her
    as she falls off, and a belay leaves her helm to the watch's keeping as she lies, so that her
    way differs a little as the yard is set; under her lying-to canvas she forereaches, and the
    draw is read on that way. Measured: in her air (12 kn) 0.6622367020 and 0.6622437757, 7.1e-6
    apart; on 55622aea, in 15 kn, 0.6607942868 and 0.6607930558 (the lead's reader); before nudge
    188, at sternway, both 0.5824157946, the draw floored at nil way. Tried and taken out: the
    watch kept off her helm while the work handed on was in hand, its helm left as the fill away
    left it, gave 0.6624321419, 2.0e-4 apart, and failed the gains-nothing pins by 0.53 m on the
    xebec and 1.17 m on the polacre (`test_a_fill_away_belayed_and_given_again_...`)."""
    settled = {"xebec": xebec, "polacre": polacre, "tartane": tartane}[probe]
    if order == "fill away":
        found = []
        for belay in (False, True):
            world = _from(settled)
            _lain_to(world)
            world.ship.sails["fore.lateen"].lug_side = "starboard"
            got, drawn = _sheet_and_its_draw_as_set(world, "fore.lateen", belay)
            assert got == pytest.approx(drawn, abs=1e-9), (belay, got, drawn)
            found.append(got)
        plain, belayed = found
        assert belayed == pytest.approx(plain, abs=FILL_AWAY_ROADS_ABS), (plain, belayed)
        return
    ids = TIMED[probe]
    found = [_sheets_as_set(_from(settled), order, ids, belay) for belay in (False, True)]
    plain, belayed = found
    assert belayed == pytest.approx(plain, abs=1e-9), (plain, belayed)


def test_pipe_down_after_the_watchs_work_is_belayed_says_who_has_it(polacre, xebec):
    """Nudge 51, item 2: the work a belay hands on has the manoeuvre's request, and `pipe down`
    reads the work's own (`orders/crew.py`, `all_hands_work`), not its file's `hands: all`. A fill
    away by twelve of the starboard watch, belayed: "Nobody is turned up; the starboard watch has
    the deck.", the yard shifted by them in its time (before, "All hands are still at work
    (shifting the foresail); pipe down when it is done.", no hand called). A tack by all hands,
    belayed: refused as before, truly."""
    world = _from(polacre)
    ship = world.ship
    _lain_to(world)
    ship.sails["fore.lateen"].lug_side = "starboard"
    _belayed_mid_change(world, "fill away", ("fore.lateen",))
    reply = world.submit("pipe down")
    assert (reply.kind, reply.text) == (
        "crew.order",
        "Nobody is turned up; the starboard watch has the deck.",
    ), reply.text
    world.run(400)
    fore = ship.sails["fore.lateen"]
    assert fore.state is SailState.SET and fore.lug_side == "larboard" and not _in_hand(world)
    tacked = _from(xebec)
    _belayed_mid_change(tacked, "tack ship", XEBEC_LATEENS)
    reply = tacked.submit("pipe down")
    assert reply.kind == "order.rejected" and reply.text.endswith(
        "All hands are still at work (shifting the mainsail and the foresail and the mizen); "
        "pipe down when it is done."
    ), reply.text


def test_where_she_has_not_paid_off_to_the_course_the_line_gives_her_head(polacre):
    """Nudge 51, item 3: a tack for a course, come round and paying off to it, ended on its last
    trim lying 44 degrees off the wind with sternway: the line names her head, not the course
    (before, "heading E by N (79°), but she has not paid off to it: she lies 44° off the wind",
    the course for her heading; twelve of the lead's 832 probe runs)."""
    world = _from(polacre)
    ship = world.ship
    assert world.submit("steer east by north").kind == "helm.order"
    runner = ship.extra["evolutions"]
    (inst,) = [i for i in runner.instances if i.evo.id == "tack"]
    script = inst.script
    for _ in range(900):
        world.tick()
        if script.phase == "pay_off":
            break
    assert script.phase == "pay_off"
    new_sign = -script.sign
    wind_from = world.wind.direction_from
    ship.dyn.heading = units.wrap_2pi(wind_from - new_sign * math.radians(44.0))
    ship.dyn.u = -0.6  # a knot of sternway
    script.last_trim, script.paying = True, None
    script._pay_off(1.0, world.wind, 1.0)
    assert script.status == "done"
    # her head in points, as the heave-to says it (the lead's nudge 263): "she lies 44° off the
    # wind" before
    assert script.not_paid_off == (
        ", but she has not paid off to it: she lies four points off the wind with a knot of "
        "sternway"
    )
    said = script.words()["new_course"]
    assert said == units.format_heading(ship.dyn.heading) != units.format_heading(script.new_course)


def _tack_from(world) -> list[tuple[str, str]]:
    """`tack ship` given and the tack run to its end, at most fifteen minutes: its lines."""
    n0 = len(world.log.all())
    assert world.submit("tack ship").kind == "order.accepted"
    runner = world.ship.extra["evolutions"]
    for _ in range(900):
        world.tick()
        if not [i for i in runner.instances if i.evo.id == "tack"]:
            break
    return [(e.kind, e.text) for e in _after(world, n0)]


def test_her_foresail_taken_in_the_polacre_is_tacked_by_the_head(polacre, monkeypatch):
    """Nudge 51, item 4: the polacre probe, her foresail taken in, tacks, her mizen is shifted in
    stays, and she falls back on her old tack: she has not come round and has missed stays, told
    so in the game's own words, her mizen said where it lies as she misses. Before, "Tacked;
    braced up on the starboard tack, heading SW by S (217°), the mizen on the mast, but she has
    not paid off: she lies 143° off the wind with no way on her." Read where the tack ends, so
    that a tack fallen back that comes round before it is a tack, as it was (the polacre at 20
    knots).

    Moved (the lead's nudge 177, her tack read by her build: her head yards abaft a bare fore
    mast, swung at "mainsail haul", `scripts.head_yards_abaft_a_bare_mast`): she no longer falls
    back. Old beside new: with the reading off she misses stays in those words, as before; with it
    she is tacked, "Tacked; braced up on the larboard tack, heading ENE (68°).".

    Renamed (the lead's nudge 240, B2), for what the path unpatched does: it was
    `test_a_tack_that_falls_back_on_her_old_tack_has_missed_stays`, kept true only with the
    reading taken away."""
    world = _from(polacre)
    world.submit("take in the foresail")
    world.run(270)
    lines = _tack_from(world)
    assert "ship.missed_stays" not in [k for k, _ in lines]
    assert [t for k, t in lines if k == "ship.tacked"] == [
        "Tacked; braced up on the larboard tack, heading ENE (68°)."
    ], lines

    old = _from(polacre)
    monkeypatch.setattr(scripts, "head_yards_abaft_a_bare_mast", lambda ship, head: False)
    old.submit("take in the foresail")
    old.run(270)
    lines = _tack_from(old)
    assert "ship.tacked" not in [k for k, _ in lines]
    assert (
        "ship.missed_stays",
        "Missed stays: she fell off on the old tack, the mizen on the mast. Up helm; square the "
        "yards; flatten in the head sheets; ease off the mizen sheet.",
    ) in lines, lines
    assert (
        "ship.fell_off",
        "Squared the yards; she fell off on the starboard tack, to try again or to wear.",
    ) in lines, lines


def _tack_at_20_knots(world) -> tuple[float, list]:
    """The polacre probe at 20 knots tacked: how far her head fell back on her old side after it
    was through the wind, and the tack's lines."""
    wind = world.wind
    wind.follow(wind.base_direction, units.knots_to_ms(20.0))
    world.scenario.wind_speed_kn = 20.0
    world.run(120)
    n0 = len(world.log.all())
    assert world.submit("tack ship").kind == "order.accepted"
    runner = world.ship.extra["evolutions"]
    (inst,) = [i for i in runner.instances if i.evo.id == "tack"]
    script = inst.script
    fell_back = 0.0
    for _ in range(900):
        world.tick()
        if script.through:
            fell_back = max(fell_back, script.sign * scripts.wind_rel(world.ship, wind))
        if inst not in runner.instances:
            break
    return fell_back, _after(world, n0)


def test_at_twenty_knots_the_polacre_comes_through_without_falling_back_and_is_tacked(
    polacre, monkeypatch
):
    """Nudge 51, item 4, read where the tack ends: the polacre probe at 20 knots, her head through
    the wind, falls back on her old side with two knots of sternway and is round on the new tack
    by the end, "Tacked; ... heading E by N (76°).". Read as she fell back, she was called missed
    (and eight of the polacre's 25 tacks with her). Moved (the lead's nudge 114): settled with her
    square main trimmed sharp by the wind, she ends the tack at 76 degrees, where it was ENE (68°)
    with it trimmed to the lift's peak.

    Moved (the lead's nudge 177, her tack read by her build,
    `scripts.head_yards_abaft_a_bare_mast`): she no longer falls back, and is tacked, "Tacked;
    braced up on the larboard tack, heading ENE (68°).". Old beside new: with the reading off she
    falls back past two points and comes round before the tack's end, at E by N (76°), as before;
    the wind crossing her stern on the way, she is now told "Missed stays and wore round; ..." for
    it (fault 85, the lead's nudge 177, in this hash), where she was told "Tacked; ...".

    Unmoved by the reading by the wind (the lead's nudge 204, `scripts.READING_TACK_KN`): two
    minutes after the wind is made 20 kn from her settling's 15, the mean wind her people feel at
    the order is 16.0 kn, a moderate breeze, and her build is read as before.

    Renamed (the lead's nudge 240, B2), for what the path unpatched does: it was
    `test_a_tack_fallen_back_that_comes_round_before_its_end_is_a_tack`, kept true only with the
    reading taken away."""
    fell_back, after = _tack_at_20_knots(_from(polacre))
    assert fell_back <= 2 * units.POINT
    kinds = [e.kind for e in after]
    assert "ship.missed_stays" not in kinds and kinds.count("ship.tacked") == 1
    (tacked,) = [e.text for e in after if e.kind == "ship.tacked"]
    assert tacked == "Tacked; braced up on the larboard tack, heading ENE (68°).", tacked

    monkeypatch.setattr(scripts, "head_yards_abaft_a_bare_mast", lambda ship, head: False)
    fell_back, after = _tack_at_20_knots(_from(polacre))
    assert fell_back > 2 * units.POINT  # back on her old side after her head was through
    kinds = [e.kind for e in after]
    assert "ship.missed_stays" not in kinds and kinds.count("ship.tacked") == 1
    (tacked,) = [e.text for e in after if e.kind == "ship.tacked"]
    assert tacked == (
        "Missed stays and wore round; braced up on the larboard tack, heading E by N (76°)."
    ), tacked


def _his_work(world, state: str = "on passage"):
    """The rules captain of `world` in `state`, his orders recorded and not given."""
    cap, given = _recording(world)
    cap.state = state
    return cap, given


def test_the_rules_captains_own_work_sets_the_practice_and_shifts_the_yards_on_the_bad_hand(xebec):
    """Nudge 51, item 5, through his own road (`_work`, which calls the lateens' work): the
    practice set as the wind falls under his book's 12 knots, and after a board of 30 minutes on
    the bad hand each yard shifted by its own order. Before, the tests called `_lateen_work`
    itself, and `_work` made to call it no longer passed every test."""
    world = _from(xebec)
    cap, given = _his_work(world)
    p = C.Perception.read(world)
    p.wind_kn = 15.0
    cap._work(p, [])
    assert given == []
    p.wind_kn = 9.0
    cap._work(p, [])
    assert ("leave the lateens in stays", "the wind under 12 knots") in given
    board = _from(xebec)
    board.submit("tack ship and leave the lateens")
    board.run(600)
    assert scripts.lateens_on_their_masts(board.ship)
    cap, given = _his_work(board, "beating")
    q = C.Perception.read(board)
    q.wind_kn = 15.0
    cap._work(q, [])
    q.tick += 1800
    cap._work(q, [])
    shifts = sorted(t for t, why in given if why == "30 minutes on the bad hand")
    assert shifts == ["shift the foresail", "shift the mainsail", "shift the mizen"], given


def test_the_rules_captains_own_work_shifts_the_lateens_the_bow_left_on_their_masts(xebec):
    """Nudge 51, item 5, through his own road (`_work`, which reads the bow's line): the wind come
    round ahead through her bow, each whole lateen the line named shifted by its own order. Before,
    the tests called `_across_the_bow` itself."""
    world = _from(xebec)
    n0 = len(world.log.all())
    _shift_the_wind(world, -8.0)
    world.run(240)
    events = _after(world, n0)
    assert [e.kind for e in events].count("sail.across_the_bow") == 1
    cap, given = _his_work(world)
    cap._work(C.Perception.read(world), events)
    bow = [t for t, why in given if why == "the wind round ahead through the bow"]
    assert bow == ["shift the foresail", "shift the mizen", "shift the mainsail"], given


# ---------------------------------------------------------------------------
# The lateen hulls' list (the lead's nudge 53)
# ---------------------------------------------------------------------------

POLACRE_LATEENS = ("fore.lateen", "mizzen.lateen")
ABACK_WAITS = "The mainsail is aback against the mast; it will not come in till she pays off."
# What a take-in or a furl of the main behind `trim sails` waits on since the bad hand's trim
# (her report's c477f93b): the trim draws the sheet the wind has put to windward on the lee.
TAKE_IN_BEHIND_TRIM = (
    "'Take in the mainsail' will follow 'trim the mainsail', which the hands are still at."
)
FURL_BEHIND_TRIM = (
    "'Furl the mainsail' will follow 'trim the mainsail', which the hands are still at."
)


def test_a_take_in_behind_other_work_says_the_lateens_wait_at_the_order(xebec_in_a_breeze):
    """Nudge 53, item 2: `take in the mainsail` given while `trim sails` is in hand, the sail aback
    in 25 kn, waits; it says why at the order, once. Before, the player read only "Order: take in
    the mainsail.", and nothing while it waited. Since the bad hand's trim (her report's
    c477f93b, the lead's nudges 167 and 168), the trim draws the main's sheet, which the wind
    come eight points through her bow has put to windward, on the lee, and her lateens fill
    10 s on: the take-in waits on the trim alone and says so. Measured, seed 7: old, "The
    mainsail is aback against the mast; it will not come in till she pays off.", begun 69 s on;
    new, the trim's words, begun 67 s on, brailed up 201 s on (old 202 s)."""
    world = _from(xebec_in_a_breeze)
    _shift_the_wind(world, -8.0)
    world.run(30)
    ship = world.ship
    main = ship.sails["main.lateen"]
    assert scripts.lateen_aback(ship, main)
    n0 = len(world.log.all())
    world.submit("trim sails")
    assert world.submit("take in the mainsail").kind == "order.accepted"
    world.run(3)
    (inst,) = [i for i in ship.extra["evolutions"].instances if i.evo.id == "take_in_lateen"]
    assert inst.waiting
    waits = [e.text for e in _after(world, n0) if e.kind == "evolution.waiting"]
    assert waits == [TAKE_IN_BEHIND_TRIM]
    world.run(300)
    assert main.state is SailState.IN_THE_GEAR
    waits = [e.text for e in _after(world, n0) if e.kind == "evolution.waiting"]
    assert waits == [TAKE_IN_BEHIND_TRIM]


def test_a_take_in_whose_lateen_comes_aback_behind_other_work_says_so_when_its_turn_comes(
    xebec_in_a_breeze,
):
    """Nudge 53, item 2, at its other door: a take-in given behind `trim sails` with its lateen
    drawing, the wind then come round ahead onto it, waits on when the trim is done, and says so
    once then (`Runner._start_waiting`), as at an order with no work before it. Measured, seed 7,
    25 kn, the wind four points ahead and then four more: begun 66 s on. Before, unsaid. Since
    nudge 60 (item 2) its wait behind the trim is said at the order too, as of every order to a
    whole lateen waiting its turn (was: nothing at the order)."""
    world = _from(xebec_in_a_breeze)
    ship = world.ship
    main = ship.sails["main.lateen"]
    _shift_the_wind(world, -4.0)
    world.run(5)
    assert not scripts.lateen_aback(ship, main)
    n0 = len(world.log.all())
    world.submit("trim sails")
    assert world.submit("take in the mainsail").kind == "order.accepted"
    world.run(5)
    (inst,) = [i for i in ship.extra["evolutions"].instances if i.evo.id == "take_in_lateen"]
    assert inst.waiting and not inst.lateen_wait_said
    follows = (
        "'Take in the mainsail' will follow 'trim the mainsail', which the hands are still at."
    )
    assert [e.text for e in _after(world, n0) if e.kind == "evolution.waiting"] == [follows]
    _shift_the_wind(world, -4.0)
    world.run(1)
    assert scripts.lateen_aback(ship, main)
    world.run(300)
    assert main.state is SailState.IN_THE_GEAR
    waits = [e.text for e in _after(world, n0) if e.kind == "evolution.waiting"]
    assert waits == [follows, ABACK_WAITS]


def test_clearing_for_action_begins_at_once_beside_the_work_handed_on(polacre):
    """Nudge 53, item 4: clearing for action is no manoeuvre and needs no lateen; given while the
    yards a belayed tack handed on are in hand, it begins at once with the hands to be had, short,
    as on the trunk it began with the tack belayed, and the yards keep their parties and are
    finished. Measured, seed 7, the polacre probe: begun at once, "Only 102 hands to clear for
    action; the rest are shifting the foresail and the mizen."; before, 182 s behind the yards,
    "'Clear for action' will follow 'shift the foresail and the mizen', ...". A manoeuvre still
    waits behind them (nudge 51, item 1, above)."""
    world = _from(polacre)
    _inst, work = _belayed_mid_change(world, "tack ship", POLACRE_LATEENS)
    n0 = len(world.log.all())
    world.submit("clear for action")
    world.run(1)
    runner = world.ship.extra["evolutions"]
    (clear,) = [i for i in runner.instances if i.evo.id == "clear_for_action"]
    assert not clear.waiting and work in runner.instances
    lines = [(e.kind, e.text) for e in _after(world, n0)]
    assert not [x for k, x in lines if k == "evolution.waiting"], lines
    short = [x for k, x in lines if k == "evolution.short_handed"]
    assert len(short) == 1 and short[0].endswith(
        "to clear for action; the rest are shifting the foresail and the mizen."
    ), short
    kept = sum(scripts.lateen_party(world.ship, world.ship.sails[i]) for i in POLACRE_LATEENS)
    assert work.assignment.got == kept
    world.run(400)
    sides = {e.text for e in _after(world, n0) if e.kind == "sail.dipped"}
    assert sides == {
        "Shifted the foresail; it stands to leeward of the mast.",
        "Shifted the mizen; it stands to leeward of the mast.",
    }


def test_letting_go_the_anchor_beside_the_work_handed_on_is_answered_as_on_the_trunk(polacre):
    """Nudge 53, item 4: letting go the anchor is no manoeuvre either; beside the yards a belayed
    tack handed on it is answered as the trunk answers it, at sea at once: "no bottom here to
    anchor in". Before, it was taken, waited 'behind shift the foresail and the mizen' and failed
    at its turn."""
    world = _from(polacre)
    _belayed_mid_change(world, "tack ship", POLACRE_LATEENS)
    reply = world.submit("let go the anchor")
    assert reply.kind == "order.rejected"
    assert reply.text == "Order not carried out ('let go the anchor'): no bottom here to anchor in"


def _drawn_with_the_head_sheets(polacre, start: str) -> dict[bool, str]:
    """`tack ship and leave the lateens` with her jibs set and with them furled: the line of each
    that begins `start`."""
    said = {}
    for jibs in (True, False):
        world = _from(polacre)
        if not jibs:
            for sail in world.ship.sails.values():
                if sail.cls == "jibheaded":
                    sail.state = SailState.FURLED
        n0 = len(world.log.all())
        world.submit("tack ship and leave the lateens")
        world.run(600)
        (said[jibs],) = [e.text for e in _after(world, n0) if e.text.startswith(start)]
    return said


def test_with_jibs_or_none_the_foresail_drawn_with_the_head_sheets_is_named_once(
    polacre, monkeypatch
):
    """Nudge 53, item 6: the polacre's fore lateen, eased and drawn with the head sheets, is named
    there alone at "let go and haul"; the lateens left are the rest. Before, with her jibs furled,
    "Draw the foresail; trim aft its sheet; draw the lateens on their masts.", and with them "Draw
    jib; trim aft the head sheets; draw the lateens on their masts.". Nudge 60, item 6: with her
    jibs set the foresail went unnamed ("Draw jib; trim aft the head sheets; draw the mizen on the
    mast."); the line names every sail hauled or left, once.

    Moved (the lead's nudge 177, her tack read by her build,
    `scripts.head_yards_abaft_a_bare_mast`): her head yards are swung at "mainsail haul", so the
    draw is its own line after it, "Let go and haul." no longer before it; the words of the draw
    are as they were. Old beside new: with the reading off, the lines as before."""
    assert _drawn_with_the_head_sheets(polacre, "Draw") == {
        True: (
            "Draw jib; trim aft the head sheets and the foresail sheet; draw the mizen on the mast."
        ),
        False: "Draw the foresail; trim aft its sheet; draw the mizen on the mast.",
    }
    monkeypatch.setattr(scripts, "head_yards_abaft_a_bare_mast", lambda ship, head: False)
    assert _drawn_with_the_head_sheets(polacre, "Let go and haul") == {
        True: (
            "Let go and haul. Draw jib; trim aft the head sheets and the foresail sheet; draw the "
            "mizen on the mast."
        ),
        False: (
            "Let go and haul. Draw the foresail; trim aft its sheet; draw the mizen on the mast."
        ),
    }


def test_the_bows_line_names_what_eases_a_lateen_aback_and_says_when_you_will_once(
    xebec, monkeypatch
):
    """Nudge 53, items 3 and 6: a whole lateen aback against its mast is said with what relieves
    it (its sheet let fly, the yard shifted, her head boxed off on the tack the wind is on), and
    one aback beside one on the bad hand is said with each its own words, "when you will" once.
    Before, "...; shift it when you will; and the mizen lies on the mast; shift it when you
    will"."""
    world = _from(xebec)
    ship = world.ship
    aback = {"main.lateen"}
    real = yard_trim.read_sheet

    class _Reading:
        def __init__(self, r, held):
            self._r, self.held_to_windward = r, held

        def __getattr__(self, name):
            return getattr(self._r, name)

    monkeypatch.setattr(
        yard_trim, "read_sheet", lambda s, sl: _Reading(real(s, sl), sl.id in aback)
    )
    for sl in ship.sails.values():
        if sl.id in ("main.lateen", "mizzen.lateen"):
            sl.lug_side = "larboard"
        elif sl.id == "fore.lateen":
            sl.lug_side = "starboard"
    n0 = len(world.log.all())
    navigation._across_the_bow(ship, "larboard")
    world.tick()  # the line is logged with the tick
    (line,) = [e.text for e in _after(world, n0) if e.kind == "sail.across_the_bow"]
    assert line == (
        "The wind has come round ahead to the larboard bow: the mainsail is aback against the "
        "mast; shift the mainsail; and the mizen lies on the mast; shift the mizen when you will."
    )  # was "...; let fly its sheet, shift it or box her off; and ..." (nudge 60, item 3), then
    # "...; shift it; and ...", which she refused as worded (nudge 76, item 2)


# ---------------------------------------------------------------------------
# The strain's line: items 1 and 3 of the list (the lead's nudge 55, `physics/strain.py` widened)
# ---------------------------------------------------------------------------


def _rated_by_the_generator(ship) -> None:
    """Her whole lateens' yards and masts rated by the generator's rule, as truths 7-670 to 7-672
    rate the probes (a lower yard for its own sail, a lower mast for every sail on it): a hull's
    own file carries these (item 7)."""
    from tools.gen_ships import DESIGN_WIND_KN, design_kn

    lower = DESIGN_WIND_KN["lower"]
    for sl in ship.sails.values():
        if sl.cls != "lateen":
            continue
        yard, mast = ship.yard_of(sl), ship.mast_of(sl)
        on_mast = [s for s in ship.sails.values() if ship.mast_of(s) is mast]
        yard.rating_kn = float(design_kn([(sl.area_m2, sl.centre_height_m, sl.curve_class)], lower))
        mast.rating_kn = float(
            design_kn([(s.area_m2, s.centre_height_m, s.curve_class) for s in on_mast], lower)
        )


@pytest.fixture(scope="module")
def xebec_in_a_gale(xebec_file) -> bytes:
    """The xebec probe rated by the generator, plain sail in a steady 57 kn on the starboard
    tack, trimmed, 600 s: her lateen yards warned on the good hand, as the lead's reader had her."""
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=57.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
    )
    world = make_world(7, xebec_file, scenario)
    _rated_by_the_generator(world.ship)
    world.submit("set plain sail")
    for i in range(600):
        if i % 120 == 0 and i > 240:
            world.submit("trim sails")
        world.tick()
    return replay.checkpoint_bytes(world)


def _warned(events, part_id: str) -> list:
    return [
        e
        for e in events
        if e.kind == "strain.warning" and part_id in (e.data.get("parts") or [e.subject])
    ]


def test_a_lateen_come_onto_the_bad_hand_in_a_gale_is_warned_for_at_once_before_it_goes(
    xebec_in_a_gale,
):
    """Nudge 53, item 1: a whole lateen coming onto the bad hand is a new cause of strain and is
    warned for as it comes, whatever was said before (`physics/strain.py`, `LATEEN_PRESSED`: the
    ten minutes' rate counted against the part and its cause). The xebec in 57 kn: her lateen
    yards warned "working under the press of sail." on the good hand inside the ten minutes, then
    put on the bad hand, each yard warned at once "bending like a whip" with its cause and what
    eases it, before any of them carries away. Measured, seed 7: warned at +1 s; the mizen's yard
    carried away at +156 s and the foresail's at +205, as before. Before, no "bending like a
    whip" before either went: the one warning a part in ten minutes had been said."""
    world = _from(xebec_in_a_gale)
    ship = world.ship
    yards = {sid: ship.yard_of(ship.sails[sid]).id for sid in XEBEC_LATEENS}
    names = {"fore.lateen": "foresail", "main.lateen": "mainsail", "mizzen.lateen": "mizen"}
    for yid in yards.values():
        (said,) = _warned(world.log.all(), yid)  # on the good hand, the plain words
        assert said.text.endswith("working under the press of sail.")
        assert world.clock.tick - said.tick < strain.WARNING_INTERVAL_S
    n0 = len(world.log.all())
    for sl in ship.sails.values():
        if sl.cls == "lateen":
            sl.lug_side = "starboard"  # the yard on the weather side of its mast
            yard_trim.set_sheet_angle(ship, sl, sl.sheet_angle, "larboard")
    world.run(300)
    after = _after(world, n0)
    gone = {e.subject: e.tick for e in after if e.kind == "spar.carried_away"}
    assert yards["mizzen.lateen"] in gone and yards["fore.lateen"] in gone, gone
    for sid, yid in yards.items():
        said = _warned(after, yid)
        assert said, sid
        assert said[0].tick < gone.get(yid, math.inf)
        assert said[0].data["ratio"] > strain.CARRY_AWAY_RATIO
        assert f"the {names[sid]} lying on the mast;" in said[0].text
        # was "let fly its sheet or shift it.": the sheet let fly raises it (nudge 60, item 3);
        # then "shift it or take it in.", the take-in easing nothing for two minutes and "shift
        # it" refused as worded (nudge 76, items 1 and 2)
        assert said[0].text.endswith(f"shift the {names[sid]}."), said[0].text
        assert "if sail is not shortened" not in said[0].text


def test_a_lateen_held_aback_is_warned_for_with_its_cause_and_what_eases_it(xebec_in_a_breeze):
    """Nudge 53, item 3: "... if sail is not shortened" pointed the wrong way of a lateen whose
    taking in the game holds while it is aback; the line names the cause and what is measured to
    ease it in the orders she will take (nudge 60, item 3: the yard shifted; the xebec has no
    head yards to box off with), as the bow's line does. The xebec in 25 kn, the wind eight
    points through her bow: her main lateen yard at 1.11 of its rating, "Main lateen yard working
    under the press of sail, the mainsail aback against the mast: shift it.", once in the ten
    minutes (was "...: let fly its sheet, shift it or box her off.")."""
    world = _from(xebec_in_a_breeze)
    ship = world.ship
    n0 = len(world.log.all())
    _shift_the_wind(world, -8.0)
    world.run(5)
    pressed = ship.extra[strain.LATEEN_PRESSED]
    assert pressed["main.lateen_yard"][:2] == ("aback", "main.lateen")
    assert pressed["main.mast"][:2] == ("aback", "main.lateen")
    (said,) = _warned(_after(world, n0), "main.lateen_yard")
    assert said.text == (
        "Main lateen yard working under the press of sail, the mainsail aback against the mast: "
        "shift the mainsail."
    )  # was "...: shift it.", refused as worded (nudge 76, item 2)
    world.run(590)
    assert len(_warned(_after(world, n0), "main.lateen_yard")) == 1


@pytest.mark.parametrize("path", sorted(str(p) for p in Path("data/ships").glob("*.yaml")))
def test_no_part_of_a_committed_ship_is_pressed_by_a_lateen_and_her_warnings_keep_their_rule(path):
    """No committed sail is a whole lateen: plain sail set in 15 kn and a gale of 50 kn striking
    her (gusting, as a scenario's wind), no part of any committed file is marked pressed
    (`strain.LATEEN_PRESSED`), and every warning she gives is counted against the part alone (or
    the anchor's cable, as before), one a part in ten minutes, in the words it had. Eleven of the
    eighteen give warnings in it (the 74's 46 parts); the eighteen in gales, old beside new, are
    the report's (`docs/design/Report-Package90-Engine.md`, nudge 55)."""
    world = make_world(
        7,
        path,
        Scenario(wind_from_deg=0.0, wind_speed_kn=15.0, ship_heading_deg=292.5, ship_speed_kn=5.0),
    )
    world.submit("set plain sail")
    world.run(300)
    wind = world.wind
    wind.follow(wind.base_direction, units.knots_to_ms(50.0))
    world.scenario.wind_speed_kn = 50.0
    for _ in range(180):
        world.tick()
        assert strain.LATEEN_PRESSED not in world.ship.extra
    st = strain.strain_state(world.ship)
    assert all(k in world.ship.parts or k.startswith("cable:") for k in st.last_warning_s)


# ---------------------------------------------------------------------------
# The lateen hulls' list as it stands (the lead's nudge 60): items 1 and 3, the strain's line
# ---------------------------------------------------------------------------


def _rated_and_settled(doc, tmp_path_factory, knots: float, seconds: int = 600) -> bytes:
    """A probe's whole lateens dipping, their yards and masts rated by the generator, plain sail in
    a steady `knots` on the starboard tack, trimmed every two minutes after four, `seconds`."""
    path = write_ship(_dipping(doc), tmp_path_factory.mktemp("rated"), "rated")
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=knots,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
    )
    world = make_world(7, path, scenario)
    _rated_by_the_generator(world.ship)
    world.submit("set plain sail")
    for i in range(seconds):
        if i % 120 == 0 and i > 240:
            world.submit("trim sails")
        world.tick()
    return replay.checkpoint_bytes(world)


@pytest.fixture(scope="module")
def xebec_in_40(tmp_path_factory) -> bytes:
    return _rated_and_settled(xebec_probe_doc(), tmp_path_factory, 40.0)


@pytest.fixture(scope="module")
def xebec_in_50(tmp_path_factory) -> bytes:
    return _rated_and_settled(xebec_probe_doc(), tmp_path_factory, 50.0)


@pytest.fixture(scope="module")
def polacre_in_40(tmp_path_factory) -> bytes:
    return _rated_and_settled(polacre_probe_doc(), tmp_path_factory, 40.0)


@pytest.fixture(scope="module")
def tartane_in_40(tmp_path_factory) -> bytes:
    """Settled 1,500 s: her watch is setting her topsail and trimming till past 600."""
    return _rated_and_settled(tartane_probe_doc(), tmp_path_factory, 40.0, 1500)


def _on_the_bad_hand(world) -> None:
    for sl in world.ship.sails.values():
        if sl.cls == "lateen":
            sl.lug_side = "starboard"  # the yard on the weather side of its mast
            yard_trim.set_sheet_angle(world.ship, sl, sl.sheet_angle, "larboard")


def _pressing(world, sail_id: str) -> float:
    """The greater of a lateen's yard's and its mast's loads over their ratings."""
    ship = world.ship
    sail = ship.sails[sail_id]
    return max(ship.yard_of(sail).strain_ratio, ship.mast_of(sail).strain_ratio)


def test_a_cause_that_ends_and_comes_again_within_ten_minutes_is_warned_for_as_it_comes(
    xebec_in_40,
):
    """Nudge 60, item 1: a lateen aback and warned, the cause ended, and aback again within the
    ten minutes was silent; the design says "warned for as it comes, whatever was said before".
    The xebec in 40 kn, the wind eight points through her bow (her main yard aback at 1.84),
    back again 40 s on (the cause gone) and through her bow again 100 s on: warned at 601 s and
    again at 701, aback at 1.15, where before the second was not said (`_causes_come`)."""
    world = _from(xebec_in_40)
    n0 = len(world.log.all())
    _shift_the_wind(world, -8.0)
    world.run(40)
    _shift_the_wind(world, 8.0)
    world.run(60)
    assert world.ship.extra.get(strain.LATEEN_PRESSED, {}).get("main.lateen_yard") is None
    _shift_the_wind(world, -8.0)
    world.run(30)
    said = _warned(_after(world, n0), "main.lateen_yard")
    assert [e.tick - said[0].tick for e in said] == [0, 100], [(e.tick, e.text) for e in said]
    assert all("the mainsail aback against the mast" in e.text for e in said)
    assert said[1].data["ratio"] > strain.DECAY_RATIO


def test_a_spar_two_lateens_press_is_warned_for_the_one_that_pulls_it_hardest(
    xebec_file, monkeypatch
):
    """Nudge 60, item 1's second half: a mast with two whole lateens was marked for whichever
    came last in the ship's order of sails, its cause and words that one's. Now the harder pull
    marks it, in either order (no probe nor committed file has two on a mast: the xebec's main
    lateen's path lent to her foresail)."""
    ship = load_ship(xebec_file)
    main, fore = ship.sails["main.lateen"], ship.sails["fore.lateen"]
    path = P._load_path(ship, main)
    causes = {"main.lateen": "aback", "fore.lateen": "bad hand"}
    monkeypatch.setattr(P, "_load_path", lambda s, sl: path)
    monkeypatch.setattr(P, "lateen_pressed", lambda sl, d: causes[sl.id])
    for first, second in ((main, fore), (fore, main)):
        ship.extra.pop(strain.LATEEN_PRESSED, None)
        P._apply_loads(ship, first, 20.0 if first is fore else 10.0)
        P._apply_loads(ship, second, 20.0 if second is fore else 10.0)
        marks = ship.extra[strain.LATEEN_PRESSED]
        assert {marks[sp.id][:2] for sp in path.spars} == {("bad hand", "fore.lateen")}


@pytest.mark.parametrize(
    ("fixture", "sail_id", "order", "words"),
    [
        ("xebec_in_40", "main.lateen", "shift the mainsail", "shift the mainsail."),
        ("polacre_in_40", "mizzen.lateen", "shift the mizen", "shift the mizen or box her off."),
        ("polacre_in_40", "mizzen.lateen", "box her off", "shift the mizen or box her off."),
        ("tartane_in_40", "main.lateen", "box her off", "shift the mainsail or box her off."),
    ],
)
def test_held_aback_a_lateen_is_eased_by_each_order_its_warning_names(
    request, fixture, sail_id, order, words
):
    """Nudge 60, item 3: the words name, by cause and by ship, only the orders she will take
    that are measured to bring the load down (`strain.pressed_reliefs`). Held aback, the wind
    eight points through her bow in 40 kn: her yard shifted, or her head boxed off where she has
    head yards to brace abox (the polacre and the tartane; the xebec refuses it, and is not
    offered it). Each order given 30 s on, and the lateen's yard and mast read: under half their
    load at the order within a minute (measured: within a second), and under it for five
    minutes more. Not named, the sheet let fly: no lower than doing nothing aback."""
    world = _from(request.getfixturevalue(fixture))
    n0 = len(world.log.all())
    _shift_the_wind(world, -8.0)
    world.run(30)
    warned = _warned(_after(world, n0), world.ship.yard_of(world.ship.sails[sail_id]).id)
    assert warned and warned[0].text.endswith(words), [e.text for e in warned]
    at_order = _pressing(world, sail_id)
    assert at_order > 0.8, at_order
    assert world.submit(order).kind != "order.rejected"
    seen = []
    for _ in range(360):
        world.tick()
        seen.append(_pressing(world, sail_id))
    eased = next(i for i, r in enumerate(seen) if r < at_order / 2)
    assert eased < 60 and max(seen[eased:]) < at_order, (eased, at_order, max(seen[eased:]))


@pytest.mark.parametrize(
    ("order", "within", "named"),
    [("shift the mainsail", 60, True), ("take in the mainsail", 240, False)],
)
def test_on_the_bad_hand_a_lateen_is_eased_at_once_only_by_the_order_its_warning_names(
    xebec_in_50, order, within, named
):
    """Nudges 60 and 76, item 3 and item 1: on the bad hand the words name its yard shifted, which
    eases it at once, and nothing that does not (the dire line names only what eases at once).
    The xebec in 50 kn, her lateens put on the bad hand, her main yard warned at once at 1.28,
    "... the mainsail lying on the mast: shift the mainsail.", and dire as it passes 1.5 within
    the same cause (package 127's rule, nudge 77, item 2; before, unsaid till the ten minutes
    were out, the lead's choice at nudge 56), at 1.57 30 s on: shifted, under half within a
    minute (measured: a second). Taken in, it eases nothing for two minutes, held at 1.57 to 1.60
    (measured: under half 169 s on), so it is not named; before nudge 76, "shift it or take it
    in.". Not named either, the sheet let fly, which raises it (this case: 1.57 to 1.71)."""
    world = _from(xebec_in_50)
    n0 = len(world.log.all())
    _on_the_bad_hand(world)
    world.run(30)
    said = _warned(_after(world, n0), "main.lateen_yard")
    assert said[0].text.endswith("the mainsail lying on the mast: shift the mainsail.")
    assert said[-1].text.endswith(
        "the mainsail lying on the mast; she will carry it away: shift the mainsail."
    ), [e.text for e in said]
    assert not any("take" in e.text for e in said)
    at_order = _pressing(world, "main.lateen")
    assert at_order > strain.CARRY_AWAY_RATIO, at_order
    assert world.submit(order).kind == "order.accepted"
    seen = []
    for _ in range(within + 120):
        world.tick()
        seen.append(_pressing(world, "main.lateen"))
    eased = next(i for i, r in enumerate(seen) if r < at_order / 2)
    assert eased < within and max(seen[eased:]) < at_order, (eased, at_order)
    if not named:
        assert eased > 120 and min(seen[:120]) > strain.CARRY_AWAY_RATIO, (eased, min(seen[:120]))


def test_on_the_bad_hand_the_sheet_let_fly_raises_the_load_and_is_not_named(xebec_in_40):
    """Nudge 60, item 3 (the reader's finding): "let fly its sheet" on the bad hand raises the
    yard's load, so neither the strain's line nor the bow's names it. The xebec in 40 kn, her
    lateens on the bad hand: her main yard and mast at 0.93 of their ratings, 1.11 a minute after
    its sheet is let fly; with no order, 0.91."""
    world = _from(xebec_in_40)
    _on_the_bad_hand(world)
    world.run(30)
    at_order = _pressing(world, "main.lateen")
    world.submit("let fly the main lateen sheet")
    world.run(60)
    assert _pressing(world, "main.lateen") > at_order + 0.1


# ---------------------------------------------------------------------------
# The lateen hulls' list as it stands (the lead's nudge 60): item 2, the waits said
# ---------------------------------------------------------------------------

LATEEN_ABACK_WAITS = (
    "The mainsail is aback against the mast; it will not come in till she pays off."
)


def test_a_furl_of_a_lateen_held_aback_waits_as_a_take_in_does_and_says_so(xebec_in_a_breeze):
    """Nudge 60, item 2: `furl the mainsail` of a set lateen held aback said "Hands to furl the
    mainsail." at once, and its brails were hauled while the take-in of the same sail waited
    (A1d). A furl brails it up first, as a take-in does (`LATEEN_BRAILED_FIRST_VERBS`): it waits
    till she pays off and says so at the order. The xebec in 25 kn, the wind eight points
    through her bow: old, begun at once, brailed up 137 s on and furled 314 s on; new, the line
    at the order, begun 35 s on as she pays off, brailed up 170 s on and furled 347 s on."""
    world = _from(xebec_in_a_breeze)
    _shift_the_wind(world, -8.0)
    world.run(30)
    n0 = len(world.log.all())
    world.submit("furl the mainsail")
    world.run(2)
    said = [e.text for e in _after(world, n0) if e.kind.startswith("evolution")]
    assert said == [LATEEN_ABACK_WAITS], said
    assert world.ship.sails["main.lateen"].is_set
    world.run(400)
    assert world.ship.sails["main.lateen"].state is SailState.FURLED


def test_a_furl_behind_trim_sails_of_a_lateen_held_aback_says_its_wait_at_the_order(
    xebec_in_a_breeze,
):
    """Nudge 60, item 2: a furl behind `trim sails` waited 69 s with only the order said (the
    take-in's case of nudge 53, item 2, which the furl now shares). Since the bad hand's trim
    (her report's c477f93b) the trim draws the main on the lee and the furl waits on it alone,
    as the take-in does. Measured, seed 7: old, `LATEEN_ABACK_WAITS`, begun 69 s on, furled
    379 s on; new, the trim's words, begun 67 s on, furled 380 s on."""
    world = _from(xebec_in_a_breeze)
    _shift_the_wind(world, -8.0)
    world.run(30)
    world.submit("trim sails")
    n0 = len(world.log.all())
    world.submit("furl the mainsail")
    world.run(2)
    waits = [e.text for e in _after(world, n0) if e.kind == "evolution.waiting"]
    assert waits == [FURL_BEHIND_TRIM], waits


def test_an_order_to_a_lateen_waiting_behind_other_work_says_so_at_the_order(xebec_in_a_breeze):
    """Nudge 60, item 2: `take in the mainsail` behind `shift the mainsail` waited over two
    minutes with only "Order: take in the mainsail." said. An order to a whole lateen waiting
    its turn says what it follows, at the order, as behind work handed on; of every other sail
    the order's reply alone says it, as on the trunk."""
    world = _from(xebec_in_a_breeze)
    _on_the_bad_hand(world)
    world.run(30)
    assert world.submit("shift the mainsail").kind == "order.accepted"
    n0 = len(world.log.all())
    world.submit("take in the mainsail")
    world.run(2)
    waits = [e.text for e in _after(world, n0) if e.kind == "evolution.waiting"]
    assert waits == [
        "'Take in the mainsail' will follow 'shift the mainsail', which the hands are still at."
    ], waits


# ---------------------------------------------------------------------------
# The lateen hulls' list, its second pass (the lead's nudge 76): item 4, the pins
# ---------------------------------------------------------------------------


def test_a_cause_that_turns_to_another_and_back_is_warned_for_each_time_it_comes(xebec_in_40):
    """Nudge 76, item 4 (the reader's hunt scenario I): a rule that begins a cause's ten minutes
    afresh only from no cause passed every case and brought the fault back. The xebec in 40 kn,
    the wind eight points through her bow: her main yard aback at 1.84 and warned; its sheet let
    fly, straight onto the bad hand at 1.04 and warned; `trim sails`, straight aback again at
    1.39, never without a cause between: warned the third time, 40 s after the first."""
    world = _from(xebec_in_40)
    n0 = len(world.log.all())
    _shift_the_wind(world, -8.0)
    world.run(10)
    world.submit("let fly the main lateen sheet")
    world.run(30)
    world.submit("trim sails")
    causes = []
    for _ in range(20):
        world.tick()
        mark = world.ship.extra.get(strain.LATEEN_PRESSED, {}).get("main.lateen_yard")
        causes.append(mark[0] if mark else None)
    said = _warned(_after(world, n0), "main.lateen_yard")
    assert [e.tick - said[0].tick for e in said] == [0, 10, 40], [(e.tick, e.text) for e in said]
    assert [("aback" in e.text, "lying on the mast" in e.text) for e in said] == [
        (True, False),
        (False, True),
        (True, False),
    ]
    assert None not in causes[: causes.index("aback") + 1], causes  # no cause between


def test_hove_to_she_is_not_offered_boxing_off(polacre_in_40):
    """Nudge 76, item 4: boxing off is refused hove to ("She is hove to; fill away first, or
    wear.", `BoxOffScript.check`), and the words offer only what she will take."""
    world = _from(polacre_in_40)
    ship = world.ship
    assert strain.pressed_reliefs(ship, "aback", "the mizen") == "shift the mizen or box her off"
    ship.extra["hove_to"] = True
    assert strain.pressed_reliefs(ship, "aback", "the mizen") == "shift the mizen"
    assert strain.pressed_reliefs(ship, "bad hand", "the mizen") == "shift the mizen"


def test_a_lateen_whose_shift_waits_for_hands_is_told_so_not_to_shift_it(xebec_in_50):
    """Nudge 76, item 2: the words give an order she takes as worded ("shift the foresail and
    the mainsail and the mizen", where "shift them" was refused), and say truly what the hands
    can do at once: the xebec's shifts run one after another, so a lateen warned while its own
    shift waits is told that, and what the hands are at, not to shift it. The xebec in 50 kn,
    her lateens on the bad hand, all three shifts ordered at once: the mizen warned again at
    1.65 of its rating ten minutes on, its shift waiting behind the mainsail's (measured: the
    foresail shifted 443 s on, the mainsail begun then)."""
    world = _from(xebec_in_50)
    n0 = len(world.log.all())
    _on_the_bad_hand(world)
    world.run(30)
    order = "shift the foresail and the mainsail and the mizen"
    assert world.submit(order).kind == "order.accepted"
    world.run(600)
    said = _warned(_after(world, n0), "mizzen.lateen_yard")
    assert said[0].text.endswith(
        "the mizen lying on the mast; she will carry them away: shift the mizen."
    )
    assert said[-1].text.endswith(
        "the mizen lying on the mast; she will carry them away: its shift waits its turn, the "
        "hands shifting the mainsail."
    ), [e.text for e in said]


# ---------------------------------------------------------------------------
# The lateen hulls' list, its third pass (the lead's nudge 77)
# ---------------------------------------------------------------------------


def _runner_of(*shifts):
    """A runner of shift instances for `strain._shift_waiting`: (sail id, waiting) each."""
    from types import SimpleNamespace

    evo = SimpleNamespace(id="change_lateen")
    return SimpleNamespace(
        instances=[SimpleNamespace(evo=evo, subject_id=s, waiting=w) for s, w in shifts]
    )


def test_waits_its_turn_is_said_only_while_her_own_shift_waits_and_names_the_hands_shifting(
    xebec_file,
):
    """Nudge 77, item 4: "its shift waits its turn" is not said while her own shift runs, and
    the hands named are those shifting, not another shift waiting too."""
    ship = load_ship(xebec_file)
    ship.extra["evolutions"] = _runner_of(("mizzen.lateen", False))
    assert strain._shift_waiting(ship, "mizzen.lateen") is None  # her own shift runs
    ship.extra["evolutions"] = _runner_of(
        ("main.lateen", False), ("fore.lateen", True), ("mizzen.lateen", True)
    )
    assert strain._shift_waiting(ship, "mizzen.lateen") == (
        "its shift waits its turn, the hands shifting the mainsail"
    )
    ship.extra["evolutions"] = _runner_of(("fore.lateen", True), ("mizzen.lateen", True))
    assert strain._shift_waiting(ship, "mizzen.lateen") == "its shift waits its turn"


def test_a_relief_that_waits_behind_work_on_its_sail_is_said_to_wait(tmp_path_factory):
    """Nudge 77, item 3: a relief named was not at once. The tartane in 40 kn, her lateens held
    aback (each yard and its cloth on the weather side of its mast) while her watch is still at
    her trims, the last of the mainsail's waiting: her main yard warned, "... shift the mainsail
    or box her off when the hands are done trimming the mainsail.". Moved (the lead's nudge
    108): the scene put her lateens on the bad hand at once, and the trim of the mainsail begun
    after cleared its sheet's side and held it aback, which made the warning; that trim keeps
    the side now, and on the bad hand alone the yard warns from 45 kn (A1d). Held aback, 120 s
    on, the line is the same."""
    world = _from(_rated_and_settled(tartane_probe_doc(), tmp_path_factory, 40.0, 600))
    world.run(120)
    n0 = len(world.log.all())
    for sl in world.ship.sails.values():
        if sl.cls == "lateen":
            sl.lug_side = "starboard"  # the yard on the weather side of its mast
            yard_trim.set_sheet_angle(world.ship, sl, sl.sheet_angle, "starboard")  # aback
    world.run(160)
    said = [e.text for e in _warned(_after(world, n0), "main.lateen_yard")]
    assert any(
        s.endswith(
            "shift the mainsail or box her off when the hands are done trimming the mainsail."
        )
        for s in said
    ), said


def test_coming_to_she_is_not_offered_boxing_off_and_a_box_given_waits_its_turn(polacre_in_40):
    """Nudge 77, item 3: `box her off` was offered while a heave-to was in hand. Coming to, the
    words offer only the shift (`scripts.heave_to_in_hand`). A box given then is taken and waits
    behind the heave-to, as on the trunk, to begin if it fails (the lead's ruling at nudge 86;
    the third pass refused it at the order, "She is heaving to; she will not box off while she
    comes to.", which was not true of a heave-to failing).

    Moved by the lead's nudge 232, rule 3: in 40 kn the heave-to close-reefs her main topsail as
    it is set, and begins when the reef is in (531 s after the order); waiting for it she is not
    coming to, and the box is offered as before the order (`heave_to_in_hand`: a heave-to waiting
    to begin is not in hand). The words are read as it begins. Before, it began 2 s after the
    order."""
    world = _from(polacre_in_40)
    ship = world.ship
    _shift_the_wind(world, -8.0)
    world.run(5)
    assert strain.pressed_reliefs(ship, "aback", "the mizen") == "shift the mizen or box her off"
    assert world.submit("heave to").kind == "order.accepted"
    world.run(2)
    assert not scripts.heave_to_in_hand(ship)
    assert strain.pressed_reliefs(ship, "aback", "the mizen") == "shift the mizen or box her off"
    for _ in range(900):
        world.tick()
        if scripts.heave_to_in_hand(ship):
            break
    else:
        raise AssertionError("the heave-to not begun in 900 s")
    assert strain.pressed_reliefs(ship, "aback", "the mizen") == "shift the mizen"
    n0 = len(world.log.all())
    assert world.submit("box her off").kind == "order.accepted"
    world.run(2)
    assert "'Box off' will follow 'heave to', which the hands are still at." in [
        e.text for e in _after(world, n0)
    ]


def test_the_bows_list_in_her_sails_order_is_taken_as_said(xebec):
    """Nudge 77, item 5: the bow's line names her sails from forward aft as a seaman lists three
    things (`scripts.sails_listed`), and the order it gives is taken as said: "shift the
    foresail, the mainsail and the mizen", where a list with commas was refused. A side after a
    comma is the grammar's side as before."""
    world = _from(xebec)
    lateens = [world.ship.sails[i] for i in ("mizzen.lateen", "main.lateen", "fore.lateen")]
    assert scripts.sails_listed(world.ship, lateens) == "the foresail, the mainsail and the mizen"
    assert scripts.sails_listed(world.ship, lateens[:2]) == "the mainsail and the mizen"
    _on_the_bad_hand(world)
    world.run(5)
    r = world.submit("shift the foresail, the mainsail and the mizen")
    assert r.kind == "order.accepted", r.text
    assert r.text == "Order: shift the foresail, the mainsail and the mizen."


def _at_sea(path: str, knots: float = 15.0):
    sc = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=knots,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=270.0,
        ship_speed_kn=5.0,
    )
    world = make_world(7, path, sc)
    world.submit("set plain sail")
    world.run(600)
    return world


@pytest.mark.parametrize(
    ("path", "first", "said"),
    [
        ("data/ships/frigate-36.yaml", "heave to", ["Belayed boxing off: she is hove to."]),
        (
            "data/ships/seventy-four.yaml",
            "lie a-try",
            [
                "Belayed boxing off: she is hove to.",
                "Piped down; the starboard watch has the deck.",
            ],
        ),
    ],
)
def test_on_a_committed_ship_a_box_given_while_she_comes_to_is_belayed_when_she_is_hove_to(
    path, first, said
):
    """Nudges 79 and 86: on the trunk, `box her off` given while she comes to was taken, waited,
    and failed once she was hove to ("Could not box her off: She is hove to; fill away first, or
    wear.", the frigate 172 s on, the 74 lying a-try 280 s on, her hands kept up). The third pass
    refused it at the order; by the lead's ruling at nudge 86 it is taken and waits as before,
    and, she hove to, it is belayed then and said so, and all hands up for it are piped down (the
    74's lie a-try called them; the frigate's heave-to called none)."""
    world = _at_sea(path)
    n0 = len(world.log.all())
    assert world.submit(first).kind == "order.accepted"
    world.run(1)
    assert world.submit("box her off").kind == "order.accepted"
    world.run(400)
    ends = ("work.belayed", "crew.piped_down", "evolution.failed", "ship.boxed_off")
    assert [e.text for e in _after(world, n0) if e.kind in ends] == said


def test_on_a_committed_ship_with_no_head_yards_a_box_given_while_she_comes_to_is_refused():
    """Nudge 79, the declaration: the lugger's box given while she comes to was taken, waited, and
    failed 82 s on, "Could not box her off: She has no head yards to brace abox.". It can never be
    done, and is refused at the order with that reason (kept at the lead's ruling of nudge 86)."""
    world = _at_sea("data/ships/lugger.yaml")
    assert world.submit("heave to").kind == "order.accepted"
    world.run(1)
    r = world.submit("box her off")
    assert r.kind == "order.rejected" and r.text.endswith("She has no head yards to brace abox.")


def test_a_box_given_behind_a_heave_to_still_waiting_is_belayed_when_she_comes_to():
    """The lead's ruling at nudge 86: a box given while a heave-to or lie a-try is in hand or
    still waiting waits behind it, to begin if it fails. The frigate wearing, `heave to` and the
    box given behind the wear, each waiting: worn 379 s on, hove to 566 s on, and the box belayed
    then and said so, all hands piped down. On the trunk: "Could not box her off: She is hove to;
    fill away first, or wear.", the hands kept up."""
    world = _at_sea("data/ships/frigate-36.yaml")
    n0 = len(world.log.all())
    for order in ("wear ship", "heave to", "box her off"):
        assert world.submit(order).kind == "order.accepted", order
        world.run(1)
    world.run(700)
    ends = ("work.belayed", "crew.piped_down", "evolution.failed", "ship.boxed_off")
    assert [e.text for e in _after(world, n0) if e.kind in ends] == [
        "Belayed boxing off: she is hove to.",
        "Piped down; the starboard watch has the deck.",
    ]


def test_a_box_given_while_her_heave_to_fails_begins_when_it_fails_and_boxes_her_off():
    """The lead's nudge 86, the reader's finding: a box given while a heave-to was failing saved
    her on the trunk, and the third pass refused it ("She is heaving to; she will not box off
    while she comes to."), leaving her aback with her helm amidships. Its purpose: a box given
    while a heave-to is failing waits, begins the second the heave-to fails, and boxes her off.

    Re-aimed by package 133 (carried faults 27 and 32; the lead's ruling of 2026-12-04), the
    brig in 12 kn. Old: `set plain sail`, 600 s, `heave to`, the wind four points onto her bow
    20 s on, the box given 60 s on: her heave-to failed 600 s on and "Boxed her off; braced
    sharp up on the larboard tack, full and by." 709 s on. Those orders no longer make a failing
    heave-to: the watch braces her yards for the course at 173 s, her main topsail is set at 839
    s for 433, the heave-to waits for it and begins with her spanker set and kept, and she lies
    to (931 s), the box belayed. New: her plain sail all set first (300 s more, nothing of her
    sail in hand) and the wind six points onto her bow: the box taken and waiting ("'Box off'
    will follow 'heave to', ..."), her heave-to failed 600 s on ("Could not heave to: she would
    not lie to on the starboard tack, ..."), the box begun that second, and "Boxed her off;
    braced sharp up on the larboard tack, full and by." 708 s on. (Why six points: with her
    plain sail all set, at four points she lies to 187 s after the order and the box is
    belayed; at five she fails as at six, the same 600 and 708 s; a reader's measure.)"""
    world = _at_sea("data/ships/brig.yaml", 12.0)
    world.run(300)
    runner = world.ship.extra["evolutions"]
    assert not [i for i in runner.instances if i.evo.verb == "set"]
    n0, t0 = len(world.log.all()), world.clock.tick
    assert world.submit("heave to").kind == "order.accepted"
    world.run(20)
    _shift_the_wind(world, -6.0)
    world.run(40)
    assert world.submit("box her off").kind == "order.accepted"
    world.run(2)
    waits = [e.text for e in _after(world, n0) if e.kind == "evolution.waiting"]
    assert waits == ["'Box off' will follow 'heave to', which the hands are still at."]
    box = next(i for i in runner.instances if i.evo.id == "box_off")
    for _ in range(537):  # to the second before her heave-to fails
        assert box.waiting and "hove_to" not in world.ship.extra
        world.tick()
    world.run(161)
    after = _after(world, n0)
    failed = [e for e in after if e.kind == "evolution.failed"]
    boxed = [e for e in after if e.kind == "ship.boxed_off"]
    assert [e.text[:15] for e in failed] == ["Could not heave"], [e.text for e in failed]
    assert failed[0].tick - t0 == 600
    begun = [e for e in after if e.kind == "evolution.started" and e.text.startswith("Box her")]
    assert [e.tick for e in begun] == [failed[0].tick], [(e.tick - t0, e.text) for e in begun]
    assert [(e.tick - t0, e.text) for e in boxed] == [
        (708, "Boxed her off; braced sharp up on the larboard tack, full and by.")
    ]


def test_a_box_behind_a_lie_a_try_that_fails_its_own_check_is_still_carried_out():
    """Nudge 79, the declaration: a heave-to or lie a-try given and still waiting to begin is not
    `heave_to_in_hand`, for it may fail its own check, and a box behind it is wanted then. The
    merchant brig, her main topsail not set and no one having ordered it: `lie a-try` taken,
    waiting behind her foresail in hand, and failed 57 s on ("Could not bring her to: The main
    topsail is not set; ..."); the box behind it carried out, "Boxed her off; braced sharp up on
    the starboard tack, full and by." (170 s on), as before.

    The fixture alone re-aimed by package 133 (the lead's word of 2026-12-04), both assertions
    as they were. Old: the brig ten minutes into `set plain sail`, her main topsail's setting
    ordered and waiting, the `lie a-try` failed 114 s on. That fixture was a fault of its own
    (the order taken, then refused for want of the one sail it had left waiting), now mended: a
    `lie a-try` whose topsail has been ordered waits for it, and does not fail. New: the same
    brig, wind and way, `set the foresail` alone and five minutes run."""
    sc = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=15.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=270.0,
        ship_speed_kn=5.0,
    )
    world = make_world(7, "data/ships/merchant-brig.yaml", sc)
    world.submit("set the foresail")
    world.run(300)
    n0 = len(world.log.all())
    assert world.submit("lie a-try").kind == "order.accepted"
    world.run(1)
    assert world.submit("box her off").kind == "order.accepted"
    world.run(300)
    kinds = [e.kind for e in _after(world, n0)]
    assert "ship.boxed_off" in kinds and "evolution.failed" in kinds


def test_within_one_cause_a_yard_risen_to_dire_is_warned_before_it_goes(xebec_in_40):
    """Nudge 77, item 2, by package 127's rule (`strain.warning_due`): a lateen's yard warned
    "working" in its cause and risen past 1.5 within the ten minutes was not warned again, and
    carried away (the lead's reader: the xebec's main yard, 334 s after its shift's order,
    warned before the order alone). The xebec in 40 kn, the wind through her bow, her sheets let
    fly onto the bad hand (the mizzen yard warned "working" at 1.05), the wind then to 56 kn:
    warned "bending like whips ... she will carry them away" at 1.77 as it rises past 1.5, before
    its loss (measured in the like run of `n60l/seq.py`: warned 88 s after "working", lost 467 s
    after it). Before, the loss with no second line."""
    world = _from(xebec_in_40)
    _shift_the_wind(world, -8.0)
    world.run(10)
    for mast in ("fore", "main", "mizzen"):
        world.submit(f"let fly the {mast} lateen sheet")
        world.run(1)
    n0 = len(world.log.all())
    world.run(87)
    world.wind.follow(world.wind.base_direction, units.knots_to_ms(56.0))
    world.scenario.wind_speed_kn = 56.0
    world.run(600)
    after = _after(world, n0)
    said = _warned(after, "mizzen.lateen_yard")
    gone = [
        e.tick for e in after if e.kind == "spar.carried_away" and e.subject == "mizzen.lateen_yard"
    ]
    dire = [e for e in said if e.data["ratio"] > strain.CARRY_AWAY_RATIO]
    assert dire and "lying on the mast; she will carry them away" in dire[0].text, [
        e.text for e in said
    ]
    assert not gone or dire[0].tick < gone[0]


def test_a_cause_given_way_and_come_again_is_warned_dire_again_within_the_ten_minutes(xebec_in_50):
    """The lead's nudge 84, on nudge 83's open line: a whole lateen's cause that gives way to
    another and comes again begins its dire count afresh, as its lesser one does
    (`strain._causes_come`, package 127's `last_dire_s`). The xebec in 50 kn, her lateens put on
    the bad hand, each yard warned dire "lying on the mast" at once; the wind eight points through
    her bow 20 s on, each warned dire "aback against the mast"; the wind back 40 s after, the bad
    hand come again: each warned "working ... lying on the mast", then dire again as it passes 1.5
    (measured in the like run of `n83/seqsev.py`: at 1.51, 55 s after the wind came back). With
    the dire count kept from the cause's first time, nothing more to the run's end, the yards at
    1.57 to 1.60."""
    world = _from(xebec_in_50)
    _on_the_bad_hand(world)
    world.run(20)
    _shift_the_wind(world, -8.0)
    world.run(40)
    n0 = len(world.log.all())
    _shift_the_wind(world, 8.0)
    world.run(240)
    said = _warned(_after(world, n0), "main.lateen_yard")
    dire = [e for e in said if e.data["ratio"] > strain.CARRY_AWAY_RATIO]
    assert dire and "lying on the mast; she will carry it away" in dire[0].text, [
        e.text for e in said
    ]


# ---------------------------------------------------------------------------
# What the client is served (the lead's nudge 88, item 2): a lateen changed round its mast
# ---------------------------------------------------------------------------


def _served_shifting(world) -> list[str]:
    return [sl["id"] for sl in queries.snapshot(world)["sails"] if sl.get("shifting")]


def _shifting_spans(world, seconds: int, at: int = 0) -> dict[str, tuple[int, int]]:
    """Each sail served `shifting`, its first and last second of it, counted from `at`."""
    spans: dict[str, tuple[int, int]] = {}
    for i in range(seconds):
        world.tick()
        for sid in _served_shifting(world):
            first = spans.get(sid, (at + i + 1,))[0]
            spans[sid] = (first, at + i + 1)
    return spans


def _shifted_at(world, n0: int, t0: int) -> dict[str, int]:
    names = {"fore.lateen": "foresail", "main.lateen": "mainsail", "mizzen.lateen": "mizen"}
    return {
        sid: next(
            e.tick - t0
            for e in _after(world, n0)
            if e.text == f"Shifted the {name}; it stands to leeward of the mast."
        )
        for sid, name in names.items()
    }


def test_a_lateen_shifted_in_a_tack_is_served_shifting_from_its_change_begun_until_it_is_set(
    xebec,
):
    """The xebec probe tacked (seed 7, 15 kn): each yard served `shifting` on the snapshot's sail
    from the line that begins the change (+44 s) to the second before its own "Shifted" (the
    mizen +151 s, the foresail +227 s, the mainsail +248 s), in its gear meanwhile as before;
    before and after, no sail is. Old: no key, each yard served only `in_the_gear` while it was
    shifted, as a lateen brailed up is (the lead's nudge 88, item 2)."""
    world = _from(xebec)
    n0, t0 = len(world.log.all()), world.clock.tick
    assert _served_shifting(world) == []
    world.submit("tack ship")
    spans = _shifting_spans(world, 100)
    sails = {sl["id"]: sl for sl in queries.snapshot(world)["sails"]}
    assert {sid: sails[sid]["state"] for sid in XEBEC_LATEENS} == dict.fromkeys(
        XEBEC_LATEENS, "in_the_gear"
    )
    spans.update(
        {sid: (spans[sid][0], b) for sid, (_, b) in _shifting_spans(world, 300, 100).items()}
    )
    begun = next(e.tick - t0 for e in _after(world, n0) if e.text.startswith("Shift the main"))
    done = _shifted_at(world, n0, t0)
    assert spans == {sid: (begun, done[sid] - 1) for sid in XEBEC_LATEENS}
    assert spans == {
        "fore.lateen": (44, 226),
        "main.lateen": (44, 247),
        "mizzen.lateen": (44, 150),
    }
    assert world.ship.dyn.tack == "larboard" and _served_shifting(world) == []


def test_a_lateen_brailed_up_is_served_in_its_gear_and_never_shifting(xebec):
    """Its mizen taken in before the tack, brailed up in its gear: never served `shifting`, through
    the tack, while the foresail and the mainsail are from their change begun (+47 s) until each
    is set (+229 s, +251 s)."""
    world = _from(xebec)
    world.submit("take in the mizen")
    world.run(120)
    mizen = world.ship.sails["mizzen.lateen"]
    assert mizen.state is SailState.IN_THE_GEAR and _served_shifting(world) == []
    world.submit("tack ship")
    spans = _shifting_spans(world, 400)
    assert spans == {"fore.lateen": (47, 228), "main.lateen": (47, 250)}
    assert mizen.state is SailState.IN_THE_GEAR


def test_a_lateen_shifted_by_itself_or_handed_on_by_a_belay_is_served_shifting_until_set(xebec):
    """`shift the mainsail` by itself: served `shifting` from the order's next second until the
    second before "Shifted the mainsail" (+347 s). A tack belayed at +100 s, its yards' change
    begun and handed on (`Script.handed_on`): each still served until it is set, at the seconds
    the tack would have set it (+151, +227, +248 s)."""
    world = _from(xebec)
    world.submit("tack ship and leave the lateens")
    world.run(300)
    n0, t0 = len(world.log.all()), world.clock.tick
    world.submit("shift the mainsail")
    spans = _shifting_spans(world, 600)
    shifted = next(e.tick - t0 for e in _after(world, n0) if e.kind == "sail.dipped")
    assert spans == {"main.lateen": (1, shifted - 1)} and shifted == 347
    world = _from(xebec)
    n0, t0 = len(world.log.all()), world.clock.tick
    world.submit("tack ship")
    world.run(100)
    assert world.submit("belay that").kind == "work.belayed"
    spans = _shifting_spans(world, 400, 100)
    done = _shifted_at(world, n0, t0)
    assert spans == {sid: (101, done[sid] - 1) for sid in XEBEC_LATEENS}
    assert done == {"fore.lateen": 227, "main.lateen": 248, "mizzen.lateen": 151}


def test_a_lateen_is_served_shifting_only_from_work_in_hand_not_waiting_held_or_ended(xebec):
    """The lead's nudge 105, item 3 (its reader's changed copy that lived: `shifting` read from
    waiting or idle work). `scripts.lateens_shifting` serves a lateen shifting only from work in
    hand: the xebec's `shift the mainsail` by itself, 100 s into its change, is served; the same
    work waiting, lying held with its hands let go (`Runner._hold`'s `paused`), or no longer
    running, is not, its yard left in its gear. Before, lying held it was served shifting."""
    world = _from(xebec)
    world.submit("tack ship and leave the lateens")
    world.run(300)
    assert world.submit("shift the mainsail").kind == "order.accepted"
    world.run(100)
    ship = world.ship
    (inst,) = [i for i in ship.extra["evolutions"].instances if i.evo.id == "change_lateen"]
    assert ship.sails["main.lateen"].state is SailState.IN_THE_GEAR
    assert scripts.lateens_shifting(ship) == {"main.lateen"}
    for field, value in (("waiting", True), ("paused", True)):
        setattr(inst, field, value)
        assert scripts.lateens_shifting(ship) == set(), field
        setattr(inst, field, False)
    inst.script.status = "done"
    assert scripts.lateens_shifting(ship) == set()
    inst.script.status = "running"
    assert scripts.lateens_shifting(ship) == {"main.lateen"}


# ---------------------------------------------------------------------------
# Filled away and not paying off by herself, a whole lateen hull casts her head (nudges 104, 107)
# ---------------------------------------------------------------------------


def _hove_to_by_night(tmp_path, clr_x_m: float, knots: float, sternway: bool = True):
    """The tartane probe, her lateens dipping, at the balance `clr_x_m` (her file's is 2.0 m, the
    cutter's -0.4): by night (02:00), seed 7, the wind from the north at `knots`, steady; plain
    sail close-hauled on the starboard tack and trimmed, then hove to 1,500 s; sternway put on her
    (0.8 kn) where she has less: the lead's nudge 107's matrix, and its scan of her balance."""
    doc = _dipping(tartane_probe_doc())
    doc["hull"]["clr_x_m"] = clr_x_m
    path = write_ship(doc, tmp_path, f"tartane-{clr_x_m}")
    scenario = Scenario(
        start_time=datetime(1805, 6, 12, 2, 0),
        wind_from_deg=0.0,
        wind_speed_kn=knots,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=3.0,
    )
    world = make_world(7, path, scenario)
    world.submit("set plain sail")
    world.run(600)
    world.submit("trim sails")
    world.run(300)
    world.submit("heave to")
    world.run(1500)
    assert "hove_to" in world.ship.extra
    if sternway:
        world.ship.dyn.u = min(world.ship.dyn.u, -0.4)
    return world


def _filled_until_cast(world, seconds: int = 900) -> int:
    """`fill away`, then her seconds till her watch casts her head, at most `seconds`."""
    assert world.submit("fill away").kind == "order.accepted"
    for t in range(1, seconds + 1):
        world.tick()
        if scripts.LATEEN_CAST in world.ship.extra:
            return t
    raise AssertionError(f"not cast in {seconds} s")


def _cast_lines(world, n0: int) -> list[str]:
    return [
        e.text
        for e in _after(world, n0)
        if e.kind == "helm.order" and not e.text.startswith("Hauled aft the head sheets")
    ]


def test_filled_away_and_not_paying_off_by_herself_a_lateen_hull_casts_her_head(tmp_path):
    """The lead's nudges 104 and 107 (the tartane's report §18.4: hove to by night and filled
    away, her file was under way in one road of four, lying 40 degrees off with steady sternway).
    Filled away, come up to the wind under steerage way and two minutes without bettering her
    way, her watch casts her head: her jibs' sheets held to windward, her aftermost lateen's eased
    right off, the helm tended. Her jibs are drawn when she has cast; her mizen trimmed with
    steerage way, or at seven minutes as she lies; each given back the trim it had; her helm her
    course again, and the cast's mark gone. The probe at a balance of a metre in 3.5 knots, by
    night, sternway on her: cast at 287 s, the jibs drawn at 582, the mizen at 706, and on her
    course close-hauled at 1.5 knots at 1,200 s (the lead's nudge 132, item 3: her lateens
    trimmed to the wind as she was hove to; old, 292, 601 and 711 s)."""
    world = _hove_to_by_night(tmp_path, 1.0, 3.5)
    ship = world.ship
    n0 = len(world.log.all())
    course = ship.dyn.target_heading
    assert _filled_until_cast(world) == 287
    jibs, eased = scripts._cast_sails(ship)
    assert [sl.id for sl in eased] == ["mizzen.lateen"] and len(jibs) == 2
    kept = dict(ship.extra[scripts.LATEEN_CAST]["sheets"])
    for sl in jibs:
        assert yard_trim.read_sheet(ship, sl).held_to_windward, sl.id
    mizen = ship.sails["mizzen.lateen"]
    assert mizen.sheet_angle == pytest.approx(yard_trim.sheet_geometry(ship, mizen).ceiling)
    world.run(1200 - 287)  # to 1,200 s from the fill away, as before
    assert _cast_lines(world, n0) == [
        "She comes up to the wind with no way on her; cast her head: the foresail and the jib "
        "sheet to windward and ease off the mizen sheet; the helm a-lee.",
        "She has cast; draw the foresail and the jib.",
        "She has not gathered steerage way; trim the mizen as she lies.",
    ]
    assert scripts.LATEEN_CAST not in ship.extra
    for sl in [*jibs, mizen]:
        assert not yard_trim.read_sheet(ship, sl).held_to_windward, sl.id
        assert sl.sheet_angle == pytest.approx(kept[sl.id], abs=1e-6), sl.id
    assert ship.dyn.helm_mode is HelmMode.HEADING and ship.dyn.target_heading == course
    off = abs(units.rad_to_deg(units.wrap_pi(world.wind.direction_from - ship.dyn.heading)))
    assert off == pytest.approx(67.5, abs=0.1)  # old 67.3
    assert units.ms_to_knots(ship.dyn.u) == pytest.approx(1.5, abs=0.01)


def test_a_cast_her_head_will_not_answer_is_left_off_as_she_lies_and_never_begun_again(tmp_path):
    """The lead's nudge 107: the give-up fires, in words true of why she stops, and leaves her as
    a seaman would. The probe at a balance of 1.25 m in three knots: cast at 323 s (old 316: her
    lateens trimmed to the wind as she was hove to, the lead's nudge 132, item 3), her head not
    fallen off a point further in two minutes, "She will not cast", each sheet given back as she
    lies and her helm her course; and her head never cast again, once a fill away (at 900 s on, in
    the same hunting cycle in irons as without the cast)."""
    world = _hove_to_by_night(tmp_path, 1.25, 3.0)
    ship = world.ship
    n0 = len(world.log.all())
    course = ship.dyn.target_heading
    assert _filled_until_cast(world) == 323
    kept = dict(ship.extra[scripts.LATEEN_CAST]["sheets"])
    for _ in range(400):
        world.tick()
        if scripts.LATEEN_CAST not in ship.extra:
            break
    assert world.clock.tick - world.log.all()[n0].tick == 580
    assert _cast_lines(world, n0) == [
        "She comes up to the wind with no way on her; cast her head: the foresail and the jib "
        "sheet to windward and ease off the mizen sheet; the helm a-lee.",
        "She will not cast; draw the foresail and the jib and trim the mizen as she lies.",
    ]
    for sid, angle in kept.items():
        assert not yard_trim.read_sheet(ship, ship.sails[sid]).held_to_windward, sid
        assert ship.sails[sid].sheet_angle == pytest.approx(angle, abs=1e-6), sid
    assert ship.dyn.helm_mode is HelmMode.HEADING and ship.dyn.target_heading == course
    assert ship.extra[scripts.FILLED_WATCH]["cast"] is True
    for _ in range(600):
        world.tick()
        assert scripts.LATEEN_CAST not in ship.extra
    assert len(_cast_lines(world, n0)) == 2


def test_filled_away_and_gathering_way_by_herself_a_lateen_hull_is_let_be(tmp_path):
    """The lead's nudge 107: "She casts when she isn't paying off by herself, not merely because
    her way is under a knot." The probe at a balance of 1.5 m in six knots comes up to the wind
    with under a knot on her at 223 s and is watched; she betters her way by a twentieth of a knot
    within each two minutes, is watched afresh each time, and gathers way to her course: never
    cast, as on the trunk, and close-hauled at 2.65 knots at 1,200 s. Cast as soon as she came up,
    as built before, her file's balance (2.0 m) was held aback while she gathered way. At that
    balance in six knots she is not hove to since the lead's nudge 132, item 3: she forereaches,
    and is told so (old: 2.0 m, watched at 232 s, 2.63 knots)."""
    world = _hove_to_by_night(tmp_path, 1.5, 6.0, sternway=False)
    ship = world.ship
    n0 = len(world.log.all())
    assert world.submit("fill away").kind == "order.accepted"
    watched, renewed, last = None, 0, None
    for t in range(1, 1201):
        world.tick()
        assert scripts.LATEEN_CAST not in ship.extra
        watch = ship.extra.get(scripts.FILLED_WATCH)
        seen = watch.get("luffed") if isinstance(watch, dict) else None
        if isinstance(seen, dict):
            watched = watched or t
            renewed += last is not None and seen["t"] != last
            last = seen["t"]
    assert watched == 223 and renewed >= 10
    assert _cast_lines(world, n0) == []
    assert units.ms_to_knots(ship.dyn.u) == pytest.approx(2.65, abs=0.01)


def test_a_cast_is_left_off_for_a_heave_to_and_a_tack_without_way_is_refused(tmp_path):
    """The lead's nudge 107, item 5: what a player gets for orders given during a cast (the scene
    of the first test, 20 s into it). `tack ship` is refused at the order for want of way, as at
    any time, and the cast goes on; `fill away` again is refused, she being filled away. `heave to`
    is begun at once, the cast left off before its first step and said, each sheet given back its
    trim and her helm her course, so that the heave-to backs her foresail itself, as with no cast,
    and trims her lateens to the wind itself, as with no cast (the lead's nudge 132, item 3: the
    mizen's sheet 0.165 rad, where before it kept the 0.346 given back). Left off after its first
    step, the backed foresail was given back drawn."""
    world = _hove_to_by_night(tmp_path, 1.0, 3.5)
    ship = world.ship
    _filled_until_cast(world)
    world.run(20)
    settled = replay.checkpoint_bytes(world)
    tack = world.submit("tack ship")
    assert tack.kind == "order.rejected" and "not way enough on her to stay" in tack.text
    again = world.submit("fill away")
    assert again.kind == "order.rejected" and again.text.endswith("She is not hove to.")
    world.tick()
    assert scripts.LATEEN_CAST in ship.extra
    world = _from(settled)
    ship = world.ship
    kept = dict(ship.extra[scripts.LATEEN_CAST]["sheets"])
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    world.tick()
    assert scripts.LATEEN_CAST not in ship.extra
    assert [(e.kind, e.text) for e in _after(world, n0)][1:4] == [
        ("helm.order", "Left off casting her head; her sheets as before she was cast."),
        ("evolution.step", "The foresail sheet to windward; braced the topsail aback; helm a-lee."),
        ("evolution.step", "Trimmed the mainsail and the mizen sheets to the wind."),
    ]
    assert set(kept) == {"fore.staysail", "jib", "mizzen.lateen"}
    assert yard_trim.read_sheet(ship, ship.sails["fore.staysail"]).held_to_windward
    jib, mizen = ship.sails["jib"], ship.sails["mizzen.lateen"]
    assert not yard_trim.read_sheet(ship, jib).held_to_windward
    assert jib.sheet_angle == pytest.approx(kept["jib"], abs=1e-6)
    assert not yard_trim.read_sheet(ship, mizen).held_to_windward
    assert mizen.sheet_angle == pytest.approx(0.16464617498991008, abs=1e-6)


@pytest.fixture(scope="module")
def cast_twenty_seconds_in(tmp_path_factory) -> bytes:
    """The scene of the cast's first test, 20 s into its cast: the reader's probe."""
    world = _hove_to_by_night(tmp_path_factory.mktemp("cast"), 1.0, 3.5)
    _filled_until_cast(world)
    world.run(20)
    return replay.checkpoint_bytes(world)


# The tartane probe's running sheets, braces, halyards and tacks by their names, every one of
# them (`test_the_cast_orders_name_every_sheet_brace_and_halyard_she_has`), and her sails'.
CAST_LINES = (
    "starboard topsail sheet",
    "larboard topsail sheet",
    "starboard topsail brace",
    "larboard topsail brace",
    "topsail halyard",
    "fore staysail halyard",
    "starboard fore staysail sheet",
    "larboard fore staysail sheet",
    "jib halyard",
    "starboard jib sheet",
    "larboard jib sheet",
    "storm jib halyard",
    "starboard storm jib sheet",
    "larboard storm jib sheet",
    "main lateen yard jeers",
    "main lateen sheet",
    "main lateen tack",
    "mizzen lateen yard jeers",
    "mizzen lateen sheet",
    "mizzen lateen tack",
)
CAST_SAILS = ("topsail", "fore staysail", "jib", "storm jib", "main lateen", "mizzen lateen")
CAST_ORDERS = (
    # every helm order
    "steer west",
    "steer 300",
    "come up a point",
    "bear away two points",
    "keep her full",
    "full and by",
    "steady",
    "meet her",
    "right the helm",
    "helm a lee",
    "helm a weather",
    # every sheet, brace, halyard and tack by its name, and each sail's sheet by the sail's
    *(f"{verb} the {line}" for line in CAST_LINES for verb in ("haul", "ease", "check", "let go")),
    *(f"belay the {line}" for line in CAST_LINES),
    *(
        f"{verb} the {sail} sheet{tail}"
        for sail in (*CAST_SAILS, "mizen")
        for verb, tail in (
            ("haul aft", ""),
            ("ease", ""),
            ("check", ""),
            ("let go", ""),
            ("haul", " to windward"),
        )
    ),
    # the yards and the sails braced and backed
    "brace the topsail yard sharp up",
    "brace the topsail yard aback",
    "square the topsail yard",
    "back the topsail",
    "back the jib",
    "back the fore staysail",
    "brace the main lateen yard sharp up",
    "square the mizzen lateen yard",
)
# each once: "let go the mizzen lateen sheet" is the line's name and the sail's sheet's
CAST_ORDERS = tuple(dict.fromkeys(CAST_ORDERS))


def _every_mark(ship) -> dict:
    """Her helm, each line, sail and spar as they stand."""
    dyn = ship.dyn
    helm = {HelmMode.RUDDER: dyn.target_rudder, HelmMode.HEADING: dyn.target_heading}
    marks: dict = {"helm": (dyn.helm_mode, helm.get(dyn.helm_mode))}
    marks |= {i: (ln.hauled, ln.state, ln.held_side) for i, ln in ship.lines.items()}
    marks |= {i: sl.state for i, sl in ship.sails.items()}
    return marks | {i: sp.brace_angle for i, sp in ship.spars.items()}


def test_the_cast_orders_name_every_sheet_brace_and_halyard_she_has(cast_twenty_seconds_in):
    from freesail.orders import resolve

    ship = _from(cast_twenty_seconds_in).ship
    running = {
        resolve.display_name(ship, i)
        for i, ln in ship.lines.items()
        if ln.cls in ("sheet", "brace", "halyard", "tack") and not ln.is_standing
    }
    assert running == set(CAST_LINES)
    assert {resolve.display_name(ship, i) for i in ship.sails} == set(CAST_SAILS)


@pytest.mark.parametrize("words", CAST_ORDERS)
def test_truth_an_order_given_in_a_cast_is_obeyed_or_refused_never_taken_and_undone(
    cast_twenty_seconds_in, words
):
    """The reader's finding on 06b65dd: an order that acts at once, given during a cast, was
    answered and then undone (the probe at a balance of a metre in 3.5 knots by night, cast at
    292 s, 20 s in: `steer west` answered and the cast kept the helm; `haul aft the mizen sheet`
    answered as done, and at 491 s the mizen put back to its trim from before the cast). Every
    helm order, and every sheet, brace, halyard and tack by its name, tried 20 s into the cast:
    refused in words, nothing of hers touched and the cast going on; or obeyed. Obeyed, an order
    that takes the helm or works a sail the cast holds leaves the cast off, said before its own
    answer, the other sails given back; any other order leaves the cast as it was. Whatever the
    order did, or the work it began did by its end, stands till the cast is done and 60 s on:
    the helm as it was ordered, and no line, sail or yard back as it was before the order."""
    world = _from(cast_twenty_seconds_in)
    ship = world.ship
    held = scripts.cast_marks(ship)
    before = _every_mark(ship)
    reply = world.submit(words)
    if reply.kind == "order.rejected":
        assert reply.data["reason"], words  # refused in words
        assert _every_mark(ship) == before and scripts.cast_marks(ship) == held, words
        return
    if scripts.LATEEN_CAST in ship.extra:
        assert scripts.cast_marks(ship) == held, words  # neither the helm nor a sail it holds
        assert "Left off casting" not in reply.text, words
    else:
        assert reply.text.startswith("Left off casting her head"), (words, reply.text)
    runner = ship.extra["evolutions"]
    for _ in range(300):
        if not runner.instances:
            break
        world.tick()  # the work the order began, done
    assert not runner.instances, words
    done = _every_mark(ship)
    changed = {k for k in done if done[k] != before[k]}
    helm = done["helm"] if "helm" in changed else None
    # a whole lateen's sheet keeps the side the wind carries its cloth over to, abaft the beam
    # (`physics.sails._carried_over_abaft_the_beam`): the main lateen held to windward, she paid
    # off past the wind's beam and it blew over to leeward, the cast not holding it
    carried = {
        i
        for i, ln in ship.lines.items()
        if ln.cls == "sheet" and yard_trim.keeps_its_side(ship.parts[ln.of])
    }

    def mark(marks: dict, k: str):
        return marks[k][:2] if k in carried else marks[k]

    for t in range(480):
        world.tick()
        now = _every_mark(ship)
        if helm is not None:
            mode, value = now["helm"]
            assert mode is helm[0] and (mode is HelmMode.FULL_AND_BY or value == helm[1]), (
                words,
                t,
                now["helm"],
            )
        undone = [k for k in changed - {"helm"} if mark(now, k) != mark(done, k)]
        assert not undone, (words, t, [(k, done[k], now[k]) for k in undone])
        if scripts.LATEEN_CAST not in ship.extra and t >= 60:
            break
    assert scripts.LATEEN_CAST not in ship.extra, words


def test_the_reader_s_two_orders_in_a_cast_stand_past_the_cast_s_end(cast_twenty_seconds_in):
    """The reader's two orders, 20 s into the cast at 292 s, out to 491 s and 300 s past it:
    `steer west` keeps her helm steering west, and `haul aft the mizen sheet` her mizen hauled
    aft. Each leaves the cast off at once, said before its answer."""
    for words, said in (
        ("steer west", "Left off casting her head; the foresail and the jib and the mizen as "),
        ("haul aft the mizen sheet", "Left off casting her head; the foresail and the jib as "),
    ):
        world = _from(cast_twenty_seconds_in)
        ship = world.ship
        reply = world.submit(words)
        assert reply.text.startswith(said + "before she was cast. "), reply.text
        mizen = ship.lines["mizzen.lateen.sheet"]
        hauled = (mizen.hauled, mizen.state)
        for _ in range(491 - 312 + 300):
            world.tick()
            assert scripts.LATEEN_CAST not in ship.extra
            if words == "steer west":
                assert ship.dyn.helm_mode is HelmMode.HEADING
                assert ship.dyn.target_heading == pytest.approx(math.radians(270.0))
            else:
                assert (mizen.hauled, mizen.state) == hauled == (1.0, LineState.BELAYED)


def test_a_head_sheet_eased_with_the_sail_held_aback_eases_the_sheet_that_holds_it(
    cast_twenty_seconds_in,
):
    """The reader's finding on 06b65dd: `ease the jib sheet`, the jib held aback by the cast, was
    refused "The larboard jib sheet is already eased right off.", the lee sheet's state and not
    why. Named without a side, an eased or checked sheet of a pair her cast holds is the one
    belayed where one only is: the weather sheet holding her. Eased a fathom, the jib still aback,
    and the cast left off for it, saying so and what draws her (the lead's nudge 132, item 2); the
    lee sheet still free."""
    world = _from(cast_twenty_seconds_in)
    ship = world.ship
    weather, lee = ship.lines["jib.sheet.starboard"], ship.lines["jib.sheet.larboard"]
    assert (weather.hauled, weather.state, lee.state) == (1.0, LineState.BELAYED, LineState.FREE)
    reply = world.submit("ease the jib sheet")
    assert reply.kind == "line.eased"
    assert reply.text == (
        "Left off casting her head; the foresail and the mizen as before she was cast; the jib is "
        "left aback, and 'let draw the jib' lets it draw. Eased the starboard jib sheet; the jib "
        "now 39° off the centreline; aback."
    )
    assert weather.hauled < 1.0 and weather.state is LineState.BELAYED
    assert lee.state is LineState.FREE
    assert yard_trim.read_sheet(ship, ship.sails["jib"]).held_to_windward


# The halyard and sheet orders on the sails the probe's cast holds (the fore staysail, the jib and
# the mizzen lateen), each by its name (the lead's nudge 132, item 2), and the lead's four
CAST_HELD_ORDERS = tuple(
    dict.fromkeys(
        (
            "ease the jib halyard",
            "ease the foresail halyard",
            "ease the jib sheet",
            "check the jib sheet",
            *(
                o
                for o in CAST_ORDERS
                if ("halyard" in o or "sheet" in o or "jeers" in o)
                and (
                    any(n in o for n in ("fore staysail", "mizzen lateen", "mizen"))
                    or ("jib" in o and "storm jib" not in o)
                )
            ),
        )
    )
)


@pytest.mark.parametrize("words", CAST_HELD_ORDERS)
def test_truth_a_sail_her_cast_held_left_aback_by_an_order_is_said_with_the_order_that_draws_it(
    cast_twenty_seconds_in, words
):
    """The lead's nudge 132, item 2: a halyard or sheet order on a sail the cast holds left that
    sail aback for good, the cast left off for the order and nobody to shift its weather sheet.
    Now, the cast left off, every sail it held that is aback is said so, with the order that
    draws it ('let draw the jib'), and that order draws it; a sail not aback is not said so. An
    order refused, or one that touches neither her helm nor a sail the cast holds, leaves the
    cast as it was and says nothing of it."""
    world = _from(cast_twenty_seconds_in)
    ship = world.ship
    held = list(ship.extra[scripts.LATEEN_CAST]["sheets"])
    assert set(held) == {"fore.staysail", "jib", "mizzen.lateen"}, held
    reply = world.submit(words)
    if scripts.LATEEN_CAST in ship.extra:
        assert "left aback" not in reply.text and "Left off casting" not in reply.text
        return
    assert reply.text.startswith("Left off casting her head"), reply.text
    aback = []
    for sid in held:
        sail = ship.sails[sid]
        name = scripts.names_of_sails(ship, [sail])
        said = f"{name} is left aback, and 'let draw {name}' lets it draw" in reply.text
        is_aback = sail.is_set and yard_trim.read_sheet(ship, sail).held_to_windward
        assert said == is_aback, (sid, said, is_aback, reply.text)
        if is_aback:
            aback.append((sail, name))
    for sail, name in aback:
        drawn = world.submit(f"let draw {name}")
        assert drawn.kind == "line.hauled", drawn.text
        assert not yard_trim.read_sheet(ship, sail).held_to_windward, name


def test_a_sheet_eased_outside_a_cast_is_the_holding_sheet_today_and_the_lee_on_a_lateen_hull(
    tmp_path,
):
    """The lead's nudge 132, item 1, re-pinned by package 133 (carried fault 42, the lead's ruling
    of 2026-12-04): the cast's rule (the belayed sheet for `ease` and `check` on a sail a cast
    holds) has not spread. Outside a cast a ship of today picks by the general rule, the sheet
    that holds the sail (`verbs._holding_sheet`), and a hull with a whole lateen by the engine's
    as it was, the lee sheet.

    The cutter hove to (no cast: today's ships have none), her fore staysail aback on its larboard
    sheet. Old, the trunk's answer word for word, the lee sheet's state: "Order not carried out
    ('ease the foresail sheet'): The starboard fore staysail sheet is already eased right off."
    New: the larboard sheet is eased and she is aback still. The cutter is run three seconds
    past the order: her heave-to now waits two for the braces the watch gave her yards for the
    course steered (carried fault 27: "'Heave to' will follow 'brace the topgallant yard'"), and
    her staysail is hauled to windward when it begins; on the trunk it began at the order, and
    the trunk's answer above is the same three seconds on.

    The tartane probe hove to by night (`_hove_to_by_night`, a metre of balance, 3.5 kn; no cast
    in hand), her fore staysail held by its starboard sheet, the larboard let go: refused with
    the larboard sheet's state, on this hash as on the trunk."""
    from tests.test_bellerophon import _hove_to_off_the_lizard

    world = _hove_to_off_the_lizard("data/ships/cutter.yaml")
    world.run(3)
    sheets = {ln.side: ln.state for ln in world.ship.sheets_of(world.ship.sails["fore.staysail"])}
    assert sheets == {"larboard": LineState.BELAYED, "starboard": LineState.FREE}
    settled = replay.checkpoint_bytes(world)
    for words in ("ease the foresail sheet", "check the foresail sheet"):
        world = _from(settled)
        assert not scripts.cast_holds(world.ship, "fore.staysail")
        reply = world.submit(words)
        assert (reply.kind, reply.text) == (
            "line.eased",
            "Eased the larboard fore staysail sheet; the fore staysail now 47° off the "
            "centreline; aback.",
        ), reply.text

    lateen = _hove_to_by_night(tmp_path, 1.0, 3.5)
    assert not scripts.cast_holds(lateen.ship, "fore.staysail")
    sheets = {ln.side: ln.state for ln in lateen.ship.sheets_of(lateen.ship.sails["fore.staysail"])}
    assert sheets == {"starboard": LineState.BELAYED, "larboard": LineState.FREE}
    settled = replay.checkpoint_bytes(lateen)
    for words in ("ease the fore staysail sheet", "check the fore staysail sheet"):
        world = _from(settled)
        reply = world.submit(words)
        assert (reply.kind, reply.text) == (
            "order.rejected",
            f"Order not carried out ('{words}'): The larboard fore staysail sheet is already "
            "eased right off.",
        ), reply.text


def test_a_whole_lateen_hull_is_watched_its_ten_minutes_past_headway_gathered_and_lost(tmp_path):
    """The lead's nudges 113 and 117 (the small hash's fifth item): on 06b65dd the fill away's
    watch ended as she gathered half a knot (`WAY_ON_KN`). Her file by night in 20 kn then lost
    it, came up into irons and was never cast: 46.4 degrees off with 0.77 kn of sternway. No
    committed file and no probe in the matrices does so, so the rule is pinned on her state: the
    probe at a balance of a metre in 3.5 kn, filled away, given half a knot of headway and then
    of sternway. She is watched still through both, each line said once, and her watch's ten
    minutes end it (`FILLED_WATCH_S`)."""
    world = _hove_to_by_night(tmp_path, 1.0, 3.5)
    ship = world.ship
    n0 = len(world.log.all())
    assert world.submit("fill away").kind == "order.accepted"
    for _ in range(600):
        world.tick()
        if scripts.FILLED_WATCH in ship.extra:
            break  # the fill away done, her watch begun
    world.run(10)
    for knots, key in ((0.6, "ahead"), (-0.6, "lost")):
        ship.dyn.u = units.knots_to_ms(knots)
        world.tick()
        watch = ship.extra.get(scripts.FILLED_WATCH)
        assert isinstance(watch, dict) and watch.get(key) is True, (knots, watch)
    for _ in range(int(scripts.FILLED_WATCH_S)):
        world.tick()
    assert scripts.FILLED_WATCH not in ship.extra
    said = [e.text for e in _after(world, n0) if e.kind == "ship.way"]
    assert [x.split(";")[0].split(" and ")[0] for x in said] == [
        "She gathers headway",
        "Filled away, she has lost her way",
    ], said


def test_filled_away_with_steerage_way_on_her_a_lateen_hull_is_filled_away_as_before(polacre):
    """The lead's nudges 104 and 107: a hull with a whole lateen set whose helm has the way to
    bear her away is filled away as she always was, her head sheets hauled aft and nothing cast.
    The polacre probe hove to forereaches at 1.3 knots when she is let fall off."""
    world = _from(polacre)
    _lain_to(world)
    n0 = len(world.log.all())
    assert world.submit("fill away").kind == "order.accepted"
    world.run(900)
    lines = [x for _, _, x in _texts(world, n0, ("helm.order", "ship.filled_away"))]
    assert lines[0] == "Hauled aft the head sheets; kept the helm a-lee to let her fall off."
    assert not [x for x in lines if "cast" in x]


SHIP_FILES = sorted(Path("data/ships").glob("*.yaml"))


@pytest.mark.parametrize("path", NO_WHOLE_LATEEN, ids=lambda p: Path(p).stem)
def test_truth_filled_away_with_no_way_on_her_no_ship_without_a_whole_lateen_casts(path):
    """The lead's nudge 107, item 1: nothing of the cast reaches a ship with no whole lateen set,
    every committed file without one (`NO_WHOLE_LATEEN`, as the guards above range: the tartane's
    two files set a whole lateen, and her cast is her report's proof, the four roads by night,
    and so do the polacre's two; old: every committed file, today's nineteen). Each in six knots
    (the brig's light airs, where the cast built for every ship moved her fill away), plain sail
    and `heave to`, then sternway put on her (0.8 kn) and `fill away`, 900 s: never cast, never
    said, and her watch's mark as it always was, with no furthest or luff of the cast's in it."""
    world = _at_sea(str(path), knots=6.0)
    world.submit("heave to")
    world.run(600)
    ship = world.ship
    assert not scripts.whole_lateens(ship)
    ship.dyn.u = min(ship.dyn.u, -0.4)
    n0 = len(world.log.all())
    world.submit("fill away")
    for _ in range(900):
        world.tick()
        assert scripts.LATEEN_CAST not in ship.extra
        watch = ship.extra.get(scripts.FILLED_WATCH)
        if isinstance(watch, dict):
            assert set(watch) <= {"t", "ahead", "tack"}, sorted(watch)
    assert not [e for e in _after(world, n0) if "cast her head" in e.text.lower()]


ANCHOR_HOIST = "Let fall! Sheet home! Hoist away the topsail. Man the bars; heave round!"


@pytest.mark.parametrize(
    ("doc", "hoist", "paid"),
    [
        (xebec_probe_doc, None, "right the helm, draw the jib."),
        (
            polacre_probe_doc,
            ANCHOR_HOIST,
            "right the helm, draw the jib, brace round the topsail yard.",
        ),
        (
            tartane_probe_doc,
            ANCHOR_HOIST,
            "right the helm, draw the jib, brace round the topsail yard.",
        ),
    ],
    ids=["xebec", "polacre", "tartane"],
)
def test_got_under_way_from_her_anchor_a_whole_lateen_hull_is_told_only_of_what_she_has(
    tmp_path, doc, hoist, paid
):
    """The lead's nudge 107, item 4: a whole lateen hull got under way from her anchor is told of
    what she carries and has set. Her cast hoists her topsail and her jib and sets no lateen:
    before, the polacre and the tartane were told "Hoist away the topsail, the main boom steadied
    over to larboard", of a boom neither has, and all three "draw the jib, haul aft the main
    sheet", the great lateen not set. Every committed file's words as they were (A2's anchor
    runs, old beside new)."""
    from tests.test_ports import CARRICK_ROAD, at_anchor_in

    world = at_anchor_in(CARRICK_ROAD, ship=str(write_ship(_dipping(doc()), tmp_path, "probe")))
    n0 = len(world.log.all())
    assert world.submit("get under way").kind == "order.accepted"
    world.run(1500)
    steps = [e.text for e in _after(world, n0) if e.kind == "evolution.step"]
    assert not [x for x in steps if "boom" in x or "main sheet" in x]
    assert hoist is None or hoist in steps
    assert [x for x in steps if x.startswith("She has paid off")] == [f"She has paid off; {paid}"]


# ---------------------------------------------------------------------------
# The lead's nudge 108: a whole lateen's set and its trim, from the tartane's report §22
# ---------------------------------------------------------------------------


def _tacked_leaving_the_lateens(tmp_path, doc=tartane_probe_doc):
    """The probe by the wind in 15 kn on the starboard tack, then `tack ship and leave the
    lateens`: on the larboard tack, each whole lateen left on its mast to windward (truth
    7-684's road, her report §22.3)."""
    from tests.test_known_truths import make, run, settle

    world = make(str(write_ship(_dipping(doc()), tmp_path, "probe")), 292.5, 15.0, 5.0, seed=7)
    settle(
        world,
        ["call all hands", "set plain sail", "brace sharp up on the starboard tack"],
        sail_wait=1800,
        ticks=600,
    )
    world.submit("tack ship and leave the lateens")
    run(world, 900)
    assert world.ship.dyn.tack == "larboard"
    return world


@pytest.mark.parametrize(
    ("doc", "knots"), [(tartane_probe_doc, 5.80), (polacre_probe_doc, 4.61)], ids=["tartane", "pol"]
)
def test_trimmed_on_the_bad_hand_a_whole_lateen_is_never_sheeted_onto_its_mast(
    tmp_path, doc, knots
):
    """The lead's nudge 108, item 2 (the tartane's report §22.4: on the bad hand and trimmed every
    two minutes, she was taken aback three times in fifteen minutes). A whole lateen's sheet,
    trimmed, keeps the side it is drawn to, the lee, as `set_sheet_angle` keeps it (A1d): its
    side was cleared by the trim (`TrimSheetScript`), its cloth read on its yard's side, to
    windward, and held aback. Trimmed every two minutes, fifteen minutes: never held to
    windward, never aback, on her course. Before, the tartane probe was held so the whole fifteen
    minutes and fell from 5.72 to 2.08 knots, the polacre from 4.59 to 2.64. The polacre's square
    main is trimmed sharp by the wind (nudge 114): 4.61 knots, where it was braced in to the
    lift's peak at 4.40."""
    from tests.test_known_truths import knots as speed
    from tests.test_known_truths import off_wind

    world = _tacked_leaving_the_lateens(tmp_path, doc)
    ship = world.ship
    lateens = [sl for sl in ship.sails.values() if yard_trim.keeps_its_side(sl) and sl.is_set]
    assert lateens and all(sl.lug_side == "larboard" for sl in lateens)  # to windward
    n0 = len(world.log.all())
    for t in range(900):
        if t % 120 == 0:
            world.submit("trim sails")
        world.tick()
        for sl in lateens:
            assert not yard_trim.read_sheet(ship, sl).held_to_windward, (t, sl.id)
    assert not [e for e in _after(world, n0) if e.kind == "ship.aback"]
    assert off_wind(world) == pytest.approx(67.5, abs=0.1)
    assert speed(world) == pytest.approx(knots, abs=0.01)


@pytest.mark.parametrize(
    ("doc", "knots", "untrimmed"),
    [(tartane_probe_doc, 5.78, 4.50), (polacre_probe_doc, 4.61, 4.03)],
    ids=["tartane", "pol"],
)
def test_on_the_bad_hand_her_sheets_left_on_the_old_lee_her_trim_never_takes_her_aback(
    tmp_path, doc, knots, untrimmed
):
    """The lead's nudge 167 (her report's section 35.13, the owner's preview): the bad hand come
    by the helm across her stern leaves each whole lateen's sheet eased right off and held to the
    old lee, now the weather, where the tack that leaves them leads it over (the case above).
    From there, trimmed every two minutes for fifteen minutes (`TrimSheetScript`, no side said):
    never held to windward, never aback, on her course, and faster than left untrimmed. Old: the
    trim hauled each sheet on the side it was held to, its cloth across her deck to windward: the
    tartane probe taken aback, the polacre held to windward the fifteen minutes and fallen to
    2.96 knots."""
    from tests.test_known_truths import knots as speed
    from tests.test_known_truths import off_wind

    way = {}
    for trimmed in (True, False):
        world = _tacked_leaving_the_lateens(tmp_path, doc)
        ship = world.ship
        lee = yard_trim.side_name(yard_trim.lee_side_sign(ship))
        weather = "larboard" if lee == "starboard" else "starboard"
        lateens = [sl for sl in ship.sails.values() if yard_trim.keeps_its_side(sl) and sl.is_set]
        assert lateens and all(sl.lug_side == weather for sl in lateens)
        for sl in lateens:
            for line in ship.sheets_of(sl):
                if line.side is None:
                    line.held_side, line.hauled = weather, 0.0  # as the helm's road leaves it
            yard_trim.refresh_reading(ship, sl)
        n0 = len(world.log.all())
        for t in range(900):
            if trimmed and t % 120 == 0:
                world.submit("trim sails")
            world.tick()
            for sl in lateens:
                assert not yard_trim.read_sheet(ship, sl).held_to_windward, (t, sl.id)
        assert not [e for e in _after(world, n0) if e.kind in ("ship.aback", "sail.backed")]
        assert off_wind(world) == pytest.approx(67.5, abs=0.1)
        way[trimmed] = speed(world)
    assert (way[True], way[False]) == (
        pytest.approx(knots, abs=0.01),
        pytest.approx(untrimmed, abs=0.01),
    )
    assert way[True] > way[False]


def test_her_sheet_eased_on_the_bad_hand_a_whole_lateen_is_not_held_aback(tmp_path):
    """The lead's nudge 108, item 2, by the order at the pin: `ease the mainsail sheet` on the
    bad hand eased the great lateen's sheet and cleared its side, "...; aback.", and she fell
    to 2.93 knots in five minutes. Now its side is kept, the lee: not aback, 5.56 knots."""
    from tests.test_known_truths import knots as speed
    from tests.test_known_truths import run

    world = _tacked_leaving_the_lateens(tmp_path)
    great = world.ship.sails["main.lateen"]
    eased = world.submit("ease the mainsail sheet")
    assert eased.kind == "line.eased" and not eased.text.endswith("aback.")
    run(world, 300)
    assert not yard_trim.read_sheet(world.ship, great).held_to_windward
    assert speed(world) == pytest.approx(5.56, abs=0.01)


def _short_company(tmp_path, complement: int = 7) -> str:
    """The tartane probe with a company of `complement`: the master and the mate, a cook, and the
    rest forecastle and afterguard hands, so that a watch on deck is two or three."""
    doc = _dipping(tartane_probe_doc())
    crew = doc["crew"]
    rest = complement - 2
    crew["complement"] = complement
    crew["stations"] = {"forecastle": rest // 2, "afterguard": rest - rest // 2 - 1, "idlers": 1}
    crew["posts"] = [{"post": "master"}, {"post": "mate"}]
    crew["idlers_by_trade"] = {"cook": 1}
    crew["people"] = []
    crew["quarter_bill"] = {
        "trimmers": {"forecastle": 1, "afterguard": 1},
        "helm": 1,
        "powder": 0,
        "filling": 0,
        "priority": "sail before guns",
        "small_arms": 0,
        "boarders": 0,
    }
    return str(write_ship(doc, tmp_path, f"tartane-{complement}"))


@pytest.mark.parametrize("hour", [2, 14], ids=["by-night", "by-day"])
def test_a_whole_lateens_set_calls_all_hands_where_the_watch_cannot_man_its_whole_party(
    tmp_path, hour
):
    """The lead's nudges 108 and 113 (the tartane's report §22.3, truth 7-687): a whole lateen's
    set is all hands' work where the watch on deck cannot man the whole party it asks, after the
    company's clamp: the great yard of a lateener was swayed up by all hands (JUDGEMENT, the
    lead's word), and it pipes them down after. Read by the sail, so the 74's and the 64's mizen
    course and driver, cut at the mast and set by the same evolution, are set as before. The probe
    with a company of seven gives five to the work: by night her watch of two, and by day her
    watch of three, call all hands. Moved (nudge 113): by the settee's rule, under half the party
    asked, her three by day began it short-handed ("Only three hands to the mainsail; there are no
    more on deck.")."""
    from freesail.crew.bill import Watch
    from tests.test_hands import trader_at

    world, _crew, _ = trader_at(_short_company(tmp_path), hour, Watch.STARBOARD)
    for order in ("call all hands", "set plain sail"):
        world.submit(order)
    world.run(600)
    world.submit("take in the mainsail")
    world.run(300)
    world.submit("pipe down")
    world.run(300)
    n0 = len(world.log.all())
    assert world.submit("set the mainsail").kind == "order.accepted"
    world.run(200)
    kinds = ("crew.all_hands", "crew.piped_down", "evolution.short_handed")
    assert [e.text for e in _after(world, n0) if e.kind in kinds] == [
        "All hands! (to set the mainsail)",
        "Piped down; the starboard watch has the deck.",
    ]
    assert world.ship.sails["main.lateen"].state is SailState.SET


def test_a_whole_lateens_set_by_a_watch_that_mans_its_whole_party_calls_no_one(tmp_path):
    """The lead's nudge 113, the guard: a watch on deck that can man the whole party a whole
    lateen's set asks (the tartane probe with the cutter's company of thirty) sets it by itself,
    and nobody is called."""
    from freesail.crew.bill import Watch
    from tests.test_hands import trader_at

    path = str(write_ship(_dipping(tartane_probe_doc()), tmp_path, "tartane"))
    world, _crew, _ = trader_at(path, 2, Watch.STARBOARD)
    for order in ("call all hands", "set plain sail"):
        world.submit(order)
    world.run(600)
    world.submit("take in the mainsail")
    world.run(300)
    world.submit("pipe down")
    world.run(300)
    n0 = len(world.log.all())
    assert world.submit("set the mainsail").kind == "order.accepted"
    world.run(200)
    kinds = ("crew.all_hands", "crew.piped_down", "evolution.short_handed")
    assert [e.text for e in _after(world, n0) if e.kind in kinds] == []
    assert world.ship.sails["main.lateen"].state is SailState.SET


@pytest.mark.parametrize(
    "start", ["tack ship", "tack ship and leave the lateens"], ids=["good-hand", "bad-hand"]
)
def test_trimmed_by_the_wind_a_lateen_hull_is_never_slower_than_left_alone(tmp_path, start):
    """The lead's nudge 114: on a hull with a whole lateen set, `trim sails` by the wind must not
    leave her slower than leaving her alone. It braced her square yards to the lift's peak for
    the apparent wind, 56 degrees from square, where the tack left them sharp at 64, and on these
    hulls each square yard draws the more the sharper it stands: the polacre probe in 15 kn,
    trimmed every two minutes for a quarter hour, was 0.12 kn slower on the good hand and 0.20 on
    the bad. Now her square yards are trimmed as sharp as their rigging allows by the wind
    (`verbs._lateen_hull_by_the_wind`, JUDGEMENT): never slower, on the mean of the last five
    minutes, than left alone."""
    from tests.test_known_truths import knots, make, run, settle

    path = str(write_ship(_dipping(polacre_probe_doc()), tmp_path, "pol"))
    world = make(path, 292.5, 15.0, 5.0, seed=7)
    settle(
        world,
        ["call all hands", "set plain sail", "brace sharp up on the starboard tack"],
        sail_wait=1800,
        ticks=600,
    )
    world.submit(start)
    run(world, 900)
    tacked = replay.checkpoint_bytes(world)
    means = {}
    for trimmed in (False, True):
        world = _from(tacked)
        tail = []
        for t in range(900):
            if trimmed and t % 120 == 0:
                world.submit("trim sails")
            world.tick()
            if t >= 600:
                tail.append(knots(world))
        means[trimmed] = sum(tail) / len(tail)
    assert means[True] >= means[False] - 0.05, means


def test_no_committed_file_is_trimmed_as_a_lateen_hull_by_the_wind():
    """The lead's nudge 114: a square yard's trim is every ship's, so the lateen hull's is kept to
    a hull with a whole lateen set; none of today's nineteen is one, on either tack. Over
    `NO_WHOLE_LATEEN`, as the file's other guards of a ship with no whole lateen: the tartane's
    two files set one (her report §26.9 and §30; old: every committed file), and the polacre's
    two (package 90, her builder)."""
    from freesail.orders import verbs

    for path in map(Path, NO_WHOLE_LATEEN):
        for heading in (292.5, 67.5):
            world = _at_sea(str(path), knots=15.0)
            world.ship.dyn.heading = math.radians(heading)
            assert not verbs._lateen_hull_by_the_wind(world.ship), path.stem


def test_a_relief_behind_two_trims_of_one_sail_names_the_trim_once(tmp_path_factory):
    """The lead's nudge 114: in 45 kn on the bad hand, the tartane probe's watch still at her
    trims, two trims of her mainsail stacked, the warning said "... when the hands are done
    trimming the mainsail and trimming the mainsail" (`physics.strain._shift_held`, which
    named each); each kind of work is said once now. Words alone."""
    world = _from(_rated_and_settled(tartane_probe_doc(), tmp_path_factory, 45.0, 630))
    held = [
        i
        for i in world.ship.extra["evolutions"].instances
        if i.subject_id == "main.lateen" and i.evo.id == "trim_lateen_sheet"
    ]
    assert len(held) >= 2
    n0 = len(world.log.all())
    _on_the_bad_hand(world)
    world.run(160)
    said = [e.text for e in _warned(_after(world, n0), "main.lateen_yard")]
    assert said and said[0].endswith(
        "shift the mainsail when the hands are done trimming the mainsail."
    ), said
    assert not [s for s in said if "and trimming" in s], said


# ---------------------------------------------------------------------------
# An all-lateen hull hove to only lying to (the lead's nudge 132, item 3)
# ---------------------------------------------------------------------------


# The way out of a heave-to an all-lateen hull cannot make or keep, by how she lies when told (the
# lead's nudge 137): fallen off or aback, forereaching, in irons
WAYS_OUT = (scripts.LATEEN_WAY_OUT, scripts.LATEEN_FULL_AND_BY, scripts.LATEEN_FILL_AWAY)


def test_no_ship_of_today_carries_a_whole_lateen_so_none_is_all_lateen():
    """Item 3 reaches an all-lateen hull alone (`scripts.all_lateen`), which carries a whole
    lateen: no committed file does, so that today's ships heave to as before. Over
    `NO_WHOLE_LATEEN`, as the file's other guards of a ship with no whole lateen: the tartane's
    two files carry one (her report §26.9 and §30; old: every committed file), and the polacre's
    two (package 90, her builder)."""
    for path in map(Path, NO_WHOLE_LATEEN):
        ship = load_ship(str(path))
        assert not [s.id for s in ship.sails.values() if scripts.is_whole_lateen(s)], path.stem


@pytest.mark.parametrize("hour", [12, 2], ids=["by-day", "by-night"])
@pytest.mark.parametrize("knots", [2.0, 4.0, 6.0, 10.0, 15.0, 25.0])
@pytest.mark.parametrize(
    "probe, clr_x_m", [("tartane", 2.0), ("tartane", 1.0), ("xebec", None)], ids=str
)
def test_truth_an_all_lateen_hull_is_said_hove_to_only_lying_to(
    tmp_path, probe, clr_x_m, knots, hour
):
    """The lead's nudge 132, item 3: "never 'hove to' unless she is lying to (head by the wind,
    way under a knot or so)". Each all-lateen probe (the tartane probe at her file's balance and
    at a metre's, the xebec) by day and by night in each wind, plain sail, trimmed, `heave to`,
    1,800 s. The second she is said hove to, her head is between the heave-to's near and far
    points and her way, ahead or astern, under `way_off_kn` (a knot and a half); kept hove to,
    she is never past the beam (`LATEEN_ABAFT_POINTS`) longer than the watch's 120 s together
    nor with more way than that longer than its 60 s, after which she is hove to no longer. Where
    she is not hove to by the evolution's 600 s she is told so then, with the way out."""
    doc = _dipping({"tartane": tartane_probe_doc, "xebec": xebec_probe_doc}[probe]())
    if clr_x_m is not None:
        doc["hull"]["clr_x_m"] = clr_x_m
    scenario = Scenario(
        start_time=datetime(1805, 6, 12, hour, 0),
        wind_from_deg=0.0,
        wind_speed_kn=knots,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=3.0,
    )
    world = make_world(7, write_ship(doc, tmp_path, f"{probe}-{clr_x_m}"), scenario)
    world.submit("set plain sail")
    world.run(600)
    world.submit("trim sails")
    world.run(300)
    ship = world.ship
    assert scripts.all_lateen(ship)
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    near, far = 4.0 * units.POINT, 7.0 * units.POINT
    abaft = way_on = 0
    said = False
    for second in range(1, 1801):
        world.tick()
        off = abs(units.wrap_pi(world.wind.direction_from - ship.dyn.heading))
        way = abs(units.ms_to_knots(ship.dyn.u))
        if "hove_to" not in ship.extra:
            abaft = way_on = 0
            continue
        if not said:
            said = True
            assert near <= off <= far and way < 1.5, (second, math.degrees(off), way)
        abaft = abaft + 1 if off > scripts.LATEEN_ABAFT_POINTS * units.POINT else 0
        way_on = way_on + 1 if way > 1.5 else 0
        assert abaft <= 121 and way_on <= 61, (second, abaft, way_on)
    lines = [(e.tick - world.log.all()[n0].tick, e.kind, e.text) for e in _after(world, n0)]
    hove = [t for t, kind, _ in lines if kind == "ship.hove_to"]
    failed = [(t, x) for t, kind, x in lines if kind == "evolution.failed"]
    assert bool(hove) != bool(failed), lines
    if failed:
        (t, text), *_ = failed
        assert t <= 601 and text.endswith(tuple(f"{w}." for w in WAYS_OUT)), (t, text)
    for _, kind, text in lines:
        # the watch's own lines of item 3: fallen off past the beam, or with way on her too long
        # (forced round through the wind, the watch's helm and shift have her, as before)
        if kind != "ship.filled" or "hove to no longer" not in text:
            continue
        named = [w for w in WAYS_OUT if f"{w}." in text]
        if text.startswith(("She has fallen off", "She drifts astern")):
            assert named, text
        elif text.startswith("She forereaches"):
            assert not named and "The helm keeps her full and by." in text, text


def _failed_heave_to(
    tmp_path, probe: str, clr_x_m, knots: float, hour: int, points: float = 0.0, at_s: int = 100
):
    """An all-lateen probe (as in the truth above) told to heave to and not brought to, the wind
    shifted `points` at a stroke `at_s` after the order where they are given: the world the tick
    after she is told, and the line, at the evolution's 600 s (`way_off_timeout_s`), or before it
    where she lies past the beam (the lead's nudge 159, item 4; before, read at 601 s however
    early she had been told)."""
    doc = _dipping({"tartane": tartane_probe_doc, "xebec": xebec_probe_doc}[probe]())
    if clr_x_m is not None:
        doc["hull"]["clr_x_m"] = clr_x_m
    scenario = Scenario(
        start_time=datetime(1805, 6, 12, hour, 0),
        wind_from_deg=0.0,
        wind_speed_kn=knots,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=3.0,
    )
    world = make_world(7, write_ship(doc, tmp_path, f"{probe}-{clr_x_m}"), scenario)
    world.submit("set plain sail")
    world.run(600)
    world.submit("trim sails")
    world.run(300)
    n0 = len(world.log.all())
    world.submit("heave to")
    told_at = None
    for second in range(1, 602):
        if points and second == at_s:
            _shift_the_wind(world, points)
        world.tick()
        if told_at is not None:
            break  # the tick after the line, as at the evolution's 600 s
        if any(e.kind == "evolution.failed" for e in _after(world, n0)):
            told_at = second
    (told,) = [e for e in _after(world, n0) if e.kind == "evolution.failed"]
    assert "hove_to" not in world.ship.extra
    return world, told.text


def _off_and_way(world) -> tuple[float, float]:
    ship = world.ship
    off = abs(units.rad_to_deg(units.wrap_pi(world.wind.direction_from - ship.dyn.heading)))
    return off, units.ms_to_knots(ship.dyn.u)


def test_fallen_off_when_she_is_told_wear_ship_fills_her_on_the_other_tack(tmp_path):
    """The lead's nudge 137, the first case: fallen off or aback when she is told, the words name
    `wear ship`, and it does what they say. The tartane probe at a balance of -3 m (lee-helmed) in
    10 knots by day is told at 295 s, 114 degrees off, running off at 2.8 knots, as she lies past
    the beam by her head's mean (the lead's nudge 159, item 4; at 600 s, 139 degrees off, before);
    worn, she is close-hauled on the other tack at 3.7 knots 900 s after. Measured on her files'
    nine failures in the road, by night and by day, `wear ship` had every one so within 300 s,
    where `trim sails` alone left three rounded up or stalled (the heave-to's failure leaves her
    helm amidships), and `box her off` three."""
    world, told = _failed_heave_to(tmp_path, "tartane", -3.0, 10.0, 12)
    assert told.endswith(f"{scripts.LATEEN_WAY_OUT}.") and not scripts.lateen_in_irons(world.ship)
    assert world.ship.dyn.tack == "starboard" and _off_and_way(world)[0] > 8 * 11.25
    assert world.submit("wear ship").kind == "order.accepted"
    world.run(900)
    off, way = _off_and_way(world)
    assert world.ship.dyn.tack == "larboard"
    assert off == pytest.approx(67.5, abs=1.0) and way == pytest.approx(3.7, abs=0.05)


def test_forereaching_when_she_is_told_full_and_by_keeps_her_on_her_course(tmp_path):
    """The second case: forereaching when she is told, her head by the wind and way on her, the
    words name `full and by`. The xebec probe in 6 knots by day, told at 600 s that she
    forereaches at a knot and a half (1.58 knots; "two knots" before the lead's nudge 159, item 5,
    her way said to the whole knot); full and by, she is on her course 900 s after, 61 degrees off
    at 1.8 knots (65 at 1.9 before X-9), on the tack she was on. `trim sails` there ran her off
    before the wind."""
    world, told = _failed_heave_to(tmp_path, "xebec", None, 6.0, 12)
    assert "she forereaches at a knot and a half" in told
    assert told.endswith(f"{scripts.LATEEN_FULL_AND_BY}.")
    assert world.submit("full and by").kind == "helm.order"
    world.run(900)
    off, way = _off_and_way(world)
    assert world.ship.dyn.tack == "starboard"
    assert off == pytest.approx(60.56, abs=1.0) and way == pytest.approx(1.76, abs=0.05)


def test_in_irons_when_she_is_told_fill_away_is_taken_and_fills_her(tmp_path):
    """The third case: in irons when she is told, her head inside the near point with sternway,
    the words name `fill away`, which is taken from where she lies (`scripts.lateen_in_irons`),
    as from no other ship that is not hove to. The tartane probe at her file's balance (2 m) in
    6 knots by day: told at 600 s, 36 degrees off at 0.7 knots astern; filled away, on her course
    close-hauled at 2.6 knots 900 s after, on the tack she was on, her head paying off by
    herself."""
    world, told = _failed_heave_to(tmp_path, "tartane", 2.0, 6.0, 12)
    assert told.endswith(f"{scripts.LATEEN_FILL_AWAY}.")
    assert scripts.lateen_in_irons(world.ship) and _off_and_way(world)[0] < 4 * 11.25
    assert world.submit("fill away").kind == "order.accepted"
    world.run(900)
    off, way = _off_and_way(world)
    assert scripts.LATEEN_IN_IRONS not in world.ship.extra
    assert world.ship.dyn.tack == "starboard"
    assert off == pytest.approx(67.7, abs=1.0) and way == pytest.approx(2.62, abs=0.05)


def test_in_irons_where_the_cast_fails_its_give_up_says_so_and_names_no_order(tmp_path):
    """The third case in a wind where the cast does not answer: the tartane probe at her file's
    balance in 15 knots by night. `fill away` is taken; she comes up with no way on her, her watch
    casts her head, and the cast gives up, saying so in its own words and naming no order. She is
    left in irons: a probe and no ship of the game, carried for whoever builds the xebec and the
    polacre (nudge 137: a hull whose file can be left so does not join)."""
    world, told = _failed_heave_to(tmp_path, "tartane", 2.0, 15.0, 2)
    assert told.endswith(f"{scripts.LATEEN_FILL_AWAY}.")
    n0 = len(world.log.all())
    assert world.submit("fill away").kind == "order.accepted"
    world.run(900)
    cast = _cast_lines(world, n0)
    assert cast == [
        "She comes up to the wind with no way on her; cast her head: the foresail and the jib "
        "sheet to windward and ease off the mizen sheet; the helm a-lee.",
        "She will not cast; draw the foresail and the jib and trim the mizen as she lies.",
    ]
    assert "'" not in cast[-1]
    assert _off_and_way(world)[0] < 4 * 11.25


# The lead's nudge 141, item 1: the reader's four runs that drew `wear ship` (old, nudge 137: the
# way out by her head alone, so that a hull drifting astern four or five points off was told to
# wear, which sat in its bearing-away for 900 s and gave up naming nothing). Now by her lie and
# her way together (`scripts.lateen_way_out`): with no headway, her head inside the far point,
# she is told `fill away`, taken from there, which fills her; past it she is told to wear, and a
# wear that will not answer says so truly. The first two states are the reader's; the third is
# the reader's with the wind's stroke at 50 s, not 100 s (the test's docstring says why). Each
# is measured here at 600 s.
@pytest.mark.parametrize(
    ("knots", "hour", "points", "at_s", "told_at", "filled"),
    [
        (30.0, 12, 0.0, 100, (48.56, -1.40), 8.86),
        (15.0, 2, 10.0, 100, (46.27, -0.92), 6.23),
        (20.0, 2, -6.0, 50, (47.80, -1.25), 7.33),
    ],
    ids=["by-day-30kn", "by-night-15kn-shifted-ten-points", "by-night-20kn-shifted-six-back"],
)
def test_drifting_astern_near_the_wind_she_is_told_fill_away_and_it_fills_her(
    tmp_path, knots, hour, points, at_s, told_at, filled
):
    """The tartane probe at a balance of 1.5 m, told at 600 s while she drifts astern four or
    five points off the wind (old: told `wear ship`, which left her drifting astern, 17 to 42
    degrees off, 900 s after). The words name `fill away`; it is taken from where she lies, and
    she is on her course close-hauled on the tack she was on 900 s after.

    The third case's stroke is moved, measured: old, the wind shifted 100 s after the order, told
    49.05 degrees off at 0.74 knots astern, filled 7.34 knots. Since the bad hand's trim (her
    report's c477f93b) the `trim sails` before the order draws her mizen, its sheet held to what
    was then the weather, on the lee, where it had been left to windward and backed 300 s on;
    with the stroke at 100 s she is then told on the larboard tack with headway, 48.05 degrees
    off at 1.23 knots, and filled on it at 6.44 knots, as the old tree had her with the stroke at
    150 s: no longer drifting astern. New, the stroke at 50 s: told 47.80 degrees off at 1.25
    knots astern, filled 7.33 knots on the starboard tack."""
    world, told = _failed_heave_to(tmp_path, "tartane", 1.5, knots, hour, points, at_s)
    off, way = _off_and_way(world)
    assert told.endswith(f"{scripts.LATEEN_FILL_AWAY}.")
    assert scripts.lateen_in_irons(world.ship)
    assert (off, way) == (pytest.approx(told_at[0], abs=0.5), pytest.approx(told_at[1], abs=0.05))
    assert 4 * 11.25 < off < 7 * 11.25 and way < 0.0
    assert world.submit("fill away").kind == "order.accepted"
    world.run(900)
    off, way = _off_and_way(world)
    assert world.ship.dyn.tack == "starboard"
    assert off == pytest.approx(67.5, abs=1.0) and way == pytest.approx(filled, abs=0.1)


def test_with_no_headway_between_five_points_and_the_far_point_she_is_told_fill_away(tmp_path):
    """The lead's nudge 146, item 3: the heave-to's far point (7 points) bounds `fill away` in
    `lateen_way_out`. The tartane probe at a balance of 1.5 m in 20 knots by day, the wind shifted
    two points at the heave-to's 600 s: she is told 61.5 degrees off with 1.1 knots of sternway,
    between five points and seven. `fill away` is named, taken, and has her close-hauled on her
    tack at 6.8 knots 900 s after; `wear ship`, which five points would name, left her 50 degrees
    off with half a knot of sternway. With her way under a knot and a half in the window and her
    head quiet for 20 s she is hove to, so a heave-to of hers fails so only where a shift or a
    swing of her head comes in its last 20 s (`docs/dev/TuningNotes.md`, nudge 146)."""
    world, told = _failed_heave_to(tmp_path, "tartane", 1.5, 20.0, 12, 2.0, at_s=600)
    assert told == (
        "Could not heave to: she would not lie to on the starboard tack, the wind on the starboard "
        f"bow; the topsail left aback and the helm amidships. {scripts.LATEEN_FILL_AWAY}."
    )
    assert scripts.lateen_in_irons(world.ship)
    off, way = _off_and_way(world)
    assert off == pytest.approx(60.13, abs=0.5) and way == pytest.approx(-1.06, abs=0.05)
    assert 5 * 11.25 < off < 7 * 11.25
    assert world.submit("fill away").kind == "order.accepted"
    world.run(900)
    off, way = _off_and_way(world)
    assert world.ship.dyn.tack == "starboard"
    assert off == pytest.approx(67.5, abs=1.0) and way == pytest.approx(6.83, abs=0.1)


def test_past_the_far_point_with_sternway_the_wear_that_will_not_answer_says_so_truly(tmp_path):
    """The reader's fourth run: the tartane probe at a balance of 2.0 m in 30 knots by day, told
    at 224 s 119 degrees off with 1.3 knots of sternway, as she lies past the beam by her head's
    mean (the lead's nudge 159, item 4; at 600 s, 116 degrees off, before). Past the far point she
    is told to wear,
    as her files are (worn from 83 to 122 degrees off, each close-hauled on the other tack); the
    wear will not answer, and its give-up says she will not pay off. It leaves her 64 degrees off
    with a knot of sternway and her topsail to the mast, inside the far point, and so names `fill
    away` (the lead's nudge 148, item 4 (c), `lateen_wear_given_up`). Here nothing serves:
    `fill away`, taken, braces the topsail full, and she comes up with no way on her; her cast
    fills her and she gathers headway on her tack, is taken aback round onto the other, and 900 s
    on lies 134 degrees off with 0.7 knots of sternway (before, told at 600 s, her cast gave up in
    its own true words and she lay 31 degrees off with 1.9 knots of sternway). `full and by`,
    `trim sails`, `box her off`, `let draw the jib` and `wear ship` again each leave her with
    sternway too. She is one of the probe's 35 wears given up of 213 where nothing tried
    serves; in 169 the order named does. Old (nudge 141): "Could not wear: she would not come
    round, nor pay off; nothing she sets fills her in this wind, and she lies as she is.", and
    `fill away` refused (before nudge 141: "Could not wear: she would not come round.")."""
    world, told = _failed_heave_to(tmp_path, "tartane", 2.0, 30.0, 12)
    off, way = _off_and_way(world)
    assert told.endswith(f"{scripts.LATEEN_WAY_OUT}.") and not scripts.lateen_in_irons(world.ship)
    assert off == pytest.approx(119.38, abs=0.5) and way == pytest.approx(-1.34, abs=0.05)
    n0 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    world.run(901)
    assert [e.text for e in world.log.all()[n0:] if e.kind == "evolution.failed"] == [
        "Could not wear: she would not come round, nor pay off, the topsail to the mast. 'Fill "
        "away' braces it full and fills her."
    ]
    off, way = _off_and_way(world)
    assert off == pytest.approx(62.93, abs=0.5) and way < 0.0
    m0 = len(world.log.all())
    assert world.submit("fill away").kind == "order.accepted"
    world.run(900)
    lines = [e.text for e in world.log.all()[m0:]]
    assert "Braced the topsail full." in lines
    assert "She has cast; draw the foresail and the jib." in lines
    off, way = _off_and_way(world)
    assert off == pytest.approx(133.63, abs=0.5) and way == pytest.approx(-0.71, abs=0.05)


def test_a_wear_given_up_by_a_ship_of_today_says_what_it_said(xebec):
    """The wear's give-up for every ship but an all-lateen hull is as before: `lateen_wear_given_up`
    adds nothing to it. Fault 79 (the lead's nudge 172): a lateen hull is one by her rig, so the
    two tartane files are all-lateen hulls as they load, their lateens furled; with no way and
    nothing to the mast the give-up adds the box-off. Old: nothing from either, read as they lay
    with no lateen set (docs/dev/TuningNotes.md, "the tiers on the hash"). The two xebecs have no
    head yards to brace abox, so no box-off is named to them (the words' follow-up, 96785262; old,
    before it: the tartanes' line, and `box her off` was refused her)."""
    box_off = ", nor pay off. 'Box her off' pays her head off and fills her"
    no_head_yards = {"merchant-xebec", "xebec"}
    lateen = set()
    for path in SHIP_FILES:
        ship = load_ship(str(path))
        said = scripts.lateen_wear_given_up(ship)
        if scripts.all_lateen(ship):
            lateen.add(path.stem)
            assert said == (", nor pay off" if path.stem in no_head_yards else box_off), path.stem
        else:
            assert said == "", path.stem
    assert {"coastguard-tartane", "tartane"} | no_head_yards <= lateen, lateen


# The lead's nudge 141, item 3: the watch's line that an all-lateen hull hove to is so no longer
# for her way (`_judge_lying_to`, `way_s`), reached by her air rising: the xebec probe hove to in
# hers (`LIES_TO_KN`, 3.89 kn) and the wind then risen to 11.66 kn, the 6 m/s its pins were
# measured in (the lead's nudge 235; old: 6.0, read as knots and given as 6 m/s), so that she
# forereaches
def test_hove_to_in_her_air_and_the_wind_risen_she_forereaches_and_is_hove_to_no_longer(xebec):
    """With a knot and a half of way on her for 60 s, her head before the beam, she is hove to no
    longer and said so for her way; her watch's helm keeps her full and by, and no order is named
    beside it. 300 s after the wind rose she is 54 degrees off at 3.0 knots (2.7 before
    X-9). A copy without the line tells her nothing in those 300 s, and fails it."""
    world = _from(xebec)
    _hove_to_in_her_air(world, "xebec")
    assert "hove_to" in world.ship.extra
    n0 = len(world.log.all())
    wind = world.wind
    wind.follow(wind.base_direction, units.knots_to_ms(11.66))
    world.scenario.wind_speed_kn = 11.66
    world.run(300)
    lines = [e.text for e in world.log.all()[n0:] if "hove to no longer" in e.text]
    assert lines == [
        "She forereaches at two knots, the wind on the starboard bow: hove to no longer. The helm "
        "keeps her full and by."
    ], lines
    assert "hove_to" not in world.ship.extra
    off, way = _off_and_way(world)
    assert off == pytest.approx(53.93, abs=0.5) and way == pytest.approx(2.95, abs=0.05)


def test_said_hove_to_at_her_near_point_she_is_kept_so_lying_to_a_point_inside_it(tmp_path):
    """The lead's nudge 141, item 4, the reader's case: the tartane probe at a balance of a metre
    in 8 knots by night, the wind shifted twelve points 100 s after `heave to`. She is said hove
    to at 322 s, 45.9 degrees off with 0.43 knots of sternway, and kept so, lying 36.6 to 42.3
    degrees off at 0.40 to 0.53 knots astern, steady and all but stopped, the rest of the hour,
    with nothing said: she lies to. She is called hove to between the near and far points (4 and
    7) under a knot and a half; she is kept so from a point through the wind (`round_points`) to
    the beam (`LATEEN_ABAFT_POINTS`), 120 s past it at most, with the same way, 60 s over it at
    most (`docs/dev/TuningNotes.md`, nudge 141)."""
    doc = _dipping(tartane_probe_doc())
    doc["hull"]["clr_x_m"] = 1.0
    scenario = Scenario(
        start_time=datetime(1805, 6, 12, 2, 0),
        wind_from_deg=0.0,
        wind_speed_kn=8.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=3.0,
    )
    world = make_world(7, write_ship(doc, tmp_path, "tartane-1.0"), scenario)
    world.submit("set plain sail")
    world.run(600)
    world.submit("trim sails")
    world.run(300)
    n0 = len(world.log.all())
    world.submit("heave to")
    said, lies = None, []
    for second in range(1, 3301):
        if second == 100:
            _shift_the_wind(world, -12.0)
        world.tick()
        assert said is None or "hove_to" in world.ship.extra, second
        if "hove_to" in world.ship.extra:
            off, way = _off_and_way(world)
            if said is None:
                said = (second, off, way)
            elif second >= said[0] + 60:
                lies.append((off, way))
    assert said[0] == 322 and said[1] == pytest.approx(45.88, abs=0.05)
    assert said[2] == pytest.approx(-0.43, abs=0.01)
    offs, ways = [o for o, _ in lies], [w for _, w in lies]
    assert min(offs) == pytest.approx(36.59, abs=0.1) and max(offs) == pytest.approx(42.3, abs=0.1)
    assert min(ways) == pytest.approx(-0.53, abs=0.01) and max(ways) == pytest.approx(
        -0.40, abs=0.01
    )
    assert max(offs) < 4 * 11.25
    lines = [e.kind for e in _after(world, n0) if e.kind in ("ship.filled", "evolution.failed")]
    assert lines == []


# The lead's nudge 142, item 5: the tartane's two files in 35 kn (her report b5393c7e, section
# 30.4), hove to and then said hove to no longer for her way with her topsail still to the mast,
# told only that her helm keeps her full and by; `fill away` refused ("She is not hove to."), and
# `full and by` doing nothing. Her file is not on this tree, so the tests' tartane probe is set as
# her file is (`_probe_as_her_file`), measured on her road beside her two files: in 35 kn the
# trader is said so in 6 runs of 8 and the guarda-costa in 4, and the probe so set in 7, each with
# her topsail to the mast, and `fill away` fills each, close-hauled at 8.0 to 9.1 kn within 300 s.
# Her figures, from her file (claude/pkg-90-tartane, b5393c7e, `data/ships/tartane.yaml`), on the
# probe's own sails and spars of the same place (its fore staysail, none of hers in her plain sail,
# is left out of plain sail), and her hull's figures. The probe keeps its own names, gear, groups,
# company and drawn lines: her hull's drawn profile left out, the probe answers as with it, run for
# run.
HER_SAILS = {
    "topsail": {
        "area_m2": 58,
        "x_m": 3.87,
        "centre_height_m": 13.1,
        "reef_bands": 1,
        "canvas_no": 6,
        "cloth_rating_kn": 13.3,
    },
    "jib": {
        "area_m2": 34,
        "x_m": 8.09,
        "centre_height_m": 4.3,
        "canvas_no": 2,
        "cloth_rating_kn": 10.9,
    },
    "storm_jib": {
        "area_m2": 23,
        "x_m": 9.17,
        "centre_height_m": 4.0,
        "canvas_no": 1,
        "cloth_rating_kn": 21.1,
    },
    "main.lateen": {
        "area_m2": 79,
        "x_m": 1.79,
        "centre_height_m": 7.6,
        "reef_bands": 1,
        "canvas_no": 2,
        "cloth_rating_kn": 25.3,
    },
    "mizzen.lateen": {
        "area_m2": 26,
        "x_m": -6.33,
        "centre_height_m": 5.1,
        "reef_bands": 1,
        "canvas_no": 3,
        "cloth_rating_kn": 7.3,
    },
}
HER_SPARS = {
    "main.mast": {"x_m": 3.87, "height_m": 16.75, "rating_kn": 120.6},
    "mizzen.mast": {"x_m": -4.37, "height_m": 7.14, "rating_kn": 11.7},
    "topsail.yard": {"height_m": 15.78, "rating_kn": 16.7},
    "main.lateen_yard": {"height_m": 8.31, "rating_kn": 25.9},
    "mizzen.lateen_yard": {"height_m": 5.22, "rating_kn": 7.8},
    "bowsprit": {"x_m": 10.58, "height_m": 2.31, "rating_kn": 15.5},
}
HER_HULL = {
    "length_waterline_m": 18.47,
    "beam_m": 6.6,
    "draught_m": 2.38,
    "displacement_kg": 142200.0,
    "gm_m": 0.8,
    "clr_x_m": 2.0,
    "lateral_area_m2": 40.9,
    "hull_speed_kn": 10.4,
    "deck_height_m": 0.54,
    "rudder": {"area_m2": 1.3, "max_angle_deg": 35, "rate_deg_s": 5.0, "span_m": 2.3},
}


def _probe_as_her_file() -> dict:
    """The tests' tartane probe, dipping, set as her file is (`HER_SAILS`, `HER_SPARS`,
    `HER_HULL`), her plain sail its five of hers."""
    doc = _dipping(tartane_probe_doc())
    for sl in doc["sails"]:
        sl.update(HER_SAILS.get(sl["id"], {}))
    for sp in doc["spars"]:
        sp.update(HER_SPARS.get(sp["id"], {}))
    doc["hull"].update(HER_HULL)
    for group in ("plain sail", "all sail"):
        doc["groups"][group] = [s for s in doc["groups"][group] if s != "fore.staysail"]
    return doc


def _hove_to_on_her_road(path, knots: float, hour: int, heading: float, before=None):
    """Her road (her report's section 30.4, the engine's own of nudge 123): seed 7, off the
    Lizard, the wind westerly; all hands set plain sail on her course 68 degrees off, `trim
    sails`, piped down to the starboard watch (`_on_her_road`); `heave to`. `before`, where
    given, is done to the world just before the order."""
    world = _on_her_road(path, knots, hour, heading)
    if before is not None:
        before(world)
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    return world, n0


def _on_her_road(path, knots: float, hour: int, heading: float, watch: str = "starboard"):
    """Her road: seed 7, off the Lizard, the wind westerly; all hands set plain sail on her
    course 68 degrees off, `trim sails`, piped down to the `watch`."""
    from freesail.crew.bill import Watch

    scenario = Scenario(
        start_time=datetime(1805, 6, 12, hour, 0),
        wind_from_deg=270.0,
        wind_speed_kn=knots,
        gustiness=0.0,
        variability=0.0,
        position={"lat_deg": 49.5, "lon_deg": -5.5},
        region="channel-west",
        ports=["falmouth", "plymouth", "brest"],
        nation="britain",
    )
    world = make_world(7, path, scenario)
    _ = world.people.all
    world.ship.extra["crew"].watch_on_deck = Watch(watch)
    world.ship.dyn.heading = units.deg_to_rad(heading)
    world.ship.dyn.speed = units.knots_to_ms(5.0)
    for order in ("call all hands", "set plain sail", f"steer {heading:g}"):
        world.submit(order)
    world.run(600)
    world.submit("trim sails")
    world.run(300)
    world.submit("pipe down")
    world.run(300)
    return world


@pytest.mark.parametrize(
    ("hour", "heading", "bow", "knots", "said_at", "filled"),
    [
        (2, 338.0, "larboard", "two knots", (61.3, 2.25), 8.64),
        (12, 202.0, "starboard", "two knots and a half", (61.4, 2.31), 8.94),
    ],
    ids=["by-night", "by-day"],
)
def test_hove_to_no_longer_with_her_topsail_to_the_mast_fill_away_is_named_taken_and_fills_her(
    tmp_path, hour, heading, bow, knots, said_at, filled
):
    """The lead's nudge 142, item 5, on a hull of her rig (`_probe_as_her_file`) in 35 knots: hove
    to, she forereaches and is hove to no longer for her way (the line of item 3, reached as her
    files reach it), with her topsail still to the mast from the heave-to. The line says so and
    names `fill away`, which is taken from there and fills her: the topsail braced full and her
    sheets trimmed, close-hauled on the tack she was on. Old: "She forereaches at two knots, the
    wind on the ... bow: hove to no longer. The helm keeps her full and by.", and `fill away`
    refused: "She is not hove to." Her way is said to the half knot (the lead's nudge 159, item 5;
    "two knots" by day before, at 2.31 knots)."""
    world, n0 = _hove_to_on_her_road(
        write_ship(_probe_as_her_file(), tmp_path, "probe-as-her"), 35.0, hour, heading
    )
    hove = False
    for _ in range(900):
        world.tick()
        hove = hove or "hove_to" in world.ship.extra
        lines = [e for e in world.log.all()[n0:] if "hove to no longer" in e.text]
        if lines:
            break
    assert hove
    assert [e.text for e in lines] == [
        f"She forereaches at {knots}, the wind on the {bow} bow: hove to no longer, the topsail "
        "still to the mast. 'Fill away' braces it full and fills her. The helm keeps her full "
        "and by."
    ]
    off, way = _off_and_way(world)
    assert off == pytest.approx(said_at[0], abs=0.5) and way == pytest.approx(said_at[1], abs=0.05)
    assert "hove_to" not in world.ship.extra and scripts.lateen_fill_away_taken(world.ship)
    tack = world.ship.dyn.tack
    m0 = len(world.log.all())
    assert world.submit("fill away").kind == "order.accepted"
    world.run(900)
    assert "Braced the topsail full." in [e.text for e in world.log.all()[m0:]]
    off, way = _off_and_way(world)
    assert world.ship.dyn.tack == tack
    assert off == pytest.approx(67.5, abs=1.0) and way == pytest.approx(filled, abs=0.1)
    assert not scripts.lateen_fill_away_taken(world.ship)


@pytest.mark.parametrize(
    ("her_file", "hour", "knots", "said_at", "filled"),
    [
        (True, 2, "two knots and a half", (61.4, 2.51), 7.98),
        (False, 12, "four knots", (56.9, 4.14), 9.0),
    ],
    ids=["as-her-file-by-night", "plain-by-day"],
)
def test_a_heave_to_that_fails_with_her_topsail_aback_and_way_on_names_fill_away_and_fills_her(
    tmp_path, her_file, hour, knots, said_at, filled
):
    """The lead's nudge 146, item 1: the tartane probe (as her file is, by night; and plain, by
    day) on her road in 30 knots, her head 202, fails her heave-to with the topsail left aback and
    way on her. Old: "... 'Full and by' keeps her on her course.", and full and by she kept her
    course with the topsail to the mast 900 s on, `fill away` refused. Now the order named braces it
    full: `fill away`, taken from there as after item 5's line, braces the topsail full and has her
    close-hauled on the tack she was on. Measured on her road in 25 to 40 kn, by night and by day,
    on four headings, each probe: 31 failures so, each now filled so. Her way is said to the half
    knot (the lead's nudge 159, item 5; "three knots" as her file before, at 2.51 knots)."""
    doc = _probe_as_her_file() if her_file else _dipping(tartane_probe_doc())
    world, n0 = _hove_to_on_her_road(write_ship(doc, tmp_path, "probe"), 30.0, hour, 202.0)
    world.run(600)
    (told,) = [e.text for e in world.log.all()[n0:] if e.kind == "evolution.failed"]
    assert told == (
        "Could not heave to: she would not lie to on the starboard tack, the wind on the starboard "
        "bow; the topsail left aback and the helm amidships, and she forereaches at "
        f"{knots}. 'Fill away' braces it full and fills her."
    )
    off, way = _off_and_way(world)
    assert off == pytest.approx(said_at[0], abs=0.5) and way == pytest.approx(said_at[1], abs=0.05)
    assert scripts.lateen_fill_away_taken(world.ship)
    m0 = len(world.log.all())
    assert world.submit("fill away").kind == "order.accepted"
    world.run(900)
    assert "Braced the topsail full." in [e.text for e in world.log.all()[m0:]]
    assert not scripts.lateen_left_aback(world.ship, 1.0)
    off, way = _off_and_way(world)
    assert world.ship.dyn.tack == "starboard"
    assert off == pytest.approx(67.5, abs=1.0) and way == pytest.approx(filled, abs=0.1)


@pytest.mark.parametrize(
    ("hour", "heading", "tack", "lies", "filled"),
    [
        (2, 22.0, "larboard", (71.1, 0.91), 3.89),
        (12, 158.0, "starboard", (71.2, 0.93), 4.17),
    ],
    ids=["by-night", "by-day"],
)
def test_told_to_heave_to_from_a_broad_reach_she_is_brought_to_the_wind_and_lies_to(
    tmp_path, hour, heading, tack, lies, filled
):
    """The lead's nudge 148, item 4 (a): a hull of her rig (`_probe_as_her_file`) on her road in
    20 knots, told to heave to from a broad reach, 112 degrees off. She is luffed up to bring the
    wind abeam, her yards and sheets trimmed as she comes, and laid to there; she lies to 71
    degrees off, and `fill away` has her close-hauled on the tack she was on. Old: laid to at once,
    her topsail aback and her lateens trimmed for the wind on her quarter, she came up to 71
    degrees, fell off again past the far point with no way, and failed at 600 s, 83.6 to 83.8
    degrees off: "... the topsail left aback and the helm amidships. 'Wear ship' fills her on the
    other tack, and she stands on." Worn, she lay 83 to 88 degrees off with sternway 900 s on, and
    `fill away` was refused."""
    world, n0 = _hove_to_on_her_road(
        write_ship(_probe_as_her_file(), tmp_path, "probe-as-her"), 20.0, hour, heading
    )
    world.run(900)
    lines = world.log.all()[n0:]
    luffed, laid = [e for e in lines if e.kind == "evolution.step"][:2]
    assert luffed.text == (
        "Luffed her up to bring the wind abeam, trimming the yards and sheets as she comes."
    )
    assert laid.text == "The jib sheet to windward; braced the topsail aback; helm a-lee."
    assert laid.tick - luffed.tick == 40
    assert not [e for e in lines if e.kind == "evolution.failed"]
    assert "hove_to" in world.ship.extra and world.ship.dyn.tack == tack
    off, way = _off_and_way(world)
    assert off == pytest.approx(lies[0], abs=0.5) and way == pytest.approx(lies[1], abs=0.05)
    m0 = len(world.log.all())
    assert world.submit("fill away").kind == "order.accepted"
    world.run(900)
    assert "Braced the topsail full." in [e.text for e in world.log.all()[m0:]]
    off, way = _off_and_way(world)
    assert world.ship.dyn.tack == tack
    assert off == pytest.approx(67.5, abs=1.0) and way == pytest.approx(filled, abs=0.1)


@pytest.mark.parametrize(
    ("hour", "knots", "heading", "tack", "lies", "braced", "filled"),
    [
        (2, 15.0, 180.0, "starboard", (52.8, -0.91), "Fallen off; braced the topsail full.", 4.86),
        (12, 20.0, 0.0, "larboard", (62.16, -0.45), "Braced the topsail full.", 5.65),
    ],
    ids=["by-night", "by-day"],
)
def test_a_wear_given_up_with_her_topsail_to_the_mast_names_fill_away_and_it_fills_her(
    tmp_path, hour, knots, heading, tack, lies, braced, filled
):
    """The lead's nudge 148, item 4 (c), on a hull of her rig: the tartane probe at a balance of
    1.0 m on her road with the wind on the beam, hove to (at 83 and 80 s, 49 and 51 degrees off),
    and told to wear 900 s on. The wear will not answer; at its 900 s she lies 53 and 62 degrees
    off with up to a knot of sternway, her topsail to the mast, inside the heave-to's far point.
    Its give-up says so and names `fill away`, which is taken from there and has her close-hauled
    on her tack. Old: "Could not wear: she would not come round, nor pay off; nothing she sets
    fills her in this wind, and she lies as she is.", `fill away` refused, and 900 s on she lay 49
    and 45 degrees off with a knot of sternway. Measured: of the probe's 60 wears given up from the
    beam (balances of 1.0 to 2.0 m, 10 to 35 knots), `fill away` served 42 and nothing else did."""
    doc = _dipping(tartane_probe_doc())
    doc["hull"]["clr_x_m"] = 1.0
    world, _ = _hove_to_on_her_road(write_ship(doc, tmp_path, "tartane-1.0"), knots, hour, heading)
    world.run(900)
    assert "hove_to" in world.ship.extra and world.ship.dyn.tack == tack
    n0 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    world.run(901)
    assert [e.text for e in world.log.all()[n0:] if e.kind == "evolution.failed"] == [
        "Could not wear: she would not come round, nor pay off, the topsail to the mast. 'Fill "
        "away' braces it full and fills her."
    ]
    off, way = _off_and_way(world)
    assert off == pytest.approx(lies[0], abs=0.5) and way == pytest.approx(lies[1], abs=0.05)
    assert scripts.lateen_fill_away_taken(world.ship)
    m0 = len(world.log.all())
    assert world.submit("fill away").kind == "order.accepted"
    world.run(900)
    assert braced in [e.text for e in world.log.all()[m0:]]
    off, way = _off_and_way(world)
    assert world.ship.dyn.tack == tack
    assert off == pytest.approx(67.5, abs=1.0) and way == pytest.approx(filled, abs=0.1)
    assert not scripts.lateen_fill_away_taken(world.ship)


@pytest.mark.parametrize(
    ("hour", "lies", "boxed"),
    [(2, (87.25, -0.6), (66.46, 4.60)), (12, (87.94, -0.77), (70.22, 5.13))],
    ids=["by-night", "by-day"],
)
def test_a_wear_given_up_past_the_far_point_names_box_her_off_and_it_fills_her(
    tmp_path, monkeypatch, hour, lies, boxed
):
    """The lead's nudge 148, item 4 (c), its other branch, on a hull of her rig
    (`_probe_as_her_file`) in the state her files were left in before (a): her road in 20 knots,
    112 degrees off, laid to at once (the come-to kept off, `LATEEN_COME_TO_NEAR`). Her heave-to
    fails at 600 s and names `wear ship`; worn from 900 s, the wear will not answer, and at its
    900 s she lies 87 and 88 degrees off with under a knot of sternway, past the heave-to's far
    point. Its give-up names `box her off`, which pays her head off and fills her: 66 and 70
    degrees off at 4.6 and 5.1 knots 900 s after, her sheets hauled in by the watch (88 and 90 at
    3.5 and 4.0 before X-9). Old (60790482): "Could not wear: she would not
    come round, nor pay off; nothing she sets fills her in this wind, and she lies as she is."
    Measured on 60790482: `box her off` served every one of her two files' 45 wears given up
    with no headway, and of the probe set as her file's 21."""
    monkeypatch.setattr(scripts, "LATEEN_COME_TO_NEAR", math.pi)
    world, n0 = _hove_to_on_her_road(
        write_ship(_probe_as_her_file(), tmp_path, "probe-as-her"), 20.0, hour, 158.0
    )
    world.run(900)
    told = [e.text for e in world.log.all()[n0:] if e.kind == "evolution.failed"]
    assert len(told) == 1 and told[0].endswith(f"{scripts.LATEEN_WAY_OUT}.")
    m0 = len(world.log.all())
    assert world.submit("wear ship").kind == "order.accepted"
    world.run(901)
    assert [e.text for e in world.log.all()[m0:] if e.kind == "evolution.failed"] == [
        "Could not wear: she would not come round, nor pay off. 'Box her off' pays her head off "
        "and fills her."
    ]
    off, way = _off_and_way(world)
    assert off == pytest.approx(lies[0], abs=0.5) and way == pytest.approx(lies[1], abs=0.05)
    assert not scripts.lateen_fill_away_taken(world.ship)
    k0 = len(world.log.all())
    assert world.submit("box her off").kind == "order.accepted"
    world.run(900)
    assert "Brace abox the yards!" in [e.text for e in world.log.all()[k0:]]
    off, way = _off_and_way(world)
    assert off == pytest.approx(boxed[0], abs=0.5) and way == pytest.approx(boxed[1], abs=0.1)


@pytest.mark.parametrize(
    ("heading", "tack", "other", "lies", "worn"),
    [
        (214.0, "starboard", "larboard", (94.36, -1.43), 5.49),
        (326.0, "larboard", "starboard", (93.85, -1.43), 5.81),
    ],
    ids=["starboard-tack", "larboard-tack"],
)
def test_hove_to_no_longer_past_the_far_point_with_her_topsail_to_the_mast_names_wear_ship(
    tmp_path, heading, tack, other, lies, worn
):
    """The lead's nudge 148, item 4 (b), on a hull of her rig (`_probe_as_her_file`) by night: her
    road in 25 knots, 56 degrees off. Hove to, she falls off past the beam with the topsail still to
    the mast, and is hove to no longer past the heave-to's far point, 94 degrees off with 1.4 knots
    of sternway, 98 and 100 by her head's mean (the lead's nudge 159, item 4: told by the mean, at
    504 and 457 s; before, 105 and 96 degrees off with a knot of sternway). The line says so, the
    wind on her quarter by that mean, and names `wear ship`, which has her close-hauled on the
    other tack. Old (item 5, nudge 142): "... the topsail still to the mast. 'Fill away' braces it
    full and fills her. ..." Measured at the moment she is told, on her two files' road from 45 to
    79 degrees off: of the 17 so, `wear ship` served 17 and `fill away` 15. By day no hull of her
    rig in the tests is left so on her road (the probe set as her file, 15 to 35 knots, 45 to 60
    degrees off, either watch); her guarda-costa file is, five times from 56 degrees, and `wear
    ship` serves each."""
    world, n0 = _hove_to_on_her_road(
        write_ship(_probe_as_her_file(), tmp_path, "probe-as-her"), 25.0, 2, heading
    )
    hove = False
    for _ in range(900):
        world.tick()
        hove = hove or "hove_to" in world.ship.extra
        lines = [e for e in world.log.all()[n0:] if "hove to no longer" in e.text]
        if lines:
            break
    assert hove
    assert [e.text for e in lines] == [
        f"She has fallen off, the wind on the {tack} quarter, abaft the beam, and the helm and "
        "the sheets will not bring her to: hove to no longer, the topsail still to the mast. "
        "'Wear ship' fills her on the other tack, and she stands on. The helm keeps her full and "
        "by."
    ]
    off, way = _off_and_way(world)
    assert off == pytest.approx(lies[0], abs=0.5) and way == pytest.approx(lies[1], abs=0.05)
    assert world.ship.dyn.tack == tack and scripts.lateen_fill_away_taken(world.ship)
    assert world.submit("wear ship").kind == "order.accepted"
    world.run(900)
    off, way = _off_and_way(world)
    assert world.ship.dyn.tack == other
    assert off == pytest.approx(67.5, abs=1.0) and way == pytest.approx(worn, abs=0.1)


def test_a_ship_of_today_hove_to_no_longer_past_the_beam_is_told_as_before_and_refused_fill_away():
    """The lead's nudge 146, item 2: item 5's line and its taking of `fill away` reach an all-lateen
    hull alone. Today's cutter, plain sail in 12 knots (`_at_sea`), hove to, and the wind shifted
    ten points 500 s after: she is forced round onto the other tack with her topsail to the mast,
    and then falls off past the beam and is hove to no longer. Her line is the trunk's, with no
    sail said to be still to the mast and no order named, and `fill away` is refused: "She is not
    hove to." (A copy that lets item 5 onto every ship past the beam tells her "... hove to no
    longer, the topsail still to the mast. 'Fill away' braces it full and fills her." and takes
    `fill away`. The reader's six points keep her hove to in this scene.)"""
    world = _at_sea("data/ships/cutter.yaml", knots=12.0)
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    world.run(500)
    assert "hove_to" in world.ship.extra
    _shift_the_wind(world, -10.0)
    lines: list = []
    for _ in range(1800):
        world.tick()
        lines = [e for e in world.log.all()[n0:] if "hove to no longer" in e.text]
        if lines:
            break
    assert [e.text for e in world.log.all()[n0:] if e.kind == "ship.forced_round"][0].startswith(
        "She has been forced round through the wind and lies on the larboard tack, the topsail to "
        "the mast: hove to on it."
    )
    assert [e.text for e in lines] == [
        "She has fallen off, the wind on the larboard quarter, abaft the beam, and the helm and "
        "the sheets will not bring her to: hove to no longer. The helm keeps her full and by."
    ]
    assert scripts.LATEEN_LEFT_ABACK not in world.ship.extra
    said = world.submit("fill away")
    assert said.kind == "order.rejected" and said.text.endswith("She is not hove to."), said.text


def test_fill_away_is_refused_to_every_ship_of_today_not_hove_to_as_before():
    """The lead's nudge 137: today's nineteen answer as before, `fill away` refused to each that
    is not hove to, in the trunk's words. Over `NO_WHOLE_LATEEN`, as the file's other guards of a
    ship with no whole lateen: the tartane's two files set one (her report §26.9 and §30; old:
    every committed file), and the polacre's two (package 90, her builder)."""
    for path in map(Path, NO_WHOLE_LATEEN):
        world = _at_sea(str(path), knots=10.0)
        said = world.submit("fill away")
        assert said.kind == "order.rejected" and said.text.endswith("She is not hove to."), path


@pytest.mark.parametrize(
    ("path", "laid"),
    [
        (
            "data/ships/frigate-36.yaml",
            [
                "Hauled up the courses; brailed up the spanker.",
                "Clewed up the fore topgallant.",
                "Braced the main topsail aback; braced up the other yards; hauled aft the head "
                "sheets; helm a-lee.",
            ],
        ),
        (
            "data/ships/cutter.yaml",
            ["Hauled flat aft the mainsail sheet; the foresail sheet to windward; helm a-lee."],
        ),
    ],
)
def test_a_ship_of_today_told_to_heave_to_with_the_wind_abaft_her_beam_is_laid_to_at_once(
    path, laid
):
    """The lead's nudge 153 (the reader's first changed copy): the coming to the wind before she is
    laid to (nudge 148, item 4 (a); `HeaveToScript._come_to`) is an all-lateen hull's alone. A
    ship of today under plain sail in 15 knots, the wind 112 degrees off, told to heave to: no
    "Luffed her up" line, and her lines of laying to at the tick her heave-to begins, as on the
    trunk before item 4. (A copy with the come-to let onto every ship luffs each up here, and
    lays the frigate to 68 s after the line and the cutter 81 s; the reader counted today's ships
    moved so in 52 cases of 60.)"""
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=15.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=248.0,
        ship_speed_kn=5.0,
    )
    world = make_world(7, path, scenario)
    world.submit("set plain sail")
    world.run(600)
    assert _off_and_way(world)[0] == pytest.approx(112.0, abs=0.5)
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    world.run(120)
    lines = world.log.all()[n0:]
    assert not [e for e in lines if "Luffed her up" in e.text]
    started = next(e for e in lines if e.kind == "evolution.started")
    steps = [e for e in lines if e.kind == "evolution.step"]
    assert [e.text for e in steps[: len(laid)]] == laid
    assert {e.tick for e in steps[: len(laid)]} == {started.tick}


@pytest.mark.parametrize(
    ("hour", "heading", "at_order", "at_laid"),
    [(2, 22.0, -35.09, -47.02), (12, 158.0, 35.41, 47.02)],
    ids=["by-night", "by-day"],
)
def test_brought_to_the_wind_her_yard_is_braced_as_she_comes_before_she_is_laid_to(
    tmp_path, hour, heading, at_order, at_laid
):
    """The lead's nudge 153 (the reader's second changed copy): "Luffed her up to bring the wind
    abeam, trimming the yards and sheets as she comes." is true of her yards. A hull of her rig
    (`_probe_as_her_file`) on her road in 20 knots, told to heave to from a broad reach, 112
    degrees off: by the tick she is laid to, 40 s on, her topsail yard has been braced from where
    it stood at the order (-35.09 and 35.41 degrees) to the trim for the wind on her beam (47.02
    degrees, on her tack), before the lay-to backs it. (A copy that does not brace the yards as
    she comes leaves it at the order's angle until the lay-to's own bracing.)"""
    world, n0 = _hove_to_on_her_road(
        write_ship(_probe_as_her_file(), tmp_path, "probe-as-her"), 20.0, hour, heading
    )
    yard = world.ship.spars["topsail.yard"]
    assert units.rad_to_deg(yard.brace_angle) == pytest.approx(at_order, abs=0.01)
    steps: list = []
    for _ in range(300):
        world.tick()
        steps = [e for e in world.log.all()[n0:] if e.kind == "evolution.step"]
        if len(steps) >= 2:
            break
    luffed, laid = steps[:2]
    assert luffed.text.startswith("Luffed her up")
    assert laid.text == "The jib sheet to windward; braced the topsail aback; helm a-lee."
    assert laid.tick - luffed.tick == 40
    assert units.rad_to_deg(yard.brace_angle) == pytest.approx(at_laid, abs=0.01)


@pytest.mark.parametrize(
    ("heading", "at_order", "at_laid"),
    [(22.0, (110.52, 0.17), (101.33, 0.21)), (158.0, (108.16, 0.24), (99.02, 0.27))],
    ids=["larboard", "starboard"],
)
def test_brought_to_the_wind_in_light_air_she_is_laid_to_after_two_minutes_coming_at_most(
    tmp_path, heading, at_order, at_laid
):
    """The lead's nudge 153 (the reader's third changed copy): her coming to the wind lasts two
    minutes at most (`LATEEN_COME_TO_S`), and then she is laid to as she lies. A hull of her rig
    on her road in a knot and a half by night, told to heave to from a broad reach with almost no
    way on her: she cannot be brought up to the beam, and is laid to 119 s after the line that
    luffs her (its own tick the first of her 120 s), 101 and 99 degrees off, still abaft the beam.
    (With the cap ten times longer she is laid to 201 and 181 s after it.)"""
    world, n0 = _hove_to_on_her_road(
        write_ship(_probe_as_her_file(), tmp_path, "probe-as-her"), 1.5, 2, heading
    )
    off, way = _off_and_way(world)
    assert off == pytest.approx(at_order[0], abs=0.05)
    assert way == pytest.approx(at_order[1], abs=0.01)
    steps: list = []
    for _ in range(400):
        world.tick()
        steps = [e for e in world.log.all()[n0:] if e.kind == "evolution.step"]
        if len(steps) >= 2:
            break
    luffed, laid = steps[:2]
    assert luffed.text.startswith("Luffed her up")
    assert laid.text == "The jib sheet to windward; braced the topsail aback; helm a-lee."
    assert laid.tick - luffed.tick == 119
    off, way = _off_and_way(world)
    assert off == pytest.approx(at_laid[0], abs=0.05)
    assert way == pytest.approx(at_laid[1], abs=0.01)


@pytest.mark.parametrize(("hour", "heading"), [(2, 22.0), (12, 158.0)], ids=["by-night", "by-day"])
def test_the_mark_of_an_earlier_failed_heave_to_is_cleared_when_she_is_told_to_heave_to(
    tmp_path, hour, heading
):
    """The lead's nudge 153 (the reader's fourth changed copy): the marks a failed heave-to leaves,
    from which `fill away` is taken (`LATEEN_IN_IRONS`, `LATEEN_LEFT_ABACK`), are cleared at the
    order to heave to anew, not when she is laid to. A hull of her rig on her road in 20 knots,
    a broad reach, 112 degrees off, with the mark a heave-to failed on the other tack leaves (set
    here as the failure sets it): `fill away` would be taken from it. Told to heave to, she
    comes to the wind; the heave-to is belayed while she comes, and `fill away` is refused: she
    is not hove to. (A copy that leaves the mark to the lay-to takes it there, and braces her
    yards full as if she had been left aback.)"""

    def marked(world) -> None:
        other = -1.0 if world.ship.dyn.tack == "starboard" else 1.0
        world.ship.extra[scripts.LATEEN_LEFT_ABACK] = other
        assert scripts.lateen_fill_away_taken(world.ship)

    world, n0 = _hove_to_on_her_road(
        write_ship(_probe_as_her_file(), tmp_path, "probe-as-her"), 20.0, hour, heading, marked
    )
    world.run(10)
    assert [e.text for e in world.log.all()[n0:] if e.kind == "evolution.step"] == [
        "Luffed her up to bring the wind abeam, trimming the yards and sheets as she comes."
    ]
    assert world.submit("belay that").kind == "work.belayed"
    world.run(5)
    said = world.submit("fill away")
    assert said.kind == "order.rejected" and said.text.endswith("She is not hove to."), said.text


# ---------------------------------------------------------------------------
# The lead's nudge 159: the tartane's list of seven, the engine's items (1 to 5)
# ---------------------------------------------------------------------------


def test_a_hull_of_her_rig_mans_her_braces_and_squares_her_yards_with_no_head_word(tmp_path):
    """The lead's nudge 159, item 3: her braced yards stand on her one great mast (the topsail
    over her great lateen), and are no head yards, as a vessel of one mast's are not. A hull of
    her rig (`_probe_as_her_file`) on her road in 20 knots by night from 326, hove to 300 s,
    filled away 300 s and worn: "Hands to the braces; heave to.", "Fill away; man the braces."
    and "Wind aft. Squared the yards; ...". Old: "the head braces" and "the head yards", her
    one yard on her foremost mast built with one (`_split_as_built`); every other line and
    tick the same."""
    world, n0 = _hove_to_on_her_road(
        write_ship(_probe_as_her_file(), tmp_path, "probe-as-her"), 20.0, 2, 326.0
    )
    world.run(300)
    assert "hove_to" in world.ship.extra
    assert world.submit("fill away").kind == "order.accepted"
    world.run(300)
    assert world.submit("wear ship").kind == "order.accepted"
    world.run(600)
    lines = [e.text for e in world.log.all()[n0:]]
    assert "Hands to the braces; heave to." in lines
    assert "Fill away; man the braces." in lines
    assert [line for line in lines if line.startswith("Wind aft")] == [
        "Wind aft. Squared the yards; shifted over the sheets; hauled out and braced up."
    ]
    assert [line for line in lines if line.startswith("Wore ship")] == [
        "Wore ship; braced sharp up on the starboard tack, heading SSW (202°)."
    ]
    for line in lines:
        assert "head braces" not in line and "head yards" not in line, line
        assert "after braces" not in line and "after yards" not in line, line


def _tack_she_lies_on(world) -> str:
    """The tack by the wind itself, as `scripts.lateen_astray` reads it (`dyn.tack` goes by her
    apparent wind, which her sternway turns)."""
    rel = units.wrap_pi(world.wind.direction_from - world.ship.dyn.heading)
    return "starboard" if rel > 0.0 else "larboard"


@pytest.mark.parametrize(
    ("points", "at_s", "kind", "said", "filled"),
    [
        (
            12.0,
            10,
            "ship.filled_away",
            "Braced full on the larboard tack; she has come round through the wind onto the "
            "starboard tack, the wind on the starboard bow, and she makes three knots of sternway. "
            f"{scripts.LATEEN_WAY_OUT}.",
            4.99,
        ),
        (
            10.0,
            60,
            "ship.way",
            "She gathers way, but she has come round through the wind onto the starboard tack, the "
            f"wind on the starboard quarter, abaft the beam. {scripts.LATEEN_WAY_OUT}.",
            4.47,
        ),
    ],
    ids=["as-she-is-braced-full", "as-she-gathers-way"],
)
def test_filled_away_and_come_round_through_the_wind_she_is_told_so_and_wear_ship_fills_her(
    tmp_path, points, at_s, kind, said, filled
):
    """The lead's nudge 159, item 1: filled away from her heave-to, an all-lateen hull that has
    come round through the wind is told the tack she lies on, never that she is filled away on
    the other, and the order that fills her. A hull of her rig on her road in 20 knots by night
    from 326, hove to on the larboard tack 300 s and told `fill away`, the wind shifted at a
    stroke after the order (a squall's front: 12 points at 10 s, so that she is round as she is
    braced full; 10 points at 60 s, after "Braced full on the larboard tack; ... no headway on
    her yet." is said of her on that tack, so that she is round as she gathers way). Old:
    "Braced full on the larboard tack; steering ESE (112°); she has no headway on her yet." 83
    degrees off on the starboard tack with three knots of sternway, and "She gathers headway;
    filled away on the larboard tack." on the starboard, 152 and 154 degrees off. `wear ship`,
    which the line names, given 10 s after it, has her close-hauled on the larboard tack 900 s
    on. `box her off` serves as well (full on the starboard tack in the first; in the second, 168
    degrees off, round by the stern onto the larboard); `full and by` leaves her aback. Her watch
    is kept as before, and casts her as before: the lines alone are mended."""
    world, n0 = _hove_to_on_her_road(
        write_ship(_probe_as_her_file(), tmp_path, "probe-as-her"), 20.0, 2, 326.0
    )
    world.run(300)
    assert "hove_to" in world.ship.extra and _tack_she_lies_on(world) == "larboard"
    m0 = len(world.log.all())
    assert world.submit("fill away").kind == "order.accepted"
    told: list = []
    for second in range(1, 901):
        if second == at_s:
            _shift_the_wind(world, points)
        k0 = len(world.log.all())
        world.tick()
        _no_line_of_the_other_tack(world, k0)
        told = [e.text for e in world.log.all()[m0:] if e.kind == kind]
        if told:
            break
    assert told == [said]
    assert _tack_she_lies_on(world) == "starboard"
    world.run(10)
    assert world.submit("wear ship").kind == "order.accepted"
    world.run(900)
    off, way = _off_and_way(world)
    assert _tack_she_lies_on(world) == "larboard"
    assert off == pytest.approx(67.5, abs=1.0) and way == pytest.approx(filled, abs=0.1)


def _no_line_of_the_other_tack(world, k0: int) -> None:
    """Filled away for the larboard tack: no line since `k0` says her filled away on it while she
    lies on the starboard, and each of her way said so names the tack she lies on."""
    if _tack_she_lies_on(world) != "starboard":
        return
    for e in world.log.all()[k0:]:
        assert "illed away on the larboard" not in e.text, e.text
        if e.kind in ("ship.way", "ship.filled_away"):
            assert "onto the starboard tack" in e.text, e.text


@pytest.mark.parametrize(
    ("held_off", "said", "filled"),
    [
        (
            False,
            "Her way lost, she has come round through the wind onto the starboard tack, the wind "
            "on the starboard bow, and she makes half a knot of sternway. "
            f"{scripts.LATEEN_WAY_OUT}.",
            5.17,
        ),
        (
            True,
            "Braced full ten minutes, she has gathered no headway; she has come round through the "
            "wind onto the starboard tack, the wind on the starboard quarter, abaft the beam, and "
            f"she makes a knot and a half of sternway. {scripts.LATEEN_WAY_OUT}.",
            4.46,
        ),
    ],
    ids=["her-way-lost", "ten-minutes-and-no-headway"],
)
def test_her_watch_says_the_tack_she_has_come_round_onto_and_wear_ship_fills_her(
    tmp_path, monkeypatch, held_off, said, filled
):
    """The lead's nudge 159, item 1, her watch's own lines (`scripts.watch_filled_away`): filled
    away and come round through the wind, she is told the tack she lies on and the order that
    fills her, where she was said filled away with sternway on the other. Your reader's case on
    her file at 2315 s: "Filled away, she has lost her way and makes sternway, under a knot, the
    wind 88° on the starboard bow." A hull of her rig on her road in 20 knots by night from 326,
    hove to on the larboard tack 300 s and told `fill away`. Her way lost: the wind shifted 6
    points at 10 s, so that she gathers headway on her tack before her cast, and 12 points 5 s
    after, which takes her round; old, "Filled away, she has lost her way and makes sternway,
    under a knot, the wind 82° on the starboard bow." 82 degrees off on the starboard tack. Ten
    minutes and no headway: the wind shifted 9 points at 10 s, her cast held off past her watch
    (`scripts.CAST_GRACE_S`), as it may be held by work in hand on her head sails; old, "Braced
    full ten minutes, she has gathered no headway and makes a knot of sternway, the wind 113° on
    the starboard bow." 106 degrees off on the starboard tack. `wear ship`, which the line
    names, given 10 s after it, has her close-hauled on the larboard tack 900 s on; `box her off`
    has her full on the starboard."""
    if held_off:
        monkeypatch.setattr(scripts, "CAST_GRACE_S", 900.0)
    world, n0 = _hove_to_on_her_road(
        write_ship(_probe_as_her_file(), tmp_path, "probe-as-her"), 20.0, 2, 326.0
    )
    world.run(300)
    assert "hove_to" in world.ship.extra and _tack_she_lies_on(world) == "larboard"
    m0 = len(world.log.all())
    assert world.submit("fill away").kind == "order.accepted"
    gathered = None
    told: list = []
    for second in range(1, 901):
        if second == 10:
            _shift_the_wind(world, 9.0 if held_off else 6.0)
        if gathered is not None and second == gathered + 5:
            _shift_the_wind(world, 12.0)
        k0 = len(world.log.all())
        world.tick()
        _no_line_of_the_other_tack(world, k0)
        way = [e.text for e in world.log.all()[m0:] if e.kind == "ship.way"]
        if gathered is None and not held_off and way:
            assert way == ["She gathers headway; filled away on the larboard tack."]
            gathered = second
        told = way[1:] if not held_off else way
        if told:
            break
    assert told == [said]
    assert _tack_she_lies_on(world) == "starboard"
    world.run(10)
    assert world.submit("wear ship").kind == "order.accepted"
    world.run(900)
    off, way = _off_and_way(world)
    assert _tack_she_lies_on(world) == "larboard"
    assert off == pytest.approx(67.5, abs=1.0) and way == pytest.approx(filled, abs=0.1)


@pytest.mark.parametrize(
    ("hour", "knots", "told", "filled"),
    [
        (
            14,
            30.0,
            "She has fallen off, the wind on the larboard quarter, abaft the beam, and the helm "
            "and the sheets will not bring her to: hove to no longer, the topsail still to the "
            f"mast. {scripts.LATEEN_WAY_OUT}. The helm keeps her full and by.",
            6.57,
        ),
        (
            12,
            25.0,
            "Could not heave to: she would not lie to on the larboard tack, the wind on the "
            "larboard quarter, abaft the beam; the topsail left aback and the helm amidships. "
            f"{scripts.LATEEN_WAY_OUT}.",
            5.67,
        ),
    ],
    ids=["hove-to", "as-she-is-brought-to"],
)
def test_lying_past_the_beam_with_sternway_she_is_told_in_the_watchs_own_time(
    tmp_path, hour, knots, told, filled
):
    """The lead's nudge 159, item 4: an all-lateen hull lying past the beam with sternway, hove to
    or as her heave-to brings her to, is told so in the watch's own time (`abaft_s`, 120 s), by
    her head's mean (`scripts.LATEEN_LIE_MEAN_S`), her yaw smoothed. A hull of her rig on her
    road from 326: hove to in 30 knots by day, she yaws 89 to 104 degrees off at about a knot
    astern; and in 25 knots by day she drifts past the beam as she is brought to. Each is told
    125 and 139 s after she first lies 95 degrees off astern, and `wear ship`, which the line
    names, has her close-hauled on the other tack 900 s on. Old: hove to, never in 900 s, the
    count beginning again each time her yaw took her inside the beam; brought to, only by the
    heave-to's `way_off_timeout_s`, 560 s after."""
    world, n0 = _hove_to_on_her_road(
        write_ship(_probe_as_her_file(), tmp_path, "probe-as-her"), knots, hour, 326.0
    )
    first = None
    lines: list = []
    for second in range(1, 901):
        world.tick()
        off, way = _off_and_way(world)
        if first is None and off > 95.0 and way < 0.0:
            first = second
        lines = [
            e
            for e in world.log.all()[n0:]
            if e.kind == "evolution.failed" or "hove to no longer" in e.text
        ]
        if lines:
            break
    assert first is not None and [e.text for e in lines] == [told]
    assert second - first <= 120 + scripts.LATEEN_LIE_MEAN_S, (first, second)
    assert world.submit("wear ship").kind == "order.accepted"
    world.run(900)
    off, way = _off_and_way(world)
    assert _tack_she_lies_on(world) == "starboard"
    assert off == pytest.approx(67.5, abs=1.0) and way == pytest.approx(filled, abs=0.1)


@pytest.mark.parametrize(
    ("knots", "said"),
    [
        (0.6, "half a knot"),
        (1.2, "a knot"),
        (1.52, "a knot and a half"),
        (1.74, "a knot and a half"),
        (1.76, "two knots"),
        (2.51, "two knots and a half"),
        (4.14, "four knots"),
    ],
)
def test_a_way_is_said_to_the_half_knot(knots, said):
    """The lead's nudge 159, item 5: an all-lateen hull's way in her lines ("she forereaches at
    ...", "she makes ... of sternway") is said to the half knot, the figure she makes. Old: to the
    whole knot, at the least one, so that 1.52 knots was "two knots" and 2.51 "three knots"."""
    assert scripts._knots(knots) == said


@pytest.mark.parametrize(("hour", "heading"), [(2, 338.0), (12, 202.0)], ids=["by-night", "by-day"])
def test_lie_a_try_is_refused_her_in_words_that_name_her_heave_to_and_it_lays_her_to(
    tmp_path, hour, heading
):
    """The lead's nudge 159, item 2, the second way (nudge 160): `lie a-try` hands her topsail and
    her jib and leaves her lateens drawing, and "Lying a-try under the topsail, helm a-lee." was
    said of the trader as she sailed on. A hull of her rig (`_probe_as_her_file`) on her road in
    35 knots is refused it in words that name her heave-to, and `heave to`, given then, lays her
    to. Old: `lie a-try` taken."""
    refused = []

    def lie_a_try(world):
        refused.append(world.submit("lie a-try"))

    world, n0 = _hove_to_on_her_road(
        write_ship(_probe_as_her_file(), tmp_path, "probe-as-her"), 35.0, hour, heading, lie_a_try
    )
    assert [(r.kind, r.text) for r in refused] == [
        (
            "order.rejected",
            "Order not carried out ('lie a-try'): Her lateens would drive her on under the "
            "topsail; 'heave to' is her way of lying to.",
        )
    ]
    hove = False
    for _ in range(900):
        world.tick()
        hove = hove or "hove_to" in world.ship.extra
    assert hove
    assert not [e for e in world.log.all()[n0:] if "a-try" in e.text]


@pytest.mark.parametrize(
    ("hands", "waits", "worn_s"),
    [
        (None, [], 677),
        (3, ["By the wind; she is worn when the mizen is shifted."], 765),
    ],
    ids=["her-company", "three-hands"],
)
def test_her_wear_says_steady_once_and_says_when_it_waits_on_her_lateens_alone(
    tmp_path, monkeypatch, hands, waits, worn_s
):
    """The owner's answer T-35b of 2026-12-05 (her report's section 35.9): a hull of her rig
    (`_probe_as_her_file`) on her road in 35 knots, the larboard watch on deck, told `wear ship`
    on the starboard tack. Her come-to on the new tack is said "Steady on NNW (338°)." once, as
    for a course given; with her company cut to three hands to give (`hands_to_give`), her
    mainsail and then her mizen shifted one after another, she is by the wind with all else done
    while the mizen is shifted, and a line says so, once. Her wear takes the seconds it took.
    Old: "Steady on" said again every twenty seconds of her come-to, seven times and five, and no
    word of what the wear waited on; worn at the same seconds."""
    if hands is not None:
        monkeypatch.setattr(scripts, "hands_to_give", lambda _ship: hands)
    path = write_ship(_probe_as_her_file(), tmp_path, "probe-as-her")
    world = _on_her_road(path, 35.0, 2, 202.0, watch="larboard")
    n0, t0 = len(world.log.all()), world.clock.tick
    assert world.submit("wear ship").kind == "order.accepted"
    worn = None
    for s in range(1, 901):
        world.tick()
        if any(e.kind == "ship.wore" for e in world.log.all()[n0:]):
            worn = s
            break
    lines = world.log.all()[n0:]
    assert worn == worn_s
    assert [e.text for e in lines if e.kind == "helm.steady"] == ["Steady on NNW (338°)."]
    assert [e.text for e in lines if "she is worn when" in e.text] == waits
    shifted = [e.tick - t0 for e in lines if e.text.startswith("Shifted the")]
    assert len(shifted) == 2 and max(shifted) <= worn_s


def test_the_owners_run_steered_across_her_stern_and_trimmed_on_the_bad_hand_she_draws(tmp_path):
    """The owner's run (her report's section 35.13; the lead's nudge 167), on a hull of her rig
    (`_probe_as_her_file`): seed 7, the wind north 12 kn as the command line gives it, her head
    180 from rest; `set plain sail`, 600 s; `steer 270`, across her wake by the stern and, her
    topsail not yet set, gybed by the helm, 420 s (the trader, her topsail set, turned eight
    points less a fiftieth and was steered by the helm): her lateens lie on their masts on the
    bad hand, their sheets eased right off and held to the old lee. `trim sails` then braces her
    yard and hauls her lateens' sheets on the lee: never held to windward, no sail backed, on
    her course, and faster than left as she was. Old: hauled on the old lee, now the weather,
    she was backed, spun through the wind and lost her way."""
    path = write_ship(_probe_as_her_file(), tmp_path, "probe-as-her")
    way = {}
    for trimmed in (True, False):
        scenario = Scenario()
        scenario.wind_from_deg, scenario.wind_speed_kn, scenario.ship_heading_deg = 0.0, 12.0, 180.0
        world = make_world(7, path, scenario)
        ship = world.ship
        world.submit("set plain sail")
        world.run(600)
        assert world.submit("steer 270").kind == "helm.order"
        world.run(420)
        lateens = [sl for sl in ship.sails.values() if yard_trim.keeps_its_side(sl) and sl.is_set]
        assert len(lateens) == 2 and all(sl.lug_side == "starboard" for sl in lateens)
        assert units.rad_to_deg(ship.dyn.apparent_wind_angle) > 0.0  # the wind on that side
        n0 = len(world.log.all())
        if trimmed:
            world.submit("trim sails")
        heads = []
        for _ in range(600):
            world.tick()
            heads.append(units.rad_to_deg(ship.dyn.heading))
            for sl in lateens:
                assert not yard_trim.read_sheet(ship, sl).held_to_windward, sl.id
        assert not [e for e in world.log.all()[n0:] if e.kind == "sail.backed"]
        assert all(abs(h - 270.0) < 3.0 for h in heads)
        way[trimmed] = units.ms_to_knots(ship.dyn.u)
    assert (way[True], way[False]) == (pytest.approx(3.43, abs=0.01), pytest.approx(1.65, abs=0.01))


@pytest.mark.parametrize(
    ("order", "said", "held", "aback"),
    [
        ("haul in the mainsail sheet", "Hauled the main lateen sheet;", "lee", False),
        ("haul home the mainsail sheet", "Hauled the main lateen sheet flat aft;", "lee", False),
        (
            "haul the mainsail sheet to windward",
            "Hauled the main lateen sheet to windward;",
            "weather",
            True,
        ),
    ],
    ids=["haul-in", "haul-home", "to-windward"],
)
def test_the_owners_run_her_sheet_hauled_on_the_bad_hand_with_no_side_said_is_hauled_on_the_lee(
    tmp_path, order, said, held, aback
):
    """The owner's answer T-sh of 2026-12-05 (the lead's nudge 169): the owner's run of the case
    above, with a sheet order given in the trim's place. Hauled with no side said (`haul in`,
    `haul home`), the great lateen's sheet, held to the old lee, now the weather, is hauled on the
    lee: the reply says no "aback", and in 600 s no sail is backed and she is never aback, on her
    course. Said `to windward`, it is hauled there and she is held aback, as before. Old: `haul
    in the mainsail sheet` was hauled where the sheet was held, "...; aback.", the great lateen
    backed and she taken aback."""
    path = write_ship(_probe_as_her_file(), tmp_path, "probe-as-her")
    scenario = Scenario()
    scenario.wind_from_deg, scenario.wind_speed_kn, scenario.ship_heading_deg = 0.0, 12.0, 180.0
    world = make_world(7, path, scenario)
    ship = world.ship
    world.submit("set plain sail")
    world.run(600)
    world.submit("steer 270")
    world.run(420)
    great = ship.sails["main.lateen"]
    (sheet,) = ship.sheets_of(great)
    lee = yard_trim.side_name(yard_trim.lee_side_sign(ship))
    weather = "larboard" if lee == "starboard" else "starboard"
    assert great.lug_side == weather and sheet.held_side == weather  # the bad hand, the old lee
    n0 = len(world.log.all())
    reply = world.submit(order)
    assert reply.kind == "line.hauled" and reply.text.startswith(said)
    assert reply.text.endswith("; aback.") is aback
    assert sheet.held_side == {"lee": lee, "weather": weather}[held]
    heads = []
    for _ in range(600):
        world.tick()
        heads.append(units.rad_to_deg(ship.dyn.heading))
    bad = [e.kind for e in world.log.all()[n0:] if e.kind in ("ship.aback", "sail.backed")]
    if aback:
        assert "sail.backed" in bad
    else:
        assert bad == []
        assert all(abs(h - 270.0) < 3.0 for h in heads)


@pytest.mark.parametrize("ship", ["brig", "probe-as-her"])
def test_a_turn_across_the_wind_by_the_stern_is_judged_by_the_wind_her_sails_feel(tmp_path, ship):
    """The owner's answer T-w of 2026-12-05, "The wind her sails feel" (her report's section
    35.13: her head lay a fiftieth of a degree past the mean wind's wake and her sails' wind five
    degrees the other side). Running before the wind, her head half a degree to starboard of the
    mean wind's wake and the wind her sails feel 4½ degrees on her larboard quarter, a course
    more than eight points round to starboard crosses her sails' wake and is worn for, and the
    same to larboard crosses only the mean wind's and is the helm's; and the other way about with
    her head and her sails' wind each on the other side. Every ship (`navigation.sails_wind_from`):
    the brig, and the probe as a hull of her rig. Old: by the mean wind, each the other way."""
    path = (
        "data/ships/brig.yaml"
        if ship == "brig"
        else str(write_ship(_probe_as_her_file(), tmp_path, "probe-as-her"))
    )
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=12.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=180.5,
        ship_speed_kn=4.0,
    )
    world = make_world(7, path, scenario)
    world.submit("set plain sail")
    world.run(900)
    dyn = world.ship.dyn
    judged = []
    cases = [
        (180.5, -175.5, 280.0),
        (180.5, -175.5, 80.0),
        (179.5, 175.5, 80.0),
        (179.5, 175.5, 280.0),
    ]
    for head, felt, course in cases:
        dyn.heading, dyn.apparent_wind_angle = math.radians(head), math.radians(felt)
        judged.append(navigation.judge_course(world.ship, math.radians(course), True).branch)
    assert judged == ["wear", "helm", "wear", "helm"]


def test_a_turn_by_the_stern_from_close_hauled_is_judged_through_the_mean_winds_wake():
    """T-w mended at its cause (`navigation._crosses`): her sails' wind is judged by where her
    head lies between its wake and the mean wind's, and elsewhere the wake she turns through is
    the mean wind's, for her sails' wind swings aft as she bears away. The brig close-hauled on
    the larboard tack at 25, the wind from 315 (its wake 135) and her sails' wind 17.5 degrees,
    about a point and a half, forward of it (52.5 degrees on her larboard bow against the mean
    wind's 70; its wake 152.5): a course of 140 or 152, past the mean wind's wake, is worn for,
    and 130, short of it, is the helm's. Old (`c477f93b`): 140 and 152 given to the helm by her
    sails' wake, her yards left braced for the larboard tack; the frigate's chase of
    `tests/test_ships.py` on 152 made 3.19 knots so, and 6.09 worn (`docs/dev/TuningNotes.md`)."""
    scenario = Scenario(
        wind_from_deg=315.0,
        wind_speed_kn=12.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=25.0,
        ship_speed_kn=4.0,
    )
    world = make_world(7, "data/ships/brig.yaml", scenario)
    world.submit("set plain sail")
    world.run(300)
    dyn = world.ship.dyn
    judged = []
    for course in (130.0, 140.0, 152.0):
        dyn.heading, dyn.apparent_wind_angle = math.radians(25.0), math.radians(-52.5)
        judged.append(navigation.judge_course(world.ship, math.radians(course), True).branch)
    assert judged == ["helm", "wear", "wear"]
