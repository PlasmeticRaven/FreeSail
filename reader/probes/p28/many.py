# many pictures, orbit and deck, glass and none, ships near and far, day, dusk, night, haze, a coast: what the page says of who is in each, with a hash of the picture.  Run on two trees and laid together.  many.py SEED N OUT
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import random,hashlib
rnd=random.Random(int(sys.argv[1])); N=int(sys.argv[2]); out=open(sys.argv[3],'w'); kinds=["frigate","seventy-four","merchant brig","cutter"]
bases=[]
for name,kw in (("day",{}),("dusk",dict(hour=19,minute=20)),("night",dict(hour=23)),("coast",dict(pos=(37.565,-0.985)))):
    w=world(**({"pos":(37.0,-0.5)}|kw)); w.crewed_settings={"cap":12}
    for i in range(12): put(w,kinds[i%4],"britain",at(w,90+25+2.2*i,900+230*i),"patrolling off Cartagena within 5 miles",name="S%d"%i)
    w.run(61)
    for deck in (True,False):
        g=ask(w,"38",**({"deck":True} if deck else {})); print(name,deck,g if isinstance(g,str) else 'ok',flush=True)
        if not isinstance(g,str): bases.append((name,deck,g[1]))
for n in range(N):
    name,deck,b=bases[n%len(bases)]; r=copy.deepcopy(b); ss=r["snapshot"]["ships"]; k=rnd.choice((1,2,5,12)); gl=rnd.choice((0,1,2)) if deck else 0; half=(38,4.5,1.8)[gl]
    rnd.shuffle(ss); r["snapshot"]["ships"]=ss=ss[:k]; mid=38
    if deck: r["aim"]["glass"]=gl; r["aim"]["turn_deg"]=mid
    for s in ss:
        t=math.radians((mid if deck else mid+180)+rnd.uniform(-half*1.15,half*1.15)); d=rnd.uniform(*((150,3500),(900,8000),(2000,12000))[gl]); s["at"]=[d*math.cos(t),d*math.sin(t)]+s["at"][2:]; s["heading"]=rnd.uniform(0,6.28)
        if "range_m" in s: s["range_m"]=d
    g=draw(r); G=g["record"]["gl"]; row=dict(n=n,scene=name,deck=deck,glass=gl,ships=k,in_frame=G.get("in_frame"),drawn=G.get("drawn"),lost=G.get("lost"),img=hashlib.sha256(g["img"].astype('uint8').tobytes()).hexdigest()[:12],cmp=G.get("cmp"),wall=round(g["wall"],1)); out.write(json.dumps(row)+"\n"); out.flush()
