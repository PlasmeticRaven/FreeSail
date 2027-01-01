"""The marks and the dangers in sight, served with the coast for the WebGL view to draw (package
155): a light, a tower, a church, a castle, a mill, a beacon, a sea mark; a rock that stands, a
rock awash, a ledge that dries. Each is its own model, composed here of plain solids in metres
about its place, and drawn by the page (`client/marks.js`) in the coast's own mesh.

**What is served** (`marks_view`, the coast's key `marks`, left out where nothing is in sight): for
each thing `at` (metres north and east of her, whole), `turn`, `solids` (the page's vocabulary,
client/marks.js) and, while it burns, `lights`. No name, no id, no kind, no place on the globe: what
it is the eye tells by its shape, as the eye does. A rock's ruggedness is one of `SHAPES` and no
number of its own. Small parts (a window, a door, a rail) are served only within `FINE_M`.

**What is in sight** (`sighted`) is the chart's own rule, `Chart.in_sight`, and never a copy of it:
- by day a mark as far as its top stands above the horizon and the weather lets it be seen, a danger
  within its three miles and only while the tide leaves it uncovered; a light not yet built never;
- by night a light that burned in the year, its tower, and every building, as the coast beside it
  is seen (`chart.land_seen_nm`: a mile, a league under a moon), dark as the land is dark. No rock
  and no ledge is served but by day, for the lookout sees none: the view warns of nothing that her
  deck cannot see.
- A STOPGAP, until the lookout's rule asks the land between (carried fault 647): a light is served
  no farther than land is drawn by night, and not to its range, since beyond the drawn land there
  is nothing to hide it where a hill stands before it (`_LIGHTS_TO_THEIR_RANGE`).

**Where the top stands** is the entry's height above the sea (`height_m`; a light's, its lantern).
The walls run down to the ground as it is drawn there (`_Drawn`); where that leaves less than such a
building can be, it stands on the ground at its least height; where more than it can be, on a knoll.
A rock's head is the entry's height, or for one that covers, its `dries_m` less the tide now.

**What it looks like** is read from its entry: the form, the colour and the count its own words give
(`LIGHTS`, `BUILDINGS`, `DANGERS`, by id, each from the entry and the source it cites; what neither
says, judgement). One whose entry does not say enough is drawn as the plain kind (`plain`); one
whose drawing would be a guess at where it runs (a mole) is not drawn (`UNDRAWN`).
"""

from __future__ import annotations

import base64
import math
import zlib
from functools import partial
from typing import Any, NamedTuple

import numpy as np

from freesail.api import viewer_models
from freesail.api.viewer_models import BUILDINGS, DANGERS, LIGHTS, UNDRAWN

STRUCTURES = frozenset({"light", "tower", "church", "castle", "beacon", "mill", "mark"})
DANGERS_OF = frozenset({"rock", "ledge", "drying"})
FINE_M = 2_500.0  # the small parts are served within this (judgement: a window a metre wide there
# spans less than the half of what the eye tells apart)
TEETH_M = 4_000.0  # and a wall's battlements within this
SHAPES = 64  # the rocks' shapes: too few to tell which rock one is
WARM_LAT = (
    44.6  # south of this the plain wall is the south's ochre, north of it granite (judgement)
)
EARTH_M = 300.0  # the land whose colour a made rise takes lies within this of its place
RUN_M = 4.0  # how finely the shore is sought about a made rise (a sixth of the near ring's cell)
# how far past its level a rise's brow is thrown, and past its run a spur, at the most
# (`hill`, client/marks.js)
HILL_OUT, HILL_SPUR = 1.2, 1.34
ROCK_TOP = 0.7  # the least of its size that a rock built on keeps at its top (`crag`, the same)
HEADS_M = 120.0  # no head of a cluster is drawn farther than this from the place its entry gives

Solid = dict[str, Any]

# the stopgap's one switch: True when `Chart.in_sight` asks the land between (carried fault 647)
_LIGHTS_TO_THEIR_RANGE = False


class Sight(NamedTuple):
    """One thing in sight: the chart's feature (never served), whether its body is seen or its
    light alone, whether its light is, the tide, its water's highest tide, the height of the sea
    that is running, and of the eye it is seen from."""

    feature: Any
    body: bool
    burning: bool
    tide_m: float
    high_m: float
    sea_m: float
    eye_m: float = 0.0


