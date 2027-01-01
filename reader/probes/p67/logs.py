"""V66: a player's squadron through a day of the climate's weather: each ship's weather lines, a follow there and back, the saves by every road, beside the other tree by digest. ROUTE START HOURS SEED from a tree's root."""
import sys,os,json,shutil,tempfile,resource
from datetime import datetime
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(7<<30,7<<30))
sys.path[:0]=["."]
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
from freesail.api.session import ship_factory
from freesail.core import replay
T=Path(tempfile.mkdtemp())
def make(seed,start,extra=""):
    f=T/"o.yaml"; f.write_text(f'''name: A squadron in weather
seed: {seed}
start: {start}
position: {{lat_deg: 49.50, lon_deg: -5.60}}
region: channel-west
ship: {{file: data/ships/frigate-36.yaml, heading_deg: 270}}
weather: {{climatology: true}}
ports: [falmouth]
{extra}
ships:
  - {{id: n, description: brig-sloop, name: Nimble, nation: britain, position: 49 31 N 5 33 W, goal: "patrolling off the Wolf within 4 miles", intent: "keep the station off the Wolf within 4 miles"}}
  - {{id: f, description: merchant brig, name: Farer, nation: britain, position: 48 50 N 7 30 W, goal: "bound for Falmouth", intent: "bound for Falmouth"}}
''')
    sf=load_scenario(str(f)); w=make_scenario_world(sf); begin(w,sf); return w
def wx(h,a=0): return [(e.tick,e.kind,e.text) for e in h.log if e.kind.startswith("weather") and e.kind!="weather.hour" and e.tick>=a]
def every(w): return {h.ship.name:[(e.tick,e.kind,e.text) for e in h.log] for h in w.hulls.values()}
def roads(w,tag):
    d=Path(tempfile.mkdtemp()); replay.save_to_file(w,d/"s.json"); j=d/"j"; j.mkdir(); shutil.copy(d/"s.json",j); A=every(w); out=[]
    for k,p in (("checkpoint",d/"s.json"),("journal",j/"s.json")):
        g,r=replay.load_report(p,ship_factory); B=every(g); print("  ",tag,k,{n:("same" if B.get(n)==A[n] else f"PARTS {[ (x,y) for x,y in zip(A[n],B.get(n) or []) if x!=y][:1] or (len(A[n]),len(B.get(n) or []))}") for n in A},[x[:140] for x in r.words if "no checkpoint" not in x],flush=True); out.append(g)
    return out
if __name__=="__main__":
    start,hours,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); w=make(seed,start); own=w.own
    for h in range(hours): w.run(3600)
    for h in w.hulls.values(): L=wx(h); print(h.ship.name,len(L),"lines",*[f"{t//3600:02d}:{t%3600//60:02d} {x[:70]}" for t,_,x in L[:40]],sep="\n     ",flush=True)
    import hashlib
    print("player's log",own.ship.name,hashlib.sha1(json.dumps([(e.tick,e.kind,e.text) for e in own.log]).encode()).hexdigest()[:10],len(own.log))
    t=w.clock.tick
    for n in ("Nimble","Amazon","Farer","Amazon"):
        try: w.follow(n)
        except Exception as e: print("follow",n,str(e)[:100]); continue
        w.run(180); print("follow",n,"weather lines since",[x for h in w.hulls.values() for x in wx(h,t)][:6])
    gs=roads(w,"saved"); w.run(3600)
    for g in gs: g.run(3600); print("   an hour on",every(g)==every(w))
