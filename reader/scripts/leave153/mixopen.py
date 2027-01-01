# mixopen.py <files>: one line a game: the leave by the checkpoint, by the replay, and what was said to have lapsed
import sys,os,json; sys.path.insert(0,os.getcwd())
from freesail.core import replay as R
from freesail.api.session import ship_factory
def st(g): return sorted(l for q in g.hulls.values() for h in q.agents.values() if not h.agent.released for l in h.agent.leaves_said())
for f in sys.argv[1:]:
    try:
        g,r=R.load_report(f,ship_factory); L=[x.split('lapsed: ')[1].split('. ')[0]+(' [visitor]' if 'not her captain' in x or 'by a visitor' in x else ' [other]') for x in r.words if 'lapsed: ' in x]
        a=st(g); b=st(R.replay(json.load(open(f)),ship_factory,road=R.BY_ACTS)); print(os.path.basename(f)[:-5],'ok  ' if a==b else 'DIFF',a,b,L,flush=True)
    except Exception as e: print(os.path.basename(f),'EXC',repr(e)[:200],flush=True)
