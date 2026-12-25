from lib import *
from freesail.ui.server import prepare_game, server_parser
import hashlib,time
for sc,hrs in(("data/scenarios/encounter.yaml",3),("data/scenarios/naval-cruise.yaml",4)):
  if not os.path.exists(sc): print('no',sc); continue
  g=prepare_game(server_parser().parse_args(["--scenario",sc])); w=getattr(g,'world',None) or (g[0] if isinstance(g,tuple) else g)
  for x in ('ship: a merchant brig "Nancy" of Britain at 49 51.2 N 5 12 W, bound for Falmouth, intent: bound for Falmouth','ship "Nancy": order heave to for a watch'):
      x=x if 'encounter' in sc or 'Nancy" of' not in x else x.replace('49 51.2 N 5 12 W',(lambda p:f'{int(p.lat_deg)} {(p.lat_deg%1)*60+0.2:.1f} N {int(-p.lon_deg)} {((-p.lon_deg)%1)*60:.1f} W')(w.position)); e=w.world_order(x); print('  ',e.text[:140])
  print('  ',w.submit('heave to').text[:90])
  for i in range(int(hrs*6)+40):
    w.run(20 if i<40 else 600)
    if True:
        r=w.submit("hail the brig: what news?"); 
        if i<4: print('  ',clock(w),r.text[:150])
        r=w.submit("hail her")
  ks=[e for e in w.log if e.kind.startswith('hail.')]
  print(sc,clock(w),'hail lines',len(ks),'log lines',len(w.log),'digest',str(w.log.digest())[:20],'hulls',[(h.ship.name,str(h.log.digest())[:12]) for h in (w.hulls or {}).values()])
