"""V37: an officer who goes aboard another ship: from which ship and place its picture is taken, there and home; and the captain aloft or below."""
import sys
sys.path[:0] = ["tests", "."]
from freesail.agents import tools, Harness, SamplingPolicy, pictures as P
from freesail.agents.fake import Fake, call, reply
from freesail.agents.agent import officer
from freesail.ui.painter import ORBIT, Painter
from tests.test_between_hulls import _brig_alongside
from test_picture_gl import _Kept, _world
w, b, x = _brig_alongside(); kept = _Kept(); P.set_painter(w, Painter(canvas=kept, gl=True, orbit=ORBIT))
h = Harness(w, officer(SamplingPolicy.in_lockstep(600, "urgent"), world=w), Fake([reply("", call("stand_by", until="eight bells"))], loop=True))
h.model_name, h.door, h.save_fn = "a stand-in", "runner", lambda *_: None; h.start(); w.run(5)
def look(tag):
    n = len(kept.asked); g = tools.call(h.world, h.station.name, "ship_view", {}); q = kept.asked[-1] if len(kept.asked) > n else {}
    return tag, h.world is w or h.world is w.first_hull, q.get("hull"), (q.get("aim") or {}).get("stand"), (g["words"] if isinstance(g, dict) else g)[:110]
print(look("home")); e = w.submit(f"send the boat to the X with {w.stations.holder('officer of the watch').name}"); print(e.text[:150])
last = None
for _ in range(1500):
    w.run(1)
    if _ % 10: continue
    now = look("")
    if now[1:4] != last: print(w.clock.tick, now); last = now[1:4]
w = _world(12); kept = _Kept(); P.set_painter(w, Painter(canvas=kept, gl=True, orbit=ORBIT))
for k in ("", "all"):
    if k: w.scenario.knowledge = "all"
    for o in ("go aloft", "go below", "come on deck"):
        e = w.submit(o); g = tools.call(w, "captain", "ship_view", {}); print(k or "by place", o, "|", e.text[:60], "|", (g["words"] if isinstance(g, dict) else g)[:90])
