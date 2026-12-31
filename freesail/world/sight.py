"""Whether one ship sees another: the one rule, asked by every looker (package 154).

A far captain's own look (`ships.Vessels.strangers_of`), an awake ship's lookout
(`ships.Vessels.in_sight`) and the doubt of a ship put into the world by order
(`orders._horizon`) each held this sum for themselves. They ask it here, so that what hides a
ship from one hides her from all. The horizon's own rule is `geo.horizon_nm`, read and not
changed.
"""

from __future__ import annotations

import math
import weakref
from typing import Any

from freesail.world.chart import HEIGHT_TILE_CELLS, HEIGHT_UNIT_M, NIGHT_LAND_NM
from freesail.world.geo import HORIZON_NM_PER_ROOT_METRE, horizon_nm

__all__ = ["BEYOND", "SHUT_IN", "TOPSAILS", "WHOLE", "Ground", "ground_of", "reach_nm", "sees"]

# What an eye has of another ship.
BEYOND = "beyond"  # past the horizon, the weather's sight, the night's mile or her own limit
WHOLE = "whole"  # in sight, no land in the way
TOPSAILS = "topsails"  # in sight over the land, her deck hidden by it and her masthead not
SHUT_IN = "shut in"  # within the reach, and the land stands over her masthead

# Two heights see each other at `HORIZON_NM_PER_ROOT_METRE` times the sum of their roots, so the
# sea's curve drops d * d / DROP metres in d miles.
DROP = HORIZON_NM_PER_ROOT_METRE**2

# The heights read: the 3-second layer, whose piece is a whole region's; and its two coarser
# levels, each cell the greatest height in it, so that a line which clears one clears the ground
# in it. 32 and 4 cells a side, both parts of a tile.
LAYER = "2"
COARSE, MIDDLE = 32, 4
CLEAR_MOST = 12  # the most coarse cells of open sea counted about a place


def reach_nm(
    eye_m: float,
    height_m: float,
    visibility_nm: float | None,
    daylight: str,
    within_nm: float | None = None,
) -> float:
    """How far a sail `height_m` high is seen from an eye at `eye_m`, in miles: to the horizon
    the two heights give (truth 67), within the weather's visibility (None: no weather), within
    a limit of her own where she has one (a boat's, `Vessel.seen_within_nm`), and when it is not
    day only close aboard, as the land is (`chart.NIGHT_LAND_NM`)."""
    reach = horizon_nm(eye_m, height_m)
    if visibility_nm is not None:
        reach = min(float(visibility_nm), reach)
    if within_nm is not None:
        reach = min(reach, within_nm)
    if daylight != "day":
        reach = min(reach, NIGHT_LAND_NM)
    return reach


def sees(
    eye_m: float,
    body: Any,
    distance_nm: float,
    visibility_nm: float | None,
    daylight: str,
    here: Any = None,
    ground: Ground | None = None,
    tide_m: float = 0.0,
) -> str:
    """What an eye at `eye_m` has of a ship `distance_nm` off: `BEYOND`, `WHOLE`, `TOPSAILS` or
    `SHUT_IN`. `body` gives her masthead (`height_m`), her deck (`deck_m`), a limit of her own
    (`seen_within_nm`) and her `position`. The reach is asked first (`reach_nm`); then, with a
    place to look from (`here`) and the chart's `ground`, whether land stands between, the
    ground lowered by the tide's height over the chart's datum. Land with no height built hides
    nothing."""
    head = body.height_m
    if distance_nm > reach_nm(eye_m, head, visibility_nm, daylight, body.seen_within_nm):
        return BEYOND
    if ground is None or here is None:
        return WHOLE
    deck = body.deck_m
    hidden = ground.hides(here, body.position, distance_nm, eye_m, deck, head, tide_m)
    if hidden <= deck:
        return WHOLE
    return SHUT_IN if hidden >= head else TOPSAILS


