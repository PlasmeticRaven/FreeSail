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
SC={}
def sc(f): SC[f.__name__]=f; return f
@sc
def a_owner_unseats(p): p.by(); p.d.tick(100); assert p.world("unseat: officer, the watch is relieved")=="done"
@sc
def b_director_unseats(p): p.by(); p.d.tick(100); assert p.world("unseat: officer, the watch is relieved","the director")=="done"
@sc
def c_directors_own_road(p):
    p.by(); p.d.tick(100)
    with p.d.lock: assert D.direct(p.w,"unseat: officer, relieved",by="the test").startswith("Done")
@sc
def d_captain_stands_him_down(p): p.by(seat=False); p.d.tick(100); k=p.order("stand down the officer"); assert p.h().agent.released,(k,p.say)
@sc
def e_own_stand_down(p): p.by(seat=False); p.d.tick(100); p.reply("officer",[("stand_down",{"note":"all well, the wind steady"})]); p.d.tick(2); assert p.h().agent.released
@sc
def f_opt_out(p): p.by(seat=False); p.d.tick(100); p.reply("officer",[("opt_out",{"reason":"I would rather stop"})]); p.d.tick(2); assert p.h().agent.released
@sc
def g_opt_out_for_good(p): p.by(); p.d.tick(100); p.reply("officer",[("opt_out",{"reason":"not in this game","final":True})]); p.d.tick(2); assert p.h().agent.released
@sc
def h_budget_spent(p):
    p.by(n=2)
    for _ in range(60):
        p.d.tick(300)
        if p.h().agent.released: break
        if p.h().open_sample is not None: p.reply("officer",[("stand_by",{"until":"a bell"})])
    assert p.h().agent.released and "budget" in p.h().agent.released_reason
@sc
def i_player_sits(p):
    from freesail.agents.seat import seat_player
    p.by(seat=False); p.d.tick(100); p.order("stand down the officer"); 
    with p.d.lock: seat_player(p.w,OFF)
    p.d.tick(30)
@sc
def j_unfilled_then_owner_seats_same_second(p):
    assert p.world(f"seat: {WEIGHTS} as officer for 20 samples")=="done"; p.d.tick(100); assert p.world("unseat: officer, not wanted")=="done"; p.by(seat=False)
@sc
def k_unfilled_then_nothing(p): assert p.world(f"seat: {WEIGHTS} as officer for 20 samples")=="done"; p.d.tick(100); assert p.world("unseat: officer, not wanted")=="done"
@sc
def l_unseated_and_seated_again_same_second(p): p.by(); p.d.tick(100); assert p.world("unseat: officer, a moment")=="done"; p.by()
@sc
def m_another_ships_captain(p): p.by("captain","X"); p.d.tick(100); assert p.world("unseat: X, enough of her")=="done"; assert p.h("captain","X").agent.released
@sc
def n_two_seats_on_a_ship(p): p.by("captain","X"); p.by("lookout","X"); p.d.tick(100); assert p.world("unseat: X, enough of her")=="done"; assert p.h("captain","X").agent.released and p.h("lookout","X").agent.released
@sc
def o_while_it_is_asked(p): p.by(answer=False); p.d.tick(20); p.open=p.h().open_sample is not None; assert p.world("unseat: officer, now")=="done"
@sc
def q_same_second_before(p):
    p.by(); p.d.tick(100); p.order("officer, heave the log"); p.reply("officer",[("read_log",{})]); assert p.world("unseat: officer, now")=="done"; p.order("heave the log")
@sc
def r_the_owners_keeps_hers(p): p.by("captain","X",seat=False); p.by("lookout","X"); p.d.tick(100); p.world("unseat: X, the lookout is done"); p.reply("captain",[("submit_order",{"text":"heave to"})],"X"); assert p.h("lookout","X").agent.released and not p.h("captain","X").agent.released
@sc
def s_refused_and_he_goes_on_the_same_second(p): p.by(seat=False); p.d.tick(100); assert p.world("unseat: officer, enough")=="refused"; p.reply("officer",[("say",{"text":"All well."})]); p.d.tick(1)
@sc
def t_seat_held_for_one_station_manned_by_another(p):
    p.by(seat=False,model=OTHER); p.d.tick(50); r=p.world(f"seat: {WEIGHTS} as officer for 20 samples"); p.note=r+" "+p.say[:80]; p.d.tick(50); p.world("unseat: officer, not wanted"); p.note+=" / "+p.say[:120]; p.order("officer, heave the log"); p.reply("officer",[("submit_order",{"text":"heave the log"})])
@sc
def u_unfilled_then_another_model(p): assert p.world(f"seat: {WEIGHTS} as officer for 20 samples")=="done"; p.d.tick(100); assert p.world("unseat: officer, not wanted")=="done"; p.by(seat=False,model=OTHER)
@sc
def v_he_had_gone_then_unseated_and_another(p): p.by(); p.d.tick(50); p.reply("officer",[("stand_down",{"note":"all well"})]); p.d.tick(50); p.note=p.world("unseat: officer, he has gone")+" "+p.say[:110]; p.by(seat=False,model=OTHER)
@sc
def w_same_name_in_our_ship(p):
    assert p.world(f"seat: {WEIGHTS} as lookout of X for 20 samples")=="done",p.say
    p.by("lookout",seat=False,model=OTHER); p.d.tick(50); p.note=p.world("unseat: X, not wanted"); p.reply("lookout",[("submit_order",{"text":"heave the log"})]) if p.h("lookout").open_sample is not None else p.order("lookout, heave the log"); p.sit("watcher",model=OTHER)
if __name__=="__main__":
    for n,f in SC.items():
        if only and n[0] not in only: continue
        p=P(brig=n[0] in 'mnrw')
        try: f(p)
        except Exception as e: print(n,"NOT PLAYED",type(e).__name__,str(e)[:300],flush=True); continue
        p.d.tick(120)
        with p.d.lock:
            replay.save_to_file(p.w,out/f"{n}.json"); data=json.loads(json.dumps(p.w.save()))
            (out/f"{n}.play").write_text(json.dumps({"save":data,"digest":p.w.log.digest(),"log":[[e.tick,e.kind,e.text] for e in p.w.log.all()],"crews":{v.id:v.crew.log.digest() for v in p.w.vessels.vessels if v.crew is not None}}))
        print(n,"played",p.w.clock.tick,getattr(p,"note",""),getattr(p,"open",""),"acts",len(data.get("station_acts") or []),"fault",p.w.fault,flush=True)
