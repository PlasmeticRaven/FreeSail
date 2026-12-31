# ruff: noqa
"""A paused station at the exit, in this process. python pause.py (cwd a tree)"""
import sys,tempfile,threading,time
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
from test_kept_seat import Seated
from freesail.ui import server as S
for how in ("paused before it calls","paused as its call is held"):
    print("==",how); s=Seated(Path(tempfile.mkdtemp())); s.b.wait=6.0; got=[]
    def call(n="stand_by",a={"until":"eight bells"}):
        t0=time.time(); r=s.b.serve(n,a); got.append((round(time.time()-t0,1),n,r[:260].replace("\n"," ")))
    if how.startswith("paused before"): s.h.pause("it was silent"); call(); call()
    else: th=threading.Thread(target=call); th.start(); time.sleep(.5); s.h.pause("it was silent"); th.join(10); call()
    th=threading.Thread(target=call); th.start(); time.sleep(.4); print("  a call of its held as the owner ends:",th.is_alive()); t0=time.time(); print("  asked:",s.desk.ask_last_word() if False else None); S.last_words(s.g.driver); print(f"  last_words took {time.time()-t0:.1f} s"); th.join(12); call("journal",{"note":"mine"})
    print(*["    "+str(g) for g in got],sep="\n"); print("  released",s.h.agent.released,"| saves",len(s.seat.saves))
