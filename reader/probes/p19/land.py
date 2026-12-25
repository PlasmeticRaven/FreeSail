# dusk at the edge, and what is said when the land is in the way
from edge import *
from edge import _about
for hour,mi in ():
    for gl,d in (("none",2500),("none",4000),("low",6000),("high",9000)):
        w=world(pos=(37.0,-0.5),hour=hour,minute=mi); put(w,"frigate","france",at(w,130,d),"patrolling off Cartagena within 5 miles",name="Fly"); w.run(60)
        m=ask(w,"0",deck=True)
        if isinstance(m,str) or not m[1]["snapshot"]["ships"]: print("dusk %d:%02d"%(hour,mi),gl,d,"not in sight"); continue
        look("dusk%d%02d_%s%d"%(hour,mi,gl,d),w,"%.2f"%(brg(w)+{"none":9,"low":2,"high":.8}[gl]),deck=True,**({} if gl=="none" else {"glass":gl}))
# a real scene: a ship close under the far side of the land
w=world(pos=(37.45,-0.98)); w.run(60); c=w.chart; print("elevations north, by 500 m:",[round(c.elevation_at(destination(w.position,0,d)) or 0) for d in range(8000,24000,1000)])
put(w,"frigate","france",at(w,0,5000),"patrolling off Cartagena within 5 miles",name="Fly"); w.run(60)
for gl in (0,1):
  for dist in (5000,14000,17000,20000,24000):
    pic,req=ask(w,"270",deck=True); r=copy.deepcopy(req); r["aim"].update(glass=gl,turn_deg=270); s=r["snapshot"]["ships"][0]; s["at"]=[0.,-float(dist)]+s["at"][2:]; s["heading"]=0.
    if "range_m" in s: s["range_m"]=dist
    r2=copy.deepcopy(r); r2["coast"]=None
    g=draw(r); g2=draw(r2); f=g["record"]["gl"]["in_frame"]; f2=g2["record"]["gl"]["in_frame"]; print("glass",gl,"dist",dist,"with land",f["shown"],f["hidden"],f["behind"],f["far"],f["strong"],"without land",f2["shown"],f2["strong"],"|",_about(f,True,1),flush=True); save(g,"land_%d_%d"%(gl,dist))
