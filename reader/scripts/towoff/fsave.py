import sys; sys.argv=['x','none']
exec(open(__import__('os').environ['S']+'/bt/succ.py').read())
from freesail.world.water import water_of; from freesail.core import replay as R; from freesail.api.session import ship_factory; from pathlib import Path
w,h=make([(0,12),(30,20)],consort=None); w.run(900); f=w.__dict__['_own']; wt=water_of(w.ship); w.submit('go to the boat'); w.run(60); wt.pumps_lost_tick=w.clock.tick; f.water._founder(wt,w.clock.tick); w.run(60); p=Path(__import__('os').environ['S'])/'bt/f.json'; R.save_to_file(w,p); g,r=R.load_report(p,ship_factory); print(r.how); q(g,'where am I','come alongside'); g.run(600); w.run(600); print(g.log.digest()==w.log.digest())
