from lib import *
w=world(); put(w,"merchant brig","britain",at(w,130,1300),"patrolling off Cartagena within 5 miles"); w.run(60)
for n,f,a in (("orb220","220",{}),("deck0","",dict(deck=True)),("deck40","40",dict(deck=True)),("deckbrig","",dict(deck=True,focused_on="the brig")),("deckbrig20","",dict(deck=True,focused_on="the brig",glass="high")),("orbfoc","",dict(focused_on="the brig"))):
    m=ask(w,f,**a)
    if isinstance(m,str): print(n,m); continue
    pic,req=m; g=draw(req); save(g,n); print(n,g["img"].shape,g["bytes"],"%.2f s"%g["wall"],json.dumps({k:v for k,v in g["record"].items() if k!="colours"})[:900]); print("  aim",req.get("aim"),[(s["key"],s["at"],s["range_m"]) for s in req["snapshot"]["ships"]])
