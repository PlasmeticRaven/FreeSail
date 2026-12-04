"""The proof that a change to the handling of today's ships moves only what it says it moves
(package 133: docs/design/Report-Package133.md): the same orders run on two trees of the game,
every line of the log and the ship's state at the end written down, and the two compared.

    # the same suite on the trunk and on the hash (each tree from its own checkout):
    py tools/handling_proof.py run orders --root ../trunk --out proof/trunk
    py tools/handling_proof.py run orders --out proof/hash
    py tools/handling_proof.py diff proof/trunk proof/hash

The suites:

    orders      every ship file that is no boat, in 8, 15 and 30 kn, the wind north and steady, seed
                7: from rest by `set plain sail` and a course; `heave to` given while sail is being
                set; and, settled close-hauled on the starboard tack as the truths settle her,
                `tack ship` and one `trim sails` after it, `wear ship`, `heave to` with every sheet
                of a fore-and-aft sail eased, checked and hauled aft, then `fill away`; the sheets
                worked under way; a course before the wind and a reach with a trim; and in the gale
                `lie a-try`.
    gusts       the from-rest runs again in the default gusts, six seeds, on four ships.
    boats       the five boats brought up to a grapnel in Carrick Road and got under way again.
    words       the gun deck's words on every ship at quarters, `trim sails` at the first tick,
                the far hail, and places on the land.
    braced      a ship under way whose yards an order has braced (`brace sharp up` given first
                and alone, then her topsails and jib and what else gives her way, a quarter of
                an hour by the wind), given `set plain sail` and a new course with the wind on
                the quarter (SW with the wind north, for which yards sharp up stand two points
                and more from the trim): the frigate, the brig, the 74 and the two schooners in
                15 kn. The watch's bracing for a course is for yards no order has braced; these
                are her captain's to trim, as they were.
    scenarios   every scenario under data/scenarios (the trials among them, which are games left to
                the game's own captain) begun as it begins and run an hour (`--seconds`).
    passages    the passages the tests sail under the game's own captain from a text of their own:
                package 126's cruise off the Lizard for every ship, an hour (`--seconds`), and its
                gale abeam for every ship, three hours.

The runs of `scenarios` and `passages` end with a line of counts (`#count ...`): the stays missed
("Missed stays" lines), the urgent lines of a ship taken aback, the seconds she was pressed aback
by the game's own reckoning, the guns fired, and the sails blown out and spars carried away.
`counts A B` prints them side by side for two trees' runs and marks each run worse or better on
the second (a stay missed, a line of taken aback, a minute pressed aback, or a loss, more or
fewer); it exits 1 if any is worse.

`--shard i/n` runs every n-th run of a suite; `--only TEXT` the runs whose name holds the text.
Each run is one file, `<out>/<suite>/<run>.txt`: the log, one line an event (`tick kind text`),
then the ship as she is at the end (her head, way, tack and helm; each sail's state; each yard's
brace; each sheet). `diff` lists the runs that differ, with the first lines that do, and those
found on one side only; it ends with the count, and exits 1 if any differ.

A tree is given by `--root` (default: the checkout this file is in): the game is imported from it
and the run is made in it, so a tree is never judged by another's code.
"""

from __future__ import annotations

import argparse
import difflib
import math
import os
import sys
import traceback
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
WINDS = (8.0, 15.0, 30.0)
SQUARE = ("square", "studding")
GUST_SHIPS = ("merchant-brig", "brig", "frigate-36", "cutter")
GUST_SEEDS = (1, 2, 3, 5, 7, 11)
GUN_WORDS = (
    "run out the guns",
    "run in the guns",
    "run out the lower deck guns",
    "run in the lower deck guns",
    "run out the main deck guns",
    "run out the quarterdeck guns",
    "shut the lower ports",
    "open the lower ports",
    "fire the quarterdeck",
    "fire the forecastle",
    "fire the quarterdeck guns",
    "fire the forecastle guns",
    "fire the lower deck",
    "fire the upper deck guns",
    "fire No. 3 gun",
    "fire the bow chaser",
    "fire",
)
HAILED = (
    'ship: a ship of the line "Mars" of Britain at 49 30.2 N 5 30 W, cruising off the Lizard',
    'ship: a frigate "Phoebe" of Britain at 49 30.2 N 5 30.2 W, bound for Falmouth',
    'ship: a ship of the line "Redoutable" of France at 49 29.8 N 5 30 W, bound for Brest',
    'ship: a merchant brig "Anna" of Britain at 49 29.8 N 5 30.2 W, bound for Falmouth',
    'ship: a cutter "Bess" of Britain at 49 30 N 5 30.3 W, bound for Falmouth',
)


