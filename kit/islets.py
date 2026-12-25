import numpy as np, json
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = 200_000_000
exec(open("trims.py").read().split("P={}")[0].split("import numpy as np, yaml, glob")[1].replace("from scipy import ndimage",""))
LAT0=48.35; K=111195.0; CX=np.cos(np.radians(LAT0))
p=np.array(json.load(open("geo-affine-rade.json"))["affine"])
def px(la,lo):
    Em=(lo+4.5)*K*CX; Nm=(la-LAT0)*K; return p[0]+p[1]*Em+p[2]*Nm, p[3]+p[4]*Em+p[5]*Nm
d=np.load("lab-brest-iroise.npz"); CL=d["CL"]/3600; CO=d["CO"]/3600; g=d["ground"]; top=d["top"]
sub=(slice(None),slice(None))
land=np.isfinite(g)&(g>top+1)
win=(CL>48.27)&(CL<48.40)&(CO>-4.66)&(CO<-4.40)
lab,n=ndimage.label(land&win)
sizes=np.bincount(lab.ravel())
isl=[k for k in range(1,n+1) if 3<=sizes[k]<=4000]
out=[]
im=Image.open("sheet/full.png").convert("RGB")
crops=[]
for k in isl:
    m=lab==k; la,lo=CL[m].mean(),CO[m].mean()
    x,y=px(la,lo); out.append((k,int(sizes[k]),round(la,5),round(lo,5),int(x),int(y)))
for k,s,la,lo,x,y in sorted(out,key=lambda t:-t[1])[:16]:
    c=im.crop((x-150,y-150,x+150,y+150)); dr=ImageDraw.Draw(c)
    dr.line((150-8,150,150+8,150),fill=(255,0,0),width=2); dr.line((150,150-8,150,150+8),fill=(255,0,0),width=2)
    for t in range(0,300,50): dr.line((t,0,t,4),fill=(0,0,255)); dr.line((0,t,4,t),fill=(0,0,255))
    dr.text((4,286),f"{k} n={s} {la},{lo}",fill=(0,0,200))
    crops.append(c); print(k,s,la,lo,x,y)
M=Image.new("RGB",(1200,1200),"white")
for i,c in enumerate(crops): M.paste(c,((i%4)*300,(i//4)*300))
M.save("sheet/islets.png")
