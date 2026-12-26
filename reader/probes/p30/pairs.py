# two ships who touch, the farther with a mark between LOW and HIGH, some of them with her taken out: pieces at natural size, shuffled, twelve to a sheet; the key apart.  pairs.py SEED N LOW HIGH OUT
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import random
rnd=random.Random(int(sys.argv[1])); N=int(sys.argv[2]); lo,hi=float(sys.argv[3]),float(sys.argv[4]); O=sys.argv[5]; kinds=["frigate","seventy-four","merchant brig","cutter"]
w=world(pos=(37.0,-0.5)); w.crewed_settings={"cap":12}
for i in range(4): put(w,kinds[i],"britain",at(w,120+4*i,900+230*i),"patrolling off Cartagena within 5 miles",name="S%d"%i)
w.run(61); b=ask(w,"38",deck=True)[1]; b["aim"]["turn_deg"]=60; got=[]; tries=0
while len(got)<N and tries<90:
    tries+=1; r=copy.deepcopy(b); ss=r["snapshot"]["ships"]; rnd.shuffle(ss); r["snapshot"]["ships"]=ss=ss[:2]; d=rnd.uniform(450,1200); a=60+rnd.uniform(-20,20)
    for s,t,q in ((ss[0],a,d),(ss[1],a+rnd.choice((-1,1))*rnd.uniform(.5,1.3)*math.degrees(24/d),d*rnd.uniform(1.4,3))): t=math.radians(t); s["at"]=[q*math.cos(t),q*math.sin(t)]+s["at"][2:]; s["heading"]=rnd.uniform(0,6.28)
    g=draw(r); f=g["record"]["gl"]["in_frame"]; st=f["strong"]
    if len(st)<2 or not lo<=st[1]<=hi or not (f["against"] or f["behind"]): continue
    alone=draw(without(r,ss[0]["key"])); D=np.abs(alone["img"][30:]-draw(without(r,"none"))["img"][30:]).max(2)>=8; ys,xs=np.nonzero(D); cx=int(min(max(xs.mean(),160),1119)); cy=int(min(max(ys.mean()+30,120),599)); box=(cx-160,cy-90,cx+160,cy+90)
    single=rnd.random()<.33; pic=alone if single else g; got.append((Image.fromarray(pic["img"].astype("uint8")).crop(box),dict(single=single,strong=st,said={k:f[k] for k in("shown","behind","against","far")})))
rnd.shuffle(got); W=Image.new("RGB",(3*330,4*190),"white"); K=open(O+"/pairs_%s.txt"%sys.argv[1],"w")
for i,(im,k) in enumerate(got[:12]): W.paste(im,((i%3)*330,(i//3)*190)); K.write(json.dumps([i+1,k])+"\n")
W.save(O+"/pairs_%s.png"%sys.argv[1]); print("made",len(got),"of",tries,"tried")
