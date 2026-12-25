import sys, inspect
import tests.test_captain_trials as T
f=T.station_gale
f=getattr(f,"__wrapped__",None) or getattr(f,"__pytest_wrapped__",None).obj if hasattr(f,"__pytest_wrapped__") else f
try: g=f._get_wrapped_function()
except Exception: g=getattr(f,"__wrapped__",f)
from pathlib import Path; import tempfile
class TF:
    def mktemp(self,n): return Path(tempfile.mkdtemp())
args=[TF() if "tmp" in p else None for p in inspect.signature(g).parameters]
w=g(*args)
if not hasattr(w,"log"): w=next(w)
print(len(w.log))
with open(sys.argv[1],"w") as o:
    for x in w.log: o.write(f"{x.tick} {x.kind} {x.text}\n")
