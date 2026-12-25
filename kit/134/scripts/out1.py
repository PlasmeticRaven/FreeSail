import sys, os; sys.path[:0]=[os.getcwd()]
sys.argv=["x","now","none","270"]
src=open("/scratch/chan.py").read().split("n0=len(w.log)")[0].replace('out = way.endswith("out")','out = True').replace('else: w.captain.set_intent("bound for Brest" if mode else "")','else: w.captain.set_intent("bound for Brest")')
exec(src)
from freesail.world.captains import Perception
for k in range(4):
    w.run(600); p=Perception.read(w); print(w.clock.tick,w.captain.state,p.in_port,p.anchor_down,p.boat_away,p.tide_is("ebb"),p.daylight,w.captain.intent, w.captain._ready_for_sea(p))
for e in w.log[-25:]: print(e.tick,e.kind,e.text[:160])
