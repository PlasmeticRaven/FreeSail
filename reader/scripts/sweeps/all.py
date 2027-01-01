from lib import *
import glob
for p in sorted(glob.glob('data/ships/*.yaml')):
    s=os.path.basename(p)[:-5]
    if s.startswith('boat'): continue
    try:
        w=sea(s,at=(49.5,-5.4),kn=0); e=w.submit('sweep her'); w.run(600); w.submit('steer 120'); w.run(1200); a=(kn(w),sw(w) and sw(w)['man'],round(math.degrees(w.ship.dyn.heading))%360); print(s,e.text[:90],a)
    except Exception as x: print(s,type(x).__name__,str(x)[:200])
w=sea("frigate-36",at=(49.5,-5.4),kn=0,fit='amazon class 1795, with sweeps'); w.submit('sweep her'); w.run(900); print('frigate with',kn(w),sw(w))
