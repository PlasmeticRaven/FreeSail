import sys,os; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail.world.captains import Planner
from freesail.world.geo import bearing_and_distance as bd
w=T._track_world(); pl=Planner(w)
for pid in "brest favignana lampedusa le-havre portsmouth san-fiorenzo falmouth".split():
    p=w.ports.ports[pid]; L=pl._port_track(p,"to_sea"); k=[l.kind for l in L].index("out")
    a=[p.anchorage.position]+[l.position for l in L]
    print(pid,"course out",p.pilot.course_out_deg,"; ".join(f"{l.words}[{l.kind}] {bd(x,l.position)[0]:.0f} {bd(x,l.position)[1]/1852:.2f}" for x,l in zip(a,L)))
