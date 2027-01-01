# ruff: noqa
"""The one comparison left out of the tests (fault 563): a word said in the opened game before its first tick, saved after, replayed by the acts; the same word on debcf0115's and the trunk's kind of leaving; and the telling too."""
import sys,json,tempfile
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import test_session_kept as K, others
ROADS=("the checkpoint","BY_TRANSCRIPT","BY_ACTS")
for o in ("I have the deck","you may not tack ship","you may not work the ship","stand down the officer of the watch","tell the officer: do not tack ship on any account","tell the officer: shorten sail"):
  for wait in (0,1):
   for again in (True,False):
    w=K.Watch(Path(tempfile.mkdtemp())); world=K._opened(K._closed(w),"the checkpoint")
    if wait: world.run(1)
    world.submit(o)
    if again: K._again(world)
    world.run(60); p=w.tmp/"x.json"; K.replay.save_to_file(world,p); out=[]
    for r in ROADS:
        try:
            b=K._opened(p,r); same=b.log.digest()==world.log.digest(); hs=others.st(b.agents[K.OFFICER])==others.st(world.agents[K.OFFICER]) and b.agents[K.OFFICER].agent.held_over==world.agents[K.OFFICER].agent.held_over
            out.append("same" if same and hs else f"LOG {same} HELD {hs}")
            if not same:
                A=[e.text for e in world.log];B=[e.text for e in b.log]; i=next((i for i,(x,y) in enumerate(zip(A,B)) if x!=y),min(len(A),len(B))); d=(A[i:i+1],B[i:i+1])
        except Exception as x: out.append("RAISES "+str(x)[:80])
    print(f"{o!r:52} after {wait} s, seated again {again}:",out, flush=True)
    if any("False" in x for x in out): print("       first line that differs:",str(d)[:420])