# -- the game, from the tree given ------------------------------------------------------------


class Game:
    """The game's own doors, imported from the tree at `root` with the run made inside it."""

    def __init__(self, root: Path) -> None:
        self.root = root
        os.chdir(root)
        sys.path.insert(0, str(root))
        from freesail import units
        from freesail.api.session import make_world
        from freesail.core.world import Scenario
        from freesail.orders import resolve
        from freesail.world.scenarios import begin, load_scenario, make_scenario_world

        self.units = units
        self.make_world = make_world
        self.Scenario = Scenario
        self.resolve = resolve
        self.begin = begin
        self.load_scenario = load_scenario
        self.make_scenario_world = make_scenario_world
        from freesail.physics.hull import hull_state

        self.hull_state = hull_state

    def ships(self, boats: bool = False) -> list[str]:
        files = sorted(p.stem for p in (self.root / "data" / "ships").glob("*.yaml"))
        return [f for f in files if f.startswith("boat-") == boats]

    def sea(self, ship: str, heading: float, knots: float, speed: float = 0.0, seed: int = 7, **kw):
        fields = {
            "wind_from_deg": 0.0,
            "wind_speed_kn": knots,
            "gustiness": 0.0,
            "variability": 0.0,
            "ship_heading_deg": heading,
            "ship_speed_kn": speed,
        }
        return self.make_world(seed, f"data/ships/{ship}.yaml", self.Scenario(**(fields | kw)))

    def settled(self, ship: str, knots: float):
        """Close-hauled on the starboard tack under plain sail, as the truths settle her
        (tests/test_known_truths.py, `close_hauled_on_starboard`)."""
        w = self.sea(ship, 292.5, knots, speed=4.0)
        w.submit("set plain sail")
        w.submit("brace sharp up on the starboard tack")
        w.run(400)
        for i in range(600):
            if i % 120 == 0:
                w.submit("trim sails")
            w.tick()
        return w

    def fore_and_aft(self, w) -> list[str]:
        """The names of her fore-and-aft sails that are set, as an order says them."""
        return [
            self.resolve.display_name(w.ship, s.id)
            for s in w.ship.sails.values()
            if s.is_set and s.cls not in SQUARE
        ]


def until(w, kinds: tuple[str, ...], limit: int) -> None:
    start = w.clock.tick
    for _ in range(limit):
        w.tick()
        if any(e.kind in kinds and e.tick > start for e in reversed(w.log[-40:])):
            return


def state_lines(g: Game, w) -> list[str]:
    """The ship as she is: what a difference in behaviour that left no line would still show."""
    ship = w.ship
    dyn = getattr(ship, "dyn", None)
    if dyn is None:
        return ["# no hull followed"]
    deg = g.units.rad_to_deg
    out = [
        f"# head {deg(dyn.heading) % 360.0:.1f} way {g.units.ms_to_knots(dyn.u):+.2f} kn "
        f"leeway {g.units.ms_to_knots(dyn.v):+.2f} kn tack {dyn.tack} helm "
        f"{getattr(dyn.helm_mode, 'value', dyn.helm_mode)} rudder {deg(dyn.rudder):+.1f} "
        f"x {dyn.x:.0f} y {dyn.y:.0f}"
    ]
    for s in ship.sails.values():
        if s.state.value != "furled" or s.reefs or s.wrecked:
            out.append(
                f"# sail {s.id} {s.state.value} reefs {s.reefs}"
                f"{' backed' if s.backed else ''}{' wrecked' if s.wrecked else ''}"
            )
    for p in ship.parts.values():
        if hasattr(p, "brace_angle") and p.brace_angle:
            out.append(f"# yard {p.id} {deg(p.brace_angle):+.1f}")
    for s in ship.sails.values():
        if s.is_set:
            for ln in ship.sheets_of(s):
                out.append(
                    f"# sheet {ln.id} {ln.state.value} hauled {ln.hauled:.2f} "
                    f"held {getattr(ln, 'held_side', None)}"
                )
    return out


