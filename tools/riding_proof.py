"""How a ship rides to her anchor through a tide (package 134; carried faults 40, 48 and 52).

The player's own ship, put on the sea at a road with the wind steady, lets go her best bower
by the deck's own order (the scope the deck's rule gives), and is followed minute by minute
for the hours asked. Each minute is read from her state alone: her way over the ground, her
head, her anchors' ground and whether the game judges them dragging, the cable's load and
whether it is taut, whether she is aground. A cable's greatest load is read at every substep
by a wrapper about `cable_forces` that only reads what it returns to the anchors.

    python tools/riding_proof.py run OUT.jsonl --case carrick-cutter [--case ...]
    python tools/riding_proof.py run OUT.jsonl --all
    python tools/riding_proof.py summary OUT.jsonl [MORE.jsonl ...]

A case already in OUT is not run again.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

CARRICK_ROAD = {"lat_deg": 50.160, "lon_deg": -5.034}
# the road of Belém, a cable south of the port's mark (whose land lies 15 m north of it:
# carried fault 41), in 15 to 18 brazas as the port's directions anchor
BELEM_ROAD = {"lat_deg": 38.6915, "lon_deg": -9.2044}
START = datetime(1805, 6, 10, 10, 0)

# name: (ship file, where, chart, ports, wind from, knots, hours, orders after the let-go)
CASES: dict[str, dict] = {}
for _ship in ("cutter", "frigate-36", "three-decker"):
    CASES[f"carrick-{_ship}"] = {
        "ship": f"data/ships/{_ship}.yaml",
        "where": CARRICK_ROAD,
        "chart": "channel-west",
        "ports": ["plymouth", "falmouth"],
        "wind": (225.0, 10.0),
        "hours": 13.0,
        "then": [],
    }
for _ship in ("cutter", "frigate-36"):
    for _two in (False, True):
        CASES[f"belem-{_ship}{'-two' if _two else ''}"] = {
            "ship": f"data/ships/{_ship}.yaml",
            "where": BELEM_ROAD,
            "chart": "atlantic-east",
            "ports": ["lisbon"],
            "wind": (315.0, 10.0),
            "hours": 13.0,
            "then": ["let go the small bower"] if _two else [],
        }
# the same, the helm put amidships after the let-go: the helm's part told from
# the cable's (the let-go evolution leaves the helm steering the course it had)
for _name in [k for k in CASES if k.startswith(("carrick-", "belem-"))]:
    CASES[f"{_name}-righted"] = dict(CASES[_name], then=CASES[_name]["then"] + ["@helm-amidships"])
# a gale at anchor: the wind rising by steps from 10 kn to 50 kn over six hours
for _ship in ("cutter", "frigate-36"):
    CASES[f"gale-{_ship}"] = {
        "ship": f"data/ships/{_ship}.yaml",
        "where": CARRICK_ROAD,
        "chart": "channel-west",
        "ports": ["plymouth", "falmouth"],
        "wind": (225.0, 10.0),
        "hours": 7.0,
        "then": [],
        "rising": [10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0, 50.0],
    }

for _name in [k for k in CASES if k.startswith("gale-")]:
    CASES[f"{_name}-righted"] = dict(CASES[_name], then=CASES[_name]["then"] + ["@helm-amidships"])


def one_case(spec: dict) -> dict:
    from freesail.api.session import make_world
    from freesail.core.world import Scenario
    from freesail.physics import anchor as A
    from freesail.physics import integrate
    from freesail.ship.parts import AnchorState, ground_tackle

    peak: dict[str, float] = {}
    real = A.cable_forces

    def watched(ship, water, h):
        out = real(ship, water, h)
        for a in ground_tackle(ship).anchors:
            if a.state is AnchorState.DOWN:
                peak[a.id] = max(peak.get(a.id, 0.0), a.cable_load_kn)
        return out

    integrate.ground_tackle.cable_forces = watched
    try:
        frm, kn = spec["wind"]
        sc = Scenario(
            start_time=START,
            wind_from_deg=frm,
            wind_speed_kn=kn,
            gustiness=0.0,
            variability=0.0,
            ship_heading_deg=180.0,
            ship_speed_kn=0.0,
            position=spec["where"],
            chart=spec["chart"],
            ports=list(spec["ports"]),
            nation="britain",
        )
        w = make_world(7, str(ROOT / spec["ship"]), sc)
        w.run(60)
        n0 = len(w.log.all())
        said = [w.submit("let go the best bower").text]
        w.run(300)
        for order in spec["then"]:
            if order == "@helm-amidships":
                # the helm put amidships by hand: the coming-to-anchor's own setting when she is
                # brought up (`right the helm` is refused at anchor)
                from freesail.ship.parts import HelmMode

                w.ship.dyn.helm_mode = HelmMode.RUDDER
                w.ship.dyn.target_rudder = 0.0
                said.append("(the helm put amidships)")
                continue
            said.append(w.submit(order).text)
        ship = w.ship
        anchors = ground_tackle(ship).anchors
        minutes = int(spec["hours"] * 60)
        rising = spec.get("rising")
        rows = []
        start_ground = {a.id: (a.ground_x, a.ground_y) for a in anchors if a.down}
        prev_head = ship.dyn.heading
        turned = swung = 0.0
        for m in range(1, minutes + 1):
            if rising:
                step = min(len(rising) - 1, (m - 1) * len(rising) // minutes)
                _set_wind(w, rising[step])
            peak.clear()
            w.run(60)
            d = ship.dyn
            from freesail.evolutions.scripts import _ground_speed

            dh = math.remainder(d.heading - prev_head, 2 * math.pi)
            turned += dh
            swung += abs(dh)
            prev_head = d.heading
            row = {
                "m": m,
                "sog": round(_ground_speed(ship), 3),
                "head": round(math.degrees(d.heading) % 360, 1),
                "turned": round(math.degrees(turned) / 360.0, 3),
                "swung": round(math.degrees(swung) / 360.0, 3),
                "rudder": round(math.degrees(d.rudder), 1),
                "aground": bool(ship.extra.get("aground")),
                "a": {},
            }
            for a in anchors:
                if not a.down:
                    continue
                g0 = start_ground.setdefault(a.id, (a.ground_x, a.ground_y))
                row["a"][a.id] = {
                    "home": round(math.dist(g0, (a.ground_x, a.ground_y)), 2),
                    "drag": a.dragging,
                    "taut": a.taut,
                    "load": round(a.cable_load_kn, 1),
                    "peak": round(peak.get(a.id, 0.0), 1),
                    "hold": round(a.holding_kn, 1),
                    "scope": round(a.scope_m, 1),
                    "depth": round(a.depth_m, 2),
                }
            rows.append(row)
        log = [
            (e.tick, e.kind, e.text)
            for e in w.log.all()[n0:]
            if e.kind.startswith(("anchor", "ship", "cable", "strain", "tide", "evolution"))
            or "anchor" in e.text.lower()
            or "riding" in e.text.lower()
            or "drag" in e.text.lower()
        ]
        return {"said": said, "rows": rows, "log": log[:400]}
    finally:
        integrate.ground_tackle.cable_forces = real


def _set_wind(w, kn: float) -> None:
    from freesail import units

    if abs(w.wind.base_speed - units.knots_to_ms(kn)) > 1e-9:
        w.wind.speed = w.wind.base_speed = units.knots_to_ms(kn)


def summarise(rec: dict) -> dict:
    rows = rec["rows"]
    out = {
        "minutes_over_0.1": sum(r["sog"] > 0.1 for r in rows),
        "max_sog": max(r["sog"] for r in rows),
        "circles": round(max(r["turned"] for r in rows) - min(r["turned"] for r in rows), 2),
        "swung_circles": rows[-1]["swung"],
        "rudder_over_10_min": sum(abs(r["rudder"]) > 10.0 for r in rows),
        "aground_min": sum(r["aground"] for r in rows),
        "anchors": {},
    }
    ids = sorted({k for r in rows for k in r["a"]})
    for i in ids:
        mine = [r["a"][i] for r in rows if i in r["a"]]
        out["anchors"][i] = {
            "home_m": max(x["home"] for x in mine),
            "dragging_min": sum(x["drag"] for x in mine),
            "slack_min": sum(not x["taut"] for x in mine),
            "peak_kn": max(x["peak"] for x in mine),
            "hold_kn": min(x["hold"] for x in mine),
        }
    return out


def run(args: argparse.Namespace) -> None:
    names = sorted(CASES) if args.all else args.case
    done = set()
    if os.path.exists(args.out):
        done = {json.loads(line)["case"] for line in open(args.out, encoding="utf-8")}
    with open(args.out, "a", encoding="utf-8") as out:
        for name in names:
            if name in done:
                continue
            t0 = time.time()
            rec = {"case": name}
            try:
                rec |= one_case(CASES[name])
                rec["summary"] = summarise(rec)
            except Exception as e:  # noqa: BLE001 (a case that cannot be run is said)
                rec["error"] = f"{type(e).__name__}: {e}"[:300]
            rec["secs"] = round(time.time() - t0, 1)
            out.write(json.dumps(rec) + "\n")
            out.flush()


def summary(args: argparse.Namespace) -> None:
    for f in args.files:
        for line in open(f, encoding="utf-8"):
            r = json.loads(line)
            print(r["case"], r.get("error") or json.dumps(r.get("summary")))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="what", required=True)
    p = sub.add_parser("run")
    p.add_argument("out")
    p.add_argument("--case", action="append", default=[])
    p.add_argument("--all", action="store_true")
    p.set_defaults(func=run)
    q = sub.add_parser("summary")
    q.add_argument("files", nargs="+")
    q.set_defaults(func=summary)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
