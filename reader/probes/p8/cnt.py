import sys; sys.path.insert(0,sys.argv[1]); from fleet import *
import tests.test_picture_gl as T
from freesail.ui.server import Driver, create_app
for n in (14,3):
    w=T._world(12); w.run(60); fleet(w,n,cap=0,where="Cartagena"); w.run(61); d=Driver(w); k=T._Kept(); p=create_app(d,canvas=k,picture="webgl").state.painter
    rng=sorted
    for c in (0,None,3,8,10,12,40):
        w.crewed_settings={} if c is None else {"cap":c}; got=[]
        for m in (2,14,None):
            d.ships_most=m; p.paint_for(w,T._seat(w),T.SHIP,"90","now"); a=k.asked.pop(); s=a["snapshot"]["ships"]; r=[x["range_m"] for x in s]
            got.append((len(s),len(a["graphs"]),r==sorted(r))); 
        d.ships_most=14; allr=sorted(x["range_m"] for x in d.snapshot()["ships"])
        print("sight",n,"cap",c,"picture",got,"nearest",r==allr[:len(r)])
