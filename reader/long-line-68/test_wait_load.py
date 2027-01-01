# ruff: noqa
"""A game saved while a SEATED director's order waits, loaded with the checkpoint beside it and without; the spent seat's own input replayed; the owner's pause and go in the wait."""
import sys,json,glob
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parent.parent/"long-line-61")]
from test_wait import *  # noqa
globals().pop("test_it",None)
def test_load(tmp_path):
    u=Under(tmp_path); w=u.g.world; u.g.driver.tick(61)
    seat_director(w,Fake([reply("",call("world_order",text=ORDER)),Reply()],loop=False,when_done=Reply()))
    for _ in range(6):
        if u.desk._stand_downs: break
        u.g.driver.tick(EVERY)
    s=u.g.driver.save("waiting"); p=Path(s.data["path"]); print("\n",[q.name for q in p.parent.iterdir()])
    for left in (True,False):
        if not left: [q.unlink() for q in p.parent.iterdir() if q!=p]
        c,r=replay.load_report(p,ship_factory); print("   the checkpoint",left,"| how",r.how,"| released",c.agents[OFFICER].agent.released,"| seats",director_seats(c)==director_seats(w),"| words:",str(r.words)[:400])
def test_spent(tmp_path):
    u=Under(tmp_path,budget="2 samples"); u.g.driver.tick(61); u.b.wait=0.0; u.b.serve("say",{"text":"A word."}); u.b.serve("stand_by",UNTIL); u.desk.tend_stand_downs(); u.b.wait=5.0; u.held(); u.b.serve("journal",{"note":NOTE}); u.held(); u.desk.tend_stand_downs(); print("\n== spent: released",u.h.agent.released,"inputs",[e for e in u.g.world.inputs if "seat_spent" in e]); u.g.driver.tick(200); roads(u.g.world,"spent")
def test_pause(tmp_path):
    for n,does in (("nothing",lambda d:None),("pauses",lambda d:d.hold()),("pauses and goes",lambda d:(d.hold(),d.go())),("goes",lambda d:d.go()),("goes and pauses",lambda d:(d.go(),d.hold())),("runs 5 s by hand",lambda d:d.tick(5))):
        for ran in (True,False):
            t=tmp_path/(n+str(ran)).replace(" ","_"); t.mkdir(); u=Under(t); d=u.g.driver; d.go() if ran else d.hold(); u.direct(); held=d.running; u.direct("unseat: officer, I said so already"); does(d); mid=d.running; u.b.wait=5.0; u.held(); u.held(); [u.desk.tend_stand_downs() for _ in range(3)]; print("\n  the clock ran" if ran else "\n  the clock was held","| in the wait",held,"| the owner",n,"->",mid,"| after it",d.running,"| released",u.h.agent.released,end=""); d.hold()
    print()
