import os; m=None; sys_argv=None
import sys; A=sys.argv[:]; sys.argv=['x','none']; exec(open(os.environ['S']+'/b2s/water.py').read()); sys.argv=A
from freesail.evolutions.repair_scripts import sprung_spars
for leak in (False,True):
    for what in ('sprung','wheel'):
        w=capt('topsail-schooner'); w.run(600)
        if leak: w.water.start_seam(2.0,'a seam started below the wale')
        w.run(900); t=w.clock.tick
        if what=='sprung': sp=[x for x in w.ship.spars.values() if 'topmast' in x.id][0]; sp.condition=20.0
        else: w.ship.extra['helm_by_tackles']=True
        w.run(5*3600); print('##',what,'leak' if leak else 'no leak',[x.id for x in sprung_spars(w.ship)]); log(w,t,'fish|wheel|tackles|caulk|stopping the leak|leak.stop|mend',n=130)
