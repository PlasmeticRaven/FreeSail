import sys; sys.path[:0]=["/scratch","."]
import ph221x as X
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
seed=int(sys.argv[1]); name=sys.argv[2]; f=sys.argv[3]; order=sys.argv[4] if len(sys.argv)>4 else "-"; at=int(sys.argv[5]) if len(sys.argv)>5 else 0
sf=load_scenario(f)
if hasattr(sf,"scenario") and hasattr(sf.scenario,"seed"): sf.scenario.seed=seed
if hasattr(sf,"seed"): sf.seed=seed
w=make_scenario_world(sf); begin(w,sf)
X.prize=lambda w:(next((x for x in w.hulls.values() if getattr(x.ship,"name","")==name),None),w.sea_vessels.find(name))
print(seed,name,X.play(w,f"{X.S}phx_{sys.argv[6] if len(sys.argv)>6 else 'consort'}_{seed}.txt",order,at,14.0),flush=True)
