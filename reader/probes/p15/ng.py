from far import *
w=world(pos=(37.0,-0.5),glass=False); put(w,"brig-sloop","france",at(w,130,9000),"patrolling off Cartagena within 5 miles",name="Fly"); w.run(60)
e=w.submit("make her out"); print(e.kind,e.text[:200]); pic,req=ask(w,"",deck=True,focused_on="the sail"); print(pic.words()[:260]); g=draw(req); D=np.abs(g["img"][30:]-draw(without(req))["img"][30:]).max(2)>4; print(int(D.sum()))
import freesail.agents.tools as T
# rough weather: heel, sea, night
w=world(pos=(37.0,-0.5),wind_speed_kn=30.,wind_from_deg=0.); put(w,"frigate","france",at(w,130,1200),"patrolling off Cartagena within 5 miles",name="Fly"); print(w.submit("set the topsails").kind); w.run(1500)
for f,a in (("",dict(deck=True,focused_on="the frigate")),("",dict(deck=True)),("230",{})):
    m=ask(w,f,**a)
    if isinstance(m,str): print(m); continue
    pic,req=m; g=draw(req); s=req["snapshot"]["ships"]; print(f,a,"heel %.1f"%math.degrees(req["snapshot"]["ship"]["heel"]),"bytes",g["bytes"],"%.2f s"%g["wall"],g["img"].shape,g["record"]["gl"]["in_frame"],(g["record"].get("gl") or {}).get("roll")); save(g,"rough_%s%d"%(f,len(a)))
