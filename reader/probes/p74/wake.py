"""V73: the wake a model's picture gives her after a turn, from rest, and at anchor. From a tree's root."""
import sys; sys.path[:0]=["."]; sys.path.insert(0,"/tmp/claude-0/s/189813301343/scratchpad/p71")
import gs,math
from pathlib import Path
gs.OUT=Path("/tmp/claude-0/s/189813301343/scratchpad/p74/o")
w=gs.world(wind=16)
def st(t): s=w.ship; print(t,"| heading %.0f speed %.1f kn"%(math.degrees(s.heading)%360,s.speed_through_water*1.94384 if hasattr(s,'speed_through_water') else -1),flush=True)
from freesail.api import queries
def now(t):
    q=queries.snapshot(w)["ship"]; print(t,"| heading %.0f way %.1f kn, leeway %.1f deg"%(math.degrees(q["heading"])%360,q["speed_through_water"]*1.94384,math.degrees(q.get("leeway") or 0)),flush=True)
now("start")
gs.shot(w,"rest-orb",150,orbit=True)
gs.say(w,"set plain sail"); w.run(60); now("60 s after"); gs.shot(w,"begin-orb",150,orbit=True)
w.run(900); now("steady"); gs.shot(w,"steady-orb",150,orbit=True); gs.shot(w,"steady-aft",180)
gs.say(w,"wear ship")
for i in range(6):
    w.run(60); now("wearing %d"%(i+1)); gs.shot(w,"wear%d-orb"%(i+1),150,orbit=True); gs.shot(w,"wear%d-aft"%(i+1),180)
