"""The proof of fault 38's mend (the lead's nudges 125, 128 and 133): every hull of the far
descriptions laid in ordinary and at the anchorage of every port of the four regions where the
world lays ships up, taken up, and followed minute by minute through a tide.

Each run: the player's cutter at anchor in the port's outer road; the hull put on the sea at the
anchorage's mark bound for the port (her voyage ends there, as the old test's does in
`tests/test_take_up_at_anchor.py`), else for the mark itself where the port's own track from it
crosses the land (Lorient's, Vigo's), her voyage then ended at the take-up as her captain ends
one to a port on arriving; laid up in ordinary by the world order, or brought to an anchor by
the far order with her far captain taken off; given the player and taken up
(`command.take_up`); then followed minute by minute for the hours asked. Nudge 128's reading,
counted each minute: never aground; one anchor down and brought up; her hawse within her scope
of it (a metre given); bitten by the half hour and never dragging after, by the game's own
judgement (`Anchor.dragging`, `anchor.judge_cables`); and from the half hour on, come home less
than `WALKS_NO_FURTHER_M` in all, a guard against a walk (the lead's nudge 135). How far its
ground came home as it bit, and where it came home at all after the bite (a snub too short to
be a dragging) the minutes, the metres and the furthest from where it bit, are recorded beside
the verdict: the anchor's physics is today's (`physics/anchor.py`, shut by nudge 128). Package
134 adds, each minute, her way over the ground above a tenth of a metre a second, the circles
her head turned, and the minutes any anchor is judged dragging (`tools/riding_proof.py`'s).

Run from the repository's root, a group of ports at a time, the groups in parallel:

    python tools/fault38_proof.py run OUT.jsonl --ports brest,cadiz
    python tools/fault38_proof.py run OUT.jsonl --extra-hull three-decker=PATH/three-decker.yaml
    python tools/fault38_proof.py summary OUT.jsonl [MORE.jsonl ...]

`--extra-hull KEY=PATH` adds a far description of a hull file not in `DESCRIPTIONS` (a ship on
her own branch, for the proof only): her words KEY, her rig "a KEY". A run already in OUT is
not run again, so a stopped run is resumed by giving it again.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# the four regions' ports where the world lays ships up (`tests/test_laid_afloat.py`'s)
PORTS = (
    "brest,dartmouth,falmouth,morlaix,plymouth,roscoff,st-marys,torbay,la-rochelle,le-palais,"
    "lorient,paimboeuf,rochefort,corunna,ferrol,royan,santander,vigo,cadiz,lagos,lisbon,oporto,"
    "setubal"
)
PLACES = ("ordinary", "anchorage")
# the anchor bites as she first rides to it; after this it holds, never dragging
BITTEN_BY_MIN = 30
# a guard against a walk, not a pin of the anchor's physics (the lead's nudges 135 and 137): from
# the half hour to the end the anchor comes home less than this in all, twice and more the
# greatest these runs measure where the reading otherwise holds (112.5 m, Paimboeuf's frigate at
# her berth). The truth's, over its 24 cases alone, is 25 m (`tests/test_laid_afloat.py`).
WALKS_NO_FURTHER_M = 250.0


def _dm(pos) -> str:
    """A place in the world order's words, to a thousandth of a minute (two metres)."""

    def one(v: float, pos_word: str, neg_word: str) -> str:
        word = pos_word if v >= 0 else neg_word
        v = abs(v)
        d = int(v)
        return f"{d} {(v - d) * 60:06.3f} {word}"

    return f"{one(pos.lat_deg, 'N', 'S')} {one(pos.lon_deg, 'E', 'W')}"


def _extra_hulls(pairs: list[str]) -> None:
    from freesail.world import ships

    for pair in pairs:
        key, _, path = pair.partition("=")
        ships.DESCRIPTIONS.setdefault(
            key, {"file": str(Path(path).resolve()), "rig": f"a {key}", "what": f"a {key}"}
        )
        ships.RIGGED_AS.setdefault(f"a {key}", "a ship")


