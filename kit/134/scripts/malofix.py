"""malo313.py with the chart's 'road of St Malo' laid where the port's anchorage is"""
import sys,os,dataclasses; sys.path[:0]=[os.getcwd()]
from freesail.api import session as SS
mk=SS.make_world
def make_world(*a,**k):
    w=mk(*a,**k); f=w.chart.feature("st-malo-road"); p=w.ports.ports["st-malo"].anchorage.position
    object.__setattr__(f,'lat_deg',p.lat_deg); object.__setattr__(f,'lon_deg',p.lon_deg)
    g=w.chart.find_feature("the road of St Malo"); assert abs(g.position.lat_deg-p.lat_deg)<1e-9 and abs(g.position.lon_deg-p.lon_deg)<1e-9
    return w
SS.make_world=make_world
exec(compile(open("/scratch/malo313.py").read(),"malo313","exec"))
