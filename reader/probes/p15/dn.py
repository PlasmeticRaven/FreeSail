from meas import *
import os,pickle
names=[l[:-5] for l in sorted(os.listdir("data/ships")) if l.endswith(".yaml")]; tag=sys.argv[1]; out={}
for n in names[int(sys.argv[2])::int(sys.argv[3])]:
    try: w=world(ship=n,pos=(37.0,-0.5)); w.run(30); m=ask(w,"0",deck=True)
    except Exception as e: print(n,repr(e)[:120]); continue
    if isinstance(m,str): print(n,m[:120]); continue
    st=stand(m[1]["ship"]); 
    for turn in (0,90,180,270):
        for rise in (-80,-50,-25):
            r=copy.deepcopy(m[1]); t=math.radians(turn); D=50.; a=r["aim"]; a["turn_deg"]=turn
            # a target placed so that the eye looks so far down
            hx=math.hypot(D*math.cos(t)-st["at"][0],D*math.sin(t)-math.sin(t)*max(st["half"]-.6,0)); a["target"]={"dist_m":D,"high_m":2*(st["at"][2]+hx*math.tan(math.radians(rise)))}
            r["orbit"]=dict(r["orbit"],px=[640,360]); g=draw(r); out[n,turn,rise]=g["img"].astype("uint8")
pickle.dump(out,open("/tmp/probes/p15/dn_%s_%s.pkl"%(tag,sys.argv[2]),"wb")); print("done",tag,len(out))
