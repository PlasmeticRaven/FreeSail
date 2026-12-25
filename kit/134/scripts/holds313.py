import sys,os; sys.path.insert(0,os.getcwd())
from freesail.evolutions import registry
R=registry
import inspect
from freesail.evolutions.scripts import SCRIPTS
for f in sorted(os.listdir("data/evolutions")):
    e=R.get(f[:-5])
    if e is None: continue
    if (e.applies_to or {}).get("class")!="ship": continue
    d=0
    for s in e.steps:
        try: d+=float(str(s.duration_s))
        except Exception: d=f"{s.duration_s}"; break
    print(e.id, "script" if e.script else "steps", d, e.crew)
