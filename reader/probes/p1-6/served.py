import sys,json,math; sys.path.insert(0,".")
from tests.test_known_truths import SEED,_a_cutter_crewed,_action_scenario
from freesail.api.session import make_world
from freesail.ui.server import Driver
w=make_world(SEED,"data/ships/cutter.yaml",_action_scenario())
v,e=_a_cutter_crewed(w,math.degrees(w.ship.heading)+90,4500.0,nation="france")
d=Driver(w); w.run(130)
m=next(iter(e.ship.spars.values())); m.condition=61.5
s=d.snapshot()
print("strangers row",{k:x for k,x in s["strangers"]["items"][0].items() if not isinstance(x,(list,dict))} if s["strangers"] else None)
for x in s["ships"]:
    sn=x["snap"]; print({k:x[k] for k in x if k!="snap"}); print("snap keys",{k:(len(sn[k]) if hasattr(sn[k],'__len__') else sn[k]) for k in sn})
    print(" spar",sn["spars"][0]," wind",sn["wind"]," gun",sn["guns"][:1]," damage",sn["damage"]," hoists",sn["hoists"][:1]," flags",json.dumps(sn["flags"])[:300])
txt=json.dumps(s); print("id in page's snapshot:",json.dumps(v.id) in txt,"name:",v.name,json.dumps(v.name) in txt)
g=__import__("freesail.api.viewer_ships",fromlist=["x"]).graph_of(w,s["ships"][0]["key"]); print("drawing",list(g)); print({k:(g[k] if len(str(g[k]))<300 else str(g[k])[:300]) for k in("rig","hull","guns","boats") if k in g})
