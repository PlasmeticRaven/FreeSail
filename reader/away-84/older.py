# ruff: noqa
"""Saves of the trunk's, with seats on hulls not followed, opened here: logs, and the director's log. argv: saves"""
import json, os, sys
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import director as D
from freesail.agents.harness import all_agents
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.orders import director_seats
for p in map(Path, sys.argv[1:]):
    a = replay.load(p, ship_factory)[0]; d = json.loads(p.read_text()); o = {"name": "m8a", "rules": "0" * 16}; d["build"], d["builds"] = o, [o]; q = p.with_suffix(".other.json"); q.write_text(json.dumps(d))
    L = lambda w: ({k: [(e.tick, e.kind, e.text) for e in h.log] for k, h in w.hulls.items()}, [x.text for x in D.log_of(w).entries if x.kind == "director.seat"])
    la = L(a); print("##", p.parent.name, p.name, "checkpoint: seats", list(director_seats(a)))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS, "another build's"):
        if road.startswith("another"): b, r = replay.load_report(q, ship_factory); said = [x[:90] for x in r.words if "parted" in x]
        else: b, said = replay.replay(replay.load_file(p), ship_factory, road=road), ""
        lb = L(b); print("    ", road, "logs", la[0] == lb[0], "director's", la[1] == lb[1], [x for x in lb[1] if x not in la[1]], [x for x in la[1] if x not in lb[1]], "seats", list(director_seats(b)), said, [(n, h.agent.state) for n, h, _ in all_agents(b)], flush=True)