def _shape(f: Any) -> int:
    return zlib.crc32(f.id.encode("utf-8")) % SHAPES + 1


def _r(x: float) -> float:
    return round(float(x), 1)


# ---------------------------------------------------------------------------
# What is in sight
# ---------------------------------------------------------------------------


def sighted(world: Any, seen_m: float, eye_m: float) -> tuple[Sight, ...]:
    """What is in sight from her now, taken under the World's lock with the coast's own ask
    (`viewer_coast.what_is_asked`): `seen_m` how far land is seen now, `eye_m` her lookout's eye."""
    from freesail.api import viewer_coast

    chart, pos = world.chart, world.position
    if not hasattr(chart, "in_sight"):
        return ()
    daylight = str(getattr(world, "daylight", "day") or "day")
    moonlit = bool(getattr(getattr(world, "lookout", None), "moonlit", False))
    tide = float(getattr(world, "tide_height_m", 0.0) or 0.0)
    when = world.clock.ship_time
    bodies = {
        s.feature.id: s.feature
        for s in chart.in_sight(pos, eye_m, seen_m / 1852.0, "day", when, tide_m=tide)
        if _drawn_kind(s.feature) and (daylight == "day" or s.feature.kind not in DANGERS_OF)
    }
    lights = {}
    if daylight != "day":
        vis = viewer_coast._visibility_m(world) / 1852.0
        lights = {
            s.feature.id: s.feature
            for s in chart.in_sight(pos, eye_m, vis, daylight, when, moonlit, tide_m=tide)
            if s.seen_as == "light" and (_LIGHTS_TO_THEIR_RANGE or s.feature.id in bodies)
        }
    sea = world.sea.reading().height_m if getattr(world, "sea", None) is not None else 0.0
    return tuple(
        Sight(f, fid in bodies, fid in lights, tide, _highest_tide(f), sea, eye_m)
        for fid, f in (bodies | lights).items()
        if fid not in UNDRAWN
    )


def _drawn_kind(f: Any) -> bool:
    return f.kind in STRUCTURES or f.kind in DANGERS_OF or (f.kind == "island" and f.grid_lacks)


def _highest_tide(f: Any) -> float:
    if f.kind in STRUCTURES:
        return 0.0
    from freesail.core.world import _tide_table
    from freesail.world.regimes import tide_span
    from freesail.world.tide import load_tide

    return float(tide_span(_tide_table(load_tide), f.position)[1])


class _Drawn:
    """The land as the coast serves it, read back from its rings: how high it is drawn at a place
    so many metres north and east of her."""

    def __init__(self, rings: list[dict[str, Any]]) -> None:
        self.rings: list[tuple[Any, ...]] = []
        self.kinds: list[np.ndarray] = []
        for r in rings:
            n = r["n"]
            dm = np.frombuffer(base64.b64decode(r["heights_dm"]), "<u2").reshape(n, n)
            self.rings.append((r["half_m"], r["cell_m"], r["mid_m"], n, dm / 10.0))
            self.kinds.append(np.frombuffer(base64.b64decode(r["kinds"]), np.uint8).reshape(n, n))

    def at(self, north: float, east: float) -> float:
        """The drawn height, between the middles of the cells about it, by the finest ring that
        has it; 0 where no land is drawn."""
        for half, cell, mid, n, h in self.rings:
            i, j = (north - mid[0] + half) / cell - 0.5, (east - mid[1] + half) / cell - 0.5
            a, b = math.floor(i), math.floor(j)
            if a < 0 or b < 0 or a + 1 >= n or b + 1 >= n:
                continue
            u, v = i - a, j - b
            low = h[a, b] * (1 - v) + h[a, b + 1] * v
            return float(low * (1 - u) + (h[a + 1, b] * (1 - v) + h[a + 1, b + 1] * v) * u)
        return 0.0

    def runs(self, north: float, east: float, ways: np.ndarray, most: float) -> np.ndarray:
        """How far land is drawn from a place each way of `ways` (radians, north through east),
        without a break, up to `most` metres: to the last of points `RUN_M` apart."""
        out = np.arange(1, int(most / RUN_M) + 2) * RUN_M
        n = north + out[None, :] * np.cos(ways)[:, None]
        e = east + out[None, :] * np.sin(ways)[:, None]
        high, unknown = np.zeros(n.shape), np.ones(n.shape, dtype=bool)
        for half, cell, mid, cells, h in self.rings:
            i, j = (n - mid[0] + half) / cell - 0.5, (e - mid[1] + half) / cell - 0.5
            a, b = np.floor(i).astype(int), np.floor(j).astype(int)
            here = unknown & (a >= 0) & (b >= 0) & (a + 1 < cells) & (b + 1 < cells)
            a, b, u, v = a[here], b[here], (i - a)[here], (j - b)[here]
            low = h[a, b] * (1 - v) + h[a, b + 1] * v
            high[here] = low * (1 - u) + (h[a + 1, b] * (1 - v) + h[a + 1, b + 1] * v) * u
            unknown &= ~here
        water = high <= 0.05
        first = np.where(water.any(axis=1), water.argmax(axis=1), out.size)
        return np.minimum(first * RUN_M, most)

    def earth(self, north: float, east: float) -> str:
        """The colour of the land drawn about a place: the built land's where any lies within
        `EARTH_M`, else the stand-in's."""
        from freesail.api.viewer_coast import BUILT

        for (_half, cell, mid, n, _h), kinds in zip(self.rings, self.kinds, strict=True):
            along = (np.arange(n) + 0.5) * cell - 0.5 * n * cell
            north2, east2 = (along + mid[0] - north) ** 2, (along + mid[1] - east) ** 2
            near = north2[:, None] + east2[None, :] <= max(EARTH_M, cell) ** 2
            if (kinds[near] & 0x7F == BUILT).any():
                return "earth"
        return "land"