def record(g: Game, w) -> list[str]:
    lines = [f"{e.tick}\t{e.kind}\t{e.text}" for e in w.log]
    return lines + state_lines(g, w)


def followed_aback(g: Game, w) -> int:
    """One when the hull followed is, this second, pressed aback by the game's own reckoning
    (`physics.integrate`: a sail set and pressed against its mast, her thrust astern, not in
    stays; a ship lying to with a yard backed by order is counted with the rest, on both
    trees alike)."""
    if getattr(w.ship, "dyn", None) is None:
        return 0
    return 1 if g.hull_state(w.ship).seconds_aback > 0.0 else 0


def count_lines(w, pressed: int) -> list[str]:
    """What the lead asked of each run under the game's own captain: the stays missed, the
    urgent lines of a ship taken aback, the seconds she was pressed aback, and the guns
    fired (a count of the action that a ship badly handled does not fight)."""
    missed = sum(1 for e in w.log if e.text.startswith("Missed stays"))
    aback = sum(1 for e in w.log if e.kind == "ship.aback" and e.text.startswith("Taken aback"))
    fired = sum(1 for e in w.log if e.kind == "action.fired")
    lost = sum(1 for e in w.log if e.kind in ("spar.carried_away", "sail.blown_out"))
    return [
        f"#count missed_stays {missed} taken_aback {aback} seconds_aback {pressed} fired {fired} "
        f"lost {lost}"
    ]


# -- the suites: each a list of (name, function making the lines) -----------------------------


def orders_suite(g: Game) -> list[tuple[str, object]]:
    runs: list[tuple[str, object]] = []

    def from_rest(ship, kn, heading, course, **kw):
        def go():
            w = g.sea(ship, heading, kn, **kw)
            w.submit("set plain sail")
            w.submit(f"steer {course:03d}")
            w.run(1500)
            return record(g, w)

        return go

    def heave_to_early(ship, kn):
        def go():
            w = g.sea(ship, 293.0, kn)
            w.submit("set plain sail")
            w.submit("brace sharp up on the starboard tack")
            w.run(600)
            w.submit("heave to")
            w.run(900)
            return record(g, w)

        return go

    def tack(ship, kn):
        def go():
            w = g.settled(ship, kn)
            w.submit("tack ship")
            until(w, ("ship.tacked", "ship.missed_stays"), 900)
            w.run(60)
            w.submit("trim sails")
            w.run(900)
            return record(g, w)

        return go

    def wear(ship, kn):
        def go():
            w = g.settled(ship, kn)
            w.submit("wear ship")
            w.run(900)
            return record(g, w)

        return go

    def hove_to(ship, kn):
        def go():
            w = g.settled(ship, kn)
            w.submit("heave to")
            w.run(600)
            for name in g.fore_and_aft(w):
                for verb in ("ease", "check", "haul aft"):
                    w.submit(f"{verb} the {name} sheet")
                    w.run(40)
            w.submit("fill away")
            w.run(400)
            return record(g, w)

        return go

    def sheets(ship, kn):
        def go():
            w = g.settled(ship, kn)
            for name in g.fore_and_aft(w):
                for verb in ("ease", "check", "haul aft"):
                    w.submit(f"{verb} the {name} sheet")
                    w.run(40)
            w.submit("trim sails")
            w.run(300)
            return record(g, w)

        return go

    def courses(ship, kn):
        def go():
            w = g.settled(ship, kn)
            w.submit("steer 180")
            w.run(300)
            w.submit("trim sails")
            w.run(600)
            w.submit("steer 090")
            w.run(300)
            w.submit("trim sails")
            w.run(300)
            w.submit("keep her full and by")
            w.run(300)
            return record(g, w)

        return go

    def a_try(ship, kn):
        def go():
            w = g.settled(ship, kn)
            w.submit("lie a-try")
            w.run(900)
            w.submit("fill away")
            w.run(300)
            return record(g, w)

        return go

    for ship in g.ships():
        for kn in WINDS:
            tag = f"{ship}-{kn:.0f}kn"
            runs.append((f"{tag}-rest-293-steer-180", from_rest(ship, kn, 293.0, 180)))
            runs.append((f"{tag}-rest-045-steer-090", from_rest(ship, kn, 45.0, 90)))
            runs.append((f"{tag}-rest-000-steer-060", from_rest(ship, kn, 0.0, 60)))
            runs.append((f"{tag}-rest-heave-to-early", heave_to_early(ship, kn)))
            runs.append((f"{tag}-tack-then-trim", tack(ship, kn)))
            runs.append((f"{tag}-wear", wear(ship, kn)))
            runs.append((f"{tag}-hove-to-sheets", hove_to(ship, kn)))
            runs.append((f"{tag}-sheets-under-way", sheets(ship, kn)))
            runs.append((f"{tag}-courses", courses(ship, kn)))
            if kn >= 30.0:
                runs.append((f"{tag}-lie-a-try", a_try(ship, kn)))
    return runs


