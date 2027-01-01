"""V49: small games in which a station is stood down, each by its own road; the play saved with its digest and its log. `play.py OUTDIR [names]` from a tree's root. No model and no program: the door's own posts."""
import sys, json, tempfile, traceback
from pathlib import Path
sys.path[:0]=["tests","."]
from tests.test_seat_hook import granted_world, WEIGHTS
from own_page import DoorClient
from freesail.ui.server import Driver, create_app
from freesail.core import replay
from freesail.agents import consent, director as D
import tests.test_kept_seat as K
from tests.test_between_hulls import _brig_alongside
out=Path(sys.argv[1]); only=sys.argv[2:]
OFF="officer of the watch"; OTHER="another-made-up-model-Q5"
class P:
    def __init__(s,seats=4,brig=False):
        s.tmp=Path(tempfile.mkdtemp()); s.w=_brig_alongside()[0] if brig else K.Game(s.tmp).world; brig or s.w.submit("heave to"); s.w.scenario.director={"models":[WEIGHTS,OTHER],"seats":seats,"seats_in_voyage":9}; (s.tmp/"consent").mkdir(exist_ok=True); s.w.consent_records_dir=s.tmp/"consent"; consent.Record(WEIGHTS,"t","2026-10-16",consent.YES,answer="Yes.",drill="passed").write(s.tmp/"consent")
        consent.Record(OTHER,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(Path(s.w.consent_records_dir))
        
        s.w.run(61); s.d=Driver(s.w,compression=1.0); s.app=create_app(s.d,game="a test",consent_records=s.w.consent_records_dir,saves_dir=s.tmp/"s"); s.http=DoorClient(s.app); s.http.__enter__(); s.keys={}
    def world(s,t,by="the owner"):
        with s.d.lock: e=s.w.world_order(t,by)
        s.say=e.text; return e.data.get("result")
    def order(s,t):
        with s.d.lock: e=s.w.submit(t)
        s.say=e.text; return e.kind
    def sit(s,st,ship="",model=WEIGHTS):
        a=s.http.post(f"/api/agents/{st}",json={"model_name":model,"door":"mcp",**({"ship":ship} if ship else {})}).json(); s.keys[st,ship]=a.get("key"); s.last=a; return a.get("phase")
    def reply(s,st,calls,ship="",text=""):
        return s.http.post(f"/api/agents/{st}/reply",json={"text":text,"calls":[{"name":n,"args":a} for n,a in calls],"key":s.keys[st,ship],**({"ship":ship} if ship else {})}).json()
    def by(s,st="officer",ship="",model=WEIGHTS,seat=True,n=20,answer=True):
        if seat: assert s.world(f"seat: {model} as {st}{' of '+ship if ship else ''} for {n} samples")=="done",s.say
        ph=s.sit(st,ship,model); assert ph=="station",s.last
        if answer: s.reply(st,[("stand_by",{"until":"eight bells"})],ship)
    def h(s,name=OFF,ship=""):
        return (s.w.vessels.find(ship).crew if ship else s.w).agents[name]
from freesail.agents.fake import Fake
from freesail.agents import Reply
from freesail.agents import tools as TT
from tests.test_director import *
SC={}
def sc(f): SC[f.__name__]=f; return f
def tool(p,*turns,ticks=8,until=None):
    """a director at its station, whose turns give these orders by its own tool"""
    from freesail.agents.model import ToolCall
    D.set_brief(p.w,"quiet-passage",source="the test")
    rs=[Reply("",tuple(ToolCall("world_order",{"text":x}) if isinstance(x,str) else ToolCall(*x) for x in t)) for t in turns]
    p.dir=seat_director(p.w,Fake(rs,when_done=Reply()))
    for _ in range(ticks):
        p.d.tick(60)
        if until and until(): break
@sc
def A_tool_unseats(p): p.by(); p.d.tick(100); tool(p,["unseat: officer, he has seen enough"]); assert p.h().agent.released
@sc
def B_tool_unseats_and_goes_on(p): p.by(); p.d.tick(100); tool(p,["unseat: officer, enough","note: the watch is quiet","unseat: officer, again"]); assert p.h().agent.released
@sc
def C_tool_unseats_unfilled_then_by_hand_same_second(p):
    assert p.world(f"seat: {WEIGHTS} as officer for 20 samples")=="done"; p.d.tick(100); tool(p,["unseat: officer, not wanted"],until=lambda: not p.w.director_seats); p.by(seat=False)
@sc
def D_the_same_by_another_model(p):
    assert p.world(f"seat: {WEIGHTS} as officer for 20 samples")=="done"; p.d.tick(100); tool(p,["unseat: officer, not wanted"],until=lambda: not p.w.director_seats); p.by(seat=False,model=OTHER)
@sc
def E_tool_unseats_and_taken_again_same_second(p): p.by(); p.d.tick(100); tool(p,["unseat: officer, a moment"],until=lambda: p.h().agent.released); p.by(seat=False)
@sc
def F_tool_refused(p): p.by(seat=False); p.d.tick(100); tool(p,["unseat: officer, enough"]); assert not p.h().agent.released; p.reply("officer",[("submit_order",{"text":"heave the log"})]) if p.h().open_sample else None
@sc
def G_tool_unseats_and_seats_again_in_one_turn(p): p.by(); p.d.tick(100); tool(p,["unseat: officer, a change",f"seat: {OTHER} as officer for 9 samples"]); assert p.h().agent.released; p.by(seat=False,model=OTHER)
@sc
def H_tool_tried_dry_first(p): p.by(); p.d.tick(100); tool(p,[("world_order",{"text":"unseat: officer, enough","dry_run":True})],["unseat: officer, enough"]); assert p.h().agent.released
@sc
def M_tool_unseats_another_ships_two(p): p.by("captain","X"); p.by("lookout","X"); p.d.tick(60); tool(p,["unseat: X, enough of her"]); assert p.h("captain","X").agent.released and p.h("lookout","X").agent.released
@sc
def N_same_name_with_us(p): p.by("lookout","X"); p.by("lookout",seat=False,model=OTHER); p.d.tick(60); tool(p,["unseat: X, enough"]); assert p.h("lookout","X").agent.released and not p.h("lookout").agent.released
@sc
def P_same_model_again_in_one_turn(p): p.by(); p.d.tick(100); tool(p,["unseat: officer, a fresh count",f"seat: {WEIGHTS} as officer for 9 samples"]); assert p.h().agent.released; p.by(seat=False)
@sc
def Q_owner_unseats_twice_in_a_second(p): p.by(); p.d.tick(100); p.world("unseat: officer, enough"); p.world("unseat: officer, again"); p.world(f"seat: {WEIGHTS} as officer for 9 samples"); p.note=p.say[:90]
if __name__=="__main__":
    for n,f in SC.items():
        if only and n[0] not in only: continue
        p=P(brig=n[0] in 'MN')
        try: f(p)
        except Exception as e: print(n,"NOT PLAYED",type(e).__name__,str(e)[:300],flush=True); continue
        p.d.tick(120)
        with p.d.lock:
            replay.save_to_file(p.w,out/f"{n}.json"); data=json.loads(json.dumps(p.w.save()))
            (out/f"{n}.play").write_text(json.dumps({"save":data,"digest":p.w.log.digest(),"log":[[e.tick,e.kind,e.text] for e in p.w.log.all()],"crews":{v.id:v.crew.log.digest() for v in p.w.vessels.vessels if v.crew is not None}}))
        print(n,"played",p.w.clock.tick,getattr(p,"note",""),getattr(p,"open",""),"acts",len(data.get("station_acts") or []),"fault",p.w.fault,flush=True)