# ---------------------------------------------------------------------------
# A model and its solids
# ---------------------------------------------------------------------------


class Model:
    """A thing as it is composed: where its ground is, how high its top is to stand, and the solids
    laid so far. `n` and `e` are metres of its own, before its turn."""

    def __init__(self, f: Any, top: float, ground: float, low: float, far: float, sea: float):
        self.f, self.top, self.ground, self.low, self.far, self.sea = f, top, ground, low, far, sea
        self.turn = 0.0
        self.solids: list[Solid] = []
        self.lights: list[dict[str, Any]] = []
        self.foot_rock: Solid | None = None  # the rock it stands high on, where no land is drawn
        self.fine = far <= FINE_M
        self.seed = _shape(f)
        self.earth = "land"
        self.stone = "ochre" if f.lat_deg < WARM_LAT else "granite"

    # -- the page's solids -------------------------------------------------------

    def turned(self, c: str, profile: list, n: int = 16, at=(0.0, 0.0), turn: float = 0.0) -> None:
        if not self.fine and n > 8:
            n = 10
        s: Solid = {"t": "turned", "c": c, "n": n, "profile": [[_r(r), _r(z)] for r, z in profile]}
        self._put(s, at, turn)

    def square(self, c: str, side0: float, side1: float, z0: float, z1: float, at=(0.0, 0.0)):
        """A square shaft, `side0` at its foot and `side1` at its top, closed above."""
        k = math.sqrt(0.5)
        self.turned(c, [(side0 * k, z0), (side1 * k, z1), (0.0, z1)], 4, at, math.pi / 4)

    def box(self, c: str, size, z0: float, z1: float, at=(0.0, 0.0), turn: float = 0.0) -> None:
        s: Solid = {"t": "block", "c": c, "size": [_r(size[0]), _r(size[1])], "z": [_r(z0), _r(z1)]}
        self._put(s, at, turn)

    def gable(
        self, c, size, eaves, ridge, at=(0.0, 0.0), turn=0.0, ends: str = "", hip: bool = False
    ) -> None:
        s: Solid = {"t": "gable", "c": c, "size": [_r(x) for x in size]}
        s["z"] = [_r(eaves), _r(ridge)]
        if hip:
            s["hip"] = True
        elif ends:
            s["ends"] = ends
        self._put(s, at, turn)

    def prism(self, c, pts, z0, z1, batter=0.0, top: str = "", at=(0.0, 0.0)) -> None:
        s: Solid = {"t": "prism", "c": c, "pts": [[_r(a), _r(b)] for a, b in pts]}
        s |= {"z": [_r(z0), _r(z1)], "batter": _r(batter)} | ({"top": top} if top else {})
        self._put(s, at, 0.0)

    def wall(self, c, pts, z0, z1, thick=1.0, teeth=0.0, closed=True) -> None:
        s: Solid = {"t": "wall", "c": c, "pts": [[_r(a), _r(b)] for a, b in pts]}
        s |= {"z": [_r(z0), _r(z1)], "thick": _r(thick), "closed": closed}
        if teeth and self.far <= TEETH_M:
            s["teeth"] = teeth
        self.solids.append(s)

    def bar(self, c: str, a, b, w: float) -> None:
        self.solids.append({"t": "bar", "c": c, "a": [*map(_r, a)], "b": [*map(_r, b)], "w": w})

    def crag(
        self, c, size, z0, top, form="stack", at=(0.0, 0.0), turn=0.0, wet=0.0, seed=0, n=0
    ) -> None:
        sides = n or max(11, min(30, int(13 + max(size) / 3)))
        s: Solid = {"t": "crag", "c": c, "size": [_r(size[0]), _r(size[1])], "form": form}
        s |= {"z": [_r(z0), round(float(top), 2)], "n": sides if self.fine else min(sides, 14)}
        s |= {"seed": (self.seed + seed) % SHAPES + 1} | ({"wet": _r(wet)} if wet > 0 else {})
        self._put(s, at, turn)

    def hill(self, edge: float, lo: float, top: float) -> None:
        """Ground raised under a thing, from the drawn land at `lo`: level under all of it and for
        `edge` metres about its middle, then falling by spurs and hollows over `run` metres, in the
        colour of the land beside it and lit as that land is, so that it reads as the land it stands
        for. Where it is level, and where the land ends, are laid when all that stands on it is
        known (`_ground_the_rise`)."""
        n, lo = (32 if self.fine else 20), max(lo, 0.0)
        s: Solid = {"t": "hill", "c": self.earth, "level": [edge] * n, "run": _r(2.4 * (top - lo))}
        s |= {"z": [_r(max(lo - 0.5, 0.0)), _r(top)], "seed": self.seed}
        self._put(s, (0.0, 0.0), 0.0)

    def surf(self, size, at=(0.0, 0.0), turn=0.0, seed=0) -> None:
        """Broken water about a rock: by the sea that is running, and a little at any time."""
        high = 0.25 + 0.5 * min(self.sea, 5.0)
        s: Solid = {"t": "surf", "c": "foam", "size": [_r(size[0]), _r(size[1])], "high": _r(high)}
        s["seed"] = (self.seed + seed) % SHAPES + 1
        s["n"] = max(14, min(64, int(max(size) * 2.0)))
        self._put(s, at, turn)

    def _put(self, s: Solid, at, turn: float) -> None:
        if at[0] or at[1]:
            s["at"] = [_r(at[0]), _r(at[1])]
        if turn:
            s["turn"] = round(float(turn), 3)
        self.solids.append(s)

    def light(self, z: float, at=(0.0, 0.0), fire: bool = False, every: float = 0.0) -> None:
        q: dict[str, Any] = {"at": [_r(at[0]), _r(at[1]), _r(z)]}
        if fire:
            q["fire"] = True
        if every:
            q["every"] = every
        self.lights.append(q)

    # -- what the models share ---------------------------------------------------

    def stand(self, least: float, most: float, wide: float) -> float:
        """Where the thing's foot stands, its top set: at least `least` high and at most `most`,
        on the ground drawn there or a knoll of rock `wide` metres across it."""
        if self.top - self.ground < least:
            self.top = self.ground + least
        if self.top - self.ground <= most:
            if self.ground <= 0.5:  # no land is drawn there: a low rock for it to stand on
                knoll = min(2.5, 0.3 * self.top)
                self.crag("rock", (wide * 0.9, wide * 0.8), 0.0, knoll, "low", wet=0.8)
                return 0.0  # its walls down to the water, whatever of them is past the rock
            return min(self.low, self.ground) - 0.5
        foot = self.top - most
        if self.ground > 0.5:
            # the land is drawn lower there than the thing stands (a stand-in shore, or a knoll less
            # than the grid's cell): a plain rounded rise, as the stand-in raises a headland
            self.hill(1.5 * wide, self.ground, foot + 0.5)
            return foot
        # flat above, as broad as what stands on it
        self.crag("rock", (wide * 1.1, wide), min(self.low, 0.0), foot + 0.6, "table", wet=1.0)
        self.foot_rock = self.solids[-1]
        return foot - 0.5

    def slit(self, out: float, z: float, ang: float, w=0.8, h=1.6, at=(0.0, 0.0), c="dark"):
        """A window or a door, `out` metres from the middle on the side `ang`, seen close to."""
        if self.fine:
            p = (at[0] + out * math.cos(ang), at[1] + out * math.sin(ang))
            self.box(c, (0.3, w), z, z + h, p, ang)

    def lantern(self, z: float, r: float, at=(0.0, 0.0), dome: str = "lead", n: int = 8) -> None:
        """A glazed lantern with its light at `z`: the gallery under it, the glass and its bars,
        a cupola and its ball."""
        h = 1.25 * r
        self.turned("iron", [(r * 1.7, z - h - 0.3), (r * 1.7, z - h), (0.0, z - h)], n, at)
        self.turned("glass", [(r, z - h), (r, z + h)], n, at)
        self.turned(
            dome,
            [
                (r * 1.25, z + h),
                (r, z + h + 0.55 * r),
                (0.45 * r, z + h + r),
                (0, z + h + 1.15 * r),
            ],
            n,
            at,
        )
        self.turned(
            "gilt", [(0, z + h + 1.1 * r), (0.2 * r, z + h + 1.3 * r), (0, z + h + 1.5 * r)], 6, at
        )
        if self.fine:
            self.rail(r * 1.65, z - h, at)
            for i in range(n):
                a = 2 * math.pi * i / n
                p = (at[0] + r * 1.03 * math.cos(a), at[1] + r * 1.03 * math.sin(a))
                self.bar("white", (*p, z - h), (*p, z + h), 0.12)

    def rail(self, r: float, z: float, at=(0.0, 0.0), n: int = 10) -> None:
        pts = [
            (at[0] + r * math.cos(2 * math.pi * i / n), at[1] + r * math.sin(2 * math.pi * i / n))
            for i in range(n)
        ]
        for i, p in enumerate(pts):
            q = pts[(i + 1) % n]
            self.bar("iron", (*p, z), (*p, z + 1.0), 0.08)
            self.bar("iron", (*p, z + 1.0), (*q, z + 1.0), 0.08)

    def brazier(self, z: float, r: float, at=(0.0, 0.0)) -> None:
        """An open fire's iron grate, its heart at `z`."""
        self.turned("iron", [(0.5 * r, z - r), (r, z), (r, z + 0.4 * r)], 8, at)
        self.turned("black", [(r * 0.9, z), (0.4 * r, z + 0.5 * r), (0, z + 0.6 * r)], 8, at)

    def house(self, size, z0, eaves, at=(0.0, 0.0), turn=0.0, wall="white", roof="slate") -> None:
        """A plain house: walls, a pitched roof, and close to a door and a chimney."""
        self.box(wall, size, z0, eaves, at, turn)
        over = (size[0] + 0.5, size[1] + 0.6)
        self.gable(roof, over, eaves, eaves + 0.42 * size[1], at, turn, ends=wall)
        if self.fine:
            c, s = math.cos(turn), math.sin(turn)
            x, y = size[0] * 0.38, 0.0
            chimney = (at[0] + x * c - y * s, at[1] + x * s + y * c)
            self.box(wall, (0.9, 0.9), eaves, eaves + 0.55 * size[1], chimney, turn)
            for side in (1, -1):
                for k in (-0.3, 0.0, 0.3):
                    x, y = k * size[0], side * size[1] / 2
                    p = (at[0] + x * c - y * s, at[1] + x * s + y * c)
                    self.box("dark", (0.8, 0.2), eaves - 2.0, eaves - 0.8, p, turn)


