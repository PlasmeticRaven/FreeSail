# "blockade PORT" read by the captains' own reader, for every port, in a world that has them all
import sys,os; sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world.captains import read_intent; from freesail.world.ports import port_files
w=make_world(7,'data/ships/cutter.yaml',Scenario(start_time=datetime(1805,6,12,8,0),position={"lat_deg":48.0,"lon_deg":-7.0},chart='atlantic-east',ports=list(port_files()),nation='britain'))
ok=[];no=[]
for k,p in w.dealings.ports.items():
    try: read_intent(w,'blockade '+p.name); ok.append(k)
    except ValueError as e: no.append((k,str(e)[:70]))
print(len(ok),'read;',len(no),'refused',no)
