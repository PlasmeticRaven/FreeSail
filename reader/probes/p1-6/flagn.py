import sys,math,json,dataclasses; sys.path.insert(0,".")
from datetime import datetime
from tests.test_known_truths import SEED,_a_cutter_crewed,_action_scenario
from freesail.api.session import make_world
from freesail.ui.server import Driver
from freesail.world import signals as S
def go(when,m,order=None):
    w=make_world(SEED,"data/ships/cutter.yaml",dataclasses.replace(_action_scenario(),start_time=when))
    v,e=_a_cutter_crewed(w,math.degrees(w.ship.heading)+90,m,nation="france"); 
    w.run(5)
    if order: r=e.submit(order); print("   her order:",r.text[:80])
    e.submit("make the signal 5") 
    w.run(200)
    s=Driver(w).snapshot(); it=[i for i in (s["strangers"] or {}).get("items",[])]
    print(when.strftime("%H:%M"),m,"m; the lookout:",[(i["made_out"],i["nation"],i["known"]) for i in it])
    for x in s["ships"]:
        sn=x["snap"]; print("   served at",x["range_m"],"flags",[{k:q for k,q in f.items() if k!="drawing"} for f in sn["flags"]],"hoists",[(h["place"],h["words"]) for h in sn["hoists"]],"lights",sn["lights"])
go(datetime(1805,6,12,12),3800.); go(datetime(1805,6,12,12),2500.)
go(datetime(1805,6,12,23,30),1500.,"hoist the colours"); go(datetime(1805,6,12,23,30),300.,"hoist the colours")
