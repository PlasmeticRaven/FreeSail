"""A ship let go at a port's anchorage in a wind from each of eight points: does she take the ground as she swings to it?
python3 swing.py PORT SHIP   (from the tree)"""
import sys,os; sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world import chart as CH; from freesail.world.ports import load_port,port_files
from freesail.world.geo import bearing_and_distance as BD
k,ship=sys.argv[1:3]; c0=CH.load_chart('atlantic-east'); A=load_port(port_files()[k],c0).anchorage.position; out=[]
for i in range(8):
    wd=45.0*i
    w=make_world(7,f'data/ships/{ship}.yaml',Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=wd,wind_speed_kn=15.0,gustiness=0.0,variability=0.0,position={"lat_deg":A.lat_deg,"lon_deg":A.lon_deg},chart='atlantic-east',ports=[k],ship_heading_deg=wd))
    w.run(5); w.submit('let go the best bower'); least=99; dat=99; far=0; ag=None
    for m in range(40):
        w.run(60); d=w.chart.depth_at(w.position); d=99 if d is None else d; dr=w.ship.hull.spec.draught_m
        least=min(least,d+w.tide_height_m-dr); dat=min(dat,d-dr); far=max(far,BD(A,w.position)[1])
        if w.ground.aground: ag=m+1; break
    out.append((int(wd),'AGROUND at %d min'%ag if ag else 'clear','%.1f'%least,'%.1f'%dat,'%.0f m'%far))
print('##',os.path.basename(os.getcwd()),k,ship,'aground',sum('AGROUND' in o[1] for o in out),'of 8 |',out,flush=True)
