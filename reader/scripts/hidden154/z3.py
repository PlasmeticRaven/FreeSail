import sys,os; sys.path.insert(0,os.getcwd())
from datetime import datetime; from pathlib import Path
from freesail.api.session import make_world,ship_factory; from freesail.core.world import Scenario; from freesail.core import replay as P
w=make_world(7,'data/ships/frigate-36.yaml',Scenario(start_time=datetime(1805,6,12,10,0),position={'lat_deg':49.985,'lon_deg':-5.07},region='channel-west',ports=['falmouth'],wind_from_deg=270,wind_speed_kn=8)); w.run(5)
w.world_order(sys.argv[1],'t')
E=[]
def go(w,lab):
    n=0
    for i in range(12):
        t=w.clock.tick
        try: w.run(60)
        except Exception as e: n+=1; E[:]=[type(e).__name__]
    print(lab,"errors in 12 tries",n,E,'tick',w.clock.tick,'X',[ (round(v.position.lat_deg,6),round(v.position.lon_deg,5)) for v in w.vessels.vessels][:2])
go(w,'the game'); f=Path(os.environ['S'])/'hd/z3.json'
try:
    P.save_to_file(w,f)
    for h in ('checkpoint','replay'):
        if h=='replay': P.checkpoint_path(f).unlink()
        try: g,r=P.load_report(f,ship_factory); print(h,r.how,str(r.words)[:150]); go(g,h)
        except Exception as e: print(h,'NOT OPENED',type(e).__name__,e)
except Exception as e: print('save',type(e).__name__,e)