# The sail each is given first, braced sharp up, so that she is by the wind WITH WAY ON when her
# plain sail and her new course are ordered (measured: 4.4, 3.1, 4.2, 2.4 and 2.4 kn of headway;
# under her topsails alone a ship of three masts gathers sternway there)
BRACED_SHIPS = {
    "frigate-36": ("set topsails", "set the jib", "set the spanker", "set the mainsail"),
    "brig": ("set topsails", "set the jib"),
    "seventy-four": ("set topsails", "set the jib", "set the spanker", "set the mainsail"),
    "privateer-schooner": ("set topsails", "set the jib", "set the foresail"),
    "topsail-schooner": ("set topsails", "set the jib", "set the foresail"),
}


def braced_suite(g: Game) -> list[tuple[str, object]]:
    def go_for(ship, first):
        def go():
            w = g.sea(ship, 292.5, 15.0, speed=5.0)
            w.submit("brace sharp up on the starboard tack")
            w.run(240)
            for text in first:
                w.submit(text)
            w.run(900)
            way = g.units.ms_to_knots(w.ship.dyn.u)
            w.submit("set plain sail")
            w.submit("steer 225")
            w.run(1500)
            return [f"# headway when her plain sail and her course are ordered: {way:+.2f} kn"] + (
                record(g, w)
            )

        return go

    return [
        (f"{ship}-braced-by-order-then-plain-sail-and-a-course", go_for(ship, first))
        for ship, first in BRACED_SHIPS.items()
    ]


def gusts_suite(g: Game) -> list[tuple[str, object]]:
    runs: list[tuple[str, object]] = []
    default = g.Scenario()

    def go_for(ship, seed, kn):
        def go():
            w = g.sea(
                ship,
                292.0,
                kn,
                seed=seed,
                wind_from_deg=3.0,
                gustiness=default.gustiness,
                variability=default.variability,
            )
            w.submit("set plain sail")
            w.submit("steer south")
            w.run(1500)
            return record(g, w)

        return go

    for ship in GUST_SHIPS:
        for seed in GUST_SEEDS:
            for kn in (12.0, 20.0):
                runs.append(
                    (f"{ship}-seed{seed}-{kn:.0f}kn-rest-steer-south", go_for(ship, seed, kn))
                )
    return runs


