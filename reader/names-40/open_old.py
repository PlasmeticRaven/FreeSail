# ruff: noqa
"""Saves of the trunk opened by the checkpoint and by the replay: how, and the logs. python open_old.py <dir> ..."""
import sys, tempfile, shutil
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
for d in sys.argv[1:]:
    for f in sorted(Path(d).glob("*.json")):
        for cp in (1,0):
            q=Path(tempfile.mkdtemp())/f.name; shutil.copy(f,q); cp and shutil.copy(f.with_suffix(".checkpoint"),q.with_suffix(".checkpoint"))
            try: g,r=replay.load_report(q,ship_factory,replay_anyway=True); print(f.stem,r.how,[h.log.digest()[:10] for h in g.hulls.values()])
            except Exception as e: print(f.stem,cp,type(e).__name__,str(e)[:80])
