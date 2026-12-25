import sys,os,json,math,numpy as np
root,out=sys.argv[1:3]; sys.path.insert(0,root); os.chdir(root)
from freesail.world.chart import load_chart
from freesail.world.geo import Position as P
from PIL import Image,ImageDraw
import yaml
c=load_chart("atlantic-east")
s,n,w,e=37.574,37.604,-0.999,-0.966; cs=0.5/3600; kx=math.cos(math.radians(37.59)); k=6
la=np.arange(s+cs/2,n,cs); lo=np.arange(w+cs/2,e,cs)
g=np.array([[(lambda d: np.nan if d is None else d)(c.depth_at(P(float(a),float(b)))) for b in lo] for a in la])
im=np.zeros(g.shape+(3,),np.uint8)
for t,col in ((-9999,(205,190,140)),(-0.6,(170,200,150)),(0,(215,232,248)),(2,(190,215,243)),(4,(165,205,240)),(7,(130,185,232)),(10,(105,165,222)),(14,(85,145,210)),(20,(65,120,195)),(28,(45,95,175))): im[g>t]=col
im=Image.fromarray(im[::-1]).resize((int(len(lo)*k*kx),len(la)*k),Image.NEAREST); d=ImageDraw.Draw(im)
X=lambda b:(b-w)/(e-w)*im.width; Y=lambda a:(n-a)/(n-s)*im.height
pts=json.load(open("/scratch/p147/carta/points.json"))
for q,col in (("shore",(220,0,0)),("frame",(150,0,150))): d.line([(X(b),Y(a)) for a,b in pts[q]+pts[q][:1]],fill=col,width=1)
for f in c.features.values():
    a,b=f.position.lat_deg,f.position.lon_deg
    if s<a<n and w<b<e: d.ellipse((X(b)-4,Y(a)-4,X(b)+4,Y(a)+4),outline=(255,0,0),width=2); d.text((X(b)+6,Y(a)-6),f.id,fill=(120,0,0))
p=yaml.safe_load(open("data/ports/cartagena.yaml"))
for q in ("outer_road","anchorage","mooring","shore"):
    a,b=p[q]["lat_deg"],p[q]["lon_deg"]; d.rectangle((X(b)-4,Y(a)-4,X(b)+4,Y(a)+4),outline=(0,0,0),width=2); d.text((X(b)-40,Y(a)+6),q,fill=(0,0,0))
for i in range(int(s*200),int(n*200)+2):
    a=i/200; d.line((0,Y(a),im.width,Y(a)),fill=(150,150,150)); d.text((2,Y(a)+1),"%.3f"%a,fill=(90,0,90))
for i in range(8):
    b=-1.0+0.005*i; d.line((X(b),0,X(b),im.height),fill=(150,150,150)); d.text((X(b)+2,2),"%.3f"%b,fill=(90,0,90))
im.save(out); print(im.size)
