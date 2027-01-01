# the same pull at the stem and at the stern of a ship lying still: how her head turns, and what the stream's force on her comes to
import sys,os,math; S='SCRATCH'; os.chdir(S+'/b1'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.physics import integrate as I, hull as H
for stern in (False,True,None):
    w=make_world(7,'data/ships/frigate-36.yaml',Scenario(start_time=datetime(1805,6,12,9,0),wind_from_deg=0.,wind_speed_kn=0.,gustiness=0.,variability=0.,ship_heading_deg=0.,ship_speed_kn=0.,position={"lat_deg":49.5,"lon_deg":-6.0},chart='atlantic-east'))
    s=w.ship; s.extra['water']=(0.,0.)
    if stern is not None: s.extra['tow']={'boat':'x','force_n':500.,'bearing_rad':math.pi/2}|({'stern':True} if stern else {})
    r0=s.dyn.r; I.step(s,1.0,w.wind); print('stern' if stern else 'none' if stern is None else 'stem','pull 500 N to starboard: r',s.dyn.r,'u',s.dyn.u,'v',s.dyn.v)
h=w.ship.hull
for k in (.25,.5,1.,1.5): u=k*.5144; print('stream',k,'kn: on her side kN',round(abs(H.sway_damping(h,0.,u))/1000,1),'end on kN',round(abs(H.resistance(h,u))/1000,2))
