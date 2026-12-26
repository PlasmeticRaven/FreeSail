# fresh pictures near the page's lines: ships standing clear, against one another, by our own gear, by the land, and none; shuffled, with a key kept apart.  blind.py SEED N OUT
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import random
from freesail.ui.painter import _about
rnd=random.Random(int(sys.argv[1])); N=int(sys.argv[2]); O=sys.argv[3]; M=1852.; kinds=["frigate","seventy-four","merchant brig","cutter"]; B={}
for name,kw in (("noon",{}),("dusk",dict(hour=19)),("coast",dict(pos=(37.53,-0.985)))):
    w=world(**({"pos":(37.0,-0.5)}|kw)); w.crewed_settings={"cap":12}
    for i in range(4): put(w,kinds[i],"britain",at(w,120+4*i,900+230*i),"patrolling off Cartagena within 5 miles",name="S%d"%i)
    w.submit("set plain sail"); w.run(200)
    for deck in (True,False): B[name,deck]=ask(w,"38",**({"deck":True} if deck else {}))[1]
jobs=[]
for n in range(N):
    sort=("clear","glass","pair","pair","gear","none","clear","orbit","land","pair")[n%10]; name=rnd.choice(("noon","noon","dusk")) if sort!="land" else "coast"; deck=sort!="orbit"; r=copy.deepcopy(B[name,deck]); ss=r["snapshot"]["ships"]; rnd.shuffle(ss); gl={"glass":rnd.choice((1,2))}.get(sort,0); mid=rnd.choice((40,60,120,300,330)) if sort!="land" else rnd.choice((285,295,300,310))
    if deck: r["aim"]["glass"]=gl; r["aim"]["turn_deg"]=mid
    else: mid=(r.get("facing") or 38)+180
    half=(30,3.6,1.5)[gl]
    def lay(s,b,d): t=math.radians(b); s["at"]=[d*math.cos(t),d*math.sin(t)]+s["at"][2:]; s["heading"]=rnd.uniform(0,6.28)
    a=mid+rnd.uniform(-half,half)*.8
    if sort=="none": ss=[]
    elif sort=="clear": ss=ss[:1]; lay(ss[0],a,rnd.uniform(1.6,3.4)*M)
    elif sort=="glass": ss=ss[:1]; lay(ss[0],a,rnd.uniform(*((4,6.2),(5,7))[gl-1])*M)
    elif sort=="land": ss=ss[:1]; lay(ss[0],a,rnd.uniform(1.5,6)*M)
    elif sort=="pair": ss=ss[:2]; d=rnd.uniform(500,1600); lay(ss[0],a,d); lay(ss[1],a+rnd.uniform(-1.4,1.4)*math.degrees(25/d),d*rnd.uniform(1.5,5))
    elif sort=="gear": ss=ss[:1]; r["aim"]["turn_deg"]=mid=rnd.choice((0,8,172,188)); lay(ss[0],mid+rnd.uniform(-20,20),rnd.uniform(500,4500))
    elif sort=="orbit": ss=ss[:1]; lay(ss[0],a,rnd.uniform(900,5000))
    r["snapshot"]["ships"]=ss; jobs.append((sort,name,deck,gl,r))
rnd.shuffle(jobs); K=open(O+"/key.txt","w")
for i,(sort,name,deck,gl,r) in enumerate(jobs):
    g=draw(r); f=g["record"]["gl"]["in_frame"] or {}; Image.fromarray(g["img"].astype("uint8")).save(O+"/b%02d.png"%i); K.write(json.dumps([i,sort,name,deck,gl,[round(math.hypot(*s["at"][:2])/M,2) for s in r["snapshot"]["ships"]],{k:f.get(k) for k in("shown","hidden","behind","against","land","far","untold","strong")},_about(f,deck,f.get("of") or 0)])+"\n")
K.close(); print("made",len(jobs))
