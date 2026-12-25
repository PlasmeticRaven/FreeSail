"""Falmouth's channel mark: ships in and out by the captain and by the pilot, with the file as it is, with the mark alone, with
the mark and the figure. chan.py MODE WAY WIND [KNOTS]. Mark and figure are put on the port in memory; no file is changed."""
import sys, os; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail.world.geo import Position, bearing_and_distance as bd
from freesail.api.session import make_world
from freesail.core.world import Scenario
from datetime import datetime
mode, way, wind = sys.argv[1:4]; kn=float(sys.argv[4]) if len(sys.argv)>4 else 14.0
MARK="50.1424 N 5.0250 W" if len(sys.argv)<6 else sys.argv[5]
SHIP=os.environ.get("SHIP","data/ships/topsail-schooner.yaml"); HOUR=int(os.environ.get("HOUR","5")); SEED=int(os.environ.get("SEED","7"))
CARRICK=Position(50.1631,-5.0345); ROCK=None
out = way.endswith("out"); start = CARRICK if out else Position(*[float(x) for x in os.environ.get("AT","49.87 -5.1").split()])
kw=dict(start_time=datetime(1805,6,12,HOUR,0),wind_from_deg=float(wind),wind_speed_kn=kn,gustiness=0.3,variability=0.2,
  position={"lat_deg":start.lat_deg,"lon_deg":start.lon_deg},region="channel-west",ports=["falmouth","plymouth","brest"],nation="britain",ship_heading_deg=190.0 if out else 30.0)
w=make_world(SEED,SHIP,Scenario(**kw))
def ports():
    seen=[]
    for h in (getattr(w,"ports",None),getattr(w,"dealings",None)):
        p=(getattr(h,"ports",None) or {}).get("falmouth")
        if p is not None and all(p is not q for q in seen): seen.append(p)
    return seen
for p in ports():
    m=" ".join(MARK.split())
    if mode!="now":
        p.tracks={**p.tracks,"in":[m,*p.tracks["in"]],"to_sea":[m,*p.tracks["to_sea"]]}
        if mode=="mark02": p.track_notes={**p.track_notes,"in":{"reached_nm":0.2},"to_sea":{"reached_nm":0.2}}
rock=w.chart.find_feature("the Black Rock").position; mk=T.parse_position(MARK) if hasattr(T,"parse_position") else None
if mk is None:
    from freesail.world.ports import parse_position; mk=parse_position(MARK)
    mk = mk if hasattr(mk,"lat_deg") else Position(*mk)
if out:
    w.submit("come to an anchor"); w.run(2400)
else: w.submit("set plain sail"); w.run(120)
if way=="pilotin": T._pilot_aboard(w); print(w.submit("let the pilot take her in").text)
elif way=="pilotout":
    T._pilot_aboard(w); print(w.submit("get under way on the starboard tack and steer S by E").text); w.run(400); print(w.submit("let the pilot take her out").text)
elif way=="in": w.captain.set_intent("run home to Falmouth")
elif way=="leg":      # the inner track by itself, no pilot: from the outer road
    from freesail.world.captains import Planner
    w.dealings.pilot_on=False
    w.dealings._tick_pilot=lambda *a,**k: None
    w.captain.set_intent("run home to Falmouth"); w.run(301); port=ports()[-1]
    w.captain.legs=[*Planner(w)._port_track(port,"from_sea")[-1:],*Planner(w)._port_track(port,"in")]; w.captain.leg_i=1; w.captain._reload_leg_book(); w.captain._shape_leg()
else: w.captain.set_intent("bound for Brest" if mode else "")
n0=len(w.log); lr=lm=1e9; tr=[]
for t in range(0,int(os.environ.get("RUN","7200")),10):
    w.run(10); q=w.position; a=bd(q,rock)[1]; b=bd(q,mk)[1]
    if a<lr: lr,at=a,(w.clock.tick,round(q.lat_deg,4),round(q.lon_deg,4))
    lm=min(lm,b)
    if w.ship.extra.get("aground"): break
print(f"== {mode} {way} wind {wind} {kn}: least off the rock {lr:.0f} m at {at}; off the mark {lm:.0f} m; aground {bool(w.ship.extra.get('aground'))}; ends {w.position} at anchor {bool(w.at_anchor)} state {w.captain.state}")
cap=w.captain
print("   legs",[(l.words,l.kind,l.reached_nm) for l in cap.legs],"at",cap.leg_i)
for e in w.log[n0:]:
    if e.kind in ("captain.plan","ship.aground","port.pilot_conn","port.pilot_berth","ship.anchored","ship.under_way") or (e.kind=="helm.set" and "shape" in str((e.data or {}).get("verb",""))) or "crosses" in e.text or ("Black Rock" in e.text and "steer" in e.text): print("  ",e.tick,e.kind,e.text[:230])
