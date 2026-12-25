"""A trunk's save of a day in which a ship was woken again, loaded by replay on the cure. save282.py write|load DIR HOURS (cwd = tree)"""
import sys,os; sys.path.insert(0,os.getcwd())
from pathlib import Path
from freesail.core import replay as R
d=Path(sys.argv[2]); d.mkdir(exist_ok=True); f=d/"day.json"
if sys.argv[1]=="write":
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world
    sf=load_scenario("data/scenarios/dispatches-falmouth.yaml"); w=make_scenario_world(sf); begin(w,sf); w.run(int(float(sys.argv[3])*3600))
    print(R.save_to_file(w,f,checkpoint=False)); print("build",R.stamp_of(R.load_file(f)),"player's log",len(w.log),w.log.digest()[:16],{h.ship.name:(len(h.log),h.log.digest()[:12]) for h in w.hulls.values()})
else:
    data=R.load_file(f); print("same build:",R.same_build(R.stamp_of(data)),R.build_stamp() if hasattr(R,"build_stamp") else "")
    from freesail.api.session import ship_factory; r=R.load_report(f, ship_factory); w=next(x for x in (r if isinstance(r,tuple) else (r,)) if hasattr(x,"hulls")); rep=next(x for x in (r if isinstance(r,tuple) else (r,)) if isinstance(x,R.LoadReport))
    print("how",rep.how,"same_build",rep.same_build); [print("  said:",x) for x in rep.words]
    print("log",len(w.log),w.log.digest()[:16],{h.ship.name:(len(h.log),h.log.digest()[:12]) for h in w.hulls.values()})
