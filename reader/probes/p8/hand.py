import sys; sys.path.insert(0,sys.argv[1]); from fleet import *
import tests.test_picture_gl as T, json
from freesail.ui.server import Driver, create_app
from freesail.agents import pictures as PP
from freesail.api import sail_keys
w=T._world(12); w.run(60); vs=fleet(w,12,cap=12,where="Cartagena"); w.run(121)
d=Driver(w); d.ships_most=12; k=T._Kept(); p=create_app(d,canvas=k,picture="webgl").state.painter
page=d.snapshot()["ships"]; far=[s["key"] for s in page[4:]]
for v in (T.SHIP,PP.CHART):
    p.paint_for(w,T._seat(w),v,"90","now"); a=k.asked[-1]; s=a["snapshot"]
    where=[f for f,x in {**{("snapshot."+q):y for q,y in s.items()},**{q:y for q,y in a.items() if q!="snapshot"}}.items() if any(q in json.dumps(x,default=str) for q in far)]
    print(v,"page",len(page),"handed",len(s["ships"]),"graphs",len(a.get("graphs") or {}),"a fifth-on ship's key found in",where)
st=s["strangers"]; print(json.dumps((st.get("items") or st)[5] if isinstance(st,dict) else st[5],default=str)[:500])
