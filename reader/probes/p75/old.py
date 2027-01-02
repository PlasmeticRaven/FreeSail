"""V74: a game saved on the trunk with a brig in sight through the head and our captain seated, opened on this hash by both roads. MODE save|open DIR, from a tree's root."""
import sys,json,shutil; mode,D=sys.argv[1:3]; sys.path[:0]=["."]
L="/tmp/claude-0/s/189813301343/scratchpad/p68/land"; exec(open(L+"/scene.py").read())
from freesail.api import queries
from pathlib import Path
D=Path(D)
if mode=='save':
    her=dict(id='renard',description='merchant brig',name='Renard',nation='france',position='49 57.0 N 5 11.0 W',goal='bound for 50 02 N 5 04 W',colours='shown')
    w=game('49 58.2 N 5 14.4 W',heading=180,speed=0,ships=[her],orders=['heave to','hoist out the launch']); w.run(1500); print(w.readings['strangers']['words'],format_position(w.vessels.find('Renard').position)); D.mkdir(exist_ok=True); replay.save_to_file(w,D/'s.json'); (D/'j').mkdir(exist_ok=True); shutil.copy(D/'s.json',D/'j')
else:
    for p in (D/'s.json',D/'j/s.json'):
        g,r=replay.load_report(p,ship_factory); n=len(g.log); print(r.how,[x[:170] for x in r.words]); g.run(600); print('  strangers',g.readings['strangers']['words'],'| rule',has(g,g.vessels.find('Renard'))); print(*[(e.tick,e.kind,e.text[:130]) for e in list(g.log)[n-3:] if e.kind.startswith(('lookout','save','load'))],sep='\n    '); queries.snapshot(g)
