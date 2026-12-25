# ruff: noqa
"""What a load does to the world beside the leave: the checkpoint read alone (read_checkpoint) set
beside the same one opened by the door (load_report), every agent field and the pickled ship, log and
clock. python world_same.py <dir> <name> ..."""
import sys
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
def flat(o, path="", seen=None, out=None, depth=0):
    seen = set() if seen is None else seen; out = {} if out is None else out
    if isinstance(o,(int,float,str,bool,type(None),bytes)): out[path]=o; return out
    if id(o) in seen: out[path]="<seen>"; return out
    seen.add(id(o))
    if isinstance(o,dict):
        out[path+"#"]=len(o)
        for k,v in o.items(): flat(v,f"{path}[{str(k)[:60]}]",seen,out)
    elif isinstance(o,(list,tuple)):
        out[path+"#"]=len(o)
        for i,v in enumerate(o): flat(v,f"{path}[{i}]",seen,out)
    elif hasattr(o,"__dict__"):
        for k,v in vars(o).items(): flat(v,f"{path}.{k}",seen,out)
    elif hasattr(o,"tolist"): out[path]=str(o.tolist())[:500]
    return out
sys.setrecursionlimit(100000)
if __name__ != "__main__": sys.argv=["",".",]
d=Path(sys.argv[1])
for n in sys.argv[2:]:
    p=d/f"{n}.json"
    _,w=replay.read_checkpoint(replay.checkpoint_path(p)); v,r=replay.load_report(p,ship_factory)
    a,b=flat(w.__dict__),flat(v.__dict__)
    diff=sorted(k for k in {*a,*b} if a.get(k,"-")!=b.get(k,"-"))
    print(n,r.how,"fields",len(a),"differ",len(diff),"digest same",w.log.digest()==v.log.digest())
    for k in diff[:25]: print("   ",k[-110:],"|",str(a.get(k,"-"))[:50],"->",str(b.get(k,"-"))[:90])
