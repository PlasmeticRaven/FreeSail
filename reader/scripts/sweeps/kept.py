from lib import *
from freesail.core import replay as R; from freesail.api.session import ship_factory; from pathlib import Path
K='course_for_her_sweeps'
def mk1(s='brig',crs=150): 
    w=sea(s,at=(49.75,-5.0),hour=2,kn=2,frm=180,wx=W((0,2),(40,2),(60,0),(600,0),hour=2,frm=180)); w.submit('set plain sail'); w.run(600); e=w.submit(f'steer {crs}'); w.run(300); return w,e
w,e=mk1(); print('store',w.ship.extra.get(K),e.text[:130]); f=Path(os.environ['S'])/'sw/k2.json'; R.save_to_file(w,f)
def on(g,x): g.run(3000); a=g.ship.extra.get(K); g.submit('sweep her'); g.run(900); print('  ',x,a,'head',round(math.degrees(g.ship.dyn.heading))%360,[e.text[:80] for e in g.log if e.kind=='helm.course_given'][-1:],g.log.digest()[:10])
on(w,'on')
for how in ('checkpoint','replay','until'):
    if how=='replay': R.checkpoint_path(f).unlink()
    g,r=R.load_report(f,ship_factory,**({'until_tick':700} if how=='until' else {})); print(' #',how,r.how,g.ship.extra.get(K)); on(g,how)
for o in ('steer 330','tack','wear ship','full and by','heave to','steady','let go the anchor','bear up','put her about'):
    w,e=mk1(); x=w.submit(o); w.run(2400); a=w.ship.extra.get(K); w.submit('sweep her'); w.run(900); print(o,x.kind,'| still kept',a,'| at the sweeps, head',round(math.degrees(w.ship.dyn.heading))%360,[y.text[:90] for y in w.log if y.kind=='helm.course_given'][-1:])
