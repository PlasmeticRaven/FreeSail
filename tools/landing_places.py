"""Where a boat lands at each port: the `landing:` of its file, beside `shore:` (carried fault 585).

`shore:` is the town, and at 116 of the 127 ports it stands on dry land: a boat steered for it took
the ground short of it. A landing is at the water's edge: of all the places a boat can be pulled to
from the port's anchorage, with water she floats in at the datum all the way (`FLOATS_M`) and ground
no tide covers within a cable of the place (`ASHORE_M`), the nearest to the town. Where the sand
dries out farther than that everywhere, the least far it does. Where a straight line from the
anchorage reaches it, that is the pull; where the harbour bends, the turnings are given in their
order (`by:`), each leg straight, and open by the chart's own reader.

    python tools/landing_places.py [PORT ...]            the places, told and not written
    python tools/landing_places.py --write [PORT ...]    written in the ports' files

To be run again when a port's anchorage, its town's mark or the ground between them moves; the
tests ask each file's landing of the chart (`tests/test_landing_places.py`)."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from freesail import units  # noqa: E402
from freesail.world.chart import load_chart  # noqa: E402
from freesail.world.geo import Position, bearing_and_distance  # noqa: E402
from freesail.world.ports import load_port, port_files  # noqa: E402
from freesail.world.tide import load_tide  # noqa: E402
from tools.water_ways import Water, beside  # noqa: E402

FLOATS_M = 1.0  # the water of the way: a launch draws two feet and a half (judgement)
DRAWS_M = 0.8  # and the least on a leg by the chart's own reader, between the grid's places
ASHORE_M = units.CABLE  # dry ground no farther from where she lands than this (the lead's ruling)
FLATS_M = units.NAUTICAL_MILE  # but where the sand dries farther out everywhere, as far as this
STEP_M = 20.0  # the grid: finer than the finest level under most ports (judgement)
MARGIN_M = 60.0  # the way is kept so far off foul ground where there is the room (judgement)


def high_water_m(tide: Any, pos: Position) -> float:
    """The highest the tide stands over the datum there: the mean level and all its swings."""
    level, consts = tide.constants_at(pos)
    return max(0.0, float(level) + sum(float(amp) for amp, _ in consts.values()))


def landing_for(chart: Any, tide: Any, port: Any) -> dict[str, Any]:
    """Where a boat of a ship in the port's anchorage lands: the place, its distance from the town's
    mark, the turnings on the way; or `none`, why there is none."""
    berth, town = port.anchorage.position, port.shore.position
    apart = bearing_and_distance(berth, town)[1]
    step = max(STEP_M, apart / 400.0)
    water = Water.about(chart, [berth, town], max(1500.0, min(4000.0, 0.6 * apart)), step)
    cost, came = water.reached(berth, FLOATS_M, MARGIN_M)
    afloat = np.isfinite(cost) & (water.depth >= FLOATS_M)
    near_dry, dries = water.depth < -high_water_m(tide, town), 0.0
    for k in range(int(FLATS_M / step)):
        near_dry = beside(near_dry, corners=bool(k % 2))
        if (k + 1) * step >= ASHORE_M and (near_dry & afloat).any():
            dries = (k + 1) * step
            break
    fit = near_dry & afloat
    if not fit.any():
        return {"none": "no water a boat floats in comes within a mile of dry ground from there"}
    rows, cols = water.depth.shape
    r1, c1 = water.cell(town)
    rr, cc = np.mgrid[0:rows, 0:cols]
    off_town = np.hypot(rr - r1, cc - c1) * step
    # the nearest the town; and of places as near within thirty metres, the shorter pull
    good = fit & (off_town <= float(off_town[fit].min()) + 30.0)
    r, c = divmod(int(np.argmin(np.where(good, cost, np.inf))), cols)
    drawn = water.in_legs([berth, *water.cells_to(came, r, c)[1:]], DRAWS_M)
    if drawn is None:
        return {"none": "the way to it is not open by the chart's own reader"}
    way = drawn[0]
    legs = list(zip(way, way[1:], strict=False))
    return {
        "place": way[-1],
        "town_m": bearing_and_distance(way[-1], town)[1],
        "by": way[1:-1],
        "pull_m": sum(bearing_and_distance(a, b)[1] for a, b in legs),
        "dries_m": dries if dries > ASHORE_M + step else 0.0,
    }


def words_for(got: dict[str, Any]) -> str:
    """What the port's file says of its landing."""
    far = f"{got['town_m'] / units.CABLE:.1f} cables"
    legs = len(got["by"]) + 1
    pull = f"a pull of {got['pull_m'] / units.NAUTICAL_MILE:.1f} miles"
    pull += " in a straight line" if legs == 1 else f" in {legs} legs"
    flats = (
        f"; the sand dries {got['dries_m'] / units.CABLE:.0f} cables out" if got["dries_m"] else ""
    )
    return f"the nearest the boat comes to the town's mark, {far} from it: {pull}{flats}"


def block_for(got: dict[str, Any]) -> str:
    p = got["place"]
    out = [
        "landing:                         # tools/landing_places.py",
        f"  lat_deg: {p.lat_deg:.5f}",
        f"  lon_deg: {p.lon_deg:.5f}",
    ]
    if got["by"]:
        by = ", ".join(f"[{q.lat_deg:.5f}, {q.lon_deg:.5f}]" for q in got["by"])
        out.append(f"  by: [{by}]")
    out.append(f'  words: "{words_for(got)}"')
    return "\n".join(out) + "\n"


def written(text: str, block: str) -> str:
    """A port file's text with its landing in it, after `shore:` and in the place of an old one."""
    text = re.sub(r"(?m)^landing:.*\n(?:[ \t]+.*\n)*", "", text)
    shore = re.search(r"(?m)^shore:.*\n(?:[ \t]+.*\n)*", text)
    if shore is None:
        raise ValueError("the file has no `shore:`")
    return text[: shore.end()] + block + text[shore.end() :]


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("ports", nargs="*")
    ap.add_argument("--chart", default="atlantic-east")
    ap.add_argument("--write", action="store_true", help="write each port's file")
    args = ap.parse_args()
    chart, tide, files = load_chart(args.chart), load_tide(), port_files()
    none = 0
    for key in args.ports or sorted(files):
        got = landing_for(chart, tide, load_port(files[key], chart))
        if "none" in got:
            none += 1
            print(f"{key}: NONE: {got['none']}", flush=True)
            continue
        p = got["place"]
        print(f"{key}: {p.lat_deg:.4f}, {p.lon_deg:.4f}: {words_for(got)}", flush=True)
        if args.write:
            path = Path(files[key])
            path.write_text(written(path.read_text(encoding="utf-8"), block_for(got)), "utf-8")
    return 1 if none else 0


if __name__ == "__main__":
    raise SystemExit(main())
