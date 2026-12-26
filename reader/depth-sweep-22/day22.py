# a shipped scenario sailed twelve hours at its own seed: the player's track every ten minutes and the log. day22.py NAME OUT.json
import sys,os,json,hashlib; sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import load_scenario,make_scenario_world,begin
sf=load_scenario(f'data/scenarios/{sys.argv[1]}.yaml'); w=make_scenario_world(sf); begin(w,sf); T=[]
for i in range(72):
    w.run(600); T.append((round(w.position.lat_deg,7),round(w.position.lon_deg,7),w.ground.aground))
L=[(e.tick,e.kind,e.text) for e in w.log]; json.dump(dict(T=T,L=L),open(sys.argv[2],'w'))
print(sys.argv[1],hashlib.sha256(json.dumps(T).encode()).hexdigest()[:12],len(L),w.log.digest()[:16])
