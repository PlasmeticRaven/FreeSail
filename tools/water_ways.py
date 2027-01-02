"""A way by water between two places of the chart: for a boat's pull from the anchorage to her
landing (`tools/landing_places.py`), and for a ship's track (`tools/lay_tracks.py`).

The chart's surface is read on a grid of `step_m` about the two places; a cell is water to go in
where it has `least_m` at the datum and no charted danger with less over it within the danger's own
ground. The way is the shortest over those cells, a cell nearer foul ground than the margin wanted
counting for more the nearer it lies; and it is then drawn in as few straight legs as the chart's
own reader of a line passes (`Chart.least_depth_along`, the true least with no step). So no leg is
taken on the grid's word."""

from __future__ import annotations

import heapq
import math
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from freesail import units
from freesail.world.geo import Position, bearing_and_distance, destination

# a charted danger's own ground where its feature gives none: a boat goes no nearer
POINT_DANGER_M = 40.0
LEG_CELLS = 10  # a leg is not turned for a wider berth sooner than this


def water_over(feature: Any) -> float | None:
    """The water over a danger's head at the datum, metres; None where its pilot gives none."""
    head = feature.head_above_datum_m()
    if head is not None:
        return -float(head)
    if feature.depth_fathoms is not None:
        return units.fathoms_to_m(float(feature.depth_fathoms))
    return None


def beside(cells: np.ndarray, corners: bool) -> np.ndarray:
    """The cells and those beside them; with their corners by turns, grown near enough round."""
    g = cells.copy()
    g[1:] |= cells[:-1]
    g[:-1] |= cells[1:]
    g[:, 1:] |= cells[:, :-1]
    g[:, :-1] |= cells[:, 1:]
    if corners:
        g[1:, 1:] |= cells[:-1, :-1]
        g[1:, :-1] |= cells[:-1, 1:]
        g[:-1, 1:] |= cells[1:, :-1]
        g[:-1, :-1] |= cells[1:, 1:]
    return g


