# ruff: noqa
"""A save of another tree's (argv: path) opened here by each road: her seats, holder, the director's log."""
import os, sys
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.agents import director as D
from freesail.agents.harness import all_agents
from freesail.world import seats
from freesail.world.orders import director_seats
for p in sys.argv[1:]:
    data = replay.load_file(p)
    for road in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS):
        v = replay.load(p, ship_factory)[0] if road == "checkpoint" else replay.replay(replay.load_file(p), ship_factory, road=road)
        d0 = v.log.digest(); t = v.clock.tick
        before = {k: (s.get("hull"), seats.used_words(v, k, s)) for k, s in director_seats(v).items()}
        v.run(180)
        print(os.path.basename(p), road, d0[:10], t, before, "| three minutes on", list(director_seats(v)), [(n, h.agent.state, h.agent.released_reason[:60]) for n, h, _ in all_agents(v)], "| told", [x.text[:130] for x in D.log_of(v).entries if x.kind == "director.seat"][-2:], flush=True)
