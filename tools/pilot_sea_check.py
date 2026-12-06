"""V-g36's check for the WebGL pilot (package 90; on the pilot's branch alone, never merged):
the drawn sea carried from asking to asking, at the level of its causes.

1. **Each game its own sea.** A driver started the harbour's way (no scenario), the pilot's
   routes on it, and the harbour's games taken up in turn (`Driver.replace_world`): each game's
   first asking must start that game's own carry (its sums at nought), whatever game came
   before. A fault where it does not.
2. **The page and the server agree.** One game (the pose below, or `--scenario`) ticked to
   `--age`, then asked as the page asks, once a snapshot: each tick at 1x (`--ones` askings) and
   each tenth tick at 10x (`--tens`). The page's own `client/shipgl.js`, run in node, carries
   each asking on to the next (`ShipGL.stateAt`, `motionServedAt`); each train's height,
   period, bearing and sums, and her motion's served values, must be the server's at the next
   asking within 1e-9. A fault where they are not.
3. **What is drawn does not jump.** At each new asking, the water's height at points 100 and
   300 m north and east of her middle by the new seaway less by the one before, at the new
   asking's tick, as a share of the drawn sea's height: a fault over 1%. Her drawn roll's jump
   is printed: it is what her served heading and speed move at each snapshot.

    python tools/pilot_sea_check.py [--scenario FILE] [--age N] [--ones N] [--tens N]

With no scenario, a bilander out of Torbay on 12 June 1805, the season's weather, the sea kept
and the world's business on, under way south-south-east (the owner's play of V-g36 was a
bilander out of Torbay from the harbour). Exits 1 on a fault.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

POSE = """\
# V-g36's pose for the pilot's sea check (tools/pilot_sea_check.py): a bilander out of Torbay.
name: A bilander out of Torbay (the pilot's sea check)
seed: 7
start: 1805-06-12T06:00
position: {lat_deg: 50.3900, lon_deg: -3.3800}
chart: atlantic-east
nation: britain
ship:
  file: data/ships/bilander.yaml
  heading_deg: 160
  speed_kn: 4
wind:
  gustiness: 0.3
  variability: 0.3
ports: [torbay, dartmouth, weymouth, alderney, st-peter-port, st-helier]
business: on
weather:
  climatology: true
  sea: true
orders:
  - set plain sail
"""
SECOND_GAME = ROOT / "data" / "scenarios" / "canaries.yaml"

MEASURE = Path(__file__).with_suffix(".js")  # the measure, run in node


def _world(tmp: str, *extra: str):
    from freesail.ui.server import prepare_game, server_parser

    argv = ["--consent-records", tmp, "--saves", tmp, *extra]
    return prepare_game(server_parser().parse_args(argv), say=lambda _line: None)


def each_game_its_own(scenario: Path, tmp: str) -> list[str]:
    """Part 1: the harbour's games in turn on a driver started with no scenario."""
    from freesail.ui.pilot_ships import ships_routes
    from freesail.ui.server import Driver

    faults = []
    driver = Driver(_world(tmp), compression=1.0)
    router = ships_routes(driver)
    ask = next(r.endpoint for r in router.routes if r.path == "/api/pilot/ships")
    for path in (scenario, SECOND_GAME, scenario):
        with driver.lock:
            driver.replace_world(_world(tmp, "--scenario", str(path)), compression=1.0)
        sea = ask()["own"]["sea"]
        sums = [tr[k] for tr in (sea or {}).get("trains", {}).values() for k in ("omega", "p")]
        if not sums or any(sums):
            faults.append(f"{path.name}: its first asking did not start its own sea ({sums})")
        for _ in range(20):
            driver.world.tick()
        sums = [tr["omega"] for tr in ask()["own"]["sea"]["trains"].values()]
        if not all(sums):
            faults.append(f"{path.name}: its second asking carried nothing ({sums})")
    return faults


def askings(scenario: Path, tmp: str, age: int, ones: int, tens: int) -> dict[str, list]:
    """Part 2's askings: the game's own sea as the page asks it at 1x and at 10x, with her
    heading and speed through the water as the snapshot serves them."""
    from freesail.api import queries
    from freesail.ui.pilot_ships import SeaCarry, own_sea

    w = _world(tmp, "--scenario", str(scenario))
    carry1, carry10 = SeaCarry(), SeaCarry()
    out: dict[str, list] = {"1x": [], "10x": []}
    end = max(age + ones, age + 10 * tens)
    while w.clock.tick < end:
        w.tick()
        t = w.clock.tick
        for name, carry, every, last in (("1x", carry1, 1, age + ones), ("10x", carry10, 10, end)):
            if t % every or t > last:
                continue
            sea = own_sea(w, carry)  # asked from the game's start, as a page open all along
            if t >= age:
                s = queries.snapshot(w)["ship"]
                out[name].append(
                    {"tick": t, "heading": s["heading"], "speed": s["speed_through_water"],
                     "sea": sea}
                )  # fmt: skip
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--scenario", help="the scenario (else the bilander out of Torbay)")
    ap.add_argument("--age", type=int, default=10600, help="the game's age at the first asking")
    ap.add_argument("--ones", type=int, default=600, help="askings at 1x, one a tick")
    ap.add_argument("--tens", type=int, default=180, help="askings at 10x, one a tenth tick")
    args = ap.parse_args(argv)
    with tempfile.TemporaryDirectory(prefix="pilot-sea-") as tmp:
        scenario = Path(args.scenario) if args.scenario else Path(tmp) / "pose.yaml"
        if not args.scenario:
            scenario.write_text(POSE, "utf-8")
        faults = each_game_its_own(scenario, tmp)
        data = askings(scenario, tmp, args.age, args.ones, args.tens)
        (Path(tmp) / "askings.json").write_text(json.dumps(data), "utf-8")
        run = subprocess.run(
            ["node", str(MEASURE), str(ROOT / "client" / "shipgl.js"),
             str(Path(tmp) / "askings.json")],
            capture_output=True, text=True, check=False,
        )  # fmt: skip
    if run.returncode:
        print(run.stderr.strip())
        return 1
    for name, r in json.loads(run.stdout).items():
        j = r["roll_jump_deg"]
        print(
            f"{name}: {r['askings']} askings, ticks {r['ticks'][0]} to {r['ticks'][1]}; "
            f"the page against the server {r['agree']:.1e}; her roll's jump "
            f"{j['median']:.3f}, {j['p95']:.3f} and {j['max']:.3f} degrees (median, 95%, most); "
            f"the water's {100 * r['water_jump_share']:.2f}% of its {r['sea_height_m']:.2f} m"
        )
        if r["agree"] > 1e-9:
            faults.append(f"{name}: the page's carry is not the server's ({r['agree']:.1e})")
        if r["water_jump_share"] > 0.01:
            faults.append(f"{name}: the water jumps {100 * r['water_jump_share']:.1f}%")
    for f in faults:
        print("FAULT: " + f)
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
