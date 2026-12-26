# ruff: noqa
"""A game with a boat manned, saved and opened by each road, and sailed on beside the game never saved. python roads.py make <dir> [scene ...] | open <dir>
make: the saves, and what the game was at the save (and two minutes after), by the build on the path. open: each by whatever build is on the path: against what it was at the save."""
import sys, json, tempfile, shutil, traceback
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world import boats as B
from tests import test_boat_command as C
from tests.test_crews import hove_to_world
ANOTHER={"name":"another","rules":"0"*16}
def st(w):
    o={}
    for k,h in w.hulls.items():
        b=getattr(getattr(h,"dealings",None),"boat",None)
        o[str(k)]={"log":h.log.digest()[:12],"n":len(h.log),"at":[round(h.position.lat_deg,8),round(h.position.lon_deg,8)],"commander":getattr(b,"commander",None),"in her":sorted(p.name for p in w.registry.aboard(k)) if B.is_boat(h) else None,"stations":sorted(n for n in h.agents)}
    return o
def nancy_with(two=(),orders=("out oars","give way","steer north"),run=90,first=C.captain):
    w=C._made(); x=C.nancy(w); a=C.Bid(w,x,first); more=[C.Bid(w,x,s) for s in two]
    a.order("go to the boat"); [m.order("go to the boat") for m in more]
    for t in orders: a.order(t)
    w.run(run); return w
def guest():
    w=C._made(); x=C.nancy(w); a=C.Bid(w,x,C.captain); g=C.Bid(w,w.players,C.officer); his=w.players.stations.holder("officer of the watch"); a.order("go to the boat"); w.world_order(f"person: {his.name} comes aboard the Nancy's jolly boat"); w.run(20); print("   guest in",his.hull); a.order("out oars"); a.order("give way"); w.run(60); return w
def very_second():
    w=C._made(); a=C.Bid(w,C.nancy(w),C.captain); a.bid.append("go to the boat")
    while not any(B.is_boat(h) for h in w.hulls.values()): w.run(1)
    return w
def home():
    w=nancy_with(run=60); x=C.nancy(w); 
    b=next(h for h in w.agents.values()) if 0 else None
    h=next(h for q in w.hulls.values() for h in q.agents.values()); return w
def prompt():
    w=hove_to_world(); w.run(60)
    for o in("go to the boat","out oars","give way","steer north"): w.submit(o); w.run(7)
    w.run(90); return w
def seat():
    from freesail.agents.seat import seat_player
    w=hove_to_world(); w.run(60); s=seat_player(w,"officer",door="console")
    for o in("go to the boat","out oars","give way"): s.submit(o); w.run(7)
    w.run(90); return w
def consort_tow():
    w=C._made(); x=C.nancy(w); C.Bid(w,x,C.officer); print("  ",x.submit('standing order "tow": every glass then tow with the boat').text[:90]); w.run(2100); return w
S=dict(captain=nancy_with,officer=lambda: nancy_with(first=C.officer),senior_after=lambda: nancy_with((C.captain,),first=C.officer,orders=("out oars",)),junior_carried=lambda: nancy_with((C.officer,)),guest=guest,very_second=very_second,prompt=prompt,seat=seat,consort_tow=consort_tow)
d=Path(sys.argv[2]); d.mkdir(exist_ok=True)
if sys.argv[1]=="make":
    for n in sys.argv[3:] or S:
        try: w=S[n]()
        except Exception as e: traceback.print_exc(limit=1); print(n,"NOT MADE",type(e).__name__,str(e)[:160]); continue
        replay.save_to_file(w,d/f"{n}.json"); s0=st(w); w.run(120); (d/f"{n}.was").write_text(json.dumps([s0,st(w)])); print(n,"made at",w.clock.tick-120,{k:(v["commander"],v["in her"] and len(v["in her"]),v["stations"]) for k,v in s0.items()},flush=True)
else:
    for f in sorted(d.glob("*.json")):
        s0,s1=json.loads(f.with_suffix(".was").read_text())
        for road in("checkpoint","transcript","acts"):
            q=Path(tempfile.mkdtemp())/"g.json"; data=json.loads(f.read_text())
            if road=="acts": data|={"build":ANOTHER,"builds":[ANOTHER]}
            q.write_text(json.dumps(data))
            if road=="checkpoint": shutil.copy(f.with_suffix(".checkpoint"),q.with_suffix(".checkpoint"))
            try:
                g,r=replay.load_report(q,ship_factory,replay_anyway=True); a=json.loads(json.dumps(st(g))); g.run(120); b=json.loads(json.dumps(st(g)))
                diff=lambda x,y:[f"{k}.{m}: {x.get(k,{}).get(m)} | {y.get(k,{}).get(m)}"[:170] for k in sorted(set(x)|set(y)) for m in("log","n","at","commander","in her","stations") if x.get(k,{}).get(m)!=y.get(k,{}).get(m)]
                print(f"{f.stem:14} {road:10} {r.how}/{r.road}: at the save {'THE SAME' if a==s0 else 'DIFFERS '+str(diff(s0,a)[:4])} | two minutes on {'the same' if b==s1 else 'DIFFERS '+str(diff(s1,b)[:3] if a==s0 else '')}",[t[:200] for t in r.words if "parted" in t or "passed over" in t or "not know" in t][:2],flush=True)
            except Exception as e: print(f.stem,road,"RAISES",type(e).__name__,str(e)[:200])
