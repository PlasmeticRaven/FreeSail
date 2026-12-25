import pathlib,json
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.ui.server import Driver
from freesail.api import viewer_ships as VS
for n in ("naval-cruise","encounter","squadron"):
    sf=load_scenario(pathlib.Path(f"data/scenarios/{n}.yaml")); w=make_scenario_world(sf); begin(w,sf); d=Driver(w)
    for _ in range(30):
        w.run(120)
        s=d.snapshot()
        if s["ships"]: break
    rows={i["id"]:i for i in s["strangers"]["items"]} if s["strangers"] else {}
    for x in s["ships"]:
        g=VS.graph_of(w,x["key"]); r=rows.get(x["key"],{})
        print(n,"t",w.clock.tick,"known:",r.get("known"),"| made_out",x["made_out"],"est",r.get("estimate"),"served range",x["range_m"],"| guns",len(g["guns"]),sorted({(q["kind"],q["length_m"],q["breech_m"],q["muzzle_m"]) for q in g["guns"]})[:4],"displacement",g["hull"].get("displacement_kg"),"gm",g["hull"].get("gm_m"),"sail keys",[k for k in g["sails"][0]][:20],"spar keys",list(g["spars"][0]))
