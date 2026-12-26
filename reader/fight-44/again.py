# ruff: noqa
"""An older fight taken up here by its checkpoint, saved again a minute on, and that save by the checkpoint and the replay. python again.py <save>"""
import sys; A=sys.argv[1]; sys.argv=[sys.argv[0],"none"]
import fight as F, tempfile, shutil, hashlib
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
f=Path(A); was=hashlib.sha256(f.read_bytes()+f.with_suffix(".checkpoint").read_bytes()).hexdigest()
g,r=replay.load_report(f,ship_factory); g.run(60); p=Path(tempfile.mkdtemp())/"n.json"; replay.save_to_file(g,p); g.run(600); s=F.norm(F.st(g))
for cp in(1,0):
    q=Path(tempfile.mkdtemp())/"m.json"; shutil.copy(p,q); cp and shutil.copy(p.with_suffix(".checkpoint"),q.with_suffix(".checkpoint"))
    try: h,r=replay.load_report(q,ship_factory); h.run(600); t=F.norm(F.st(h)); print(r.how,{k:s[k]==t[k] for k in s}," ".join(r.words)[:700])
    except Exception as e: print("cp" if cp else "replay",type(e).__name__," ".join(getattr(getattr(e,"report",None),"words",[str(e)]))[:500])
print("the older files untouched",was==hashlib.sha256(f.read_bytes()+f.with_suffix(".checkpoint").read_bytes()).hexdigest())
