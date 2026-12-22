"""The count of wakes a watch, and which line caused each (package 139: how the owner sees
the floor's cost).

Four scenes, each with scripted stations that stand by for one named thing ("eight bells")
and do nothing; no model is seated or asked anything, and nothing reaches the network:

  a. a quiet night passage: the frigate under plain sail off the Lizard, the first and the
     middle watch; the officer of the watch with the deck, and a watcher without it;
  b. a day at anchor in a busy road: the frigate at anchor in Carrick Road, six sail
     coming and going, twenty-four hours; the same two stations;
  c. a third ship in sight of a long action: a cutter four cables from two others, one
     firing on the other, a quarter of an hour; her captain;
  d. a convoy under signals: the convoy of six (`data/scenarios/convoy-six.yaml`), four
     hours; the commodore's officer of the watch with the deck, and a watcher.

It uses nothing a tree before package 139 lacks, so the same file run on the trunk gives
the count before:

    python3.11 tools/wake_count.py --json before.json     (on the trunk)
    python3.11 tools/wake_count.py --json after.json      (on the package's hash)
    python3.11 tools/wake_count.py --table before.json after.json

The table is the report's. The last part lists every notable kind that woke a station more
than once in ten minutes of the ship's time in (a) or (b), for the lead's ruling.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

FRIGATE = str(ROOT / "data/ships/frigate-36.yaml")
CUTTER = str(ROOT / "data/ships/cutter.yaml")
WATCH_S = 4 * 3600
UNTIL = "eight bells"
AN_EVENT = "a sail sighted"  # an event that does not come in the quiet night


def _seat(world: Any, make: Any, deck: bool = False, until: str = UNTIL) -> Any:
    from freesail.agents.agent import SamplingPolicy
    from freesail.agents.fake import Fake, call, reply
    from freesail.agents.harness import Harness

    fake = Fake([reply("", call("stand_by", until=until))], loop=True)
    st = make(SamplingPolicy.in_lockstep(None, "notable", "urgent"), world=world)
    h = Harness(world, st, fake, save=lambda _w, _why: None)
    h.model_name, h.door = "the fake", "runner"
    h.start()
    if deck:
        h.give_deck()
    return h


def _wakes(h: Any, since: int) -> list[dict[str, Any]]:
    """Each wake of a station from its stand-by, from its ship's log: the tick, the reason
    the log's line gives, and the kind and weight of the line that caused it where the
    reason quotes one."""
    log = list(h.world.log)
    by_tick: dict[int, list[Any]] = {}
    for e in log:
        by_tick.setdefault(int(e.tick), []).append(e)
    out = []
    for e in log:
        if e.kind != "agent.resumed" or e.actor != h.actor or e.tick < since:
            continue
        reason = str(e.data.get("reason") or "")
        cause, weight = "", ""
        for t in (int(e.tick), int(e.tick) - 1):
            for line in by_tick.get(t, ()):
                if line.actor == h.actor or line.kind.startswith("agent."):
                    continue
                if line.text.rstrip(".!") and line.text.rstrip(".!") in reason:
                    cause, weight = line.kind, line.severity.value
                    break
            if cause:
                break
        if not cause:
            cause = "the bell" if reason.startswith(("eight bells", UNTIL)) else "other"
        out.append({"tick": int(e.tick), "reason": reason, "kind": cause, "weight": weight})
    return out


def _row(name: str, station: str, h: Any, since: int, seconds: int) -> dict[str, Any]:
    woke = _wakes(h, since)
    kinds = Counter(w["kind"] for w in woke)
    return {
        "scene": name,
        "station": station,
        "hours": round(seconds / 3600.0, 2),
        "wakes": len(woke),
        "a_watch": round(len(woke) * WATCH_S / seconds, 1),
        "by_kind": dict(sorted(kinds.items(), key=lambda kv: (-kv[1], kv[0]))),
        "list": woke,
    }


def _frigate(where: dict[str, float], start: datetime, heading: float = 250.0) -> Any:
    from freesail.api.session import make_world
    from freesail.core.world import Scenario

    sc = Scenario(
        start_time=start,
        wind_from_deg=225.0,
        wind_speed_kn=12.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=heading,
        position=where,
        chart="channel-west",
        region="channel-west",
        ports=["falmouth", "plymouth", "brest"],
        nation="britain",
        glass=True,
    )
    return make_world(7, FRIGATE, sc)


def quiet_night() -> list[dict[str, Any]]:
    from freesail.agents.agent import officer, passenger, watcher

    w = _frigate({"lat_deg": 49.5, "lon_deg": -5.5}, datetime(1805, 6, 10, 19, 0), 90.0)
    w.submit("set plain sail")
    w.run(3600)  # her sail set and settled, to eight bells of the second dog watch
    deck = _seat(w, officer, deck=True)
    watch = _seat(w, watcher)
    sail = _seat(w, passenger, until=AN_EVENT)
    w.run(2)  # the deck's giving is past
    since = int(w.clock.tick)
    seconds = 2 * WATCH_S
    w.run(seconds)
    name = "a. a quiet night passage"
    return [
        _row(name, "officer of the watch, with the deck", deck, since, seconds),
        _row(name, "watcher, without the deck", watch, since, seconds),
        _row(name, f"a passenger, standing by for {AN_EVENT}", sail, since, seconds),
    ]


def busy_road() -> list[dict[str, Any]]:
    from freesail.agents.agent import officer, watcher

    # Carrick Road, the usual anchorage for ships of war (data/ports/falmouth.yaml)
    w = _frigate({"lat_deg": 50.16307, "lon_deg": -5.03453}, datetime(1805, 6, 10, 8, 0), 0.0)
    w.submit("let go the anchor")
    w.run(600)
    sail = (
        ('a merchant brig "Ann" of Britain at 50 06 N 4 58 W, bound for Falmouth', 0),
        ('a cutter "Fly" of Britain at 50 04 N 5 02 W, bound for Falmouth', 2),
        ('a merchant brig "Hope" of Britain at 50 09 N 5 02 W, bound for Plymouth', 5),
        ('a merchant brig "Mary" of Britain at 50 05 N 4 55 W, bound for Falmouth', 9),
        ('a cutter "Swift" of Britain at 50 09 N 5 02 W, bound for Plymouth', 13),
        ('a merchant brig "Jane" of Britain at 50 03 N 5 00 W, bound for Falmouth', 18),
    )
    deck = _seat(w, officer, deck=True)
    watch = _seat(w, watcher)
    w.run(2)
    since = int(w.clock.tick)
    seconds = 24 * 3600
    hour = 0
    for words, at in sail:
        w.run((at - hour) * 3600)
        hour = at
        w.world_order(f"ship: {words}", "the count")
    w.run(seconds - hour * 3600)
    name = "b. a day at anchor in a busy road"
    return [
        _row(name, "officer of the watch, with the deck", deck, since, seconds),
        _row(name, "watcher, without the deck", watch, since, seconds),
    ]


def _a_cutter(world: Any, name: str, nation: str, bearing_deg: float, distance_m: float) -> Any:
    from freesail.world import crews
    from freesail.world.geo import destination
    from freesail.world.ships import vessel_from_spec

    there = destination(world.position, bearing_deg, distance_m)
    world.vessels.serial += 1
    v = vessel_from_spec(
        world,
        {
            "description": "cutter",
            "name": name,
            "nation": nation,
            "position": there,
            "goal": "bound for 48 30 N 5 18 W",
            "intent": "bound for 48 30 N 5 18 W",
            "fit": "carronades",
        },
        world.vessels.serial,
    )
    v.plan = [("lie_to", math.inf)]
    v.sail_state = "lying to"
    world.vessels.add(v)
    return crews.promote(world, v)


def long_action() -> list[dict[str, Any]]:
    from freesail.agents.agent import captain
    from freesail.api.session import make_world
    from freesail.core.world import Scenario

    sc = Scenario(
        start_time=datetime(1805, 6, 12, 10, 0),
        wind_from_deg=270.0,
        wind_speed_kn=12.0,
        gustiness=0.0,
        variability=0.0,
        position={"lat_deg": 49.8, "lon_deg": -5.3},
        region="channel-west",
        ports=["falmouth", "plymouth", "brest"],
        nation="britain",
        ship_heading_deg=180.0,
        ship_speed_kn=0.0,
    )
    w = make_world(7, CUTTER, sc)
    w.submit("beat to quarters")
    w.run(5)
    w.submit("cast loose the guns")
    w.run(200)
    heading = float(w.ship.heading)
    enemy = _a_cutter(w, "Renard", "france", math.degrees(heading) + 90.0, 450.0)
    enemy.captain.state = "engaging"
    enemy.ship.dyn.heading = heading
    third = _a_cutter(w, "Lark", "britain", math.degrees(heading) - 90.0, 4 * 185.2)
    third.captain.state = "idle"
    w.submit("hold your fire")
    w.run(65)
    w.submit("engage her to starboard")
    w.run(1)
    h = _seat(third, captain)
    since = int(w.clock.tick)
    w.submit("fire as they bear")
    seconds = 900
    w.run(seconds)
    return [_row("c. a third ship in sight of a long action", "her captain", h, since, seconds)]


def convoy() -> list[dict[str, Any]]:
    from freesail.agents.agent import officer, watcher
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario(str(ROOT / "data/scenarios/convoy-six.yaml"))
    w = make_scenario_world(sf)
    begin(w, sf)
    w.run(120)
    deck = _seat(w, officer, deck=True)
    watch = _seat(w, watcher)
    w.run(2)
    since = int(w.clock.tick)
    seconds = WATCH_S
    w.run(seconds)
    name = "d. a convoy under signals"
    return [
        _row(name, "the commodore's officer of the watch, with the deck", deck, since, seconds),
        _row(name, "watcher, without the deck", watch, since, seconds),
    ]


def own_action() -> list[dict[str, Any]]:
    """The ship's own action: the scenario `first-action` for an hour and a half, as the
    lead's reader measured it (22 December 2026)."""
    from freesail.agents.agent import officer, watcher
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario(str(ROOT / "data/scenarios/first-action.yaml"))
    w = make_scenario_world(sf)
    begin(w, sf)
    w.run(2)
    deck = _seat(w, officer, deck=True)
    watch = _seat(w, watcher)
    w.run(2)
    since = int(w.clock.tick)
    seconds = 5400
    w.run(seconds)
    name = "e. her own action (first-action)"
    return [
        _row(name, "officer of the watch, with the deck", deck, since, seconds),
        _row(name, "watcher, without the deck", watch, since, seconds),
    ]


