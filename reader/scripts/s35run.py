import sys; from s35 import *
import traceback
port=sys.argv[1]; near=None if sys.argv[2]=="-" else float(sys.argv[2]); dest=sys.argv[3]; ship=sys.argv[4]
kw={}
for a in sys.argv[6:]:
    k,v=a.split("="); kw[k]=v if k in("ship",) else float(v) if k in ("kn","course","near") else int(v)
if kw.pop("carrick",0): kw["at"]=Position(50.1631,-5.0345); OTH=("plymouth","brest")
else: OTH=("brest",)
import s35
s35.world.__defaults__=tuple(OTH if d==("brest",) else d for d in s35.world.__defaults__)
kw["verbose"]=bool(kw.get("verbose"))
for wd in sys.argv[5].split(","):
    try: sailing_out(port,float(wd),near,dest,ship,**kw)
    except Exception: print("ERR",port,wd); traceback.print_exc(limit=-3,file=sys.stdout)
    sys.stdout.flush()
