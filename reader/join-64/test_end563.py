# ruff: noqa
"""As acts563.py, the game closed by the harbour's own end (its save is written inside the stand-down)."""
import sys
from pathlib import Path
import pytest
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import test_session_kept as K, others
from test_claude_door import no_real_program  # noqa
def test_it(tmp_path,monkeypatch):
    p0=K._ended_at_the_harbour(tmp_path,monkeypatch); print()
    for o in ("I have the deck","you may not tack ship","stand down the officer of the watch","tell the officer: do not tack ship on any account","steer west"):
      for first in ("the checkpoint","BY_TRANSCRIPT","BY_ACTS"):
       for wait in (0,1):
        world=K._opened(p0,first)
        if wait: world.run(1)
        e=world.submit(o); h=K._again(world); world.run(60); p=tmp_path/"x.json"; K.replay.save_to_file(world,p); out=[]; d=""
        for r in ("the checkpoint","BY_TRANSCRIPT","BY_ACTS"):
            b=K._opened(p,r); same=b.log.digest()==world.log.digest(); hs=others.st(b.agents[K.OFFICER])==others.st(h); out.append("same" if same and hs else f"LOG {same} HELD {others.st(b.agents[K.OFFICER])} for {others.st(h)}")
            if not same:
                A=[e.text for e in world.log];B=[e.text for e in b.log]; i=next((i for i,(x,y) in enumerate(zip(A,B)) if x!=y),min(len(A),len(B))); d=(A[i:i+1],B[i:i+1])
        print(f"{o!r} opened by {first}, after {wait} s:",out); 
        if d: print("      ",str(d)[:400])
