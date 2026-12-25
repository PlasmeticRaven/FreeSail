from meas import *
from freesail.ui.painter import _about
import random
w=world(pos=(37.0,-0.5)); print("cap words"); r=random.Random(4); K=["frigate","merchant brig","cutter","brig-sloop","seventy-four","frigate"]
for i in range(8): put(w,K[i%6],"britain",at(w,45*i+r.uniform(-15,15),r.uniform(500,6000)),"patrolling off Cartagena within 5 miles",name="S%d"%i)
for o in ("set the topsails","set the courses","set the main topsail","make sail"): print(o,w.submit(o).kind)
w.run(400)
def go(face,**a):
    pic,req=ask(w,face,**a); g=draw(req); fr=g["record"]["gl"]["in_frame"]; g0=draw(without(req)); n=0; per=[]
    for s in req["snapshot"]["ships"]:
        gi=draw(without(req,s["key"])); D=np.abs(gi["img"][30:]-g["img"][30:]).max(2)>6; per.append((round(math.degrees(math.atan2(s["at"][1],s["at"][0]))%360),round(s["range_m"]),int(D.sum()))); n+=D.sum()>3
    print(face,a,_about(fr,bool(a.get("deck"))),"| seen by pixels",int(n),"of",len(per),[p for p in per if p[2]],flush=True); save(g,"cnt_%s_%s"%(face,"d" if a else "o"))
for f in sys.argv[1:]: go(f[1:],**({"deck":True} if f[0]=="d" else {}))
