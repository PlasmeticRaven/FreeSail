"""Where a hull is laid up at a port: at the anchorage's mark, at a berth so many metres from it, or
refused, by the chart and the rule (`regimes.laid_up_berth`). Nothing is sailed, and all the ports
take a few seconds a ship.

Run it when the chart's heights or a hull's draught change. `tests/test_laid_afloat.py` holds where
each hull is moved and refused, but its metres stand in comments, which no test reads: with the
heights of 2026-12-22 the xebecs' berth at Dartmouth went from 667 m to 638, and nothing failed.

    python tools/measuring/berths.py xebec merchant-xebec
    python tools/measuring/berths.py xebec --ports dartmouth morlaix
"""

from __future__ import annotations

import argparse
from pathlib import Path
from types import SimpleNamespace

import roads

from freesail.world import regimes
from freesail.world.chart import load_chart
from freesail.world.geo import bearing_and_distance
from freesail.world.ports import load_port, port_files
from freesail.world.tide import load_tide

# the four regions' ports where the world lays ships up, as `tests/test_laid_afloat.py` has them
PORTS = (
    "brest dartmouth falmouth morlaix plymouth roscoff st-marys torbay la-rochelle le-palais "
    "lorient paimboeuf rochefort corunna ferrol royan santander vigo cadiz lagos lisbon oporto "
    "setubal"
).split()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("ships", nargs="+", help="files of data/ships by their names, or paths")
    p.add_argument("--ports", nargs="+", default=PORTS)
    args = p.parse_args(argv)
    roads.its_own_game()
    chart = load_chart("atlantic-east")
    world = SimpleNamespace(chart=chart, tide=load_tide())
    for ship in args.ships:
        path = ship if ship.endswith(".yaml") else f"data/ships/{ship}.yaml"
        draught = regimes.figures_of_file(path).draught_m
        tally = {"at the mark": 0, "moved": 0, "refused": 0}
        print(f"{Path(path).stem}, drawing {draught:.2f} m:")
        for port_id in args.ports:
            port = load_port(port_files()[port_id], chart)
            mark = port.anchorage.position
            place, why = regimes.laid_up_berth(world, path, port)
            if place is None:
                tally["refused"] += 1
                print(f"  {port_id}: refused: {why}")
            elif place is mark:
                tally["at the mark"] += 1
            else:
                tally["moved"] += 1
                print(f"  {port_id}: {bearing_and_distance(mark, place)[1]:.0f} m from the mark")
        print("  " + ", ".join(f"{k} {v}" for k, v in tally.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
