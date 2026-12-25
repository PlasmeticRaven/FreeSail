from edge import *
from edge import _about
w=world(pos=(37.545,-0.985)); put(w,"cutter","france",at(w,180,1500),"patrolling off Cartagena within 5 miles",name="Fly"); w.run(60)
pic,req=ask(w,"270",deck=True); tops=[]
for t in range(200,345,12):
    r=without(req); r["aim"].update(glass=0,turn_deg=t); r2=copy.deepcopy(r); r2["coast"]=None
    D=np.abs(draw(r)["img"][30:]-draw(r2)["img"][30:]).max(2)>3; ys=np.nonzero(D[:,560:720].any(1))[0]; tops.append((int(ys.min()) if len(ys) else 999,t))
print("top of the land by bearing",tops); t=min(tops)[1]
for dist in (3000,5000,7000,9000):
  for gl in (0,1):
    r=copy.deepcopy(req); r["aim"].update(glass=gl,turn_deg=t); a=math.radians(t); s=r["snapshot"]["ships"][0]; s["at"]=[dist*math.cos(a),dist*math.sin(a)]+s["at"][2:]; s["heading"]=0.
    if "range_m" in s: s["range_m"]=dist
    r2=copy.deepcopy(r); r2["coast"]=None
    g=draw(r); g2=draw(r2); f=g["record"]["gl"]["in_frame"]; f2=g2["record"]["gl"]["in_frame"]; print("glass",gl,"dist",dist,"with land",f["shown"],f["hidden"],f["behind"],f["far"],f["strong"],"without land",f2["shown"],f2["strong"],"|",_about(f,True,1),flush=True); save(g,"land3_%d_%d"%(gl,dist))
