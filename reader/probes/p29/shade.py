# her masts' and yards' shadows while her boat tows in a seaway: the page as joined beside a copy in which the spars' shadows are not given the boat's float.  shade.py CLIENT_A CLIENT_B OUTDIR [SECONDS]
import sys,os,pathlib; sys.path.insert(0,'/tmp/probes/p28')
from lib import *
from freesail.world.boats import put_in_tow
A,B,O=pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]),sys.argv[3]
w=world(ship=sys.argv[4] if len(sys.argv)>4 else "frigate-36",hour=10,pos=(37.0,-0.5),wind_speed_kn=24.,sea=True); w.submit("set plain sail"); w.run(3000); print(put_in_tow(w.ship)); 
CA,CB=Chromium(A),Chromium(B)
for sec in range(4):
    w.run(7); g=ask(w,"60"); r=g[1]; s=r["snapshot"]; print([ (b.get('id'),b.get('place')) for b in s['boats']],str(s.get("seaway"))[:260])
    x,y=[c.draw(copy.deepcopy(r),90.) for c in(CA,CB)]; im=[]
    for q in(x,y): raw=base64.b64decode(q["png"].split(",")[1]); im.append(np.asarray(Image.open(io.BytesIO(raw)).convert("RGB"),dtype=float))
    D=np.abs(im[0]-im[1]).max(2); print(sec,'pixels changed',int((D>=8).sum()),'greatest',D.max(),flush=True)
    for n,i in zip('ab',im): Image.fromarray(i.astype('uint8')).save(f"{O}/shade_{sec}{n}.png")
CA.close(); CB.close()
