# ruff: noqa
"""A real save of an older package, which this build may not replay, with a fault forced in the hearing;
and one it may. What is said to the player and to each officer, and what is heard after."""
import sys, shutil
from pathlib import Path
from freesail.core import replay
from freesail.world import reports
from freesail.agents import tools
from freesail.agents.harness import holder_of
from freesail.api.session import ship_factory
from tests.test_checkpoint import _the_37d_save, _playtest_save, PLAYTEST_SAVES
O="officer of the watch"; d=Path(sys.argv[1]); d.mkdir(exist_ok=True); saves=Path(sys.argv[2])
door,again=reports.heard_at_load,reports._heard_again
def tell(w,r,tag):
    print("==",tag,"| opened by",r.how); [print("   LOAD:",x) for x in r.words]
    for hull in w.hulls.values():
        for n,h in hull.agents.items(): print("  ",n,"released" if h.agent.released else "held","| leaves",h.agent.leaves,"| general",h.agent.general,"| NOTICES",h.agent.notices)
def at_the_door(world): raise KeyError("a leave of no kind")
def part_way(ship,agent): again(ship,agent); raise KeyError("a leave of no kind")
def general(w):
    w.submit("you may work the ship"); return w
for name,p in (("37d",_the_37d_save()),*((n[:12],_playtest_save(n)) for n in sorted(PLAYTEST_SAVES))):
    for how in ("at the door","part way"):
        if how=="part way" and name!="37d": continue
        try:
            if how=="at the door": reports.heard_at_load=at_the_door
            else: reports._heard_again=part_way
            w,r=replay.load_report(p,ship_factory)
        finally: reports.heard_at_load,reports._heard_again=door,again
        tell(w,r,f"{name}, the fault {how}")
        if name!="37d": continue
        print("   may he take a fix by leave:",[g.said() for g in w.agents[O].grants()]); print("  ",w.submit("the officer of the watch").text)
        w.submit("tell the officer to tack ship"); w.submit("you may wear ship"); print("   told after:",w.agents[O].agent.leaves_said())
        w.run(120); q=d/f"after_{how[:2]}.json"; replay.save_to_file(w,q)
        v,s=replay.load_report(q,ship_factory); print("   saved and opened:",s.how,v.agents[O].agent.leaves_said(),"digest",v.log.digest()==w.log.digest(),"said again:",[x for x in s.words if "leave" in x.lower()])
# the general authority, on the same real save
_,w=replay.read_checkpoint(replay.checkpoint_path(_the_37d_save())); w.submit("you may work the ship")
print("== the general authority:",reports.no_leave_at_load(w)); a=w.agents[O].agent
print("   general still:",a.general,"|",w.submit("the officer of the watch").text,"| judge 'wear ship':",tools.judge(w,O,"wear ship"))
for n in ("plain","m2a"):
    q=d/f"may_{n}.json"; shutil.copy(saves/f"{n}.json",q); shutil.copy(saves/f"{n}.checkpoint",d/f"may_{n}.checkpoint")
    reports.heard_at_load=at_the_door
    try: w,r=replay.load_report(q,ship_factory)
    finally: reports.heard_at_load=door
    tell(w,r,f"{n}, of the trunk")