def plain(f: Any) -> bool:
    """Whether a thing is drawn as its plain kind, its entry giving no form to draw it by."""
    return f.id not in LIGHTS and f.id not in BUILDINGS and f.id not in DANGERS


def plan_of(s: Solid) -> list[tuple[float, float]]:
    """The corners of a solid in plan, about its thing's middle; a round one's of a figure of
    twelve sides drawn outside it, and a rock's with what it is thrown past its size."""
    if s["t"] == "bar":
        return [tuple(s["a"][:2]), tuple(s["b"][:2])]
    if "pts" in s:
        out = s.get("batter", 0.0) + 0.5 * math.sqrt(2.0) * s.get("thick", 0.0)
        far = [(math.hypot(x, y), x, y) for x, y in s["pts"]]
        return [(x * (1 + out / max(r, 0.1)), y * (1 + out / max(r, 0.1))) for r, x, y in far]
    if s["t"] in ("block", "gable"):
        x, y = s["size"][0] / 2, s["size"][1] / 2
        pts = [(x, y), (-x, y), (-x, -y), (x, -y)]
    else:
        round_m = max(r for r, _z in s["profile"]) if "profile" in s else 1.3 * max(s["size"])
        r = round_m / math.cos(math.pi / 12)
        pts = [(r * math.cos(k * math.pi / 6), r * math.sin(k * math.pi / 6)) for k in range(12)]
    (a, b), c, n = s.get("at", (0.0, 0.0)), math.cos(s.get("turn", 0)), math.sin(s.get("turn", 0))
    return [(x * c - y * n + a, x * n + y * c + b) for x, y in pts]


