"""V55: an observer's eye moved far and back: the ships' weather beside a world whose eye stayed; the sky shown; saves. From a tree's root."""
import sys,json,shutil,tempfile
from pathlib import Path
sys.path[:0]=["."]
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.api import queries
from freesail.api.session import ship_factory
from freesail.core import replay
T=Path(tempfile.mkdtemp()); f=T/"o.yaml"
f.write_text('''name: An observed sea
seed: 11
start: 1805-11-12T04:00
position: {lat_deg: 49.70, lon_deg: -5.20}
region: channel-west
ship: none
weather: {climatology: true}
ports: [falmouth, brest]
ships:
  - {id: a, description: merchant brig, name: Aa, nation: britain, position: 49 45 N 5 15 W, goal: "bound from the Longships for the Eddystone"}
  - {id: b, description: cutter, name: Bb, nation: britain, position: 48 20 N 5 50 W, goal: "patrolling off the Wolf within 4 miles"}
''')
def make():
    sf=load_scenario(str(f)); w=make_scenario_world(sf); begin(w,sf); return w
def air(w):
    out={}
    for v in w.vessels.vessels:
        p=w.weather_plane(v.position); s=w.systems
        d,k=s.surface_wind_at(p[0]/1000,p[1]/1000) if s is not None else (0,0); out[v.name]=(round(d,4),round(k,3),round(v.position.lat_deg,4),round(v.position.lon_deg,4))
    return out
def sky(w):
    c=w.conditions; wd=w.wind; return (c.weather,c.visibility,round(float(wd.direction_from),3),round(float(wd.speed),2),round(w.ship_x_km),round(w.ship_y_km))
def log(w): return [(e.tick,e.kind,e.text) for e in w.log.all()]
still=make(); eye=make(); print("systems",still.systems is not None)
for step,(words,n) in enumerate([(None,1800),("49 50 N 15 30 W",3600),("45 00 N 20 00 W",7200),("49 42 N 5 12 W",3600)]):
    if words: eye.look_at(words)
    still.run(n); eye.run(n); a,b=air(still),air(eye)
    print(step,words,"ships' wind and place the same" if a==b else f"DIFFER still {a} eye {b}","| sky still",sky(still),"eye",sky(eye),flush=True)
    if step==2:
        far=make(); far.scenario  # the eye's own place asked of the still world
        p=still.weather_plane(eye.position); d,k=still.systems.surface_wind_at(p[0]/1000,p[1]/1000); print("   the still world's wind at the eye's place",round(d,3),round(k,2))
        q=eye.weather_plane(eye.position); d,k=eye.systems.surface_wind_at(q[0]/1000,q[1]/1000); print("   the eye's own",round(d,3),round(k,2), "plane out by km",round((q[0]-p[0])/1000,1),round((q[1]-p[1])/1000,1))
        replay.save_to_file(eye,T/"s.json"); L,A,K=log(eye),air(eye),sky(eye)
        j=T/"j"; j.mkdir(); shutil.copy(T/"s.json",j)
        for g in (T/"s.json",j/"s.json"):
            w,r=replay.load_report(g,ship_factory); print("   opened by",r.how,getattr(r,"road",""),"log",log(w)==L,"ships",air(w)==A,"sky",sky(w)==K,[x[:90] for x in r.words],end=" "); w.run(1800); print("| half an hour on",air(w),sky(w),flush=True)
        import copy
    try: json.dumps(queries.snapshot(eye) if hasattr(queries,"snapshot") else {},default=str)
    except Exception as e: print("snapshot",type(e).__name__,e)
