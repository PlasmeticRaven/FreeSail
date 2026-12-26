# ruff: noqa
"""A far ship at an anchor that comes to full detail. python anchored.py make <dir> [scene ...] | open <dir>
port: she sails into Falmouth by her own business, asleep, anchors, and is brought to full detail beside us. hand: anchored by the director's order. twice: brought to full detail, asleep again, and again. none: no ship at anchor.
make: saved before she comes near, an hour after, and what she was; open: by the build on the path."""
import sys, json, shutil, tempfile, traceback, os
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.geo import bearing_and_distance as bd
N=1852.0
def st(w):
    o={str(k):{"log":h.log.digest()[:12],"n":len(h.log),"at":[round(h.position.lat_deg,7),round(h.position.lon_deg,7)] if h.position else None} for k,h in w.hulls.items()}
    o["sea"]={v.name:[round(v.position.lat_deg,6),round(v.position.lon_deg,6),str((v.plan or [("-",)])[0][0]),v.state,bool(v.crew and v.crew.awake),bool(v.crew and v.crew.at_anchor)] for v in w.vessels.vessels if v.name!=w.ship.name}
    return o
def base():
    from tests.test_captains import world_at
    w=world_at(50.105,-5.03,"data/ships/frigate-36.yaml",crewed={"cap":2,"range_nm":1.0}); w.submit("set plain sail"); w.submit("heave to"); return w
def put(w,at,intent="bound for Falmouth",name="P"):
    e=w.world_order(f'ship: a merchant brig "{name}" of Britain at {at}, bound for Falmouth, intent: {intent}'); assert e.data.get("result")=="done",e.text
def say(w,o): e=w.world_order(o); print("    ",o[:60],"->",e.data.get("result"),e.text[-110:]); return e
def until_anchored(w,h=6):
    v=w.vessels.find("P")
    for _ in range(h*12):
        if v.plan and v.plan[0][0]=="anchor": return v
        w.run(300)
    raise AssertionError(f"never anchored {v.plan} {v.state}")
def port():
    from tests.test_captains import world_at
    w=world_at(49.90,-5.25,"data/ships/frigate-36.yaml",crewed={"cap":2,"range_nm":3.0}); w.submit("set plain sail"); w.submit("heave to"); put(w,"50 1.5 N 4 56 W"); v=until_anchored(w,14); w.run(300); return w
def hand(): w=base(); put(w,"50 8.2 N 5 1.6 W"); say(w,'ship "P": order come to an anchor for a watch'); w.run(600); return w
def none(): w=base(); put(w,"50 1 N 5 2 W","bound for Plymouth"); w.run(600); return w
SC=dict(port=port,hand=hand,twice=hand,none=none)
def tell(w,t): v=w.vessels.find("P"); print("  ",t,"tick",w.clock.tick,v and (v.name,v.plan[:1],v.state,"awake",bool(v.crew and v.crew.awake),"anchor",bool(v.crew and v.crew.at_anchor),f"{bd(w.position,v.position)[1]/N:.2f} nm {v.position.lat_deg:.4f} {v.position.lon_deg:.4f} {v.speed_kn:.1f} kn"),flush=True)
if __name__=="__main__":
    d=Path(sys.argv[2]); d.mkdir(exist_ok=True)
    if sys.argv[1]=="make":
        for n in sys.argv[3:] or SC:
            print("==",n)
            try:
                w=SC[n](); tell(w,"at her anchor"); replay.save_to_file(w,d/f"{n}-before.json"); (d/f"{n}-before.was").write_text(json.dumps([st(w),0]))
                v=w.vessels.find("P")
                def near(t):
                    for _ in range(200):
                        if v.crew and v.crew.awake: break
                        w.run(60)
                    tell(w,t)
                if n!="none":
                    if n=="port": w.submit("fill away"); w.submit("shape a course for 50 6 N 5 1.5 W")
                    near("near"); w.submit("heave to") if n=="port" else None
                w.run(2400); tell(w,"forty minutes")
                if n=="twice":
                    w.submit("fill away"); w.run(400); w.submit("steer south"); w.run(4200); tell(w,"we stand off"); w.submit("shape a course for 50 7.5 N 5 1.5 W"); near("near again"); w.run(1200); tell(w,"twenty minutes")
                replay.save_to_file(w,d/f"{n}.json"); s=st(w); w.run(600); (d/f"{n}.was").write_text(json.dumps([s,st(w)]))
                print("    her log:",[e.text[:100] for e in (w.vessels.find("P").crew.log if w.vessels.find("P") and w.vessels.find("P").crew else [])][-3:])
            except Exception: traceback.print_exc(limit=3)
    else:
        for f in sorted(d.glob("*.json")):
            s0,s1=json.loads(f.with_suffix(".was").read_text())
            for road in("checkpoint","replay"):
                q=Path(tempfile.mkdtemp())/"g.json"; shutil.copy(f,q); road=="checkpoint" and shutil.copy(f.with_suffix(".checkpoint"),q.with_suffix(".checkpoint"))
                try:
                    g,r=replay.load_report(q,ship_factory); a=json.loads(json.dumps(st(g))); same=a==s0
                    if s1: g.run(600)
                    print(f"{f.stem:14} {road:10} {r.how}: {'THE SAME' if same else 'PARTS '+str({k:(s0.get(k),a.get(k)) for k in s0 if s0.get(k)!=a.get(k) and k!='the ship'})[:330]}",("| ten minutes on "+str(json.loads(json.dumps(st(g)))==s1)) if s1 else "","\n      says:"," ".join(r.words)[:620])
                except Exception as e: print(f.stem,road,type(e).__name__," ".join(getattr(getattr(e,"report",None),"words",[str(e)]))[:300])
