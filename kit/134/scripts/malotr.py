import sys,os; sys.path[:0]=[os.getcwd()]
src=open("/scratch/maloacc.py").read()
from freesail.world import captains as K
o=K.Captain._passage; dd=K.Captain._distance_by_account
def P(self,p,events,kinds):
    i=self.leg_i; r=o(self,p,events,kinds)
    leg=self.legs[i] if i<len(self.legs) else None
    if leg is not None and leg.kind=="anchorage": print("   passage at",self.world.clock.tick,"state",self.state,"leg",i,"dist",round(dd(self,leg)*1852),"by hand",round(K.bearing_and_distance(self.world.navigation.account_now(),leg.position)[1]),"to mark",round(K.bearing_and_distance(leg.position,self.world.ports.ports["st-malo"].anchorage.position)[1]),"or nm",leg.reached_nm,"conn",p.pilot_conn,"manoeuvre",p.manoeuvre)
    return r
K.Captain._passage=P
exec(compile(src,"maloacc","exec"))
