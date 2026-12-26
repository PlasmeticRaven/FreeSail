# ruff: noqa
"""Files written by an old build itself as the X's captain leaves, with a third ship, the Y, about. python third.py <dir>
a, b: alike but for an order aboard the Y. gone: the Y wrecked and gone from the sea before it. sunk: the Y foundering. asleep: the Y far off and put to sleep. held: the Y with a captain of her own seated. follow: the X followed. taken: the X taken by us."""
import sys, json, gzip
from pathlib import Path
from freesail.agents import Fake, Harness, SamplingPolicy
from freesail.agents.agent import captain
from freesail.agents.model import Reply
from freesail.core import replay
from freesail.world import crews
from tests.test_between_hulls import _brig_alongside
d=Path(sys.argv[1]); d.mkdir(exist_ok=True)
P=SamplingPolicy.in_lockstep(30,"urgent")
def seat(h,save):
    s=Harness(h,captain(P,world=h),Fake([Reply()],loop=True),save=save); s.model_name,s.door="the fake","runner"; s.start(); return s
def game(name):
    try:
        w,v,x=_brig_alongside(); us=w.first_hull; p=d/f"{name}.json"; wrote=[]
        lat,lon=w.position.lat_deg,-w.position.lon_deg
        far=0.6 if name=="asleep" else 0.02
        print(name,w.world_order(f'ship: a merchant brig "Y" of France at {int(lat+far)} {(lat+far)%1*60:.2f} N {int(lon)} {lon%1*60:.2f} W, bound for Brest').text[:90])
        w.world_order('ship "Y": intent bound for Brest'); w.run(61)
        if name!="asleep": crews.station_world(w,"Y")
        y=next(q for q in w.vessels.vessels if q.name=="Y")
        def save(world,reason): wrote.append(type(world).__name__); replay.save_to_file(world,p); return p
        h=seat(x,save); hy=seat(y.crew,lambda *_:None) if name=="held" and y.crew else None
        w.run(60)
        if y.crew and name in("a","b"): print("  Y:",y.crew.submit("heave the lead" if name=="a" else "heave the log").text[:60])
        if name=="gone": y.done=True
        if name=="sunk": y.crew.ship.extra["sunk"]=True; y.sunk=True
        if name=="follow": w.follow("X")
        if name=="taken": print("  ",x.submit("strike the colours").text[:60]); w.run(60); print("  ",w.submit("take possession of her").text[:80])
        w.run(60); h.door_act("stand_down","to rest","its own word")
        s=json.loads(p.read_text())
        with gzip.open(p.with_suffix(".checkpoint")) as f: hd=json.loads(f.readline())
        print("  written of a",wrote,"tick",w.clock.tick,"hulls",{k:q.log.digest()[:6] for k,q in w.hulls.items()},"save's ends",[(q.get("id"),(q.get("log_end") or {}).get("digest","")[:6]) for q in [s,*(s.get("hulls") or []),*(s.get("hull_logs") or [])]],"header",hd.get("digest","")[:6],"save digest" if hd.get("save") else "no save digest",flush=True)
    except Exception as e: print(name,"MAKING FAILS",type(e).__name__,str(e)[:200])
for n in sys.argv[2:] or ["a","b","gone","sunk","asleep","held","follow","taken"]: game(n)
