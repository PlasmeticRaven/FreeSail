# ruff: noqa
"""A save of an older hash (argv: its folder, its name, and the same save of this hash's) opened here: by each road, and run on. nospent: the third road."""
import os, sys
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.agents import director as D
from freesail.world import seats
p = f"{sys.argv[1]}/{sys.argv[2]}.json"
for r in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS):
    v = replay.load(p, ship_factory)[0] if r == "checkpoint" else replay.replay(replay.load_file(p), ship_factory, road=r)
    print(r, v.clock.tick, "held", list(v.director_seats)); v.run(4000 if sys.argv[2] == "window" else 70)
    print("   run on:", v.clock.tick, "held", list(v.director_seats), [(k, h.agent.released, h._kept_at, h.agent.released_reason[:70]) for hull in v.hulls.values() for k, h in hull.agents.items()], [e.text[:80] for e in D.log_of(v).entries if e.kind == "director.seat"][-1:])
