# ruff: noqa
"""Every save opened with its own checkpoint; then with every other of the directory whose tick, seed and counts are its own. python open34.py <dir>"""
import sys, shutil, tempfile, json, gzip
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
d=Path(sys.argv[1]); t=Path(tempfile.mkdtemp()); names=[p.stem for p in sorted(d.glob("*.json"))]
key={n:(lambda s:(s["seed"],s["end_tick"],len(s["journal"]),len(s.get("inputs") or [])))(json.loads((d/f"{n}.json").read_text())) for n in names}
def op(js,cp):
    p=t/"x.json"; shutil.copy(d/f"{js}.json",p); shutil.copy(d/f"{cp}.checkpoint",p.with_suffix(".checkpoint"))
    try:
        w,r=replay.load_report(p,ship_factory,replay_anyway=True)
        return f"{r.how} hulls {[q.log.digest()[:6] for q in w.hulls.values()]} | {str(r.checkpoint)[:100]}"
    except Exception as e: return f"RAISES {type(e).__name__}: {str(e)[:150]}"
for n in names: print("own  ",n,op(n,n),flush=True)
for a in names:
    for b in names:
        if a!=b and key[a]==key[b]: print("other",a,"with",b+"'s:",op(a,b),flush=True)
