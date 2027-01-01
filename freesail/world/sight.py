"""Whether one ship sees another: the one rule, asked by every looker (package 154).

A far captain's own look (`ships.Vessels.strangers_of`), an awake ship's lookout
(`ships.Vessels.in_sight`) and the doubt of a ship put into the world by order
(`orders._horizon`) each held this sum for themselves. They ask it here, so that what hides a
ship from one hides her from all. The horizon's own rule is `geo.horizon_nm`, read and not
changed.
"""

from __future__ import annotations

from freesail.world.chart import NIGHT_LAND_NM
from freesail.world.geo import horizon_nm

__all__ = ["BEYOND", "WHOLE", "reach_nm", "sees"]

# What an eye has of another ship.
BEYOND = "beyond"  # past the horizon, the weather's sight, the night's mile or her own limit
WHOLE = "whole"  # in sight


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
    height_m: float,
    distance_nm: float,
    visibility_nm: float | None,
    daylight: str,
    within_nm: float | None = None,
) -> str:
    """What an eye at `eye_m` has of a ship `distance_nm` off (`BEYOND`, `WHOLE`), by the reach
    of `reach_nm`."""
    if distance_nm > reach_nm(eye_m, height_m, visibility_nm, daylight, within_nm):
        return BEYOND
    return WHOLE
