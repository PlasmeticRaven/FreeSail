# ruff: noqa
"""The officer under a director's seat, with the deck and a leave; the director's order held for his last word; he leaves by each way, or the game is ended in the wait; the save before, the save in the wait and the save after opened in the same program, his model asking again."""
import sys; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from test_join import *  # noqa
for n in ("test_save","test_again"): globals().pop(n)
import shutil
WAYS={"stand_down":("stand_down",{"note":"All well."}),"opt_out":("opt_out",{"reason":"Enough."}),"for good":("opt_out",{"reason":"Enough.","final":True})}
def a(w): x=w.agents[OFFICER].agent; return dict(rel=x.released,deck=x.has_deck,leaves=x.leaves_said(),over=bool(x.held_over),why=x.released_reason[:70])
@pytest.mark.parametrize("how",[*WAYS,"his note","the game ended"])
def test_it(tmp_path,how):
    u=Under(tmp_path); w=u.g.world; w.submit("you have the deck"); w.submit("you may tack ship"); u.g.driver.tick(61); S=tmp_path/"saves"; S.mkdir(exist_ok=True)
    before=S/"before.json"; replay.save_to_file(w,before); held(u,ORDER); wait=S/"wait.json"; replay.save_to_file(w,wait); u.b.wait=2.0; print("\n==",how,"| waiting",len(u.desk._stand_downs),a(w)); print("   told:",u.held()[:80])
    if how in WAYS:
        for _ in range(2): r=u.b.serve(*WAYS[how])
    elif how=="his note": u.b.serve("journal",{"note":NOTE}); r=u.held()
    else: r=u.g.http.post("/api/harbour/end",json={"lose_unsaved":True}); r=str(r.status_code)+" "+(u.held()[:150] if r.status_code==200 else r.text[:200])
    print("   answered:",r[:170].replace("\n"," "))
    for _ in range(3): u.desk.tend_stand_downs()
    print("   then:",a(w),"| waiting",len(u.desk._stand_downs),inputs(w)[-1:],"| seat",list(director_seats(w)),"| remembered",len(u.desk._said_to_leave)); roads(w,"after")
    after=S/"after.json"; replay.save_to_file(w,after)
    for nm,p in (("after",after),("in the wait",wait),("before",before)):
        r=u.g.http.post("/api/harbour/start",json={"load":str(p),"lose_unsaved":True})
        if r.status_code!=200: print("   start",r.status_code,r.text[:200]); continue
        v=u.g.driver.world; print("   opened",nm,a(v),"| seat",list(director_seats(v)),"| told",told(v))
        b=u.bridge(); b.serve("state",{}); print("     his model asks:",b.phase,a(v),"| seat",list(director_seats(v)),"| told",told(v),[e.text[:150] for e in v.log if OFFICER in e.text][-1:]); roads(v,"     ")
