import sys,os,math,re; root="/home/user/wt-h2"; sys.path.insert(0,root); os.chdir(root)
import numpy as np
from PIL import Image, ImageDraw
from freesail.world.chart import load_chart
from freesail.world.geo import destination as dp
from freesail.core.world import Position
c=load_chart("atlantic-east"); T=open("/tmp/claude-0/s/090418368502/scratchpad/p147/f352/place.txt").read().split("== ")[1:]
cells=[]; half=float(sys.argv[2]) if len(sys.argv)>2 else 800; want=sys.argv[3].split(",") if len(sys.argv)>3 else None; N=int(sys.argv[4]) if len(sys.argv)>4 else 70; px=int(sys.argv[5]) if len(sys.argv)>5 else 350
for t in T:
    fid=t.split(":")[0]
    if want and fid not in want: continue
    p=c.features[fid].position; ky=111200; kx=111320*math.cos(math.radians(p.lat_deg)); st=2*half/N
    im=np.zeros((N,N,3),np.uint8)
    for j in range(N):
        for i in range(N):
            d=c.depth_at(Position(p.lat_deg+(half-(j+.5)*st)/ky,p.lon_deg+(-half+(i+.5)*st)/kx))
            im[j,i]=(255,255,255) if d is None else (225,205,160) if d<-3 else (190,200,140) if d<0 else (90,140,210) if d<3.6 else (130,175,225) if d<6 else (175,210,240) if d<12 else (205,228,246) if d<25 else (238,246,253)
    I=Image.fromarray(im).resize((px,px),0); d=ImageDraw.Draw(I); q=lambda la,lo:(px/2+(lo-p.lon_deg)*kx/half*px/2,px/2-(la-p.lat_deg)*ky/half*px/2)
    def dot(la,lo,col,R): 
        x,y=q(la,lo); r=R/half*px/2; d.ellipse((x-r,y-r,x+r,y+r),outline=col); d.ellipse((x-3,y-3,x+3,y+3),fill=col)
    dot(p.lat_deg,p.lon_deg,(200,0,0),100)
    for m,col in zip(re.findall(r"swing (\d+): \d+ m \w+: ([\d.-]+) ([\d.-]+)",t),((0,120,0),(120,0,160))): dot(float(m[1]),float(m[2]),col,float(m[0]))
    for k,f in c.features.items():
        x,y=q(f.position.lat_deg,f.position.lon_deg)
        if 0<x<px and 0<y<px and k!=fid: d.point((x,y),0); d.rectangle((x-1,y-1,x+1,y+1),fill=0); d.text((x+4,y-5),k[:22],fill=(60,60,60))
    d.text((4,4),fid,fill=0); d.rectangle((0,0,px-1,px-1),outline=0); cells.append(I)
n=int(math.ceil(math.sqrt(len(cells)))); W=Image.new("RGB",(n*px,math.ceil(len(cells)/n)*px),"white")
for i,I in enumerate(cells): W.paste(I,((i%n)*px,(i//n)*px))
W.save(sys.argv[1]); print(W.size)
