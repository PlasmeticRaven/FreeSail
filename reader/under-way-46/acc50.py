import sys,os,math; S='SCRATCH'; os.chdir(S+'/b1'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
from freesail.world.geo import destination
at=load_port(port_files()['dover'],load_chart('atlantic-east')).anchorage.position
for shift in (0,4):
    w=make_world(7,'data/ships/frigate-36.yaml',Scenario(start_time=datetime(1805,6,12,1,0),wind_from_deg=225.,wind_speed_kn=12.,gustiness=0.,variability=0.,position={"lat_deg":at.lat_deg,"lon_deg":at.lon_deg},chart='atlantic-east'))
    w.run(60); w.submit('let go the best bower'); w.run(300)
    if shift: 
        to=destination(w.position,150.0,shift*1852.0); nav=w.navigation; type(nav).account_now=lambda self,_t=to:_t
    w.submit('get under way on the larboard tack'); w.run(5); print('account out by',shift,'miles, one in the morning:',[e.text for e in w.log if 'by the chart' in e.text], 'account',w.navigation.account_now())
