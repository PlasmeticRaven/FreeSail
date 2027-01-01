# ruff: noqa
"""Run by an OLDER copy: each save opened with its checkpoint and without."""
import sys,json,shutil,tempfile
from pathlib import Path
sys.path[:0]=[str(Path.cwd())]
from freesail.core import replay
from freesail.api.session import ship_factory
for p in sorted(Path(sys.argv[1]).glob("*.json")):
    for cp in (True,False):
        t=Path(tempfile.mkdtemp()); shutil.copy(p,t/p.name); c=p.with_suffix(".checkpoint"); cp and c.exists() and shutil.copy(c,t/c.name)
        try: w,r=replay.load_report(t/p.name,ship_factory,replay_anyway=True); print(p.stem,"| checkpoint",cp and c.exists(),"| opened by",r.how)
        except replay.ReplayRefused as e: print(p.stem,"| checkpoint",cp and c.exists(),"| REFUSED:"," ".join(e.report.words)[-120:])
        except Exception as e: print(p.stem,"|",type(e).__name__,str(e)[:200])