def stands(s: Solid) -> bool:
    """Whether a solid wants ground under it: not the ground itself, nor broken water, nor a rock
    that rises from the water."""
    return s["t"] not in ("hill", "surf") and not (s["t"] == "crag" and s["z"][0] <= 0.0)


def footing(solids: list[Solid], ways: np.ndarray) -> np.ndarray:
    """How far what stands on a rise reaches from its middle each way of `ways` (radians from its
    own x toward its y): to the edge of the figure drawn tight about its corners in plan."""
    pts = [p for s in solids if stands(s) for p in plan_of(s)]
    pts = sorted({(float(x), float(y)) for x, y in [*pts, (1, 1), (-1, 1), (-1, -1), (1, -1)]})
    hull: list[tuple[float, float]] = []
    for run in (pts, pts[::-1]):  # the lower side, then the upper
        side: list[tuple[float, float]] = []
        for p in run:
            while len(side) > 1 and _left(side[-2], side[-1], p) <= 0:
                side.pop()
            side.append(p)
        hull += side[:-1]
    far = np.full(ways.shape, np.inf)
    for (ax, ay), (bx, by) in zip(hull, hull[1:] + hull[:1], strict=True):
        # the middle lies within, so that each way meets the sides it heads out through once
        off, out_x, out_y = ax * by - ay * bx, by - ay, ax - bx
        toward = out_x * np.cos(ways) + out_y * np.sin(ways)
        ahead = toward > 1e-9
        far[ahead] = np.minimum(far[ahead], off / toward[ahead])
    return far


