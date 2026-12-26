# a merchant riding at an anchor brought to full detail: does she lie, and does she go on with her voyage?
import sys,os; sys.path.insert(0,os.getcwd())
from tests.test_brains import world_at
from freesail.world import crews as K
w=world_at(50.40,-3.47); T=lambda e:e.text[:110]; w.crewed_settings={'stationed':'always','cap':4}
print(T(w.world_order('ship: a merchant brig "Nancy" of Britain at 50 24.7 N 3 29.5 W, bound for Plymouth'))); v=w.vessels.find('Nancy'); print(T(w.world_order('ship "Nancy": intent bound for Plymouth')))
v.saved_plan=list(v.plan); v.plan=[('anchor','')]; v.brain and v.brain._enter('at anchor') if hasattr(v.brain,'_enter') else None
p0=v.position; w.run(60)
from freesail.world.geo import bearing_and_distance as bd
for k in range(9):
    w.run(1200); c=v.crew; print(os.path.basename(os.getcwd()),(k+1)*20,'min',c and c.shape,'moved',round(bd(p0,v.position)[1]),'m',v.plan[:1] and v.plan[0][0],c and ('anchored' if c.at_anchor else 'not anchored',round(c.speed_kn if hasattr(c,'speed_kn') else 0,1)),v.brain and v.brain.state)
