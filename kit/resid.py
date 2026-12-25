import numpy as np, json
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = 200_000_000
exec(open("chamfer.py").read().split("print(\"dark fraction\"")[0].replace("X0,Y0,X1,Y1=[int(v) for v in sys.argv[1].split(\",\")]","X0,Y0,X1,Y1=5800,2150,8100,3800"))
p=np.array(json.load(open("geo-affine-rade.json"))["affine"])
d=np.load("lab-brest-iroise.npz"); CL=d["CL"]/3600; CO=d["CO"]/3600; gr=d["ground"]; top=d["top"]
land=np.isfinite(gr)&(gr>top)
e=np.zeros_like(land); e[1:-1,1:-1]=land[1:-1,1:-1]&~(land[:-2,1:-1]&land[2:,1:-1]&land[1:-1,:-2]&land[1:-1,2:])
mpp=1/np.sqrt(abs(p[1]*p[5]-p[2]*p[4]))
areas={"Brest town to Le Portzic (N shore)":(48.355,48.39,-4.54,-4.47),"the Goulet, both shores":(48.33,48.37,-4.63,-4.54),
"Roscanvel peninsula, E side":(48.29,48.345,-4.55,-4.52),"Ile Longue":(48.29,48.32,-4.53,-4.49),"Le Fret to Lanveoc (S shore)":(48.27,48.30,-4.52,-4.43),
"Plougastel W shore":(48.33,48.38,-4.48,-4.43),"Camaret road":(48.27,48.30,-4.62,-4.56)}
for nm,(S,N,W,E) in areas.items():
    sel=e&(CL>=S)&(CL<=N)&(CO>=W)&(CO<=E); la,lo=CL[sel],CO[sel]
    Em=(lo+4.5)*K*CX; Nm=(la-LAT0)*K
    def dist(dx=0,dy=0):
        x=p[0]+p[1]*Em+p[2]*Nm-X0+dx; y=p[3]+p[4]*Em+p[5]*Nm-Y0+dy
        ok=(x>=0)&(x<D.shape[1]-1)&(y>=0)&(y<D.shape[0]-1); return D[y[ok].astype(int),x[ok].astype(int)]*mpp
    v=dist(); b=np.concatenate([dist(dx,dy) for dx,dy in ((25,0),(-25,0),(0,25),(0,-25))])
    print(f"{nm:38} pts {len(v):5}  median {np.median(v):4.0f} m  90% {np.percentile(v,90):4.0f} m   | shifted 220 m: median {np.median(b):4.0f} m 90% {np.percentile(b,90):4.0f} m")
