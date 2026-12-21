"""Diagnostic observations for the stations trial. Run from the repository root.
Uses in-memory test worlds, fake seats and one temporary directory. No voyage files.
"""

import sys
from pathlib import Path

if not Path("tests/test_world_orders.py").is_file():
    raise SystemExit("Run from the repository root.")
sys.path.insert(0, str(Path.cwd()))


def letter():
    from freesail.world.geo import bearing_and_distance
    from tests.test_world_orders import _frigate_with_the_brig_x

    w, _, x = _frigate_with_the_brig_x()
    e = w.world_order(
        'message: by a cutter from Falmouth from the agent to the X: "Your cargo waits."', "t"
    )
    c = w.vessels.get(e.data["id"])
    c.position = w.position.advanced(120, 0)
    print(c.letter.to_hull, x.id, round(bearing_and_distance(x.position, c.position)[1]), c.hailed)
    w.run(60)
    print("retained", c.letter is not None)
    for h in [w.players, x]:
        print(h.id, [(a.kind, a.text[:135]) for a in h.log if "letter" in a.text.lower()][-3:])


def command():
    from tempfile import TemporaryDirectory

    from freesail.agents import tools
    from freesail.agents.agent import VISITOR_DOMAIN
    from freesail.world import boats, reports
    from tests.test_boat_hull import hove_to_world
    from tests.test_door_follows import WEIGHTS, _desk

    with TemporaryDirectory() as tmp:
        w = hove_to_world()
        home = w.players
        post = "officer of the watch"
        desk = _desk(Path(tmp), w)
        desk.station(post, {"model_name": WEIGHTS, "door": "api"})
        officer = home.stations.holder(post)
        h = home.agents[post]
        print(boats.go_to_boat(w, officer)[1])
        b = h.world
        name = h.station.name
        print(
            boats.is_boat(b),
            boats.ship_of(w, b) is home,
            h.domain == VISITOR_DOMAIN,
            reports.in_command(b, name),
        )
        for order in ("easy all", "give way", "helm a-lee"):
            print(tools.judge(b, name, order))


def control():
    from freesail.agents import director as d
    from freesail.world.orders import held_stations_everywhere
    from tests.test_between_hulls import _brig_alongside

    w, _, x = _brig_alongside()
    print(w.followed, x.id, held_stations_everywhere(w))
    print(d.dry_run(w, "say as " + x.people.captain.name + ": Good morning."))
    print(d.dry_run(w, 'ship "X": order heave the lead'))


def place():
    from freesail.world import boats
    from tests.test_crews import hove_to_world

    w = hove_to_world()
    b, _ = boats.man_boat(w, w.players, "")
    print("actual boat", b.id, b.ship.name)
    for name, spot in [("Yann Reed", "in the boat"), ("John Green", "aboard the Amazon's launch")]:
        result = w.world_order(f'person: make "{name}", a seaman, {spot}', "t")
        print(result.text)
        print([(p.name, p.hull, p.where) for p in w.registry.persons() if p.name == name])


def work():
    from freesail.ui.server import Driver
    from tests.test_knowledge import world_at

    w = world_at()
    d = Driver(w)
    print(d.submit("reef the topsails").kind)
    first = None
    for delta in (1, 24):
        d.tick(delta)
        reading = w.readings.value("work_in_hand")
        if first is not None:
            print("same reading", reading == first)
        else:
            first = reading
        print(w.clock.tick, sorted(reading))
        print(d.snapshot()["evolutions_in_progress"][0])


if __name__ == "__main__":
    import argparse

    checks = {fn.__name__: fn for fn in (letter, control, place, work, command)}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("probe", nargs="?", choices=[*checks, "all"], default="all")
    selection = parser.parse_args().probe
    for name, fn in checks.items():
        if selection in ("all", name):
            print("----", name, flush=True)
            fn()
