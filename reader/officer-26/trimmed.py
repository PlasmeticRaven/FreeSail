# ruff: noqa
"""An older save's checkpoint with lines gone from its log, heard again: what stands, and what is said."""
import sys, copy
from freesail.core import replay
from freesail.world import reports
from officer_scenes import O
d1,d2=sys.argv[1:]
told=lambda e:e.kind=="agent.told"; acc=lambda e:e.kind in("order.accepted","order.rejected"); sat=lambda e:e.kind=="agent.stationed"
for d,n in ((d1,"plain"),(d1,"so2"),(d1,"m2a"),(d2,"down_after"),(d2,"back_over"),(d2,"thrice")):
    for cut,f in (("whole",None),("no told",told),("no accepted",acc),("no stationed",sat),("all gone",lambda e:True),("first half gone","half")):
        _,w=replay.read_checkpoint(f"{d}/{n}.checkpoint"); a=w.agents[O].agent; log=w.first_hull.log; ev=list(log)
        keep=ev if f is None else ev[len(ev)//2:] if f=="half" else [e for e in ev if not f(e)]
        class L(list):
            def __getattr__(s,k): return getattr(log,k)
        w.first_hull.__dict__["log"]=L(keep)
        was=(list(a.told),[g.said() for g in a.grants])
        said=reports.heard_at_load(w)
        print(f"{n:11}{cut:16} had {was} -> {a.leaves_said()} | {[x.split('has lapsed: ')[1].split('. The save')[0] for x in said]}")
