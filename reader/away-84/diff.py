# ruff: noqa
"""A save of away.py's by each road: the lines that differ, the acts about there. argv: save"""
import json, os, sys
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.agents.harness import all_agents
p = Path(sys.argv[1]); a = replay.load(p, ship_factory)[0]
def logs(w): return {k: [(e.tick, e.kind, e.text[:230]) for e in h.log] for k, h in w.hulls.items()}
for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
    b = replay.replay(replay.load_file(p), ship_factory, road=road); la, lb = logs(a), logs(b)
    for k in la:
        print(road, k, la[k] == lb.get(k), "only in play", [x for x in la[k] if x not in lb.get(k, [])][:4], "only in replay", [x for x in lb.get(k, []) if x not in la[k]][:4], "| first parting", next((i for i, (x, y) in enumerate(zip(la[k], lb.get(k, []))) if x != y), None) and [(la[k][i:i+3], lb[k][i:i+3]) for i in [next(i for i, (x, y) in enumerate(zip(la[k], lb[k])) if x != y)]])
