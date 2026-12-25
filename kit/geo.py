import numpy as np, json, sys
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = 200_000_000
LAT0=48.35; K=111195.0; CX=np.cos(np.radians(LAT0))
def to_m(la,lo): return np.array([(lo+4.5)*K*CX,(la-LAT0)*K])
def fit(pairs):
    # similarity: [E,N] = s*R*[x,-y] + t ; solve complex: z = a*w + b, w = x - i*y
    W=np.array([complex(x,-y) for (x,y),_ in pairs]); Z=np.array([complex(*to_m(*ll)) for _,ll in pairs])
    A=np.vstack([W,np.ones_like(W)]).T; (a,b),*_=np.linalg.lstsq(A,Z,rcond=None)
    res=np.abs(A@np.array([a,b])-Z)
    return a,b,res
def sheet_of(la,lo,a,b):
    z=complex(*to_m(la,lo)); w=(z-b)/a; return w.real,-w.imag
pairs=json.load(open(sys.argv[1]))
a,b,res=fit([(tuple(p["px"]),tuple(p["ll"])) for p in pairs])
print("scale m/px",abs(a),"turn deg",np.degrees(np.angle(a)))
for p,r in zip(pairs,res): print(f"  {p['name']:12} residual {r:6.0f} m")
json.dump({"a":[a.real,a.imag],"b":[b.real,b.imag]},open("geo-fit.json","w"))
# overlay the model's shore (ground over the highest tide) and the chart's shore (el>=0)
d=np.load("lab-brest-iroise.npz"); CL=d["CL"]/3600; CO=d["CO"]/3600; g=d["ground"]; top=d["top"]; el=d["el"]
land=np.isfinite(g)&(g>top); cl=np.isfinite(el)&(el>=0)
def edge(m): 
    e=np.zeros_like(m); e[1:-1,1:-1]=m[1:-1,1:-1]&~(m[:-2,1:-1]&m[2:,1:-1]&m[1:-1,:-2]&m[1:-1,2:]); return e
im=Image.open("sheet/full.png").convert("RGB")
x0,y0,x1,y1=[int(v) for v in sys.argv[2].split(",")]
c=im.crop((x0,y0,x1,y1)); dr=ImageDraw.Draw(c)
for m,col in ((edge(land),(255,0,0)),(edge(cl),(0,120,255))):
    ii,jj=np.where(m)
    for la,lo in zip(CL[ii,jj],CO[ii,jj]):
        x,y=sheet_of(la,lo,a,b)
        if x0<=x<x1 and y0<=y<y1: dr.point((x-x0,y-y0),fill=col)
for p in pairs:
    x,y=p["px"]; dr.ellipse((x-x0-6,y-y0-6,x-x0+6,y-y0+6),outline=(0,160,0),width=2)
c=c.resize(((x1-x0)//int(sys.argv[3]),(y1-y0)//int(sys.argv[3])))
c.save(sys.argv[4])
