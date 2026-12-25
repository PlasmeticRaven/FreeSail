"""How far a small rock could be crossed unseen between two refreshes of the list the strike reads (ground.Ground.tick)."""
import sys, os; sys.path[:0]=[os.getcwd()]
from freesail import units
from freesail.world.geo import destination
from freesail.world.chart import load_chart
from freesail.world.ground import DANGERS_REFRESH_S as R
from dataclasses import replace
c=load_chart("channel-mid"); f=c.features["the-blackstone-dartmouth"]
def crossing(reach, kn, length=45.0, draught=5.0):
    """the share of phases of the refresh at which she crosses over the rock's middle and the strike is never made"""
    v=units.knots_to_ms(kn); missed=0
    for phase in range(R):
        t0=-(1000//v)-phase; held=[]; hit=False; last=-10**9; t=0
        for t in range(int(2000//v)):
            y=-1000+v*t
            if t==0 or (t+phase)%R==0: held = abs(y) <= max(reach_list(reach),0)+length
            if held and min(abs(y),abs(y-length/2),abs(y+length/2))<=reach: hit=True; break
        missed+=not hit
    return missed/R
def reach_list(r): return r
print("refresh every", R, "s")
for reach in (185.2,92.6,60,40,15):
    print(reach, [(kn, round(crossing(reach,kn),2)) for kn in (3,5,8,11)])