class Ground:
    """The land's heights as a line of sight meets them, for one chart: the coarser levels made
    from a tile when a line first needs them, and kept when the tile itself is let go (33 kB a
    tile, in memory alone)."""

    def __init__(self, layer: Any) -> None:
        self.layer = layer
        self._levels: dict[tuple[int, int], tuple[memoryview, memoryview] | None] = {}
        self._coarse: dict[tuple[int, int], float] = {}
        self._clear: dict[tuple[int, int], int] = {}

    def _tile(self, ty: int, tx: int) -> tuple[memoryview, memoryview] | None:
        """A tile's greatest heights in decimetres, by `COARSE` and by `MIDDLE` cells, row by
        row; None where the layer holds no tile."""
        key = (ty, tx)
        if key not in self._levels:
            a = self.layer.tile(ty, tx)
            self._levels[key] = a if a is None else (_greatest(a, COARSE), _greatest(a, MIDDLE))
        return self._levels[key]

    def _greatest_of(self, r: int, c: int) -> float:
        """The greatest height in a coarse cell, in metres; 0.0 where none is held."""
        n = HEIGHT_TILE_CELLS // COARSE
        tile = self._tile(r // n, c // n)
        got = 0.0 if tile is None else tile[0][r % n * n + c % n] * HEIGHT_UNIT_M
        self._coarse[r, c] = got
        return got

    def _open_sea(self, r: int, c: int) -> int:
        """How many coarse cells about this one, on every side, hold no height (-1 where it
        holds one itself), `CLEAR_MOST` at the most."""
        rings = -1
        while rings < CLEAR_MOST:
            k = rings + 1
            ring = {(r + i, c + j) for i in range(-k, k + 1) for j in (-k, k)}
            ring |= {(r + i, c + j) for i in (-k, k) for j in range(-k, k + 1)}
            if any(self._greatest_of(*cell) for cell in ring):
                break
            rings = k
        self._clear[r, c] = rings
        return rings

    def hides(
        self,
        a: Any,
        b: Any,
        miles: float,
        eye_m: float,
        deck_m: float,
        head_m: float,
        tide_m: float,
    ) -> float:
        """How high above the water at `b` the land hides her from an eye at `a`: `deck_m` where
        it hides nothing over her deck, and no more than is wanted to pass `head_m`."""
        per_deg = 3600.0 / self.layer.step_sec
        r0, c0 = (a.lat_deg + 90.0) * per_deg, (a.lon_deg + 180.0) * per_deg
        r1, c1 = (b.lat_deg + 90.0) * per_deg, (b.lon_deg + 180.0) * per_deg
        dr, dc = r1 - r0, c1 - c0
        if abs(dc) > 180.0 * per_deg:
            return deck_m  # across the date line, where nothing is built
        # open sea all about the middle of the line, farther than its ends: nothing to ask
        mid = (int((r0 + r1) / (2 * COARSE)), int((c0 + c1) / (2 * COARSE)))
        rings = self._clear.get(mid)
        if rings is None:
            rings = self._open_sea(*mid)
        if rings * 2 * COARSE >= max(abs(dr), abs(dc)):
            return deck_m
        ends = ((int(r0), int(c0)), (int(r1), int(c1)))
        line = (r0, c0, dr, dc, miles, eye_m, head_m, tide_m, ends)
        return self._walk(COARSE, line, 0.0, 1.0, deck_m)

    def _walk(self, k: int, line: tuple[Any, ...], t: float, last: float, most: float) -> float:
        """The line from `t` to `last` (0 at the eye, 1 at her) over the cells of `k` a side: the
        greatest height at her place that the ground hides, `most` or over. A coarse cell that
        might hide more is entered at the next level; the ground itself answers."""
        r0, c0, dr, dc, miles, eye, head, tide, ends = line
        a, b, da, db = r0 / k, c0 / k, dr / k, dc / k
        r, c = int(a + da * (t + 1e-9)), int(b + db * (t + 1e-9))
        down, across = (1 if da > 0.0 else -1), (1 if db > 0.0 else -1)
        # the fraction of the line at which the next row and the next column begin
        at_r = ((r + (da > 0.0)) - a) / da if da else 9.0
        at_c = ((c + (db > 0.0)) - b) / db if db else 9.0
        by_r, by_c = (abs(1.0 / da) if da else 9.0), (abs(1.0 / db) if db else 9.0)
        coarse, value = self._coarse, self.layer.value
        n = HEIGHT_TILE_CELLS // MIDDLE
        within: list[tuple[float, float, float]] = []
        while t < last:
            if k == COARSE:
                g = coarse.get((r, c))
                if g is None:
                    g = self._greatest_of(r, c)
            elif k == MIDDLE:
                tile = self._tile(r // n, c // n)
                g = 0.0 if tile is None else tile[1][r % n * n + c % n] * HEIGHT_UNIT_M
            else:
                # the two cells the ships float in are none of the land between
                g = 0.0 if (r, c) in ends else value(r, c) or 0.0
            end = at_r if at_r < at_c else at_c
            if end > last:
                end = last
            if g > tide:
                over = g - tide - eye
                near, far = t * miles or 1e-6, end * miles
                if over >= 0.0:
                    d = near
                else:  # the place in the cell where ground of this height hides the most
                    d = math.sqrt(-DROP * over)
                    d = near if d < near else far if d > far else d
                hidden = eye + miles * miles / DROP + miles * (over / d - d / DROP)
                if hidden > most:
                    if k > 1:
                        within.append((hidden, t, end))
                    else:
                        most = hidden
                        if most >= head:
                            return most
            t = end
            if at_r <= at_c:
                r += down
                at_r += by_r
            else:
                c += across
                at_c += by_c
        # the cell that may hide the most first: a hidden ship is settled by one or two
        within.sort(reverse=True)
        for hidden, t, end in within:
            if hidden <= most:
                break
            most = self._walk(MIDDLE if k == COARSE else 1, line, t, end, most)
            if most >= head:
                break
        return most


def _greatest(tile: Any, k: int) -> memoryview:
    """A tile's greatest heights by cells of `k` a side, row by row."""
    n = HEIGHT_TILE_CELLS // k
    return memoryview(tile.reshape(n, k, n, k).max(axis=(1, 3)).astype("H").tobytes()).cast("H")


_GROUNDS: weakref.WeakKeyDictionary[Any, Ground | None] = weakref.WeakKeyDictionary()


def ground_of(chart: Any) -> Ground | None:
    """The chart's ground for a line of sight, made once; None with no chart, or on one with no
    heights built."""
    if chart is None:
        return None
    if chart not in _GROUNDS:
        layer = next((x for x in getattr(chart, "heights", ()) if x.key == LAYER), None)
        _GROUNDS[chart] = Ground(layer) if layer is not None and layer.paths else None
    return _GROUNDS[chart]
