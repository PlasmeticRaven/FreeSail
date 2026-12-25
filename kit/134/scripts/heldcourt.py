"""A prize let go whose captain's station is held by a model that is paused, so that another stands in (carried
fault 381's early return): does her court sit, is her captor paid, is she struck off? ARM free | paused | asleep-free | asleep-paused. Run in a tree."""
import sys, os, pathlib, tempfile; sys.path[:0]=[".","tests"]
import tests.test_prize_home as T
from freesail import units
arm=sys.argv[1]
class F:
    def mktemp(self,n): return pathlib.Path(tempfile.mkdtemp())
f=T.off_falmouth; f=getattr(f,"__wrapped__",None) or getattr(f,"_fixture_function",None) or f._get_wrapped_function()
path=f(F())
w,prize,sq=T._let_go(path); v=prize.vessel
h=None
if 'awake' in arm: w.scenario.crewed={'range_nm': 200.0}
if "paused" in arm:
    h=T._a_model_at_her_captains_station(prize); w.run(5); h.pause("a test"); w.run(60)
    print("held:",prize.captain.seated,"stand_in",prize.captain.stand_in,"state",prize.captain.state,"intent",prize.captain.intent_words)
def show(tag):
    i=prize.captain.intent; b=getattr(v.brain,"intent",None)
    print(tag,w.clock.tick,"awake",prize.awake,"state",prize.captain.state,"anchor",prize.at_anchor,"stand_in",prize.captain.stand_in,"captain done",getattr(i,"done",None),"brain done",getattr(b,"done",None),"over",getattr(b,"over",None),"vessel done",v.done,"in world",v in w.vessels.vessels,"court_due",v.prize.get("court_due"),"court",(v.prize.get("court") or {}).get("sentence"),"purse",round(w.purse.pounds),"aground",bool(prize.ship and prize.ship.extra.get("aground")),flush=True)
show("begun")
if arm.startswith("asleep"):
    T._brought_in_asleep(w,prize); show("in, asleep")
else:
    for i in range(20*6):
        w.run(600 if i<200 else 60)
        if i%6==0: show("under way")
        if v.prize.get("court_due") is not None and prize.at_anchor: break
    show("in"); w.run(3600); show("an hour on")
jobs=[j for j in prize.dealings.jobs if j.kind=="prize_court"]; print("jobs",[(j.kind,j.due_tick) for j in jobs])
if jobs:
    jobs[0].due_tick=w.clock.tick+90
    v.prize["court_due"]=w.clock.tick+90
    w.run(60); show("before the sentence"); w.run(300); show("sentenced")
    w.run(3600); show("an hour after")
    if h is not None and v in w.vessels.vessels:
        h.stand_down("enough", by="its own word"); w.run(600); show("her own captain back")
for e in prize.log:
    if e.kind in("prize.court_sits","prize.no_court","ship.anchored","ship.brought_up","ship.aground","prize.let_go","captain.arrived") or "court" in e.kind: print("  prize",e.tick,e.kind,e.text[:200])
for e in w.log:
    if e.kind.startswith("prize.") or "£" in e.text or "purse" in e.kind: print("  ours",e.tick,e.kind,e.text[:200])
