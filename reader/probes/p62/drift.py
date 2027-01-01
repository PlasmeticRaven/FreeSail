"""V59: a course corrected by a point every so many seconds while the wear for it is not begun: is she ever worn? From a tree's root."""
import sys; sys.path[:0]=[__file__.rsplit("/",1)[0],__file__.rsplit("/",1)[0]+"/../p56"]; sys.argv=[sys.argv[0],"none"]
from cap import *
P=["SE by S","SSE","S by E"]
for ship in ("frigate-36","merchant-brig","merchant-xebec"):
    for gap in (20,40,60,90):
        w=sea(ship=f"data/ships/{ship}.yaml"); w.run(600); t0=w.clock.tick
        for k in range(15*60//gap): w.submit("steer "+P[k%3]); w.run(gap)
        ev=[(e.tick-t0) for e in w.log if e.kind=="ship.wore" and e.tick>t0]; b=sum(e.kind=="work.belayed" for e in w.log); s=state(w)
        print(ship,f"a point every {gap}s for 15 min: worn at {ev}; belayed {b} times; head {s['head']} steering {s['target']} {s['tack']} queue {s['queue']}",flush=True)
