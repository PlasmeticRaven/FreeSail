# the very same requests drawn by two trees' pages, under the land and off it: the answers and the pictures.  pages.py CLIENT_A CLIENT_B N
import sys,os,pathlib; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import random
rnd=random.Random(5); kinds=["frigate","seventy-four","merchant brig","cutter"]; w=world(pos=(37.565,-0.985)); w.crewed_settings={"cap":12}
for i in range(12): put(w,kinds[i%4],"britain",at(w,90+25+2.2*i,900+230*i),"patrolling off Cartagena within 5 miles",name="S%d"%i)
w.run(61); bs=[(True,ask(w,"38",deck=True)[1]),(False,ask(w,"38")[1])]; A,B=[Chromium(pathlib.Path(x)) for x in sys.argv[1:3]]; bad=0; seen=0
for n in range(int(sys.argv[3])):
    deck,b=bs[n%2]; r=copy.deepcopy(b); ss=r["snapshot"]["ships"]
    for s in ss: t=math.radians((38 if deck else 218)+rnd.uniform(-40,40)); d=rnd.uniform(150,4000); s["at"]=[d*math.cos(t),d*math.sin(t)]+s["at"][2:]; s["heading"]=rnd.uniform(0,6.28)
    x,y=[c.draw(copy.deepcopy(r),90.) for c in (A,B)]; f,g=[q["record"]["gl"]["in_frame"] for q in (x,y)]; same=f==g and x["png"]==y["png"]; bad+=not same; seen+=g["shown"]
    if not same: print(n,deck,"answers same",f==g,"png same",x["png"]==y["png"],f,g)
print("pictures",n+1,"ships shown",seen,"differ",bad); A.close(); B.close()
