# ruff: noqa
"""The rows of the table that bear on a station, with a real seat at it: a trader let go off Falmouth with her marks laid, carried round to Mounts Bay under whoever has her,
and put to sleep by the range alone. What marks has her far body, and does any line of them cross the land? Then handed back, or awake again.
python rows.py <captain|model|silent|hand|given up>"""
import sys
import tests.test_prize_home as T
from freesail import units
from freesail.agents import Fake, Harness, SamplingPolicy, call
from freesail.agents.agent import captain as cs
from freesail.agents.model import Reply
from freesail.world.geo import bearing_and_distance as bd, destination
from freesail.world.ships import land_crossing
N=units.NAUTICAL_MILE; who=sys.argv[1]; near="near" in sys.argv
off=getattr(T.off_falmouth,"__wrapped__",None) or T.off_falmouth.__pytest_wrapped__.obj
import tempfile, pathlib, inspect
class F:  # the fixture's own argument
    def mktemp(s,n): return pathlib.Path(tempfile.mkdtemp())
g=off(*([F()] if inspect.signature(off).parameters else [])); g=next(g) if inspect.isgenerator(g) else g
w,sq,brig,cap=T._a_merchant_let_go(g); h=brig.crew; print("let go",cap.let_go_for("falmouth"),"marks",[l.words for l in cap.legs][cap.leg_i:])
w.scenario.crewed={"range_nm":60.0}; w.run(61)
if who in("model","silent"):
    said=[]
    def act(l,_):
        if "tool_results" in l: return Reply()
        said.append((w.clock.tick,str(l.get("reason"))[:200]))
        return Reply() if who=="silent" else Reply(calls=(call("stand_by",until="a glass"),))
    m=Harness(h,cs(SamplingPolicy.in_lockstep(600,"notable","urgent"),3600,world=h),Fake([act],loop=True),save=lambda *_:None); m.model_name,m.door="the fake","runner"; m.start(); w.run(4200 if who=="silent" else 600)
if who=="hand": print(h.submit("steer west").kind,cap.aside); w.run(300)
if who=="given up": cap.give_up("Captain Bowen"); w.run(300)
print("state",cap.state,"commands",cap.commands,"seated",cap.seated,"stand-in",cap.stand_in,"marks he steers by",[l.words for l in cap.marks_he_steers_by()] if hasattr(cap,"marks_he_steers_by") else "-")
print("awake before she is carried west",h.awake)
if not near:
    for x in (w.players,h): x._position=destination(x.position,250.0,22*N)
    brig.position=h.position
w.scenario.crewed={"range_nm":-2.0}; w.run(61)
def plan(): return [(str(k[-1])[:22],round(bd(brig.position,k[1])[1]/N,1)) for k in brig.plan if k[0]=="to"] or [k[0] for k in brig.plan]
print("asleep",not h.awake,"far state",brig.brain.state,"plan",plan(),"|",land_crossing(w,brig.position,brig.plan))
w.run(3600); print("an hour on",plan(),brig.brain.state,"|",land_crossing(w,brig.position,brig.plan),"moved %.1f"%0)
if who=="hand" or who=="given up": print(h.submit("captain: carry on").text[:120]); 
if who=="model": m.door_act("stand_down","to rest","its own word")
w.run(660); print("his again, asleep",plan(),brig.brain.state,"|",land_crossing(w,brig.position,brig.plan))
w.scenario.crewed={"range_nm":60.0}; w.run(660); print("awake: commands",cap.commands,cap.state,[l.words for l in cap.legs][cap.leg_i:])
