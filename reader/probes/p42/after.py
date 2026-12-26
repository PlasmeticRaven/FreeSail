"""V41: the ship retaken, her captain's model answering: he gives an order, and so is she marked his; or she is saved before he does."""
import sys, tempfile; sys.path[:0] = ["tests", "."]
from pathlib import Path
from freesail.agents import tools as T
from freesail.agents.agent import CAPTAIN
from freesail.agents.fake import Fake, call, reply
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import prizes
from tests.test_between_hulls import _brig_alongside
from tests.test_ship_lost_in_the_replay import _held_by
B = reply("", call("stand_by", until="eight bells"))
w, v, x = _brig_alongside(); h = _held_by(x, CAPTAIN, "her old captain"); h.model = Fake([B], loop=True)
m = lambda g: (lambda c: (c.seated, c.stand_in, c.station_paused))(g.vessels.find("X").crew.captain)
w.run(60); v.struck = True; prizes.possess(w, w.vessels.own, v, by="us"); w.run(600); prizes.retake(w, v, by="her own people", how="risen on the prize crew"); w.run(60)
print("retaken", m(w)); f = Path(tempfile.mkdtemp()) / "a.json"; replay.save_to_file(w, f); g, r = replay.load_report(f, ship_factory); print("opened", m(g), [s[:230] for s in r.words if "captain's station" in s])
n = len(x.log); w.run(3600); print("what her rules' captain did in the hour:", [(e.actor, e.text[:90]) for e in list(x.log)[n:] if "rule" in e.actor][:8])
print(str(T.call(x, CAPTAIN, "submit_order", {"text": "heave the log"}))[:120]); w.run(2); print("after his first order", m(w))
