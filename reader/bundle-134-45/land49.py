import sys,os; S='SCRATCH'; t='b1'; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
import freesail.core.world as WM, tests.test_captain_trials as T
o=WM.World.tick; best=[9e9,None]
def tk(self,*a,**k):
    r=o(self,*a,**k); c=self.clock.tick
    if c%60==0 and c>3000 and self.position:
        d=self.chart.coast_distance(self.position)
        if d and c<13000 and d[0]<best[0]: best[:]=[d[0],(c,round(self.position.lat_deg,4),round(self.position.lon_deg,4))]
    return r
WM.World.tick=tk; w=T.trial('trial-trade-thick'); print('nearest the land before the road: cables',round(best[0]/185.2,1),best[1])
