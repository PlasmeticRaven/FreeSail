# the join's drawing, the hotfix's (7a04c070's term) and one whose depth is worked out at each pixel, close to the eye in the orbit and on deck: where is each wrong?  exact.py JOIN HOTFIX EXACT OUT SHIPS...  (three client folders)
import sys,os,pathlib; sys.path.insert(0,'/tmp/probes/p28')
from lib import *
C={k:Chromium(pathlib.Path(d)) for k,d in zip(('join','hot','exact'),sys.argv[1:4])}; tot={}; out=pathlib.Path(sys.argv[4])
def img(g): raw=base64.b64decode(g["png"].split(",")[1]); return np.asarray(Image.open(io.BytesIO(raw)).convert("RGB"),dtype=float)[30:]
for ship in sys.argv[5:]:
    w=world(ship=ship,hour=10,pos=(37.0,-0.5)); w.submit("set plain sail"); w.run(1500)
    for deck in (True,False):
        g=ask(w,"60",**({"deck":True} if deck else {}))
        if isinstance(g,str): print(ship,deck,g); continue
        r0=g[1]; best=(0,None)
        for k in range(8):
            r=copy.deepcopy(r0)
            if deck: r["aim"]["turn_deg"]=45*k
            else: r["facing"]=45*k; r["orbit"]["zoom"]=.15; r["orbit"]["tilt_deg"]=(-5,10,30)[k%3]
            im={n:img(c.draw(copy.deepcopy(r),90.)) for n,c in C.items()}; J=np.abs(im['join']-im['exact']).max(2)>=24; H=np.abs(im['hot']-im['exact']).max(2)>=24
            t=tot.setdefault(deck,[0,0,0]); t[0]+=J.size; t[1]+=int((J&~H).sum()); t[2]+=int((H&~J).sum()); print(ship,'deck' if deck else 'orbit',45*k,'join alone wrong',int((J&~H).sum()),'hotfix alone',int((H&~J).sum()),'both',int((J&H).sum()),flush=True)
            if J.sum()>best[0]: best=(int(J.sum()),k,im)
        if best[1] is not None:
            for n,i in best[2].items(): Image.fromarray(i.astype('uint8')).save(out/f"ex_{ship}_{'deck' if deck else 'orbit'}_{n}.png")
print({('deck' if k else 'orbit'):v for k,v in tot.items()}); [c.close() for c in C.values()]
