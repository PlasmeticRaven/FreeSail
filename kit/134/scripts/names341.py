"""In every shipped scenario: whether any name in it is read as another place by the new finder (carried fault 341). Reads only."""
import sys,os,glob,yaml; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
import find341 as F
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
def words_of(o,out):
    if isinstance(o,str): out.add(o)
    elif isinstance(o,dict): [words_of(v,out) for v in o.values()]
    elif isinstance(o,(list,tuple)): [words_of(v,out) for v in o]
for f in sorted(glob.glob("data/scenarios/*.yaml")):
    n=os.path.basename(f)[:-5]
    sf=load_scenario(f); w=make_scenario_world(sf, seed=None); begin(w,sf)
    P=w.ports
    if P is None or not getattr(P,"ports",None): print(n,"no ports",flush=True); continue
    asks=set()
    for p in P.ports.values(): asks|={p.id,p.name,p.name.removeprefix("the ")}
    ch=w.chart
    for q in getattr(ch,"features",{}).values() if isinstance(getattr(ch,"features",None),dict) else getattr(ch,"features",[]): asks|={q.id,q.name}
    words_of(yaml.safe_load(open(f)),asks)
    d=[]
    for a in sorted(asks):
        o=F.old(P,a); r=F._find(P,a)
        if o is not r: d.append(f"{a!r}: {o.id if o else None} -> {r.id if r else None}")
    print(n,len(P.ports),"ports",len(asks),"names; read otherwise:",d or "none",flush=True)
