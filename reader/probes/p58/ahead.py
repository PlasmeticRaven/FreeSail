"""V54: a station a replay makes ahead. `ahead.py OUTDIR [letters]` from a tree's root: games in which seats are filled late or given up; p53/check.py replays them."""
import sys, json, tempfile
from pathlib import Path
sys.path[:0]=["tests","."]
from tests.test_seat_hook import WEIGHTS
from own_page import DoorClient
from freesail.ui.server import Driver, create_app
from freesail.core import replay
from freesail.agents import consent
from freesail.agents.seat import seat_player
from tests.test_brains import world_at
OFF="officer of the watch"; OTHER="another-made-up-model-Q5"
class P:
    def __init__(s,ships=("X",),port=False):
        s.tmp=Path(tempfile.mkdtemp())
        if port:
            from tests.test_ports import at_anchor_in, CARRICK_ROAD
            s.w=at_anchor_in(CARRICK_ROAD)
        else: s.w=world_at(49.5,-5.5); s.w.submit("set plain sail"); s.w.submit("heave to")
        s.w.scenario.director={"models":[WEIGHTS,OTHER],"seats":6,"seats_in_voyage":20}; d=s.tmp/"consent"; d.mkdir(); s.w.consent_records_dir=d
        for m in (WEIGHTS,OTHER): consent.Record(m,"t","2026-10-16",consent.YES,answer="Yes.",drill="passed").write(d)
        for k,x in enumerate(ships): 
            assert s.world(f'ship: a merchant brig "{x}" of Britain at 49 {33-k} N 5 {30+3*k} W, bound for Falmouth, intent: bound for Falmouth',lock=False)=="done",s.say
        s.w.run(61); s.d=Driver(s.w,compression=60.0); s.app=create_app(s.d,game="a test",consent_records=d,saves_dir=s.tmp/"s"); s.http=DoorClient(s.app); s.http.__enter__(); s.note=""
    def world(s,t,by="the owner",lock=True):
        if lock:
            with s.d.lock: e=s.w.world_order(t,by)
        else: e=s.w.world_order(t,by)
        s.say=e.text; return e.data.get("result")
    def order(s,t):
        with s.d.lock: e=s.w.submit(t)
        s.say=e.text; s.note+=f" [{t}: {e.text[:70]}]"; return e.kind
    def seat(s,st,ship="",model=WEIGHTS,n="20 samples"): assert s.world(f"seat: {model} as {st}{' of '+ship if ship else ''} for {n}")=="done",s.say
    def come(s,st,ship="",model=WEIGHTS):
        a=s.http.post(f"/api/agents/{st}",json={"model_name":model,"door":"mcp",**({"ship":ship} if ship else {})}).json(); assert a.get("phase")=="station",a; return a
    def un(s,x): r=s.world(f"unseat: {x}, enough"); s.note+=f" [{r}]"; assert r=="done",s.say
    def both(s,st,ship="",model=WEIGHTS): s.seat(st,ship,model); s.come(st,ship,model)
    def t(s,n): s.d.tick(n)
    def crew(s,x): return s.w.vessels.find(x).crew
SC={}
def sc(f): SC[f.__name__]=f; return f
@sc
def a_two_seats_one_ship(p): p.both("captain","X"); p.t(60); p.both("lookout","X")
@sc
def b_unfilled_unseat_then_by_hand(p): p.seat("officer"); p.t(100); p.un("officer"); p.come("officer")
@sc
def c_hours_before_the_door(p): p.both("captain","X"); p.t(60); p.seat("lookout","X",n="1 hours"); p.t(3700); p.come("lookout","X")
@sc
def d_ship_unseated_then_lookout(p): p.both("captain","X"); p.t(60); p.un("X"); p.come("lookout","X")
@sc
def e_two_ships_two_seats(p):
    for st in ("captain","lookout"):
        for x in "XY": p.both(st,x); p.t(40)
    p.un("X"); p.t(60); p.come("lookout","X",OTHER)
@sc
def f_given_up_and_another_same_second(p): p.both("captain","X"); p.t(60); p.un("X"); p.both("captain","X",OTHER)
@sc
def g_unfilled_given_up_and_another_same_second(p): p.both("captain","X"); p.t(60); p.seat("lookout","X"); p.t(50); p.world("unseat: lookout of X, enough"); p.note=p.say[:90]; p.both("lookout","X",OTHER)
@sc
def h_player_sat_there_first(p):
    with p.d.lock: seat_player(p.w,OFF)
    p.t(300); p.order("stand down the officer"); p.t(60); p.come("officer"); p.t(60)
