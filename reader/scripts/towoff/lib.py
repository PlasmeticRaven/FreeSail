import sys,os,math,re,random,json,time; sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.core.world import Scenario
from freesail.api.session import make_world
from freesail import units
from freesail.world.geo import Position,bearing_and_distance,destination
def mk(ship,pos,hour,kn,frm,mins=0,day=12,head=270.0,crewed=None,**k):
    sc=Scenario(start_time=datetime(1805,6,day,hour,mins),wind_from_deg=frm,wind_speed_kn=kn,gustiness=0.0,variability=0.0,ship_heading_deg=head,ship_speed_kn=0.0,position={'lat_deg':pos[0],'lon_deg':pos[1]},region='channel-west',ports=['falmouth','plymouth'],**({'crewed':crewed} if crewed else {}),**k)
    return make_world(7,f'data/ships/{ship}.yaml',sc)
def q(w,*o,n=420):
    for x in o: e=w.submit(x); print(f'   > {x} -> [{e.kind}] {e.text[:n]}')
    return e
def log(w,t=0,pat='ground|off|boat|tow|kedge|afloat|lift|gone|found|alongside',n=260):
    for e in w.log:
        if e.tick>=t and re.search(pat,e.kind+' '+e.text) and e.severity.name!='ROUTINE': print(f'      [{e.tick}] {e.severity.name[:3]} {e.kind}: {e.text[:n]}')
def grip(w):
    g=w.ground; p=w.chart.aground(w.position,w.ship.heading,w.ship.hull.spec.length_waterline_m,w.ship.hull.spec.draught_m,0.0,tide_m=w.tide_height_m); return round(g.grip_kn(p),1),(round(p.depth_m,2) if p else None)
def run(w,mins,step=60):
    """first off, aground again, moved"""
    p=w.position; t=w.clock.tick; off=None; again=0; was=w.ground.aground
    for _ in range(mins):
        w.run(step); a=w.ground.aground
        if was and not a and off is None: off=(w.clock.tick-t)//60
        if not was and a: again+=1
        was=a
    b,d=bearing_and_distance(p,w.position); return off,again,was,round(d),round(b)
