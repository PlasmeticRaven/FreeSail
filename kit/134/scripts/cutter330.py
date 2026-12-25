"""THE FIRST TEST OF THE RULE: a ship who gives the Blackstone the period's half cable. The real cutter (and a frigate, and a
seventy-four) is sailed by the engine past the rock, laid so that her middle passes at the berth asked; the strike is asked
at every second by each candidate rule. Scratch only: nothing of the tree is changed."""
import math, sys, os; sys.path[:0]=[os.getcwd()]
from datetime import datetime
from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.geo import Position, bearing_and_distance
HALF=units.CABLE/2
RULES={"today (a cable at least)":lambda e:max(e,units.CABLE),
 "one line: judged, a cable at least":lambda e:max(e,units.CABLE),
 "the size alone":lambda e:e,
 "a quarter more, a cable at most":lambda e:max(e,min(1.25*e,units.CABLE)), "half as much again, a cable at most":lambda e:max(e,min(1.5*e,units.CABLE)),
 "25 m more, a cable at most":lambda e:max(e,min(e+25,units.CABLE))}
def sail(ship, heading, from_deg, knots, sails="set plain sail"):
    sc=Scenario(start_time=datetime(1805,6,12,12,0),wind_from_deg=from_deg,wind_speed_kn=knots,gustiness=0.15,variability=0.1,
        ship_heading_deg=heading,position={"lat_deg":50.20,"lon_deg":-3.45},region="channel-mid")
    w=make_world(7,ship,sc); w.submit(sails); w.submit(f"steer {heading:.0f}"); tr=[]
    for _ in range(1500):
        w.run(1); tr.append((w.position,w.ship.state.heading if hasattr(w.ship.state,'heading') else w.ship.heading))
    return w,tr
if __name__=="__main__":
    import inspect
    for ship,L in (("cutter",None),("frigate-36",None),("seventy-four",None)):
        for hd,wd in ((20,200),(20,290)):
            w,tr=sail(f"data/ships/{ship}.yaml",hd,wd,18)
            s=w.ship.spec if hasattr(w.ship,"spec") else w.ship
            L=s.hull.length_waterline_m; B=s.hull.beam_m
            p0=tr[1000][0]; p1=tr[1100][0]; x,y=p0.offset_to(p1); d=math.hypot(x,y); ux,uy=x/d,y/d
            rock=p1.advanced(-uy*HALF,ux*HALF)         # abeam to larboard of the track she made, at half a cable
            near=[1e9,1e9]
            for p,h in tr[900:1300]:
                fx,fy=p.offset_to(rock); hx,hy=math.sin(h)*L/2,math.cos(h)*L/2
                three=min(math.hypot(fx-a*hx,fy-a*hy) for a in (1,-1,0))
                t=max(-1,min(1,(fx*hx+fy*hy)/(hx*hx+hy*hy))); keel=math.hypot(fx-t*hx,fy-t*hy)
                near=[min(near[0],three),min(near[1],keel-B/2)]
            print(f"{ship:13s} L {L:.0f} B {B:.1f} heading {hd} wind {wd}: {d/100/0.5144:.1f} kn; nearest of her three points {near[0]:.0f} m, of her side {near[1]:.0f} m")
            for size in (24,50,60):
                for n,r in RULES.items(): print(f"     size {size}, {n}: reach {r(size):.0f} m: {'STRIKES' if near[1]<=r(size) else 'passes by %.0f m' % (near[1]-r(size))}")
