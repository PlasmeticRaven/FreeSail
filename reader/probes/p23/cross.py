# a save of one build on another: where the player is, and every log.  cross.py SAVE [LOG]
import json,sys,pathlib; sys.path.insert(0,'.')
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.knowledge import players_person
f=pathlib.Path(sys.argv[1]); T=json.loads(pathlib.Path(sys.argv[2]).read_text()) if len(sys.argv)>2 else None
d=json.loads(f.read_text()); print(f.name,'written by',d['build'],'his_moves',d.get('his_moves','(none in it)'),'player_in',d.get('player_in'))
for how in ('checkpoint','replay'):
    q=f
    if how=='replay': q=pathlib.Path('/tmp')/('x_'+f.name); q.write_text(f.read_text())
    elif not f.with_suffix('.checkpoint').exists(): continue
    try: g,rep=replay.load_report(q,ship_factory)
    except replay.ReplayRefused as e: print('  ',how,'REFUSED',e.report.words); continue
    L={k:[[e.tick,e.kind,e.text] for e in h.log.all()] for k,h in g.hulls.items()}
    print('  ',how,rep.how,rep.road,(str(getattr(players_person(g),'hull','')),str(g.followed)),'logs as played',None if T is None else {k:L[k]==T.get(k) for k in L},'digest as saved',g.first_hull.log.digest()[:12],[x[:260] for x in rep.words if 'parted' in x or 'ou are' in x or 'you were' in x]); g.run(30)
