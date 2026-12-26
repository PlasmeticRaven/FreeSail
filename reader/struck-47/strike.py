# ruff: noqa
"""first-action, the colours struck. python strike.py make|open <dir>; play <strike at> [order at] ; theirs | theirs-held: the enemy strikes to us; tack: struck in the midst of a tack (cwd a tree)"""
import sys, json, shutil, tempfile
from pathlib import Path
R=Path.cwd(); sys.path.insert(0,str(R/"tools"))
from checkpoint_names import scenario_world
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.geo import bearing_and_distance as bd
st=lambda w: json.loads(json.dumps({str(k):(h.log.digest()[:12],len(h.log)) for k,h in w.hulls.items()}|{"own":str(w.players.id)}))
def begin(): return scenario_world(R/"data/scenarios/first-action.yaml",0)
def to(w,t): t>w.clock.tick and w.run(t-w.clock.tick)
def tell(w,h,t): print(f"   {t:18} tick {w.clock.tick} {h.ship.name} {h.captain.state} aside {h.captain.aside} | {h.readings.value('manoeuvre_in_hand')} {float(h.ship.dyn.speed)*1.944:.1f} kn | the player's ship: {w.players.ship.name}",flush=True)
m=sys.argv[1]
if m=="make":
    d=Path(sys.argv[2]); d.mkdir(exist_ok=True)
    for n,orders,at in (("struck",[(310,"steer south"),(700,"strike the colours")],800),("late",[(310,"steer south"),(700,"strike the colours")],2000),("his",[(700,"strike the colours")],800),("before",[(310,"steer south")],690)):
        w=begin()
        for t,o in orders: to(w,t); e=w.submit(o); print(n,e.kind,e.text[:130])
        to(w,at); own=w.first_hull if hasattr(w,"first_hull") else w.own; tell(w,own,"saved"); replay.save_to_file(w,d/f"{n}.json"); a=st(w); to(w,3000); tell(w,own,"at 3000"); (d/f"{n}.was").write_text(json.dumps([a,st(w)]))
elif m=="open":
    for f in sorted(Path(sys.argv[2]).glob("*.json")):
        a,b=json.loads(f.with_suffix(".was").read_text())
        for cp in (1,0):
            q=Path(tempfile.mkdtemp())/"g.json"; shutil.copy(f,q); cp and shutil.copy(f.with_suffix(".checkpoint"),q.with_suffix(".checkpoint"))
            g,r=replay.load_report(q,ship_factory); x=st(g); to(g,3000); print(f.stem,r.how,"opened",x==a,"to 3000",st(g)==b,[t[:260] for t in r.words if "parted" in t],flush=True)
elif m=="play":
    w=begin(); own=w.own; o=int(sys.argv[3]) if len(sys.argv)>3 else None
    if o is not None: to(w,o); w.submit("steer south")
    to(w,int(sys.argv[2])); print("  ",w.submit("strike the colours").text[:150])
    for _ in range(18):
        w.run(300)
        if w.players is not own or getattr(w,"followed","")!=own.id: break
    tell(w,own,"at the end"); print("   followed",w.followed)
elif m.startswith("theirs"):
    from freesail.combat import action
    w=begin(); to(w,900); v=next(v for v in w.vessels.vessels if v.id=="renard"); h=v.crew; print("  Renard awake",bool(h and h.awake)); 
    if m=="theirs-held": h.captain.aside=True
    tell(w,h,"before"); action.strike(h,False,"to the Sherbourne")
    for _ in range(6): w.run(120); tell(w,h,"after"); print("      ",bd(w.position,v.position)[1]//1,"m from us")
    print([e.text[:120] for e in h.log if "struck" in e.text or "heave to" in e.text or "heaving to" in e.text][-4:])
elif m=="tack":
    w=begin(); to(w,310); w.submit("steer south"); to(w,400); print("  ",w.submit("tack").text[:100]); w.run(20); print("  ",w.submit("strike the colours").text[:130])
    for _ in range(6): w.run(120); tell(w,w.first_hull,"after")
    print([e.text[:170] for e in w.first_hull.log if "struck" in e.text or "eaving to" in e.text or "heave to" in e.text][-5:])