def _rigs() -> dict[str, str]:
    """Her words by her file's stem: the first description that names each file."""
    from freesail.world.ships import DESCRIPTIONS

    rigs: dict[str, str] = {}
    for words, spec in DESCRIPTIONS.items():
        rigs.setdefault(Path(str(spec["file"])).stem, words)
    return rigs


def one_run(port_id: str, words: str, place: str, minutes: int) -> dict:
    """One hull at one port, laid and taken up, followed `minutes`: her record."""
    sys.path.insert(0, str(ROOT / "tests"))
    from freesail.physics.anchor import hawse_position
    from freesail.ship.parts import AnchorState, ground_tackle
    from freesail.world import command, knowledge
    from freesail.world import crews as K
    from freesail.world.chart import load_chart
    from freesail.world.movement import put_aboard
    from freesail.world.ports import load_port, port_files
    from tests.test_ordnance import at_anchor_in

    port = load_port(port_files()[port_id], load_chart("atlantic-east"))
    mark = port.anchorage.position
    road = port.outer_road.position
    w = at_anchor_in(
        {"lat_deg": road.lat_deg, "lon_deg": road.lon_deg},
        chart="atlantic-east",
        ports=(port_id,),
    )
    w.crewed_settings = {"cap": 0}
    said = e = None
    for intent in (f"bound for {port.name}", f"bound for {_dm(mark)}"):
        e = w.world_order(
            f'ship: a {words} "Lark" of Britain at {_dm(mark)}, bound for {_dm(mark)}, '
            f"intent: {intent} [reason: the proof]",
            "the proof",
        )
        if e.data.get("result") == "done":
            said = intent
            break
    if said is None:
        return {"error": f"not put on the sea: {e.text if e else ''}"[:300]}
    v, hull = K.station_world(w, "Lark")
    if place == "ordinary":
        laid = w.world_order(f'ship "Lark": in ordinary at {port.name} [reason: the proof]', "p")
        if laid.data.get("result") != "done":
            return {"intent": said, "refused": laid.text}
    else:
        hull.submit("come to an anchor", actor="the captain")
        v.brain = None
    w.run(60)
    me = knowledge.players_person(w)
    command.give(w, v, me, by="the proof")
    n0 = len(list(hull.log))
    put_aboard(w, me, hull, "quarterdeck", by="the boat")
    command.take_up(w, me, hull)
    intent = getattr(getattr(hull, "captain", None), "intent", None)
    ended = False
    if intent is not None and intent.kind == "passage" and intent.destination != port.id:
        intent.done = True
        ended = True
    ship = hull.ship
    lines = [x.text for x in list(hull.log)[n0:] if x.kind in ("ship.berth", "ship.no_berth")]
    tally = {
        "aground": 0,
        "not_one_down": 0,
        "not_brought_up": 0,
        "over_scope": 0,
        "dragging": 0,
    }
    down0 = [a for a in ground_tackle(ship).anchors if a.state is AnchorState.DOWN]
    laid_at = (down0[0].ground_x, down0[0].ground_y) if len(down0) == 1 else None
    bitten, bite_m, worst_over, first_aground = None, None, -1e9, None
    # the ground after the bite: each minute it moved, how far in all, the furthest from the bite
    last, moves, came_m, far_m, most_pull = None, [], 0.0, 0.0, 0.0
    dragging_as_it_bites = 0
    # package 134's readings (`tools/riding_proof.py`'s): the minutes her way over the ground is
    # above a tenth of a metre a second, the circles her head turned (the most less the least of
    # her heading's turning, unwound), and every minute an anchor is judged dragging
    from freesail.evolutions.scripts import _ground_speed

    way_min, dragging_min = 0, 0
    prev_head, turned, most_turned, least_turned = ship.dyn.heading, 0.0, 0.0, 0.0
    for m in range(1, minutes + 1):
        w.run(60)
        way_min += _ground_speed(ship) > 0.1
        turned += math.remainder(ship.dyn.heading - prev_head, 2 * math.pi)
        prev_head = ship.dyn.heading
        most_turned, least_turned = max(most_turned, turned), min(least_turned, turned)
        dragging_min += any(a.dragging for a in ground_tackle(ship).anchors if a.down)
        if ship.extra.get("aground"):
            tally["aground"] += 1
            first_aground = first_aground or m
        down = [a for a in ground_tackle(ship).anchors if a.state is AnchorState.DOWN]
        if len(down) != 1:
            tally["not_one_down"] += 1
            continue
        a = down[0]
        hx, hy = hawse_position(ship)
        over = math.hypot(hx - a.ground_x, hy - a.ground_y) - a.scope_m
        worst_over = max(worst_over, over)
        tally["not_brought_up"] += not a.brought_up
        tally["over_scope"] += over > 1.0
        if m < BITTEN_BY_MIN:
            dragging_as_it_bites += bool(a.dragging)
        if m == BITTEN_BY_MIN and laid_at is not None:
            bitten = (a.ground_x, a.ground_y)
            bite_m = math.dist(laid_at, bitten)
        elif m > BITTEN_BY_MIN and bitten is not None:
            g = (a.ground_x, a.ground_y)
            tally["dragging"] += bool(a.dragging)
            if g != last:
                step = math.dist(g, last)
                came_m += step
                far_m = max(far_m, math.dist(g, bitten))
                moves.append([m, round(step, 3), round(math.dist(g, bitten), 3)])
            last = g
            if a.holding_kn > 0.0:
                most_pull = max(most_pull, a.cable_load_kn / a.holding_kn)
        if m == BITTEN_BY_MIN:
            last = bitten
    holds = (
        not any(tally.values())
        and bite_m is not None
        and laid_at is not None
        and came_m < WALKS_NO_FURTHER_M
    )
    return {
        "intent": said,
        "voyage_ended_at_the_take_up": ended,
        "laid": lines,
        "laid_m_from_the_mark": round(_metres(mark, hull.position), 1),
        "tally": tally,
        "bite_m": None if bite_m is None else round(bite_m, 2),
        "dragging_as_it_bites_min": dragging_as_it_bites,
        "worst_over_scope_m": round(worst_over, 2),
        "first_aground_min": first_aground,
        "came_home_after_bite": {
            "minutes": len(moves),
            "metres": round(came_m, 3),
            "furthest_from_the_bite_m": round(far_m, 3),
            "first": moves[:6],
        },
        "most_load_over_holding": round(most_pull, 3),
        "way_over_0_1_min": way_min,
        "circles": round(math.degrees(most_turned - least_turned) / 360.0, 2),
        "judged_dragging_min": dragging_min,
        "holds": holds,
    }


