"""V39: a prize taken by us, her old captain (a model's seat) confined in her cabin. Saved a minute after, by this very build;
opened; played on beside the game that was never saved: who commands her, and where she goes. `same.py HOURS`"""
import sys, tempfile; sys.path[:0] = ["tests", "."]
from pathlib import Path
from freesail.agents.agent import CAPTAIN
from freesail.agents.fake import Fake
from freesail.agents.harness import harnesses_of
from freesail.agents.fake import call, reply
BELLS = reply("", call("stand_by", until="eight bells"))
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import prizes
from freesail.world.geo import bearing_and_distance
from tests.test_between_hulls import _brig_alongside
from tests.test_ship_lost_in_the_replay import _held_by
w, v, x = _brig_alongside(); h = _held_by(x, CAPTAIN, "her old captain"); h.model = Fake([BELLS], loop=True); w.run(60); v.struck = True
prizes.possess(w, w.vessels.own, v, by="us"); w.run(60)
_ = None
m = lambda g: (lambda c: (c.seated, c.stand_in))(g.vessels.find("X").crew.captain)
man = next(p for p in w.registry.persons() if p.name == h.station.person); print("her old captain:", man.name, man.hull, man.where, "confined to", man.confined_to, "| in command by the game:", x.stations.holder(CAPTAIN).name)
D = Path(tempfile.mkdtemp()); replay.save_to_file(w, D / "a.json"); g, r = replay.load_report(D / "a.json", ship_factory)
for _hull, k in harnesses_of(g): k.model = Fake([BELLS], loop=True)
print("in play", m(w), "| opened by", r.how, m(g)); [print("   SAYS:", s[:260]) for s in r.words]
for hr in range(int(sys.argv[1])):
    w.run(3600); g.run(3600); a, b = w.vessels.find("X"), g.vessels.find("X")
    print(f"h{hr+1} never saved: {a.position} {a.speed_kn:.1f} kn {a.crew.captain.state!r} {m(w)} log {len(a.crew.log)} | opened: {b.position} {b.speed_kn:.1f} kn {b.crew.captain.state!r} {m(g)} log {len(b.crew.log)} | apart {bearing_and_distance(a.position, b.position)[1]/1852:.2f} nm, log same {a.crew.log.digest()==b.crew.log.digest()}", flush=True)
n = {e.text for e in w.vessels.find('X').crew.log}; k = {e.text for e in g.vessels.find('X').crew.log}
print("only in the played:", [t[:110] for t in n - k][:6]); print("only in the opened:", [t[:110] for t in k - n][:6])
