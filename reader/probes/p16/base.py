import sys,os,time,math,collections; sys.path[:0]=[".","tests"]
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world import business as B
from freesail.world.ports import port_files, load_port
from freesail.world.geo import Position, bearing_and_distance as bd
import freesail.world.chart as Ch
TREE=os.path.basename(os.getcwd()); C=Ch.load_chart("atlantic-east")
def ports_in(region):
    m=Ch.load_manifest()["regions"][region]["bounds"]; s,n,w,e=(m[k] for k in("south","north","west","east"))
    return [p for p,f in port_files().items() if (lambda q:s<=q.lat_deg<=n and w<=q.lon_deg<=e)(load_port(f,C).outer_road.position)]
def world(seed=7,hour=10,minute=0,day=12,wind=270.,kn=12.,pos=(49.9,-4.2),region="channel-west",ports=None,ship="topsail-schooner",head=110.,speed=5.,business=None,nation="britain",**k):
    sc=dict(start_time=datetime(1805,6,day,hour,minute),wind_from_deg=wind,wind_speed_kn=kn,gustiness=0.,variability=0.,position={"lat_deg":pos[0],"lon_deg":pos[1]},region=region,nation=nation,ship_heading_deg=head,ship_speed_kn=speed)
    if business: sc["business"]=business
    if ports: sc["ports"]=ports
    sc.update(k); return make_world(seed,"data/ships/%s.yaml"%ship,Scenario(**sc))
