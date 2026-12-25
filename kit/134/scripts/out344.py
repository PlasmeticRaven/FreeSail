"""A ship weighs from her berth at a port and stands out for sea by her captain: out344.py PORT MODE WIND [KN]. MODE: now | a figure in
miles (put on the port in memory as track_notes to_sea reached_nm; MARK=1 adds Falmouth's mark first; COURSE= sets the pilot's course out).
Says whether she took the ground, where, how long to her last port mark, least under her by the chart."""
import sys,os,json; sys.path[:0]=[os.getcwd()]
from datetime import datetime
from freesail.world.geo import Position, bearing_and_distance as bd
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.captains import Planner
from freesail import units
pid, mode, wind = sys.argv[1:4]; kn=float(sys.argv[4]) if len(sys.argv)>4 else 12.0
S="/scratch"
SHIP=os.environ.get("SHIP","data/ships/topsail-schooner.yaml"); HOUR=int(os.environ.get("HOUR") or json.load(open(S+"/hours.json")).get(pid,5))
berth=json.load(open(S+"/berths.json"))[pid]
from freesail.world.geo import Position as _P
_all=json.load(open(S+"/berths.json")); _b=_P(berth[0],berth[1])
DEST=os.environ.get("DEST") or min((bd(_b,_P(v[0],v[1]))[1],k) for k,v in _all.items() if bd(_b,_P(v[0],v[1]))[1]>40*1852)[1]
kw=dict(start_time=datetime(1805,6,12,HOUR,0),wind_from_deg=float(wind),wind_speed_kn=kn,gustiness=0.3,variability=0.2,
 position={"lat_deg":berth[0],"lon_deg":berth[1]},chart="atlantic-east" ,ports=[pid,DEST],nation=berth[2],ship_heading_deg=float(wind))
if berth[3]: kw["chart"]=berth[3]
w=make_world(7,SHIP,Scenario(**kw))
port=w.dealings.ports[pid]
if os.environ.get("MARK"):
    port.tracks={**port.tracks,"to_sea":["50.1424 N 5.0250 W",*port.tracks["to_sea"]]}
if os.environ.get("COURSE"): port.pilot.course_out_deg=float(os.environ["COURSE"])
if mode!="now": port.track_notes={**port.track_notes,"to_sea":{**port.track_notes.get("to_sea",{}),"reached_nm":float(mode)}}
pass
w.run(10); w.submit("let go the best bower"); w.run(300)
marks=[l for l in Planner(w)._port_track(port,"to_sea")]
sea=marks[-1].position
b=Position(berth[0],berth[1]); far=Position(sea.lat_deg+3*(sea.lat_deg-b.lat_deg), sea.lon_deg+3*(sea.lon_deg-b.lon_deg))
anch=bool(w.at_anchor)
w.captain.set_intent(f"bound for {abs(far.lat_deg):.4f} {'N' if far.lat_deg>=0 else 'S'} {abs(far.lon_deg):.4f} {'E' if far.lon_deg>=0 else 'W'}") if False else w.captain.set_intent(os.environ.get("INTENT","bound for "+DEST))
print("intent",w.captain.intent and w.captain.intent.words,"anchored",anch)
n0=len(w.log); least=99; done=None; tr=[]; weighed=None
for t in range(0,int(os.environ.get("RUN","50000")),10):
    w.run(10)
    if weighed is None and not w.at_anchor: weighed=w.clock.tick
    if w.ship.extra.get("aground"): break
    if weighed is not None and w.clock.tick-weighed>int(os.environ.get("OUT","10800")): break
    q=w.position
    if t%60==0: tr.append((w.clock.tick,round(q.lat_deg,5),round(q.lon_deg,5)))
    if bd(q,sea)[1]<=2.0*units.NAUTICAL_MILE and w.captain.leg_i>=len(marks)-1: done=w.clock.tick; break
print(f"== {pid} {mode} wind {wind} {kn:g}: {'AGROUND' if w.ship.extra.get('aground') else ('out' if done else 'not out')} weighed {weighed} at {w.clock.tick}; leg {w.captain.leg_i} of {len(marks)} marks; at {w.position}; state {w.captain.state}")
if os.environ.get("TRK"):
    for a in tr:
        if weighed and a[0]>=weighed-60: print("  T",*a)
if os.environ.get("LOG")=="all":
    for e in w.log[n0:]:
        if weighed and e.tick>=weighed-30: print("  ",e.tick,e.kind,e.text[:200])
elif os.environ.get("LOG"):
    for e in w.log[n0:]:
        if e.kind in ("captain.plan","ship.aground","port.pilot_conn","ship.anchored","ship.under_way","order.rejected","captain.state") or (e.kind=="helm.set") or "crosses" in e.text or "tak" in e.text and "ground" in e.text: print("  ",e.tick,e.kind,e.text[:220])
