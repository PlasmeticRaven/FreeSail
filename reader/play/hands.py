#!/usr/bin/env python3
"""Hands lent, sent home and taken off, by orders; every head counted every second on both decks. It plays, reads and prints."""
import os,sys,collections; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
import fight as F
from freesail.core import replay
def crew(h): return (getattr(h.ship,"extra",None) or {}).get("crew")
def heads(w):
    """every man somewhere: {identity: [where]} by object, ships' musters, boats' hands and loads."""
    at=collections.defaultdict(list)
    for h in w.hulls.values():
        c=crew(h); b=getattr(getattr(h,"dealings",None),"boat",None)
        if ":" in str(h.id): continue
        for x in getattr(c,"sailors",()): at[id(x)].append(str(h.id)+(" "+(x.post or "")))
        if b is not None:
            for x in b.hands: at[id(x)].append("boat of "+str(h.id))
            for ld in b.loads or ():
                for x in ld[0]: at[id(x)].append("told off "+str(h.id))
    return at
def count(w):
    at=heads(w); c=collections.Counter(v[0].split(" ")[0] if not v[0].startswith(("boat","told")) else v[0] for v in at.values()); two=[v for v in at.values() if len(v)>1]
    return dict(c), sum(c.values()), two
def lent(w): return {str(h.id):{k:len(v) for k,v in h.dealings.hands_of.items()} for h in w.hulls.values() if getattr(h,"dealings",None) is not None and h.dealings.hands_of}
def named(w): return collections.Counter((p.home,str(p.hull or p.where),bool(getattr(p,"dead",0))) for p in w.registry.persons())
class Watch:
    def __init__(s,w): s.w=w; s.n=count(w)[1]; s.bad=0
    def run(s,secs,step=5,say=True):
        for _ in range(0,secs,step):
            s.w.run(step); c,n,two=count(s.w)
            if (n!=s.n or two) and s.bad<6: s.bad+=1; print("   !! tick",s.w.clock.tick,"heads",n,"for",s.n,"twice",len(two),two[:2],c)
            if n!=s.n: s.n=n
    def say(s,t=""): print("   ",t,"tick",s.w.clock.tick,count(s.w)[0],"all",count(s.w)[1],"| lent",lent(s.w))
def o(w,t,world=False):
    e=w.world_order(t) if world else w.submit(t); print("  >",t,"->",e.text[:330]); return e
def log(w,since,who=None):
    for h in w.hulls.values():
        if ":" in str(h.id): continue
        for e in h.log:
            if e.tick>=since and (e.kind.startswith(("company","boat","person")) or "hands" in e.text.lower() and e.kind.startswith("world")): print(f"      {e.tick} [{h.ship.name}] {e.text[:210]}")
