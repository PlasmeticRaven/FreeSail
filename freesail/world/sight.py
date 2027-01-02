"""Whether one ship sees another: the one rule, asked by every looker (package 154).

A far captain's own look (`ships.Vessels.strangers_of`), an awake ship's lookout
(`ships.Vessels.in_sight`) and the doubt of a ship put into the world by order
(`orders._a_sail_seen`) each held this sum for themselves. They ask it here, so that what hides a
ship from one hides her from all. The horizon's own rule is `geo.horizon_nm`, read and not
changed.
"""

from __future__ import annotations

import math
import weakref
from typing import Any

from freesail.world.chart import HEIGHT_TILE_CELLS, HEIGHT_UNIT_M, NIGHT_LAND_NM
from freesail.world.geo import HORIZON_NM_PER_ROOT_METRE, horizon_nm

__all__ = [
    "BEYOND",
    "SHUT_IN",
    "SHUT_IN_S",
    "TOPSAILS",
    "UNSEEN",
    "WHOLE",
    "Ground",
    "ground_of",
    "reach_nm",
    "sees",
]

# What an eye has of another ship.
BEYOND = "beyond"  # past the horizon, the weather's sight, the night's mile or her own limit
WHOLE = "whole"  # in sight, no land in the way
TOPSAILS = "topsails"  # in sight over the land, her deck hidden by it and her masthead not
SHUT_IN = "shut in"  # within the reach, and the land stands over her masthead
UNSEEN = (BEYOND, SHUT_IN)  # nobody at the eye has anything of her

# Two heights see each other at `HORIZON_NM_PER_ROOT_METRE` times the sum of their roots, so the
# sea's curve drops d * d / DROP metres in d miles.
DROP = HORIZON_NM_PER_ROOT_METRE**2

# A ship that goes behind the land is shut in, not lost: whoever had her in sight holds her so for
# this long (judgement: half an hour, the lookout's own `LOOKOUT_REPEAT_MIN`).
SHUT_IN_S = 1800

