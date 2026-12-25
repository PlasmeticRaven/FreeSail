# the cutter 2.4 times off behind the 74 by the eye: is the 8,710 hers, or flicker?
from edge import *
sys.argv=[sys.argv[0]]
w=world(pos=(37.0,-0.5)); put(w,"seventy-four","britain",at(w,130,700),"patrolling off Cartagena within 5 miles",name="Near"); put(w,"cutter","britain",at(w,130,1500),"patrolling off Cartagena within 5 miles",name="Far"); put(w,"cutter","britain",at(w,130,2500),"patrolling off Cartagena within 5 miles",name="Post"); w.run(60)
pic,req=ask(w,"43",deck=True); th=math.atan2(480.,520.)
s=req["snapshot"]["ships"]; req["aim"].update(glass=0,turn_deg=math.degrees(th)); s[0]["at"]=[520.,480.]; s[1]["at"]=[520*2.4,480*2.4]; s[0]["heading"]=th+1.5708; s[2]["at"]=[12000*math.cos(th+1.2),12000*math.sin(th+1.2)]
r=copy.deepcopy(req); r["snapshot"]["ships"]=s[:2]
for tag,q in (("as it is",r),("depth held",req)):
    g=draw(q); D=np.abs(g["img"][30:]-draw(without(q,s[1]["key"]))["img"][30:]).max(2); ys,xs=np.nonzero(D>=8); print(tag,"page",g["record"]["gl"]["in_frame"]["strong"],"px",len(xs),"near her",[(int(x),int(y)+30,int(D[y,x])) for x,y in zip(xs,ys) if y<400][:24]); 
Image.fromarray(g["img"][330:390,600:720].astype("uint8")).resize((1200,600),0).save("/tmp/probes/p19/img/beh3.png")