def _widen_the_rock(solids: list[Solid], rock: Solid) -> None:
    """The rock a thing stands high on, where no land is drawn, made as broad as what stands on it:
    its flat top, drawn in and thrown about as the page does it (`crag`), holds every corner."""
    rock["even"], ways = True, np.arange(48) * math.pi / 24
    own = footing([s for s in solids if s is not rock], ways)
    for k, along in enumerate((np.cos(ways), np.sin(ways))):
        rock["size"][k] = _r(max(rock["size"][k], float(np.abs(own * along).max()) / ROCK_TOP))


def _left(a: tuple[float, float], b: tuple[float, float], p: tuple[float, float]) -> float:
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def _ground_the_rise(out: dict[str, Any], land_runs: Any) -> None:
    """A made rise fitted to what stands on it and to the land it stands on. It is level under
    every corner of the thing (Dover's end towers stood on air: the view's reader on 9853d001).
    And it ends where the land drawn about it ends, as a cliff there (`shore`), so that no ground is
    raised over water, but for what the thing itself stands on: thirty of the chart's rises ran
    out over the sea, the Needles light's by 290 m. `land_runs(ways, most)` says how far land is
    drawn each way from the middle, up to `most` metres."""
    for hill in (s for s in out["solids"] if s["t"] == "hill"):
        n = len(hill["level"])
        step = 2.0 * math.pi / n
        # each way, and seven ways between it and each of its neighbours: the rise's edge runs
        # straight from one way to the next
        about = np.arange(n)[:, None] * step + np.linspace(-step, step, 17)[None, :]
        own = footing(out["solids"], about.ravel()).reshape(about.shape).max(axis=1)
        own = own / math.cos(math.pi / n) + 1.0
        level = np.maximum(own, hill["level"])
        hill["level"] = [math.ceil(x) for x in level]
        if land_runs is None:
            continue
        most = float(HILL_OUT * level.max() + HILL_SPUR * hill["run"])
        land = land_runs(about.ravel() + out.get("turn", 0.0), most).reshape(about.shape)
        shore = np.maximum(np.floor(land.min(axis=1)), np.ceil(own))
        if (shore < most - 1.0).any():
            hill["shore"] = [int(x) for x in shore]


