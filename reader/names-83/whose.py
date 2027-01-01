# ruff: noqa
"""Whose names a ship of each type and nation has, as she is put on the sea."""
import os, sys
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from tests.test_knowledge import world_at
for what in ("merchant brig", "corvette", "lugger", "topsail schooner"):
    for nation in ("France", "Britain", "Spain", "the United States", "Holland", "Portugal"):
        w = world_at({"lat_deg": 49.5, "lon_deg": -5.5}); w.submit("heave to")
        e = w.world_order(f'ship: a {what} "Nancy" of {nation} at 49 30.3 N 5 30 W, bound for Falmouth', "t"); w.world_order('ship "Nancy": intent bound for Falmouth', "t"); w.run(61)
        v = w.vessels.find("Nancy"); c = v.crew
        print(what, "|", nation, "->", v.nation, "| list", c and c.ship.extra["crew"] and getattr(w.nations, "names_list", lambda n: "-")(v.nation), "|", [p.name for p in c.people.people][:4] if c else None, flush=True)
