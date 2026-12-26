# ruff: noqa
"""The player seated as an officer, down in the launch: the log as played and as replayed, side by side. python seatdiff.py <save>"""
import sys, tempfile, shutil, json
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
f=Path(sys.argv[1]); a,_=replay.load_report(f,ship_factory); q=Path(tempfile.mkdtemp())/"g.json"; shutil.copy(f,q); b,r=replay.load_report(q,ship_factory)
print([{k:v for k,v in e.items()} for e in a.inputs]); print(r.words)
for k in a.hulls:
    x=[(e.tick,e.kind,e.actor,e.text[:170]) for e in a.hulls[k].log]; y=[(e.tick,e.kind,e.actor,e.text[:170]) for e in b.hulls[k].log] if k in b.hulls else []
    print("==",k); [print("  played  ",l) for l in x if l not in y]; [print("  replayed",l) for l in y if l not in x]