@sc
def i_asleep_between_two_stations(p):
    p.both("captain","X"); p.t(60); p.un("X"); p.order("steer south"); p.order("make sail")
    for _ in range(60):
        p.t(600)
        if p.crew("X").shape!="full": break
    p.note+=f" shape {p.crew('X').shape} at {p.w.clock.tick}"; p.come("lookout","X",OTHER)
@sc
def j_master_after_the_noon(p): p.t(3*3600); p.come("master"); p.t(600)
@sc
def k_captain_late_the_owner_about(p): p.order("go to the cabin"); p.t(120); p.order("go to the quarterdeck"); p.order("go to the boat"); p.t(60); p.order("come alongside"); p.t(600); p.come("captain"); p.t(120)
@sc
def l_officer_and_lookout_late_a_night(p): p.t(14*3600); p.come("officer"); p.come("lookout"); p.t(3600)
@sc
def m_owner_visits_then_her_lookout(p): p.both("captain","X"); p.t(60); p.order("go aboard the X"); p.t(1200); p.come("lookout","X",OTHER); p.t(300)
@sc
def n_ashore_then_a_captain(p): p.order("go ashore"); p.t(3600); p.order("go aboard"); p.t(3600); p.come("captain"); p.t(120)
@sc
def o_ashore_and_back_then_a_captain(p):
    p.order("go ashore"); p.t(3600)
    for _ in range(8):
        if p.order("come aboard")!="order.rejected": break
        p.t(900)
    p.t(3600); p.come("captain"); p.t(120)
@sc
def q_seat_saved_opened_then_the_door(p):
    from freesail.api.session import ship_factory
    p.seat("officer")
    p.t(200); f=p.tmp/"s.json"
    with p.d.lock: replay.save_to_file(p.w,f)
    w,r=replay.load_report(f,ship_factory); p.note+=f" [{r.how}]"; w.consent_records_dir=p.w.consent_records_dir
    p.w=w; p.d=Driver(w,compression=60.0); p.app=create_app(p.d,game="a test",consent_records=w.consent_records_dir,saves_dir=p.tmp/"s2"); p.http=DoorClient(p.app); p.http.__enter__()
    p.t(100); p.come("officer"); p.t(60)
@sc
def r_the_same_by_its_journal(p):
    from freesail.api.session import ship_factory
    import shutil
    p.both("captain","X"); p.t(60); p.seat("lookout","X"); p.t(200); f=p.tmp/"s.json"
    with p.d.lock: replay.save_to_file(p.w,f)
    g=p.tmp/"j"; g.mkdir(); shutil.copy(f,g); w,r=replay.load_report(g/"s.json",ship_factory); p.note+=f" [{r.how} {getattr(r,'road','')}]"; w.consent_records_dir=p.w.consent_records_dir
    p.w=w; p.d=Driver(w,compression=60.0); p.app=create_app(p.d,game="a test",consent_records=w.consent_records_dir,saves_dir=p.tmp/"s2"); p.http=DoorClient(p.app); p.http.__enter__()
    p.t(100); p.come("lookout","X"); p.t(60)
@sc
def s_player_sat_there_first_by_another_door(p):
    with p.d.lock: seat_player(p.w,"captain")
    p.t(300); p.order("stand down the captain"); p.t(60); p.come("captain"); p.t(60)
@sc
def u_owner_in_a_boat_then_a_captain(p): p.order("go to the boat"); p.t(60); p.order("come alongside"); p.t(600); p.come("captain"); p.t(60)
@sc
def v_owner_in_a_boat_then_an_officer(p): p.order("go to the boat"); p.t(60); p.order("come alongside"); p.t(600); p.come("officer"); p.t(60)
if __name__=="__main__":
    out=Path(sys.argv[1]); out.mkdir(exist_ok=True); only="".join(sys.argv[2:])
    for n,f in SC.items():
        if only and n[0] not in only: continue
        p=P(ships=("X","Y") if n[0]=="e" else () if n[0] in "bhjklnoqsuv" else ("X",),port=n[0] in "no")
        try: f(p)
        except Exception as e: print(n,"NOT PLAYED",type(e).__name__,str(e)[:300],p.note,flush=True); continue
        p.d.tick(120)
        with p.d.lock:
            replay.save_to_file(p.w,out/f"{n}.json"); data=json.loads(json.dumps(p.w.save()))
            (out/f"{n}.play").write_text(json.dumps({"save":data,"digest":p.w.log.digest(),"log":[[e.tick,e.kind,e.text] for e in p.w.log.all()],"crews":{v.id:v.crew.log.digest() for v in p.w.vessels.vessels if v.crew is not None}}))
        print(n,"played",p.w.clock.tick,p.note,"fault",p.w.fault,flush=True)
