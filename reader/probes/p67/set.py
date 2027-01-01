"""V66: a stated current of 3 knots on a game of every kind of hull: the ship, her launch, an awake brig, a far brig, one bound in, one at anchor, and the observer's eye; an hour with it less an hour without. Saves. from a tree's root."""
import sys; sys.path[:0]=["."]; import tempfile,shutil,json
from pathlib import Path
from freesail import units
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
from freesail.api.session import ship_factory
from freesail.core import replay
T=Path(tempfile.mkdtemp())
def make(cur,ship=True):
    f=T/"o.yaml"; f.write_text(f'''name: A set
seed: 5
start: 1805-06-12T10:00
position: {{lat_deg: 49.00, lon_deg: -7.50}}
region: channel-west
ship: {"{file: data/ships/frigate-36.yaml, heading_deg: 270}" if ship else "none"}
weather: {{climatology: true}}
ports: [falmouth]
{"current: {knots: 3, toward_deg: 90}" if cur else ""}
ships:
  - {{id: n, description: brig-sloop, name: Nimble, nation: britain, position: 49 03 N 7 30 W, goal: "bound for Falmouth", intent: "bound for Falmouth"}}
  - {{id: f, description: merchant brig, name: Farer, nation: britain, position: 48 20 N 8 30 W, goal: "bound for Falmouth", intent: "bound for Falmouth"}}
  - {{id: p, description: cutter, name: Patrol, nation: britain, position: 49 30 N 7 00 W, goal: "patrolling off the Wolf within 4 miles"}}
''')
    sf=load_scenario(str(f)); w=make_scenario_world(sf); begin(w,sf); return w
def places(w): 
    out={v.name:v.position for v in w.vessels.vessels}; out["first hull"]=w.first_hull.position; out["own"]=w.own.position; return out
def run(cur,ship,boat):
    w=make(cur,ship); w.run(5)
    if ship: w.submit("heave to"); 
    if ship: w.submit("set plain sail"); w.run(300); w.submit("heave to")
    w.run(1200)
    if boat: print(w.submit("go to the launch").text[:60])
    a=places(w); w.run(3600); return w,a,places(w)
for ship,boat in ((True,True),):
    _,a0,b0=run(False,ship,boat); w,a1,b1=run(True,ship,boat)
    print("== ship" if ship else "== observed", {k:round((a1[k].offset_to(b1[k])[0]-a0[k].offset_to(b0[k])[0])/1852,2) for k in a0 if k in b1 and k in b0 and k in a1},flush=True)
    d=Path(tempfile.mkdtemp()); replay.save_to_file(w,d/"s.json"); j=d/"j"; j.mkdir(); shutil.copy(d/"s.json",j)
    for p in (d/"s.json",j/"s.json"):
        g,r=replay.load_report(p,ship_factory); x=places(g); print("  ",r.how,"places",all(abs(x[k].lat_deg-b1[k].lat_deg)+abs(x[k].lon_deg-b1[k].lon_deg)<1e-9 for k in b1),"plane",g.weather_plane(w.position)==w.weather_plane(w.position),"sun",g.sun_times()==w.sun_times(),flush=True)
