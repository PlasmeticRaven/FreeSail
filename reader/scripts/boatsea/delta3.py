import sys; sys.argv=['x','none']
exec(open(__import__('os').environ['S']+'/bt/succ.py').read())
from freesail.core import replay as R; from freesail.api.session import ship_factory; from pathlib import Path
d=lambda v,a,b:f"{int(abs(v))} {abs(v)%1*60:.3f} {a if v>=0 else b}"
w,_=make(G2,consort=None); p=destination(w.position,90,.3*1852); r=w.world_order(f'ship: a brig-sloop "Harpy" of Britain at {d(p.lat_deg,"N","S")} {d(p.lon_deg,"E","W")}, patrolling off the Lizard within 30 miles, intent: keep the station off the Lizard within 30 miles','t'); w.run(60); h=w.vessels.find('Harpy').crew
with w.as_hull(h): h.submit('heave to')
w.run(540); q(w,'go to the boat','come alongside the Harpy',n=100); f=w.__dict__['_own']; w.run(1200); print('aboard',w.own.id,w.clock.tick)
while sea(w)[0]!='very heavy' and w.clock.tick<30000: w.run(60)
w.run(300); show(f,0,('boat.','adrift','drown','swamp')); print(books(f),w.own.id)
F=Path(__import__('os').environ['S'])/'bt/dl.json'; R.save_to_file(w,F); t=w.clock.tick; w.run(1800); print('on',w.log.digest()[:12],books(f),w.own.id)
for how in ('checkpoint','replay','until'):
    if how=='replay': R.checkpoint_path(F).unlink()
    g,rep=R.load_report(F,ship_factory,**({'until_tick':t-60} if how=='until' else {})); print('##',how,rep.how,' / '.join(rep.words)[:200])
    if how!='until': g.run(1800); print('on',g.log.digest()[:12],books(g.__dict__['_own']),g.own.id)
