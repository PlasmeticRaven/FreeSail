import sys, json
from pathlib import Path
from freesail.agents import Fake, Harness, Reply, SamplingPolicy
from freesail.agents.agent import CAPTAIN, captain as cs
from freesail.agents.harness import harnesses_of
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import movement
from tests.test_prizes import _struck_brig, _frigate
from tests.test_ship_lost_in_the_replay import _held_by

W = "officer of the watch"


def m(x):
    c = x.captain
    return (c.seated, c.stand_in, c.station_paused, c.active, c.commands)


def openit(w, p, label):
    x = w.vessels.find("X").crew
    before = m(x)
    replay.save_to_file(w, p)
    print(
        "==",
        label,
        "saved marks",
        before,
        "holder",
        getattr(x.stations.holder(CAPTAIN), "name", None),
        flush=True,
    )
    if "saveonly" in sys.argv:
        return
    g, r = replay.load_report(p, ship_factory)
    y = g.vessels.find("X").crew
    print(
        "  opened",
        r.how,
        m(y),
        "SAME" if m(y) == before else "MOVED",
        "logsame",
        y.log.digest() == x.log.digest(),
    )
    for l in r.words:
        print("   :", l)
    return g


def seats(w):
    print(
        "  seats",
        [
            (
                getattr(u, "name", u),
                h.station.name,
                h.station.person,
                h.visiting,
                h.agent.released,
                h.agent.deck,
            )
            for u, h in harnesses_of(w)
        ],
    )


def taken(master_model=False, old_model=True):
    # the ordinary road: seated captain, strikes, possession by the order
    w = _frigate()
    w.submit("set plain sail")
    w.submit("heave to")
    w.world_order('ship: a merchant brig "X" of France at 49 30 N 5 29 W, bound for Brest')
    w.world_order('ship "X": intent bound for Brest')
    w.run(61)
    w.world_order('ship "X": order heave to for a watch')
    w.run(60)
    x = w.vessels.find("X").crew
    h = None
    if old_model:
        h = Harness(
            x, cs(SamplingPolicy.in_lockstep(300, "urgent"), world=x), Fake([Reply()], loop=True)
        )
        h.save_fn = lambda *_: None
        h.start()
        w.run(60)
    x.submit("strike the colours")
    w.run(65)
    w.world_order(f"person: Mr Ward comes aboard as {W}")
    if master_model:
        _held_by(w, W, "our officer")
    e = w.submit("take possession of her")
    print("possess:", e.kind)
    return w, x, h
