# ruff: noqa
"""When does a voyage end? A merchant brig sails in to Falmouth, awake, by her own captain, or with a scripted model at the captain's station who is paused,
silent, lends the deck, or lends it and takes it back. python voyage.py <own|paused|silent|lent|back|asleep> "<intent>" <hours>"""
import sys
import tests.test_known_truths as K
from tests.test_crews import put
from tests.test_crews import world_at
from freesail import units
from freesail.agents import Fake, Harness, SamplingPolicy, call, tools
from freesail.agents.agent import captain as cs
from freesail.agents.model import Reply
from freesail.world.geo import bearing_and_distance as bd, destination
from freesail.world.geo import Position
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
def W():
    sc=Scenario(start_time=datetime(1805,6,12,6,0),wind_from_deg=215.0,wind_speed_kn=14.0,gustiness=0.0,variability=0.0,position=dict(lat_deg=50.03,lon_deg=-4.96),region="channel-west",ship_heading_deg=100.0,ship_speed_kn=0.0)
    sc.ports=["falmouth","plymouth"]
    return make_world(7,"data/ships/brig.yaml",sc)
who,intent,hours=sys.argv[1],sys.argv[2],float(sys.argv[3]); N=units.NAUTICAL_MILE
w=world_at(50.02,-4.98,WIND) if False else W(); w.submit("heave to"); port=w.ports.ports["falmouth"]; road=port.outer_road.position
at=Position(50.015,-4.965); v=put(w,"merchant brig","britain",f"{int(at.lat_deg)} {at.lat_deg%1*60:.2f} N {int(-at.lon_deg)} {-at.lon_deg%1*60:.2f} W",intent,intent,name="Nancy") if False else put(w,"merchant brig","britain",at,intent.replace("carry","bound") if False else "bound for Falmouth",intent,name="Nancy")
w.scenario.crewed={"range_nm":60.0}; w.run(61); h=v.crew; c=h.captain; m=None
if who!="own":
    def act(l,_):
        return Reply()
    m=Harness(h,cs(SamplingPolicy.in_lockstep(600,"notable","urgent"),10**6 if who!="silent" else 3600,world=h),Fake([act],loop=True),save=lambda *_:None); m.model_name,m.door="the fake","runner"; m.start(); w.run(5)
    if who in("paused","asleep"): m.pause("a test")
    if who in("lent","back"): print(str(tools.call(h,"captain","hand_over",{"note":"to sleep"}))[:120])
print(who,intent,"| kind",c.intent.kind,"stand-in",c.stand_in,"commands",c.commands,"awake",h.awake)
last=None; t0=w.clock.tick; ends=None
def st(): return (c.state,c.stand_in,bool(c.intent.done),h.at_anchor,v.done,h.awake)
def go(s,label):
    global last,ends
    for _ in range(int(s/60)):
        w.run(60)
        if c.intent.done and ends is None: ends=w.clock.tick-t0
        k=st()
        if k!=last: print("  ",label,w.clock.tick-t0,"state,stand-in,done,anchor,gone,awake",k,"| berth %.2f"%(bd(v.position,port.anchorage.position)[1]/N),flush=True); last=k
        if v.done: return
go(600,"")
if c.legs:  # the marks to seaward passed over, to save the hours: she makes for the outer road now
    c.leg_i=next(i for i,l in enumerate(c.legs) if l.kind=="road"); c._shape_leg(why="the reader's hand")
go(hours*3600,"")
if who=="back":
    tools.call(h,"captain","submit_order",{"text":"heave the lead"}); go(900,"he has her again")
if who=="asleep": w.scenario.crewed={"range_nm":-2.0}; go(7200,"asleep, held")
if m is not None:
    m.stand_down("enough",by="its own word"); go(3600,"let go")
    if who!="asleep" and not v.done: w.scenario.crewed={"range_nm":-2.0}; go(5400,"let go, asleep")
print("ENDED AT",ends,"purse",getattr(getattr(h,"purse",None),"pounds",None),"in the world",v in w.vessels.vessels,"log",h.log.digest()[:10])