# The heights read: the 3-second layer, whose piece is a whole region's; and its two coarser
# levels, each cell the greatest height in it, so that a line which clears one clears the ground
# in it. 32 and 4 cells a side, both parts of a tile.
LAYER = "2"
COARSE, MIDDLE = 32, 4
CLEAR_MOST = 12  # the most coarse cells of open sea counted about a place
KEPT_MOST = 20_000  # the most cells whose insides are kept at hand (some 10 MB)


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
    light_nm: float | None = None,
) -> str:
    """What an eye at `eye_m` has of a ship `distance_nm` off: `BEYOND`, `WHOLE`, `TOPSAILS` or
    `SHUT_IN`. `body` gives her masthead (`height_m`), her deck (`deck_m`), a limit of her own
    (`seen_within_nm`) and her `position`. The reach is asked first (`reach_nm`); then, with a
    place to look from (`here`) and the chart's `ground`, whether land stands between, the
    ground lowered by the tide's height over the chart's datum. Land with no height built hides
    nothing. With `light_nm` it is her light that is looked for, by night, as far as a light
    carries and the weather lets it: the land shuts it in as it does her."""
    head = body.height_m
    if light_nm is not None:
        reach = light_nm if visibility_nm is None else min(float(visibility_nm), light_nm)
    else:
        reach = reach_nm(eye_m, head, visibility_nm, daylight, body.seen_within_nm)
    # asked so that a visibility which is no number (the weather never gives one) shows nobody
    if not distance_nm <= reach:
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
        self._levels: dict[tuple[int, int], tuple[Any, Any] | None] = {}
        self._coarse: dict[tuple[int, int], float] = {}
        self._clear: dict[tuple[int, int], int] = {}
        self._inside: dict[tuple[int, int, int], list[float]] = {}

    def _tile(self, ty: int, tx: int) -> tuple[Any, Any] | None:
        """A tile's greatest heights in decimetres, by `COARSE` and by `MIDDLE` cells; None where
        the layer holds no tile."""
        key = (ty, tx)
        if key not in self._levels:
            a = self.layer.tile(ty, tx)
            self._levels[key] = None if a is None else (_greatest(a, COARSE), _greatest(a, MIDDLE))
        return self._levels[key]

    def _greatest_of(self, r: int, c: int) -> float:
        """The greatest height in a coarse cell, in metres; 0.0 where none is held."""
        n = HEIGHT_TILE_CELLS // COARSE
        tile = self._tile(r // n, c // n)
        got = 0.0 if tile is None else float(tile[0][r % n, c % n]) * HEIGHT_UNIT_M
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

    def _cells(self, k: int, r: int, c: int) -> list[float]:
        """The heights in metres of the next level's cells inside the cell (r, c) of `k` a side,
        row by row: 8 by 8 greatest heights in a coarse one, 4 by 4 of the ground in a middle
        one (from the tile, which is read again if the chart has let it go)."""
        side, held = (COARSE // MIDDLE, 1) if k == COARSE else (MIDDLE, 0)
        n = HEIGHT_TILE_CELLS // k
        ty, tx = r // n, c // n
        if held:
            tile = self._tile(ty, tx)
            level = None if tile is None else tile[1]
        else:
            level = self.layer.tile(ty, tx)
        if level is None:
            return [0.0] * (side * side)
        y, x = r % n * side, c % n * side
        got = [v * HEIGHT_UNIT_M for v in level[y : y + side, x : x + side].ravel().tolist()]
        if len(self._inside) >= KEPT_MOST:
            self._inside.clear()
        self._inside[k, r, c] = got
        return got

    def hides(
        self,
        a: Any,
        b: Any,
        miles: float,
        eye_m: float,
        deck_m: float,
        head_m: float,
        tide_m: float = 0.0,
    ) -> float:
        """How high above the water at `b` the land hides her from an eye at `a`: `deck_m` where
        it hides nothing over her deck, and no more than is wanted to pass `head_m`."""
        if miles <= 0.0:
            return deck_m  # both at one place, as a scenario may start them: nothing between
        per_deg = 3600.0 / self.layer.step_sec / COARSE
        r0, c0 = (a.lat_deg + 90.0) * per_deg, (a.lon_deg + 180.0) * per_deg
        r1, c1 = (b.lat_deg + 90.0) * per_deg, (b.lon_deg + 180.0) * per_deg
        dr, dc = r1 - r0, c1 - c0
        if dc > 180.0 * per_deg or dc < -180.0 * per_deg:
            return deck_m  # across the date line, where nothing is built
        # open sea all about the middle of the line, farther than its ends, or all about the
        # middle of each half: nothing to ask
        far = max(abs(dr), abs(dc))
        clear, open_sea = self._clear, self._open_sea
        for shares, reach in (((0.5,), 0.5 * far), ((0.25, 0.75), 0.25 * far)):
            for share in shares:
                r, c = int(r0 + share * dr), int(c0 + share * dc)
                rings = clear.get((r, c))
                if rings is None:
                    rings = open_sea(r, c)
                if rings < reach:
                    break
            else:
                return deck_m
        # the coarse cells with land that might hide more than her deck, each entered in turn
        most, line = deck_m, None
        for t, end, r, c, g in self._coast(r0, c0, dr, dc):
            if _hidden(g - tide_m, eye_m, miles, t, end) <= most:
                continue
            if line is None:
                ends = {
                    (int(r0 * COARSE), int(c0 * COARSE)),
                    (int(r1 * COARSE), int(c1 * COARSE)),
                }
                line = (r0, c0, dr, dc, miles, eye_m, head_m, tide_m, ends)
            most = self._walk(COARSE, r, c, line, t, end, most)
            if most >= head_m:
                break
        return most

    def _coast(self, r0: float, c0: float, dr: float, dc: float) -> list[tuple[Any, ...]]:
        """The coarse cells under the line that hold land: where on it each begins and ends (0 at
        the eye, 1 at her), its row and column, and its greatest height."""
        r, c = int(r0), int(c0)
        down, across = (1 if dr > 0.0 else -1), (1 if dc > 0.0 else -1)
        at_r = ((r + (dr > 0.0)) - r0) / dr if dr else 9.0
        at_c = ((c + (dc > 0.0)) - c0) / dc if dc else 9.0
        by_r, by_c = (abs(1.0 / dr) if dr else 9.0), (abs(1.0 / dc) if dc else 9.0)
        get, t, found = self._coarse.get, 0.0, []
        while t < 1.0:
            g = get((r, c))
            if g is None:
                g = self._greatest_of(r, c)
            end = at_r if at_r < at_c else at_c
            if g and end > 0.0:  # a line from an eye on the cell's edge may leave it at once
                found.append((t, end if end < 1.0 else 1.0, r, c, g))
            t = end
            if at_r <= at_c:
                r += down
                at_r += by_r
            else:
                c += across
                at_c += by_c
        return found

    def _walk(
        self, k: int, row: int, col: int, line: tuple[Any, ...], t: float, last: float, most: float
    ) -> float:
        """The part of the line inside the cell (row, col) of `k` a side, from `t` to `last`, over
        the next level's cells: the greatest height at her place that the ground there hides, or
        `most`. A middle cell that might hide more is entered; the ground itself answers."""
        r0, c0, dr, dc, miles, eye, head, tide, ends = line
        cells = self._inside.get((k, row, col)) or self._cells(k, row, col)
        finer, side = (MIDDLE, COARSE // MIDDLE) if k == COARSE else (1, MIDDLE)
        scale = COARSE // finer
        a, b, da, db = r0 * scale, c0 * scale, dr * scale, dc * scale
        r, c = int(a + da * (t + 1e-9)), int(b + db * (t + 1e-9))
        down, across = (1 if da > 0.0 else -1), (1 if db > 0.0 else -1)
        at_r = ((r + (da > 0.0)) - a) / da if da else 9.0
        at_c = ((c + (db > 0.0)) - b) / db if db else 9.0
        by_r, by_c = (abs(1.0 / da) if da else 9.0), (abs(1.0 / db) if db else 9.0)
        mask, stop = side - 1, last - 1e-9  # a sliver at the edge is the next cell's
        while t < stop:
            g = cells[(r & mask) * side + (c & mask)]
            end = at_r if at_r < at_c else at_c
            if end > last:
                end = last
            if g > tide and end > 0.0:
                hidden = _hidden(g - tide, eye, miles, t, end)
                if hidden > most:
                    if finer > 1:
                        most = self._walk(MIDDLE, r, c, line, t, end, most)
                    elif (r, c) not in ends:  # the cells the ships float in are not between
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
        return most


def _hidden(ground_m: float, eye_m: float, miles: float, t: float, end: float) -> float:
    """How high above the water, `miles` off, ground of one height from `t` to `end` of the line
    hides from the eye: by its near edge where it stands over the eye, else by the place in it
    where the line just touching it runs highest."""
    over = ground_m - eye_m
    d = t * miles or 1e-6
    if over < 0.0:
        best, far = math.sqrt(-DROP * over), end * miles
        if best > d:
            d = best if best < far else far
    return eye_m + miles * miles / DROP + miles * (over / d - d / DROP)


def _greatest(tile: Any, k: int) -> Any:
    """A tile's greatest heights by cells of `k` a side."""
    n = HEIGHT_TILE_CELLS // k
    return tile.reshape(n, k, n, k).max(axis=(1, 3))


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
