"""V52: course A, then course B a minute after, behind the anchor; twenty minutes. Is the last course ordered the one she has? `sweep.py WIND...` from a tree's root."""
import sys; sys.path[:0]=[__file__.rsplit("/",1)[0]]
import io, contextlib
from kin import *
C={"NE by E":56.25,"E":90,"SE by S":146.25,"S":180,"SW":225,"W":270,"NW":315}
for wind in map(float,sys.argv[1:]):
    lost=ground=n=0
    for a in (None,*C):
        for b in C:
            if a in("E","S","W") : continue
            with contextlib.redirect_stdout(io.StringIO()):
                w=scene(wind=wind,heading=wind); K0=[x for x in (a,b) if x]
                for c in K0: w.submit("steer "+c); w.run(60)
                w.run(20*60)
            s=state(w); off=abs((s["target"]-C[b]+180)%360-180); near=abs((C[b]-wind+180)%360-180)<67.5; g=len(events(w,"ship.aground")); ok=(s["helm"]=="HEADING" and off<2) or near or s["helm"]!="HEADING" and bool(g)
            n+=1; lost+=not ok; ground+=bool(g); nw=[e.text for e in w.log if "not wanted" in e.text]
            if not ok or nw: print(f"wind {wind:.0f} {a} then {b}: {s['helm']} {s['target']} {s['tack']}{' AGROUND' if g else ''}{'' if ok else '  LAST COURSE NOT HERS'} {nw}",flush=True)
    print(f"== wind {wind:.0f}: {n} games, the last course not hers {lost}, aground {ground}",flush=True)