def boats_suite(g: Game) -> list[tuple[str, object]]:
    def go_for(boat):
        def go():
            sc = g.Scenario(
                start_time=datetime(1805, 6, 10, 10, 0),
                wind_from_deg=225.0,
                wind_speed_kn=8.0,
                gustiness=0.0,
                variability=0.0,
                ship_heading_deg=335.0,
                ship_speed_kn=2.0,
                position={"lat_deg": 50.152, "lon_deg": -5.040},
                chart="channel-west",
            )
            w = g.make_world(7, f"data/ships/{boat}.yaml", sc)
            w.submit("set the lug")
            w.run(60)
            w.submit("come to an anchor")
            w.run(1200)
            w.submit("get under way")
            w.run(1100)
            w.submit("set the lug")
            w.run(300)
            return record(g, w)

        return go

    return [(boat, go_for(boat)) for boat in g.ships(boats=True)]


def words_suite(g: Game) -> list[tuple[str, object]]:
    def channel(ship, **kw):
        fields = {
            "start_time": datetime(1805, 6, 12, 10, 0),
            "wind_from_deg": 270.0,
            "wind_speed_kn": 14.0,
            "gustiness": 0.0,
            "variability": 0.0,
            "position": {"lat_deg": 49.5, "lon_deg": -5.5},
            "region": "channel-west",
            "ports": ["falmouth", "plymouth", "brest"],
            "nation": "britain",
        }
        return g.make_world(7, f"data/ships/{ship}.yaml", g.Scenario(**(fields | kw)))

    def guns(ship):
        def go():
            w = channel(ship)
            w.run(10)
            w.submit("beat to quarters")
            w.run(5)
            w.submit("cast loose the guns")
            w.run(200)
            w.submit("engage a mark four cables on the starboard beam")
            for words in GUN_WORDS:
                w.submit(words)
                w.run(20)
            return record(g, w)

        return go

    def first_tick(ship):
        def go():
            w = channel(ship)
            w.submit("trim sails")
            w.run(120)
            return record(g, w)

        return go

    def hail():
        w = channel("frigate-36")
        for words in HAILED:
            w.world_order(words, "the proof")
        for name in ("Mars", "Phoebe", "Redoutable", "Anna", "Bess"):
            for q in ("what ship is that?", "what cargo?", "heave to"):
                w.submit(f"hail the {name}: {q}")
                w.run(5)
        w.run(600)
        return record(g, w)

    def land():
        w = channel("frigate-36", ports=["falmouth", "plymouth"])
        n = 0
        for la in range(0, 28):
            for lo in range(0, 28):
                where = f"50 {6 + la * 0.25:05.2f} N 5 {1 + lo * 0.25:05.2f} W"
                w.world_order(f'ship: a cutter "Cat {n}" of Britain at {where}, bound for Plymouth')
                n += 1
        return record(g, w)

    runs = [(f"guns-{ship}", guns(ship)) for ship in g.ships()]
    runs += [(f"first-tick-trim-{ship}", first_tick(ship)) for ship in g.ships()]
    return runs + [("far-hail", hail), ("on-the-land", land)]


def scenarios_suite(g: Game, seconds: int) -> list[tuple[str, object]]:
    def go_for(path):
        def go():
            sf = g.load_scenario(path)
            w = g.make_scenario_world(sf)
            g.begin(w, sf)
            pressed = 0
            for _ in range(seconds):
                w.tick()
                pressed += followed_aback(g, w)
            return record(g, w) + count_lines(w, pressed)

        return go

    base = g.root / "data" / "scenarios"
    files = sorted(base.glob("*.yaml")) + sorted((base / "trials").glob("*.yaml"))
    return [
        (str(p.relative_to(base)).replace("/", "--")[:-5], go_for(str(p.relative_to(g.root))))
        for p in files
    ]


# The passages the tests sail under the game's own captain from a text of their own, and no
# shipped scenario: package 126's cruise (tests/test_mends_126.py, `CRUISE`: the game's captain
# keeping station off the Lizard, his first course across the wind from her head at five
# minutes, her plain sail still going up) and its gale abeam (`GALE`, twenty knots rising to
# thirty-five in the second hour), word for word as the tests have them.
CRUISE = """
name: a spar carried away
seed: 7
start: 1805-06-12T10:00
position: {{lat_deg: 49.80, lon_deg: -5.30}}
region: channel-west
nation: britain
ship:
  file: data/ships/{ship}.yaml
  heading_deg: 180
  speed_kn: 5
intent: cruise off the Lizard within 10 miles
wind: {{from_deg: 270, knots: 12, gustiness: 0.0, variability: 0.0}}
ports: [falmouth, plymouth, brest]
orders:
  - set plain sail
"""

