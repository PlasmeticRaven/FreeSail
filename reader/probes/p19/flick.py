# a ship wholly behind another: does the flicker of the near one's edges, when the farthest is taken away, pass for her?
from edge import *
from edge import _about
def solid(D):
    m=D>=8; b=m[:-1,:-1]&m[1:,:-1]&m[:-1,1:]&m[1:,1:]; k=np.zeros_like(m); k[:-1,:-1]|=b; k[1:,:-1]|=b; k[:-1,1:]|=b; k[1:,1:]|=b; return float((D**2*(m&k)).sum())
w=world(pos=(37.0,-0.5)); put(w,"seventy-four","britain",at(w,130,700),"patrolling off Cartagena within 5 miles",name="Near"); put(w,"cutter","britain",at(w,130,1500),"patrolling off Cartagena within 5 miles",name="Far"); put(w,"cutter","britain",at(w,130,2500),"patrolling off Cartagena within 5 miles",name="Post"); w.run(60)
pic,req=ask(w,"43",deck=True); th=math.atan2(480,520.)
def place(s,d,th,h):
    s["at"]=[d*math.cos(th),d*math.sin(th)]+s["at"][2:]; s["heading"]=h
    if "range_m" in s: s["range_m"]=d
n=bad=0
for near in (250,500,900):
  for f in (1.5,3,6,10):
    for gl in (0,1,2):
      for tw in (1.5708,1.0):
        if near*f>9000: continue
        r=copy.deepcopy(req); ss=r["snapshot"]["ships"]; r["aim"].update(glass=gl,turn_deg=math.degrees(th)); place(ss[0],near,th,th+tw); place(ss[1],near*f,th,th+.4)
        r["snapshot"]["ships"]=ss[:2]; g=draw(r); fr=g["record"]["gl"]["in_frame"]
        q=copy.deepcopy(r); post=copy.deepcopy(ss[2]); place(post,12000,th+1.2,0.); post["key"]="post"; q["snapshot"]["ships"].append(post)
        clean=solid(np.abs(draw(q)["img"][30:]-draw(without(q,ss[1]["key"]))["img"][30:]).max(2)); st=fr["strong"]; n+=1; wrong=(fr["shown"]==2)!=(clean>=20000); bad+=wrong
        print("74 at",near,"cutter at",round(near*f),"glass",gl,"tw",tw,"page's marks",st,"her clean mark %.0f"%clean,{k:fr[k] for k in ("shown","hidden","behind","far")},"!!" if wrong else "",flush=True)
        if wrong: save(g,"fl_%d_%d_%d_%s"%(near,near*f,gl,tw))
print("wrong",bad,"of",n)
