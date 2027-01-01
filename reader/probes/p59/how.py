"""V55: how far a look leaves the ships in a calm, and for how long; the eye back after a minute, after an hour. From a tree's root."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0]); import contextlib,io
src=open(__file__.rsplit("/",1)[0]+"/eye.py").read().split("still=make()")[0]; exec(src)
def kn(w): a=air(w); return {k:(round(v[0]*57.3),round(v[1]*1.944,1)) for k,v in a.items()}
def sysn(w):
    s=w.systems; return [(type(x).__name__,round(getattr(x,"x",getattr(x,"x_km",0))),round(getattr(x,"y",getattr(x,"y_km",0)))) for x in (getattr(s,"systems",None) or getattr(s,"lows",None) or [])]
for where,stay in ((None,60),("49 50 N 8 30 W",3600),("49 50 N 12 30 W",3600),("49 50 N 15 30 W",3600),("49 50 N 20 30 W",60),("49 50 N 20 30 W",3600),("45 00 N 20 00 W",3600)):
    w=make(); w.run(600)
    if where: w.look_at(where)
    w.run(stay); there=kn(w); w.look_at("49 42 N 5 12 W"); out=[]
    for h in range(4): w.run(3600 if h else 60); out.append(kn(w))
    print(where,stay,"there",there,"| back: 1 min",out[0],"1 h",out[1],"3 h",out[3],"systems",sysn(w)[:4],flush=True)
