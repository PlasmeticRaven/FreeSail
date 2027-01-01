"""A game saved with a course held, by each of the new reasons, opened by the checkpoint and by its
acts: the same held course, and the same ship twenty minutes on."""
import json
import math
import tempfile
from pathlib import Path

from play import scene

from freesail.api.session import ship_factory
from freesail.core import replay

G = {
    "till round": ("starboard", [("steer SE by S", 45), ("steer W by N", 30)]),
    "till boxed off": ("road", [("steer SE by S", 20), ("box her off", 5), ("steer W by N", 20)]),
    "behind a wear by name": ("starboard", [("reef the topsails", 2), ("wear ship", 5),
                                            ("steer W by N", 10)]),
}


def state(w):
    d = w.ship.dyn
    return (w.clock.tick, round(math.degrees(d.heading), 3), round(d.u, 4), d.helm_mode.value,
            json.dumps(w.ship.extra.get("course_pending"), default=str))


for name, (where, orders) in G.items():
    w = scene(where, aweigh=240 if where == "road" else 0)
    for o, gap in orders:
        w.submit(o)
        w.run(gap)
    p = Path(tempfile.mkdtemp()) / "g.json"
    replay.save_to_file(w, p)
    now = state(w)
    w.run(1200)
    for how in ("checkpoint", replay.BY_ACTS):
        if how == "checkpoint":
            v = replay.load(p, ship_factory)[0]
        else:
            v = replay.replay(replay.load_file(p), ship_factory, road=how)
        a = state(v) == now
        v.run(1200)
        print(name, "|", how, "|", now[-1], "| opens the same:", a,
              "| 20 min on the same:", state(v) == state(w), flush=True)