GALE = """
name: a gale abeam
seed: 7
start: 1805-06-14T04:00
position: 48 40 N 5 05 W
region: channel-west
nation: britain
ship:
  file: data/ships/{ship}.yaml
  heading_deg: 0
  speed_kn: 6
  glass: true
intent: bound for Falmouth
ports: [falmouth, plymouth, brest]
weather:
  wind:
    - {{at: 1805-06-14T00:00, from_deg: 270, knots: 20, air_mass: neutral}}
    - {{at: 1805-06-14T04:30, from_deg: 270, knots: 20}}
    - {{at: 1805-06-14T05:30, from_deg: 270, knots: 35}}
    - {{at: 1805-06-14T08:00, from_deg: 270, knots: 35}}
  background:
    {{hpa: 1004, gradient_hpa_per_100km: 1.2, high_toward_deg: 200}}
  sea: true
orders:
  - set plain sail
"""

GALE_SECONDS = 3 * 3600


def passages_suite(g: Game, seconds: int) -> list[tuple[str, object]]:
    """The cruise for every ship, `seconds` of it, and the gale for every ship, three hours:
    the log whole and the counts, as the scenarios' runs."""
    import tempfile

    def go_for(text, ship, run_s):
        def go():
            path = Path(tempfile.mkdtemp()) / "passage.yaml"
            path.write_text(text.format(ship=ship), encoding="utf-8")
            sf = g.load_scenario(str(path))
            w = g.make_scenario_world(sf)
            g.begin(w, sf)
            pressed = 0
            for _ in range(run_s):
                w.tick()
                pressed += followed_aback(g, w)
            return record(g, w) + count_lines(w, pressed)

        return go

    runs = [(f"cruise-{ship}", go_for(CRUISE, ship, seconds)) for ship in g.ships()]
    return runs + [(f"gale-{ship}", go_for(GALE, ship, GALE_SECONDS)) for ship in g.ships()]


# -- running and comparing --------------------------------------------------------------------


def run(args: argparse.Namespace) -> int:
    g = Game(Path(args.root).resolve())
    if args.suite == "scenarios":
        runs = scenarios_suite(g, args.seconds)
    elif args.suite == "passages":
        runs = passages_suite(g, args.seconds)
    else:
        runs = {
            "orders": orders_suite,
            "gusts": gusts_suite,
            "braced": braced_suite,
            "boats": boats_suite,
            "words": words_suite,
        }[args.suite](g)
    if args.only:
        runs = [r for r in runs if args.only in r[0]]
    if args.shard:
        i, n = (int(x) for x in args.shard.split("/"))
        runs = [r for k, r in enumerate(runs) if k % n == i - 1]
    out = Path(args.out).resolve() / args.suite
    out.mkdir(parents=True, exist_ok=True)
    failed = 0
    for name, go in runs:
        target = out / f"{name}.txt"
        if target.exists() and not args.again:
            continue
        try:
            lines = go()  # type: ignore[operator]
        except Exception:  # noqa: BLE001  (a run that raises is written down as it raised)
            failed += 1
            lines = ["# RAISED", *traceback.format_exc().splitlines()]
        target.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"{name}: {len(lines)} lines", flush=True)
    print(f"{len(runs)} runs of '{args.suite}' in {out}; {failed} raised")
    return 0


