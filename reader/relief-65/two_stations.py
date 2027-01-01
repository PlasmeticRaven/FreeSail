# ruff: noqa
"""The officer's station and the captain's held by ONE model; one of them leaves; an earlier save, and the save of an ending, opened after in the same program; each station asked for: who has the deck, who is released."""
from relief import *
import shutil
def both(v): return {k:(("let go" if h.agent.released else "held"),"deck" if h.agent.has_deck else "-","over" if h.agent.held_over else "-",h.agent.seatings) for k,h in v.agents.items()}
for who in ("officer","captain"):
  for how in ("stand_down","opt_out","for good"):
    t,s,w=seated(); c=sit(s.g,"captain"); print("==",who,how,"| before:",both(w)); p1=save(t,w,"early.json"); s.g.driver.tick(20)
    b,at=(s.b,OFF) if who=="officer" else (c,"captain"); leave(b,w.agents[at],how); print("    left, the living game:",both(w)); f=shutil.copy(end(s,t),t/"saves"/"ending.json")
    for nm,p in (("the early save",p1),("the ending's save",Path(f))):
        for first in (("officer","captain"),("captain","officer")):
            v=start(s,p); n=len(v.log); ph={}
            for a in first: q=br(s.g,a); KS.read_whole(q,q.serve("state",{})); ph[a]=q.phase
            z=Path(tempfile.mkdtemp())/"q.json"; replay.save_to_file(v,z); print("   ",nm,"asked",ph,both(v),"| roads",same(z,v)); [print("       ",l[:200]) for l in told(v,n) if "opted_out" in l or "stopped" in l]
