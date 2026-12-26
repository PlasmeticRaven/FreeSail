"""V39: who has the prize, seat by seat, as a save is opened. `who.py SAVE...`"""
import sys; sys.path.insert(0, ".")
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.agents.harness import harnesses_of
from freesail.world.movement import own_post
for s in sys.argv[1:]:
    g, r = replay.load_report(Path(s), ship_factory); x = g.vessels.find("X").crew; c = x.captain
    print(Path(s).stem, (c.seated, c.stand_in), "holder", x.stations.holder("captain").name)
    for hull, h in harnesses_of(g): print("   ", h.model_name, "| person", h.station.person, "| post", own_post(h)[0], own_post(h)[1].name, "| world", h.world.id if hasattr(h.world, "id") else "root", "visiting", h.visiting, "released", h.agent.released, "deck", h.agent.deck)
    print([w[:170] for w in r.words if "captain's station" in w])
