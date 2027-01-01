# ruff: noqa
"""A SEATED director's order held for a last word: the order twice and the end of it; a save made in the wait; the model leaves by its own word in the wait; the owner runs the game on, or opens the save; each by both roads."""
import sys,json
from pathlib import Path
import pytest
sys.path.insert(0,str(Path.cwd()/"tests"))
from test_directors_last_word import *  # noqa
def roads(w,what,opened=False):
    data=json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try:
            c=replay.replay(data,ship_factory,road=road); a=c.agents[OFFICER].agent; d=[(x.text[:130],y.text[:130]) for x,y in zip(w.log,c.log) if x.text!=y.text][:1] or len(w.log)-len(c.log)
            print("    ",what,road,"digest the play's:",c.log.digest()==w.log.digest(),"| seats",director_seats(c)==director_seats(w),"| released",a.released,"(play",str(w.agents[OFFICER].agent.released)+")",d if c.log.digest()!=w.log.digest() else "", "| the director's log",[e.text for e in D.log_of(c).entries]==[e.text for e in D.log_of(w).entries])
        except Exception as e: print("    ",what,road,"RAISED",type(e).__name__,str(e)[:200])
OTHER_WORDS="unseat: officer, I said so already"
@pytest.mark.parametrize("second",[None,ORDER,OTHER_WORDS])
@pytest.mark.parametrize("then",["it has its word","it leaves itself","the owner runs on","the owner runs on, then its word","the owner ends the game"])
def test_it(tmp_path,second,then):
    u=Under(tmp_path); w=u.g.world; u.g.driver.tick(61); a=[call("world_order",text=x) for x in (ORDER,second) if x]
    d=seat_director(w,Fake([reply("",*a),Reply()],loop=False,when_done=Reply()))
    for _ in range(6):
        if u.desk._stand_downs or u.h.agent.released: break
        u.g.driver.tick(EVERY)
    print("\n==",second,"|",then,"| waiting",len(u.desk._stand_downs)); roads(w,"SAVED IN THE WAIT")
    u.b.wait=2.0
    if then=="it has its word": u.held(); u.b.serve("journal",{"note":NOTE}); u.held()
    elif then=="it leaves itself": u.b.serve("stand_down",{"note":"Going."}); u.b.serve("stand_down",{"note":"Going."})
    elif then.startswith("the owner runs on"):
        u.g.driver.tick(45)
        if "word" in then: u.held(); u.b.serve("journal",{"note":NOTE}); u.held()
    else: u.desk.ask_last_word(); print("     told:",u.held()[:70])
    for _ in range(3): u.desk.tend_stand_downs()
    u.g.driver.tick(120); print("     then: released",u.h.agent.released,repr(u.h.agent.released_reason)[:110],"| waiting",len(u.desk._stand_downs),"| inputs",[{k:v for k,v in e.items() if k!="by"} for e in w.inputs if "after_last_word" in e]); roads(w,"at the end")
