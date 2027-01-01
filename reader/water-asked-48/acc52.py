# acc52.py: a road with nothing in sight and the account wrong by a mile or two: what she is told, and what the "tide" comes to
import sys,os,math; S='SCRATCH'; os.chdir(S+'/b1'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
from freesail.world.geo import destination
import freesail.evolutions.scripts as SC
ch=load_chart('atlantic-east')
for port,wd in (('falmouth',270),('dover',225),('plymouth',0)):
    at=load_port(port_files()[port],ch).anchorage.position
    w=make_world(7,'data/ships/frigate-36.yaml',Scenario(start_time=datetime(1805,6,12,9,0),wind_from_deg=float(wd),wind_speed_kn=12.,gustiness=0.,variability=0.,position={"lat_deg":at.lat_deg,"lon_deg":at.lon_deg},chart='atlantic-east'))
    w.run(60); w.submit('let go the best bower'); w.run(300); w.lookout.sightings.clear(); p=w.position; true=w.tide_height_m; d=ch.depth_at(p)
    for brg in range(0,360,45):
        for off in (.3,1.):
            a=destination(p,brg,off*1852); w.navigation.account_now=lambda _a=a:_a; da=ch.depth_at(a)
            if da is None or da<0: note='(account on dry land)'
            else: note=''
            runs=[round(SC._clear_run_nm(w,math.radians(h)),1) for h in range(0,360,45)]
            tide=max(0.,d+true-(da or 0)); print(port,'account',off,'mi to',brg,note,'chart there %.1f m, lead %.1f, so tide taken %.1f (true %.1f)'%(da or 0,d+true,tide,true),'runs N NE E..',runs)
