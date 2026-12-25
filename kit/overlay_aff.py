import numpy as np, json, sys
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = 200_000_000
LAT0=48.35; K=111195.0; CX=np.cos(np.radians(LAT0))
f=json.load(open(sys.argv[1])); p=np.array(f["affine"])
def px(la,lo):
    Em=(lo+4.5)*K*CX; Nm=(la-LAT0)*K; return p[0]+p[1]*Em+p[2]*Nm, p[3]+p[4]*Em+p[5]*Nm
d=np.load("lab-brest-iroise.npz"); CL=d["CL"]/3600; CO=d["CO"]/3600; g=d["ground"]; top=d["top"]; el=d["el"]; lab=d["lab"]
land=np.isfinite(g)&(g>top)
def edge(m):
    e=np.zeros_like(m); e[1:-1,1:-1]=m[1:-1,1:-1]&~(m[:-2,1:-1]&m[2:,1:-1]&m[1:-1,:-2]&m[1:-1,2:]); return e
x0,y0,x1,y1=[int(v) for v in sys.argv[2].split(",")]; sc=float(sys.argv[3])
im=Image.open("sheet/full.png").convert("RGB").crop((x0,y0,x1,y1))
im=im.resize((int((x1-x0)/sc),int((y1-y0)/sc)))
dr=ImageDraw.Draw(im)
layers=[(edge(land),(230,0,0))]
if len(sys.argv)>5:
    bid=int(sys.argv[5]); layers.append((lab==bid,(0,170,0)))
for m,col in layers:
    ii,jj=np.where(m)
    X,Y=px(CL[ii,jj],CO[ii,jj])
    for x,y in zip(X,Y):
        if x0<=x<x1 and y0<=y<y1: dr.point(((x-x0)/sc,(y-y0)/sc),fill=col)
im.save(sys.argv[4])