SCENES = {"a": quiet_night, "b": busy_road, "c": long_action, "d": convoy, "e": own_action}


def often(rows: list[dict[str, Any]], within_s: int = 600) -> dict[str, int]:
    """The notable kinds that woke a station more than once in ten minutes of the ship's
    time in (a) or (b): the kind, and how many such wakes."""
    out: Counter[str] = Counter()
    for row in rows:
        if not row["scene"].startswith(("a.", "b.")):
            continue
        last: dict[str, int] = {}
        for w in row["list"]:
            if w["weight"] != "notable":
                continue
            k = w["kind"]
            if k in last and w["tick"] - last[k] <= within_s:
                out[k] += 1
            last[k] = w["tick"]
    return dict(out)


def table(before: list[dict[str, Any]], after: list[dict[str, Any]]) -> str:
    def kinds(row: dict[str, Any]) -> str:
        return ", ".join(f"{k} {n}" for k, n in row["by_kind"].items()) or "none"

    was = {(r["scene"], r["station"]): r for r in before}
    lines = [
        "| Scene | Station | Hours | Wakes before | a watch | Wakes after | a watch | "
        "What woke it before | What woke it after |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in after:
        b = was.get((r["scene"], r["station"]))
        lines.append(
            f"| {r['scene']} | {r['station']} | {r['hours']:g} | "
            f"{b['wakes'] if b else ''} | {b['a_watch'] if b else ''} | {r['wakes']} | "
            f"{r['a_watch']} | {kinds(b) if b else ''} | {kinds(r)} |"
        )
    lines.append("")
    lines.append(
        "Notable kinds that woke a station more than once in ten minutes in (a) or (b), "
        f"before: {often(before) or 'none'}; after: {often(after) or 'none'}."
    )
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", help="run the scenes and write the count to this file")
    ap.add_argument("--only", help="the scenes to run, by letter (default: all)", default="abcde")
    ap.add_argument("--table", nargs=2, metavar=("BEFORE", "AFTER"), help="print the table")
    args = ap.parse_args()
    if args.table:
        before, after = (json.loads(Path(p).read_text()) for p in args.table)
        print(table(before, after))
        return 0
    rows: list[dict[str, Any]] = []
    for letter in args.only:
        rows.extend(SCENES[letter]())
    if args.json:
        Path(args.json).write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(
            f"{r['scene']}: {r['station']}: {r['wakes']} wakes in {r['hours']:g} h: {r['by_kind']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
