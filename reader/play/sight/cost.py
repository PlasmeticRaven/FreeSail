"""Reads and prints: what the looking costs. cost.py lines N MINUTES  (a scene of N ships about the Lizard, strangers_of for each, MINUTES times)"""
import sys,time,random; sys.path.insert(0,'.')
from datetime import datetime; from types import SimpleNamespace
from freesail.api.session import make_world; from freesail.core.world import Scenario; from freesail.world import ships as S; from freesail.world.geo import Position
n,m=int(sys.argv[1]),int(sys.argv[2])
w=make_world(7,'data/ships/frigate-36.yaml',Scenario(start_time=datetime(1805,6,12,10),wind_from_deg=315.,wind_speed_kn=14.,gustiness=0.,variability=0.,ship_heading_deg=180.,ship_speed_kn=0.,position=Position(49.9,-5.3).to_dict(),region='channel-west'))
w.conditions=SimpleNamespace(visibility_nm=12.0); r=random.Random(3)
for i in range(n):
    w.vessels.serial+=1; v=w.vessels.add(S.vessel_from_spec(w,dict(description=r.choice(['merchant brig','cutter','seventy-four','lugger']),name=f'S{i}',nation='britain',position=Position(49.9+r.uniform(-.4,.2),-5.3+r.uniform(-.6,.6)),goal='bound for Falmouth'),w.vessels.serial))
vs=list(w.vessels.vessels); seen=0; best=9e9; asked=m*n*(len(vs)-1)
for k in range(m):
    t=time.process_time(); seen=sum(len(w.vessels.strangers_of(w,v,set())) for v in vs); best=min(best,time.process_time()-t)
print(n,'ships; lines asked a minute',n*(len(vs)),'seen',seen,'best %.1f ms a minute'%(1000*best))
