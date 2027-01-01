# ruff: noqa
"""a159aa3c2: the owner's clock over the desk's holds (my twelve ways, with a second hold before the owner's word and after it); faults in the wait, by the driver's own round; every other thing that might stop the clock."""
import sys
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path.cwd()/"tests"))
from test_directors_last_word import *  # noqa
from freesail.ui.server import Driver
OTHER="unseat: officer, I said so already"
WAYS={"nothing":lambda d:None,"pauses":lambda d:d.hold(),"pauses and goes":lambda d:(d.hold(),d.go()),"goes":lambda d:d.go(),"goes and pauses":lambda d:(d.go(),d.hold()),"runs 5 s by hand":lambda d:d.tick(5)}
def word(u): u.b.wait=5.0; u.held(); u.held(); [u.desk.tend_stand_downs() for _ in range(3)]
def test_owner(tmp_path):
    bad=[]; k=0
    for n,does in WAYS.items():
        for ran in (True,False):
            for when in ("one hold","after the second hold","before the second hold","between a second and a third"):
                k+=1; t=tmp_path/str(k); t.mkdir(); u=Under(t); d=u.g.driver; d.go() if ran else d.hold(); u.direct()
                if when.startswith(("after","between")): u.direct(OTHER)
                does(d); left=d.running if n!="nothing" else ran
                if when.startswith(("before","between")): u.direct(OTHER if when.startswith("before") else "unseat: officer, for the third time")
                word(u); ok=d.running==left and u.h.agent.released and not u.desk._stand_downs and d.fault is None
                if not ok: bad.append((n,ran,when,"left",left,"after",d.running))
                d.hold()
    print("\n  tried",k,"| not as the owner last left it:",bad)
class Broken(RuntimeError): pass
def boom(*a,**k): raise Broken("made by the test")
def strike(u,how,mp):
    d=u.g.driver; w=u.g.world
    if how=="between ticks, in the driver's round": mp.setattr(d,"_tend",boom); d._round(0.0,0.1); d._round(0.0,0.1); mp.undo()
    elif how=="in a tick, run by hand": mp.setattr(w.ship,"step",boom); d.tick(2); mp.undo()
    elif how=="in a tick, the owner's go": mp.setattr(w.ship,"step",boom); d.go(); [d._round(3.0,0.1) for _ in range(3)]; mp.undo()
def test_fault(tmp_path,monkeypatch):
    k=0
    for how in ("between ticks, in the driver's round","in a tick, run by hand","in a tick, the owner's go"):
        for when in ("one hold","two holds","before the second hold","before the first hold"):
            k+=1; t=tmp_path/str(k); t.mkdir(); u=Under(t); d=u.g.driver; d.go(); m=pytest.MonkeyPatch()
            if when=="before the first hold": strike(u,how,m)
            try: r=u.direct()
            except Exception as e: r=type(e).__name__+str(e)[:60]
            if when=="two holds": u.direct(OTHER)
            if when!="before the first hold": strike(u,how,m)
            f=d.fault; words=d.fault_words
            if when=="before the second hold":
                with u.desk.lock: u.desk._hold_for(u.g.world,[SimpleNamespace(released=True,last_word="done",kept_until=None,director_seat="")])
            waited=len(u.desk._stand_downs)
            try: word(u); e=""
            except Exception as x: e=type(x).__name__+" "+str(x)[:80]
            print("\n ",how,"|",when,"| fault met",f is not None,"| after: running",d.running,"| waiting then",waited,"| the same fault held",d.fault is f and f is not None,"said still",bool(d.fault_words) and d.fault_words==words,"waiting",len(u.desk._stand_downs),"released",u.h.agent.released,e,"| the world part-way",d._stopped(),"tick",d.world.clock.tick,end="")
            if "between" in how: d.go(); print(" | the owner's go: runs",d.running,"fault let go",d.fault is None,end="")
            else: d.go(); print(" | the owner's go: runs",d.running,end="")
            d.hold()
    print()
def test_other_things(tmp_path):
    things={"a save":lambda u:u.g.driver.save("x"),"the speed":lambda u:u.g.driver.set_compression(10),"a download":lambda u:u.g.driver.downloaded(),"an order of the captain's":lambda u:u.g.driver.submit("steer west"),"a word to the officer":lambda u:u.g.driver.submit("tell the officer Carry on"),"the officer calls the captain":lambda u:u.b.serve("submit_order",{"text":"call the captain"}),"the officer paused and resumed":lambda u:(u.g.driver.submit("pause the officer of the watch"),u.g.driver.submit("resume the officer of the watch")),"a snapshot":lambda u:u.g.driver.emit_snapshot(),"rounds of the clock":lambda u:[u.g.driver._round(0.0,0.1) for _ in range(20)],"the page read":lambda u:u.g.http.get("/api/state")}
    for n,does in things.items():
        t=tmp_path/n.replace(" ","_").replace("'",""); t.mkdir(); u=Under(t); d=u.g.driver; d.go(); u.direct(); s=d.clock_said; does(u); c=d.clock_said-s; word(u); print("\n ",n,"| counted as setting the clock",c,"| fault",d.fault,"| runs after",d.running,end=""); d.hold()
    print()
def test_replaced(tmp_path):
    u=Under(tmp_path); d=u.g.driver; d.go(); u.direct(); u.direct(OTHER); from test_mcp_server import frigate_world; d.replace_world(frigate_world(seed=11)); d.go(); u.desk.tend_stand_downs(); print("\n  replaced and set going: waiting",len(u.desk._stand_downs),"runs",d.running)
    o=SimpleNamespace(released=False,last_word="asked",kept_until=None,director_seat="")
    with u.desk.lock: u.desk._hold_for(d.world,[o])
    print("  a hold of the new game: runs",d.running); o.last_word="done"; u.desk.tend_stand_downs(); print("  ended: runs",d.running); d.hold()