def diff(args: argparse.Namespace) -> int:
    a, b = Path(args.a), Path(args.b)
    names_a = {str(p.relative_to(a)) for p in a.rglob("*.txt")}
    names_b = {str(p.relative_to(b)) for p in b.rglob("*.txt")}
    differ = 0
    for name in sorted(names_a | names_b):
        if name not in names_a or name not in names_b:
            print(f"ONLY {'in the first' if name in names_a else 'in the second'}: {name}")
            differ += 1
            continue
        la = (a / name).read_text(encoding="utf-8").splitlines()
        lb = (b / name).read_text(encoding="utf-8").splitlines()
        if la == lb:
            continue
        differ += 1
        same_log = [x for x in la if not x.startswith("#")] == [
            x for x in lb if not x.startswith("#")
        ]
        print(
            f"DIFFERS: {name} ({len(la)} lines against {len(lb)}; "
            f"{'the log the same, her state at the end not' if same_log else 'the log differs'})"
        )
        shown = 0
        for line in difflib.unified_diff(la, lb, lineterm="", n=0):
            if line.startswith(("---", "+++", "@@")):
                continue
            if shown >= args.lines:
                print("    ...")
                break
            print(f"    {line[0]} {line[1:]}")
            shown += 1
    both = len(names_a & names_b)
    print(f"{both} runs on both sides; {differ} differ or are on one side only")
    return 1 if differ else 0


def counts(args: argparse.Namespace) -> int:
    """The counts of two trees' runs side by side, one line a run, and which are worse on the
    second (more stays missed, more urgent lines of a ship taken aback, a minute more pressed
    aback, or more sails and spars lost) and which better."""
    a, b = Path(args.a), Path(args.b)
    worse = better = 0
    print(
        "run | missed stays | taken aback | minutes pressed aback | guns fired | "
        "sails and spars lost | (first, second)"
    )
    for pa in sorted(a.rglob("*.txt")):
        pb = b / pa.relative_to(a)
        if not pb.exists():
            continue
        both = []
        for p in (pa, pb):
            line = next(
                (x for x in p.read_text(encoding="utf-8").splitlines() if x.startswith("#count")),
                "",
            ).split()
            both.append({line[i]: int(line[i + 1]) for i in range(1, len(line) - 1, 2)})
        x, y = both
        if not x or not y:
            continue
        mark = ""
        if (
            y["missed_stays"] > x["missed_stays"]
            or y["taken_aback"] > x["taken_aback"]
            or y["seconds_aback"] >= x["seconds_aback"] + 60
            or y.get("lost", 0) > x.get("lost", 0)
        ):
            mark = "WORSE"
            worse += 1
        elif (
            y["missed_stays"] < x["missed_stays"]
            or y["taken_aback"] < x["taken_aback"]
            or y["seconds_aback"] + 60 <= x["seconds_aback"]
            or y.get("lost", 0) < x.get("lost", 0)
        ):
            mark = "better"
            better += 1
        print(
            f"{pa.relative_to(a)} | {x['missed_stays']} {y['missed_stays']} | "
            f"{x['taken_aback']} {y['taken_aback']} | {x['seconds_aback'] / 60:.1f} "
            f"{y['seconds_aback'] / 60:.1f} | {x['fired']} {y['fired']} | "
            f"{x.get('lost', 0)} {y.get('lost', 0)} | {mark}"
        )
    print(f"{worse} worse on the second; {better} better")
    return 1 if worse else 0


SUITES = ("orders", "gusts", "braced", "boats", "words", "scenarios", "passages")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run a suite on a tree")
    r.add_argument("suite", choices=SUITES)
    r.add_argument("--root", default=str(HERE), help="the tree of the game to run")
    r.add_argument("--out", required=True)
    r.add_argument("--shard", default="", help="i/n: every n-th run, the i-th of them")
    r.add_argument("--only", default="", help="the runs whose name holds this")
    r.add_argument("--seconds", type=int, default=3600, help="a scenario's run, in seconds")
    r.add_argument("--again", action="store_true", help="run again what is already written")
    d = sub.add_parser("diff", help="compare two trees' runs")
    d.add_argument("a")
    d.add_argument("b")
    d.add_argument("--lines", type=int, default=12, help="the lines shown of each difference")
    c = sub.add_parser("counts", help="the stays missed and the time aback, two trees' runs")
    c.add_argument("a")
    c.add_argument("b")
    args = ap.parse_args()
    if args.cmd == "counts":
        return counts(args)
    if not math.isfinite(getattr(args, "seconds", 0)):
        return 2
    return run(args) if args.cmd == "run" else diff(args)


if __name__ == "__main__":
    raise SystemExit(main())