def _metres(a, b) -> float:
    from freesail.world.geo import bearing_and_distance

    return float(bearing_and_distance(a, b)[1])


def run(args: argparse.Namespace) -> None:
    _extra_hulls(args.extra_hull)
    rigs = _rigs()
    stems = args.hulls.split(",") if args.hulls else sorted(rigs)
    done = set()
    if os.path.exists(args.out):
        for line in open(args.out, encoding="utf-8"):
            r = json.loads(line)
            done.add((r["port"], r["hull"], r["place"]))
    with open(args.out, "a", encoding="utf-8") as out:
        for port_id in args.ports.split(","):
            for stem in stems:
                for place in args.places.split(","):
                    if (port_id, stem, place) in done:
                        continue
                    t0 = time.time()
                    rec = {"port": port_id, "hull": stem, "place": place}
                    try:
                        rec |= one_run(port_id, rigs[stem], place, int(args.hours * 60))
                    except Exception as e:  # noqa: BLE001 (a run that cannot be made is said)
                        rec["error"] = f"{type(e).__name__}: {e}"[:300]
                    rec["secs"] = round(time.time() - t0, 1)
                    out.write(json.dumps(rec) + "\n")
                    out.flush()


def summary(args: argparse.Namespace) -> None:
    rows = [json.loads(line) for f in args.files for line in open(f, encoding="utf-8")]
    # judged again here with the walk's ceiling, for runs recorded before it was set
    for r in rows:
        came = (r.get("came_home_after_bite") or {}).get("metres", 0.0)
        r["holds"] = bool(r.get("holds")) and came < WALKS_NO_FURTHER_M
    held = [r for r in rows if r.get("holds")]
    refused = [r for r in rows if "refused" in r]
    # anchored by the far order where no berth within a mile floats her: laid where she lies
    # at the take-up, and said (`command._her_berth`)
    no_berth = [
        r
        for r in rows
        if not r.get("holds") and any("laid where she lies" in x for x in r.get("laid", ()))
    ]
    failed = [r for r in rows if r not in held and r not in refused and r not in no_berth]
    secs = sum(r.get("secs", 0.0) for r in rows)
    print(
        f"{len(rows)} runs: {len(held)} hold, {len(refused)} refused, {len(no_berth)} laid where "
        f"they lie with no berth (said), {len(failed)} do not"
    )
    for r in no_berth:
        print(f"  no berth: {r['port']} {r['hull']} {r['place']}: {r.get('tally')}")
    print(f"{secs / 3600.0:.2f} hours of one worker in all")
    for r in failed:
        why = r.get("error") or r.get("tally")
        print(f"  does not hold: {r['port']} {r['hull']} {r['place']}: {why}")
    for r in refused:
        print(f"  refused: {r['port']} {r['hull']} {r['place']}: {r['refused'][:160]}")
    bites = sorted(r["bite_m"] for r in rows if r.get("bite_m") is not None)
    if bites:
        said = sum(bool(r.get("dragging_as_it_bites_min")) for r in rows)
        print(
            f"come home as it bit: {bites[0]} to {bites[-1]} m, the middle {bites[len(bites) // 2]}"
            f" m; said dragging as it bit in {said} runs"
        )
    came = [(r.get("came_home_after_bite") or {}).get("metres", 0.0) for r in rows]
    print(f"came home after the bite: at most {max(came, default=0.0)} m in a run (the walk's")
    print(f"ceiling {WALKS_NO_FURTHER_M} m)")
    if any("circles" in r for r in rows):
        way = [r.get("way_over_0_1_min", 0) for r in rows]
        circles = [r.get("circles", 0.0) for r in rows]
        judged = [r.get("judged_dragging_min", 0) for r in rows]
        print(
            f"way over the ground above 0.1 m/s: {sum(way)} minutes in all, at most {max(way)} in "
            f"a run; circles turned at most {max(circles)}; judged dragging {sum(judged)} minutes "
            f"in all, in {sum(bool(j) for j in judged)} runs"
        )
    crept = [r for r in rows if (r.get("came_home_after_bite") or {}).get("minutes")]
    print(f"{len(crept)} runs whose anchor came home after the bite:")
    for r in crept:
        c = r["came_home_after_bite"]
        print(
            f"  {r['port']} {r['hull']} {r['place']}: {c['minutes']} minutes, {c['metres']} m "
            f"in all, {c['furthest_from_the_bite_m']} m from the bite at most; first {c['first']}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="what", required=True)
    p = sub.add_parser("run", help="run the proof's runs into OUT (resumed where it stopped)")
    p.add_argument("out")
    p.add_argument("--ports", default=PORTS)
    p.add_argument("--places", default=",".join(PLACES))
    p.add_argument("--hulls", default="", help="hull files' stems; every description's if none")
    p.add_argument("--hours", type=float, default=13.0)
    p.add_argument("--extra-hull", action="append", default=[], metavar="KEY=PATH")
    p.set_defaults(func=run)
    q = sub.add_parser("summary", help="the verdict of the runs in the files")
    q.add_argument("files", nargs="+")
    q.set_defaults(func=summary)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