@dataclass
class Water:
    """The chart's water on a grid about some places: `depth[row, col]`, metres at the datum, rows
    from the south; the dangers counted in by their own depth over their own ground, which for one
    with no extent is `point_m`."""

    chart: Any
    south: float
    west: float
    step_m: float
    depth: np.ndarray
    dlat: float
    dlon: float
    point_m: float = POINT_DANGER_M
    dangers: list[Any] = field(default_factory=list)

    @classmethod
    def about(
        cls,
        chart: Any,
        places: list[Position],
        room_m: float,
        step_m: float,
        point_m: float = POINT_DANGER_M,
    ) -> Water:
        lats, lons = [p.lat_deg for p in places], [p.lon_deg for p in places]
        mid = math.cos(math.radians((min(lats) + max(lats)) / 2.0))
        dlat = step_m / units.NAUTICAL_MILE / 60.0
        dlon = dlat / mid
        pad_lat, pad_lon = room_m / step_m * dlat, room_m / step_m * dlon
        south, west = min(lats) - pad_lat, min(lons) - pad_lon
        rows = int((max(lats) + pad_lat - south) / dlat) + 1
        cols = int((max(lons) + pad_lon - west) / dlon) + 1
        depth = np.full((rows, cols), -99.0)
        for r in range(rows):
            lat = south + r * dlat
            for c in range(cols):
                d = chart.depth_at(Position(lat, west + c * dlon))
                if d is not None:
                    depth[r, c] = d
        out = cls(chart, south, west, step_m, depth, dlat, dlon, point_m)
        centre = Position((min(lats) + max(lats)) / 2.0, (min(lons) + max(lons)) / 2.0)
        reach = math.hypot(rows, cols) * step_m / 2.0
        for f, _bearing, _off in chart.dangers_near(centre, reach):
            over = water_over(f)
            ground = out.ground_of(f)
            if over is None or bearing_and_distance(places[0], f.position)[1] <= ground:
                continue  # none given; or she lies within it, and is not shut in by it
            r0, c0 = out.cell(f.position)
            k = int(ground / step_m) + 1
            for r in range(max(0, r0 - k), min(rows, r0 + k + 1)):
                for c in range(max(0, c0 - k), min(cols, c0 + k + 1)):
                    if math.hypot(r - r0, c - c0) * step_m <= ground:
                        depth[r, c] = min(depth[r, c], over)
            out.dangers.append(f)
        return out

    def ground_of(self, f: Any) -> float:
        return max(float(f.extent_m), self.point_m)

    def cell(self, p: Position) -> tuple[int, int]:
        return (
            int(round((p.lat_deg - self.south) / self.dlat)),
            int(round((p.lon_deg - self.west) / self.dlon)),
        )

    def place(self, r: int, c: int) -> Position:
        return Position(self.south + r * self.dlat, self.west + c * self.dlon)

    def off_foul(self, least_m: float, most_m: float) -> np.ndarray:
        """How far each cell lies from ground with less than `least_m`, metres, up to `most_m`."""
        foul = self.depth < least_m
        off = np.where(foul, 0.0, most_m)
        grown = foul
        for k in range(1, int(most_m / self.step_m) + 1):
            wider = beside(grown, corners=k % 2 == 0)
            off[wider & ~grown] = (k - 1) * self.step_m
            grown = wider
        return off

    def reached(self, start: Position, least_m: float, margin_m: float) -> tuple[Any, Any]:
        """(the cost of the way from `start` to every cell, the cell each is come to from): the
        shortest by water of `least_m`, a cell within `margin_m` of foul ground counting up to five
        times."""
        rows, cols = self.depth.shape
        off = self.off_foul(least_m, max(margin_m, self.step_m))
        dear = 1.0 + 4.0 * (1.0 - np.minimum(off / max(margin_m, self.step_m), 1.0)) ** 2
        cost = np.full((rows, cols), np.inf)
        came = np.full((rows, cols), -1, dtype=np.int64)
        r0, c0 = self.cell(start)
        cost[r0, c0] = 0.0
        heap = [(0.0, r0, c0)]
        steps = [(a, b, math.hypot(a, b)) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
        water = self.depth >= least_m
        while heap:
            g, r, c = heapq.heappop(heap)
            if g > cost[r, c]:
                continue
            for a, b, length in steps:
                i, j = r + a, c + b
                # (by a corner only where the cells beside it are water too)
                if (
                    0 <= i < rows
                    and 0 <= j < cols
                    and water[i, j]
                    and (not (a and b) or (water[i, c] and water[r, j]))
                ):
                    n = g + length * self.step_m * dear[i, j]
                    if n < cost[i, j] - 1e-9:
                        cost[i, j], came[i, j] = n, r * cols + c
                        heapq.heappush(heap, (n, i, j))
        return cost, came

    def cells_to(self, came: Any, r: int, c: int) -> list[Position]:
        """The way to a cell, from the start, cell by cell."""
        cols = self.depth.shape[1]
        out = [self.place(r, c)]
        while came[r, c] >= 0:
            r, c = divmod(int(came[r, c]), cols)
            out.append(self.place(r, c))
        return out[::-1]

    def line_open(self, a: Position, b: Position, least_m: float, margin_m: float = 0.0) -> bool:
        """Whether the straight line from `a` to `b` has `least_m` at the datum all along it, and as
        far as `margin_m` to either hand, by the chart's own reader, and passes as far clear of the
        ground of every danger with less."""
        way, run = bearing_and_distance(a, b)
        if run < 1.0:
            return True
        for side in (0.0, margin_m / 2.0, -margin_m / 2.0, margin_m, -margin_m):
            p, q = (destination(x, way + 90.0, side) if side else x for x in (a, b))
            got = self.chart.least_depth_along(p, q)
            if got is None or got[0] < least_m:
                return False
        here = {f.id for f in self.dangers}
        for f, off, _ in self.chart.line_passes(a, b, margin_m):
            over = water_over(f)
            if over is None or over >= least_m or f.id not in here:
                continue
            # (a cell's half diagonal off: the grid let the way pass so near)
            if off <= self.ground_of(f) + margin_m - 0.75 * self.step_m:
                return False
        return True

    def in_legs(
        self, way: list[Position], least_m: float, margins_m: tuple[float, ...] = (0.0,)
    ) -> tuple[list[Position], list[float]] | None:
        """(the way drawn in as few straight legs as the chart passes, the margin each is kept off
        less water by): from each turning to the farthest place of the way a straight line reaches
        by the widest of the margins that carries her on at all; None where no next cell is."""
        out, kept, i = [way[0]], [], 0
        last = len(way) - 1
        while i < last:
            best = None
            for margin in margins_m:
                j = next(
                    (
                        k
                        for k in range(last, i, -1)
                        if self.line_open(way[i], way[k], least_m, margin)
                    ),
                    None,
                )
                if j is not None and (j == last or j - i >= LEG_CELLS or margin == margins_m[-1]):
                    best = (j, margin)
                    break
            if best is None:
                return None
            i = best[0]
            out.append(way[i])
            kept.append(best[1])
        return out, kept
