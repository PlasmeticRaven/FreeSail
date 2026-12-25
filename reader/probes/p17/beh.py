from meas import *
from freesail.ui.painter import _about
w=world(pos=(37.0,-0.5)); put(w,"seventy-four","britain",at(w,130,700),"patrolling off Cartagena within 5 miles",name="Near"); put(w,"cutter","britain",at(w,130,1500),"patrolling off Cartagena within 5 miles",name="Far"); w.run(60)
pic,req=ask(w,"43",deck=True)
for far,gl in ((1.4,0),(1.4,1),(2.4,0)):
    r=copy.deepcopy(req); s=r["snapshot"]["ships"]; r["aim"].update(glass=gl,turn_deg=math.degrees(math.atan2(480.,520.))); s[0]["at"]=[520.,480.]; s[1]["at"]=[520*far,480*far]; s[0]["heading"]=math.atan2(480.,520.)+1.5708
    g=draw(r); D=np.abs(g["img"][30:]-draw(without(r,s[1]["key"]))["img"][30:]).max(2)>=8; ys,xs=np.nonzero(D); print("cutter at %.1f times the 74's distance, glass %d:"%(far,gl),"her px",len(xs),(xs.min(),xs.max(),ys.min()+30,ys.max()+30) if len(xs) else "",{k:v for k,v in g["record"]["gl"]["in_frame"].items()},"|",_about(g["record"]["gl"]["in_frame"],True,2)); save(g,"beh_%s_%d"%(far,gl))