def drawing_of(
    s: Sight, north: float, east: float, ground: Any, earth: str = "land", land_runs: Any = None
) -> dict[str, Any] | None:
    """One thing in sight as it is served, its place so far north and east of her; `ground(n, e)`
    how high land is drawn at a place from her, `earth` the colour it is drawn in, and
    `land_runs(ways, most)` how far it runs each way from the thing (`_Drawn.runs`)."""
    f = s.feature
    far = math.hypot(north, east)
    here = ground(north, east)
    about = [ground(north + a, east + b) for a, b in ((-15, 0), (15, 0), (0, -15), (0, 15))]
    m = Model(f, float(f.height), here, min(here, *about), far, s.sea_m)
    m.earth = earth
    viewer_models.compose(m, s)
    if m.foot_rock is not None:
        _widen_the_rock(m.solids, m.foot_rock)
    out: dict[str, Any] = {"at": [int(round(north)), int(round(east))]}
    if m.turn:
        out["turn"] = round(m.turn, 3)
    out["solids"] = m.solids if s.body else []
    _ground_the_rise(out, land_runs)
    if s.burning and m.lights:
        # how bright it looks from here, to a tenth, and never its range, which would name it
        reach = float((f.lit or {}).get("range_nm") or 10.0) * 1852.0
        bright = round(min(max(1.0 - far / reach, 0.0), 1.0), 1)
        out["lights"] = [q | {"bright": bright} for q in m.lights]
        if not s.body:
            _as_the_eye_has_it(out, far, s.eye_m)
    return out if out["solids"] or "lights" in out else None


def _as_the_eye_has_it(out: dict[str, Any], far: float, eye_m: float) -> None:
    """A light seen without its tower, put where the eye has it and no nearer to the truth: on its
    bearing to a tenth of a degree, which two lights in one are told by, and at a distance that is
    every such light's, beyond any land drawn by night; raised and spread so that it is seen as
    high and as wide as it is. Its true distance is left out: the eye has none, and two lights
    placed to the metre gave her own place (the view's reader on a1a73849)."""
    from freesail.api import viewer_coast

    north, east = out["at"]
    bearing = math.radians(round(math.degrees(math.atan2(east, north)), 1))
    away, k = viewer_coast.COAST_REACH_M, viewer_coast.COAST_REACH_M / max(far, 1.0)
    curve = (1.0 - viewer_coast.REFRACTION) / (2.0 * viewer_coast.EARTH_R_M)
    out["at"] = [int(round(away * math.cos(bearing))), int(round(away * math.sin(bearing)))]
    for q in out["lights"]:
        n, e, z = q["at"]
        up = (z - curve * far * far - eye_m) * k + eye_m + curve * away * away
        q["at"] = [round(n * k), round(e * k), round(up)]


def marks_view(
    sights: tuple[Sight, ...],
    lat0: float,
    lon0: float,
    kx: float,
    ky: float,
    rings: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """What is in sight as it is served, the nearest first: each at its place from her by the
    coast's own metres to a degree, `ky` of latitude and `kx` of longitude."""
    if not sights:
        return []
    drawn = _Drawn(rings)
    out = []
    for s in sights:
        n, e = (s.feature.lat_deg - lat0) * ky, (s.feature.lon_deg - lon0) * kx
        got = drawing_of(s, n, e, drawn.at, drawn.earth(n, e), partial(drawn.runs, n, e))
        if got is not None:
            out.append(got)
    out.sort(key=lambda g: (math.hypot(*g["at"]), g["at"]))
    return out
