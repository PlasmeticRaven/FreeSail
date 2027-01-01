"""V64: every road that sets the player on "the deck": his boat, a visit to another ship and home, a save. What the words say of each place, and the eye. from a tree's root. [save DIR|open DIR]"""
import sys,os,shutil,tempfile
from pathlib import Path
sys.path[:0]=["tests","."]
from freesail.world import stands,knowledge as K
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
from freesail.api.session import ship_factory
from freesail.core import replay
def eye(w,tag):
    p=K.players_person(w); print(f"  {tag:34s} where {str(p.where):12s} words {K.senses_of(w,p).words()!s:24s} eye {stands.served(w,stands.players(w))} in {w.own.ship.name}",flush=True)
def go(name="lesson-falmouth"):
    sf=load_scenario(f"data/scenarios/{name}.yaml"); w=make_scenario_world(sf); begin(w,sf); return w
m=sys.argv[1] if len(sys.argv)>1 else ""
if m=="open":
    for p in sorted(Path(sys.argv[2]).glob("**/*.json")):
        if p.name.count(".")>1: continue
        g,r=replay.load_report(p,ship_factory); eye(g,f"opened {p.parent.name}/{p.name} {r.how}"); g.run(61); eye(g,"a minute on"); print("   ",g.submit("go to the galley").text[:60]); g.run(120); eye(g,"galley")
    sys.exit()
w=go(); w.run(600); w.submit("heave to"); w.run(240); eye(w,"ship")
w.submit("go to the launch"); w.run(30); eye(w,"launch"); print("   ",w.submit("come alongside").text[:70]); w.run(600); eye(w,"back")
if m=="save":
    d=Path(sys.argv[2]); (d/"j").mkdir(parents=True,exist_ok=True); replay.save_to_file(w,d/"s.json"); shutil.copy(d/"s.json",d/"j"); sys.exit()
for o in ("go to the galley","go to the quarterdeck","go to the main top","go to the masthead","go below","go to the cabin","go to the gun deck","go on deck","come on deck"):
    t=w.submit(o); w.run(240); eye(w,o+("" if t.kind!="order.rejected" else " (refused)"))
w=go("squadron"); w.run(120); own=w.own; eye(w,"squadron")
for o in ("go to the launch",):
    w.submit("heave to"); w.run(900); w.ship.dyn.u=0.0; w.ship.dyn.speed=0.0; print("   ",w.submit(o).text[:110]); w.run(30)
v=[h for h in w.hulls.values() if h.ship.name=="Nimble"] ; 
from freesail.world.geo import destination
if v and w.own is not own:
    b=w.own; q=destination(v[0].position,90.0,45.0); b.vessel.position=q; b.__dict__["_position"]=q
    for o in ("go aboard the brig","board the Nimble","go aboard","go on board the Nimble","pull for the Nimble","go aboard"):
        t=w.submit(o); print("   ",o,"|",t.kind,t.text[:120]); w.run(60)
        if w.own.ship.name=="Nimble": break
    eye(w,"visitor in the Nimble"); 
    for o in ("go to the galley","go to the quarterdeck"): print("   ",w.submit(o).text[:80]); w.run(120); eye(w,"  "+o)
    print("   ",w.submit("go to the launch").text[:80]); w.run(10); eye(w,"in his boat again"); q=destination(own.position,90.0,45.0)
    if w.own is not own: w.own.vessel.position=q; w.own.__dict__["_position"]=q; print("   ",w.submit("come alongside").text[:80]); w.run(600); eye(w,"home")
