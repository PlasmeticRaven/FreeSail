"""The way a ship has come through the water, kept by the second for the new view to draw her wake
along (package 135, the trial of a richer view on the 36-gun frigate, step 3;
docs/design/Plan-Package135-Frigate.md; `client/water.js`).

The page once kept it for itself, from whenever it began to look. So a model's picture, which is
drawn by a page that has watched nothing, showed a wake dead straight astern of a ship half-way
through a wear, and so did the player's page opened just after a turn. It is kept here, and every
page and every picture draws the same one.

- **What is kept:** a point each `POINT_M` of her run, for the last `ROAD_M` of it, by her headway
  and her leeway: where she was from where she is, when, and her way there. It is metres through
  the water about herself. It has no place in it, and nothing of the stream she is in.
- **For whom:** a ship the new view draws the water about, which is any with a hull drawn from her
  lines but an open boat, as the page has it (`client/inside.js`, `opened`: `stirs`).
- **Where:** beside the World, never in it. No save has it, and nothing of the game reads it. A
  game loaded, and a hull worked by the second again after a time at far detail, begins anew; the
  page then draws no more of a wake than it can be sure of.
- **Served** (`served`, the snapshot's `wake`) for the ship the snapshot is of, and for no other.
"""

from __future__ import annotations

import math
import weakref
from collections import deque
from typing import Any

# the road kept, a point every so many metres of it, and two to spare past its end
ROAD_M, POINT_M = 340.0, 5.0
POINTS = int(ROAD_M / POINT_M) + 2
# the metres over which the patterns laid by her run come round, and those that lie in the water
# about her (`client/water.js`, RUN_M and STILL_M): her run and her place since the road was begun
# are served within these alone
RUN_M, STILL_M = 512.0, 64.0

_KEPT: weakref.WeakKeyDictionary[Any, dict[str, Any]] = weakref.WeakKeyDictionary()


def water_way(ship: Any) -> tuple[float, float]:
    """Her way through the water, metres a second north and east: her headway and leeway, with
    nothing of the stream."""
    dyn = getattr(ship, "dyn", None)
    if dyn is None:
        return (0.0, 0.0)
    h = float(dyn.heading)
    return (
        round(float(dyn.u) * math.cos(h) - float(dyn.v) * math.sin(h), 6),
        round(float(dyn.u) * math.sin(h) + float(dyn.v) * math.cos(h), 6),
    )


def has_one(ship: Any) -> bool:
    """Whether the new view draws the water about her."""
    spec = getattr(ship, "spec", None)
    lines = getattr(getattr(spec, "hull", None), "profile", None)
    return lines is not None and getattr(spec, "oars", None) is None


def keep(ship: Any, tick: int) -> None:
    """Her road carried on to `tick`, the second she has just been worked through."""
    if not has_one(ship):
        return
    way = water_way(ship)
    road = _KEPT.get(ship)
    if road is None or tick != road["tick"] + 1:
        if road is None or tick != road["tick"]:
            began = deque([(0.0, 0.0, math.hypot(*way), float(tick))], POINTS)
            _KEPT[ship] = {"tick": tick, "way": way, "at": (0.0, 0.0), "run": 0.0, "points": began}
        return
    # over the second, the mean of her way at its beginning and at its end
    north, east = (road["way"][0] + way[0]) / 2, (road["way"][1] + way[1]) / 2
    speed = math.hypot(north, east)
    road["way"], points = way, road["points"]
    at = road["at"] = (road["at"][0] + north, road["at"][1] + east)
    road["tick"], road["run"] = tick, road["run"] + speed
    last = points[0]
    gone = math.hypot(at[0] - last[0], at[1] - last[1])
    for i in range(1, int(gone / POINT_M) + 1 if speed else 1):
        f = i * POINT_M / gone
        n, e = last[0] + (at[0] - last[0]) * f, last[1] + (at[1] - last[1]) * f
        points.appendleft((n, e, speed, tick - (1 - f) * gone / speed))


def served(ship: Any, tick: int) -> dict[str, Any]:
    """Her `wake` as the snapshot of `tick` has it, or nothing where none is known: `road`, the
    points astern of her from the nearest to the farthest, each the seconds since she was there,
    how far north and east of her it lies, metres, and the metres a second she made there; and
    `run` and `at`, her run and her way made good since the road was begun, by which the foam's
    patterns lie still in the water, within `RUN_M` and `STILL_M`."""
    road = _KEPT.get(ship) if has_one(ship) else None
    if road is None or road["tick"] != tick:
        return {}
    north, east = road["at"]
    return {
        "wake": {
            "run": round(road["run"] % RUN_M, 2),
            "at": [round(north % STILL_M, 2), round(east % STILL_M, 2)],
            "road": [
                [round(tick - t, 2), round(n - north, 2), round(e - east, 2), round(v, 2)]
                for n, e, v, t in road["points"]
            ],
        }
    }
