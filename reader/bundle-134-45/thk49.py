# the merchant's thick day, both trees: every ten minutes her heading, way, where she is and where his account has her
import sys,os,math; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
import freesail.core.world as WM, tests.test_captain_trials as T
from freesail.world.geo import bearing_and_distance
o=WM.World.tick
def tk(self,*a,**k):
    r=o(self,*a,**k); c=self.clock.tick
    if c%600==0 and 6000<=c<=13800:
        d=self.ship.dyn; ac=self.navigation.account_now(); b,m=bearing_and_distance(self.position,ac); print(t,c,'head',round(math.degrees(d.heading)%360),'wind',round(math.degrees(self.wind.direction_from)%360),'kn %.1f'%(d.speed*1.944),'helm',d.helm_mode.value,'at',round(self.position.lat_deg,4),round(self.position.lon_deg,4),'| account off %.1f nm toward %d'%(m/1852,b),'| sheets',[(s.id.split('.')[-1][:9],round(math.degrees(s.sheet_angle or 0))) for s in self.ship.sails.values() if s.is_set][:5],flush=True)
    return r
WM.World.tick=tk
w=T.trial('trial-trade-thick')
