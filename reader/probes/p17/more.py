from meas import *
from freesail.ui.painter import _about, Painter
import pickle
P17="/tmp/probes/p17/"
if "behind" in sys.argv:
    w=world(pos=(37.0,-0.5)); put(w,"seventy-four","britain",at(w,130,700),"patrolling off Cartagena within 5 miles",name="Near"); put(w,"cutter","britain",at(w,130,1500),"patrolling off Cartagena within 5 miles",name="Far"); w.run(60)
    pic,req=ask(w,"43",deck=True); s=req["snapshot"]["ships"]; s[0]["at"]=[520.,480.]; s[1]["at"]=[520*2.4,480*2.4+15]; s[0]["heading"]=s[0]["heading"]*0+1.5708+.75
    for gl in (0,1,2):
        r=copy.deepcopy(req); r["aim"]["glass"]=gl; r["aim"]["turn_deg"]=math.degrees(math.atan2(480.,520.)); g=draw(r); g1=draw(without(r,s[1]["key"])); print("cutter behind the 74, glass",gl,"cutter's px",int((np.abs(g["img"][30:]-g1["img"][30:]).max(2)>=8).sum()),g["record"]["gl"]["in_frame"],"|",_about(g["record"]["gl"]["in_frame"],True,2)); save(g,"behind%d"%gl)
if "many" in sys.argv:
    from freesail.world import crews
    w=world(pos=(37.0,-0.5)); w.crewed_settings={"cap":12}
    for i in range(14): put(w,["frigate","seventy-four","merchant brig","cutter"][i%4],"britain",at(w,90+25+2.2*i,900+230*i),"patrolling off Cartagena within 5 miles",name="S%d"%i)
    w.run(61); p=Painter(gl=True,orbit=ORBIT); print("the painter waits",p.gl_wait_s,"s")
    for f,a in (("38",dict(deck=True)),("38",dict(deck=True)),("220",{}),("38",dict(deck=True,glass="low"))):
        t=time.time(); m=p.paint_for(w,seat(w),SHIP,f,"now","",a or None); print(f,a,"%.1f s"%(time.time()-t),(m if isinstance(m,str) else m.about)[:330],p.last_fault,flush=True)
        if isinstance(m,str): time.sleep(12)
    p.close()
if "save" in sys.argv:
    w=world(pos=(37.0,-0.5)); put(w,"frigate","britain",at(w,130,900),"patrolling off Cartagena within 5 miles",name="Near"); w.run(60); pickle.dump([ask(w,f,**a)[1] for f,a in (("48",dict(deck=True)),("220",{}),("44",dict(deck=True,glass="high")))],open(P17+"req.pkl","wb"))
if "draw" in sys.argv: pickle.dump([draw(r)["img"] for r in pickle.load(open(P17+"req.pkl","rb"))],open(P17+"img_%s.pkl"%sys.argv[2],"wb"))
if "cmp" in sys.argv:
    a,b,c=(pickle.load(open(P17+"img_%s.pkl"%k,"rb")) for k in ("new","new2","old"))
    for i in range(3): print("picture",i,"new against old: pixels over 8:",int((np.abs(a[i]-c[i]).max(2)>=8).sum()),"| new against itself:",int((np.abs(a[i]-b[i]).max(2)>=8).sum()))
