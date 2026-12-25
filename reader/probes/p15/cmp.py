import pickle,numpy as np
from PIL import Image
D="/tmp/probes/p15/"
N={};O={}
for k in "01": N.update(pickle.load(open(D+"dn_new_%s.pkl"%k,"rb"))); O.update(pickle.load(open(D+"dn_old_%s.pkl"%k,"rb")))
r=[]
for k in N: d=(np.abs(N[k][30:].astype(int)-O[k][30:].astype(int)).max(2)>12).mean(); r.append((round(float(d)*100,1),k))
r.sort(reverse=True); print("changed views",sum(x[0]>1 for x in r),"of",len(r),r[:14])
sel=[x[1] for x in r[:8]]; im=Image.new("RGB",(1280,8*180//1))
for i,k in enumerate(sel):
    im.paste(Image.fromarray(O[k]).resize((320,180)),((i%2)*640,(i//2)*180)); im.paste(Image.fromarray(N[k]).resize((320,180)),((i%2)*640+320,(i//2)*180))
im.crop((0,0,1280,720)).save(D+"c1.png")
ks=[k for k in N if k[2]==-80 and k[1] in(0,)]+[k for k in N if k[2]==-50 and k[1]==0]; im=Image.new("RGB",(1280,144*6))
for i,k in enumerate(ks[:42]): im.paste(Image.fromarray(N[k]).resize((183,103)),((i%7)*183,(i//7)*103))
im.save(D+"c2.png"); print([k[0] for k in ks[:21]])
ks=[k for t in (90,180,270) for k in N if k[2] in (-50,) and k[1]==t]; im=Image.new("RGB",(1281,9*103))
for i,k in enumerate(ks[:63]): im.paste(Image.fromarray(N[k]).resize((183,103)),((i%7)*183,(i//7)*103))
im.save(D+"c3.png")
