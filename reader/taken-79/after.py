# ruff: noqa
"""Opened from retaken.py's save 'seated again': whose voice is the captain's station of a ship
retaken, once her first captain's model has it again. argv: its out dir, and `rising`."""
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
import rising  # noqa: F401
from freesail.agents import tools as T  # noqa: E402
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402

w, _ = replay.load(Path(sys.argv[1]) / "kept" / "seated again.json", ship_factory)
r = next(h for h in w.hulls.values() if getattr(h.ship, "name", "") == "Renard")
h = r.agents["captain"]
print("home", h._home and h._home[0], h._home and h._home[1].name, "| station's person", h.station.person)
for p in w.registry.persons():
    if p.name in ("Mr Pearce", "Mr Webster"):
        print("  ", p.name, "home", p.home, "in", p.hull, p.place if hasattr(p, "place") else "", p.confined_to)
for o in ("where am I", "go on deck", "steer S", "bear away a point"):
    print(o, "->", str(T.call(r, "captain", "submit_order", {"text": o}))[:300])
    w.run(60)
print([(e.tick, e.kind, e.actor, e.text[:150]) for e in r.log][-12:])
