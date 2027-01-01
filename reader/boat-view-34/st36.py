import sys,os; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from freesail.api import queries
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
sf=load_scenario('data/scenarios/lesson-falmouth.yaml'); w=make_scenario_world(sf); begin(w,sf); w.run(600); w.submit('heave to'); w.run(240); own=w.own
def s(tag):
    q=queries.snapshot(w); print(t,tag,q.get('stand'),str(q.get('knowledge'))[:150])
s('aboard'); w.submit('go to the boat'); w.run(60); s('boat'); w.submit('come alongside'); w.run(1); print(w.own is own)
for n in (1,60,600,1800): w.run(n); s(f'back +{n}')
