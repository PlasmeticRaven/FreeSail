import sys; sys.path.insert(0,sys.argv[1]); from fleet import *
from tests.test_brains import world_at
from tests import test_ships_in_sight as TS
from freesail.api import queries, viewer_ships
import json,datetime
w=world_at(49.5,-5.5); w.run(60); vs=fleet(w,14,first=0.3,step=0.9,cap=12); w.run(150)
items=w.readings.value("strangers")["items"]; s=queries.snapshot(w)["ships"]
print("in sight",len(items),"served",len(s),"ranges nm",[round(x["range_m"]/1852,1) for x in s],"made out",[x["made_out"] for x in s])
print("sorted",[x["range_m"] for x in s]==sorted(x["range_m"] for x in s),"keys unique",len({x["key"] for x in s})==len(s))
bad=set().union(*[TS.paths(x) for x in s])-TS.SERVED; print("fields beyond the table",bad)
named=[i.get("name") for i in items]; print("names served",[x.get("name") for x in s]==named[:len(s)], named)
txt=json.dumps(s); print("ids of unnamed in it",[v.id for v in vs if v.id in txt and v.name not in named])
g=[viewer_ships.graph_of(w,x["key"]) for x in s]; print("drawings beyond the table",set().union(*[TS.paths(x) for x in g if x])-TS.DRAWN)
