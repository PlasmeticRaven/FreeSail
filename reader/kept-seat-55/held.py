# ruff: noqa
"""The game closed with an officer at the watch (the deck, the general authority, leave to tack), opened again; the captain does this or that while the station is empty; the same model is seated. python held.py [scene ...] (cwd a tree)"""
import sys,tempfile,re
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import test_session_kept as K
from freesail.agents import harness as H
def last(w,n): return [(e.kind,e.text[:230]) for e in list(w.log)[n:]]
SC={"nothing":[],"the captain takes the deck":["I have the deck"],"he takes it and cons her":["I have the deck","steer west"],"he cons her, no word of the deck":["steer west","tack ship"],
"takes back the general authority":["you may not work the ship"],"takes back the leave to tack":["you may not tack ship"],"takes both back, and the deck":["you may not work the ship","you may not tack ship","I have the deck"],
"forbids by a telling":["tell the officer: do not tack ship on any account"],"stands the empty station down":["stand down the officer of the watch"],"six hours on":[21600]}
def scene(n,road="the checkpoint"):
    w=K.Watch(Path(tempfile.mkdtemp())); was=w.held(); world=K._opened(K._closed(w),road); print("==",n,"| he held",was)
    for o in SC[n]:
        if isinstance(o,int): world.run(o); continue
        e=world.submit(o); print("    captain:",o,"->",e.kind,e.text[:210])
    k=len(world.log); h=K._again(world); print("    SEATED AGAIN he holds",w.held(h)); print("    line:",[t for c,t in [(e.kind,e.text) for e in list(world.log)[k:]] if "again" in t][-1][-250:]); return w,world,h
if __name__=="__main__":
    for n in sys.argv[1:] or SC:
        try: scene(n)
        except Exception as e: print("   RAISES",repr(e)[:300])
