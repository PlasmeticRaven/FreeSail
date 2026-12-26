"""V41: the taken ship saved later on in the same build: her old captain's model silent, or answering, or he on parole. What the load says and marks."""
import sys, tempfile; sys.path[:0] = ["tests", "."]
from pathlib import Path
from freesail.agents.agent import CAPTAIN
from freesail.agents.fake import Fake, call, reply
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import prizes
from tests.test_between_hulls import _brig_alongside
from tests.test_ship_lost_in_the_replay import _held_by
B = reply("", call("stand_by", until="eight bells")); D = Path(tempfile.mkdtemp())
m = lambda g: (lambda c: (c.seated, c.stand_in, c.station_paused))(g.vessels.find("X").crew.captain)
for how in ("silent", "answers", "parole"):
    w, v, x = _brig_alongside(); h = _held_by(x, CAPTAIN, "her old captain")
    if how != "silent": h.model = Fake([B], loop=True)
    w.run(60); v.struck = True; prizes.possess(w, w.vessels.own, v, by="us"); w.run(60)
    man = next(p for p in w.registry.persons() if p.name == h.station.person)
    if how == "parole":
        for o in (f"let {man.name} out on parole", f"parole {man.name}", f"take {man.name}'s parole"): print("   >", o, "|", x.submit(o).text[:120])
        man.confined_to = ""
    for hr in (0, 1, 2):
        if hr: w.run(3600)
        replay.save_to_file(w, D / "a.json"); g, r = replay.load_report(D / "a.json", ship_factory)
        print(how, f"after {hr} h: in play", m(w), "opened", m(g), [s[:230] for s in r.words if "captain's station" in s], flush=True)
