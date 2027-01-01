"""V72: every mark and danger of the chart a cable off on one fixed grid, without the ground made under it: write FILE | read FILE."""
from sea import *; import json
out={}
for f in CH.features.values():
    if not M._drawn_kind(f) or f.id in M.UNDRAWN: continue
    try: got=near(f)[0]
    except Exception as e: got=None
    if got is None: out[f.id]=None; continue
    out[f.id]=[got["at"],got.get("turn"),[s for s in got["solids"] if s["t"]!="hill" and not(f.kind in M.STRUCTURES and s["t"]=="crag")]]
if sys.argv[1]=="write": Path(sys.argv[2]).write_text(json.dumps(out)); print(len(out))
else:
    old=json.loads(Path(sys.argv[2]).read_text()); new=json.loads(json.dumps(out)); d=[k for k in new if new[k]!=old.get(k)]; print("marks",len(new),"not the same",len(d)); by={}
    for k in d:
        a,b=old[k],new[k]; c="place" if a[:2]!=b[:2] else "count" if len(a[2])!=len(b[2]) else "foot only" if all({q:v for q,v in x.items() if q not in("z","profile")}=={q:v for q,v in y.items() if q not in("z","profile")} for x,y in zip(a[2],b[2])) else "other"; by.setdefault(c,[]).append(k)
    print({c:(len(v),v[:12]) for c,v in by.items()})
