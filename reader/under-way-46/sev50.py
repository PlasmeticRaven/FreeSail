# sev50.py TREE: the seven lost that the trunk kept: what she is told, the water each way by the chart, and how she is lost
import sys,os,math; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail import units
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
from freesail.world.geo import bearing_and_distance
import freesail.evolutions.scripts as SC
ch=load_chart('atlantic-east')
for port,ship,wd in (('falmouth','frigate-36',135),('falmouth','frigate-36',270),('falmouth','seventy-four',135),('lisbon','seventy-four',225),('lisbon','seventy-four',270),('dover','brig',135),('ceuta','brig',45)):
    at=load_port(port_files()[port],ch).anchorage.position
    w=make_world(7,f'data/ships/{ship}.yaml',Scenario(start_time=datetime(1805,6,12,9,0),wind_from_deg=float(wd),wind_speed_kn=12.,gustiness=0.,variability=0.,position={"lat_deg":at.lat_deg,"lon_deg":at.lon_deg},chart='atlantic-east',ports=[port]))
    w.run(60); w.submit('let go the best bower'); w.run(300); n=len(w.log); w.submit('get under way'); aw=None
    print(f'#### {t} {port} {ship} wind {wd}')
    if hasattr(SC,'_clear_run_nm'):
        by=SC.close_hauled_true_angle(w.ship)+.5*units.POINT
        print('   water by the chart, miles:',{n_:round(SC._clear_run_nm(w,math.radians(wd)-s*by),1) for n_,s in SC.CASTS})
    for k in range(4200):
        w.tick(); d=w.ship.dyn; new=list(w.log)[n:]; n=len(w.log)
        for e in new:
            if e.kind in('evolution.step','evolution.failed','ship.aground','ship.under_way','ship.aback') and not any(x in e.text for x in('messenger','Pawl','cable is up','Let fall','Let go the down','best bower up')) or e.kind=='lookout.land_ahead':
                print('   ',e.tick-(aw or e.tick),e.kind,e.text[:175],f'| head {round(math.degrees(d.heading)%360)} off wind {round((wd-math.degrees(d.heading)+180)%360-180)} u {d.u*1.944:.1f}')
            if 'is aweigh' in e.text: aw=e.tick; p0=w.position
        if aw and (w.clock.tick-aw>1500 or any(e.kind=='ship.aground' for e in new)): break
    b,m=bearing_and_distance(p0,w.position); print('    END',round(m),'m to',round(b),'after',w.clock.tick-aw,'s')
