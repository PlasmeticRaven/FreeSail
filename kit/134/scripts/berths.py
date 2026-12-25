import sys,os,json; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
w=T._track_world(); o={}
for pid,p in w.ports.ports.items(): o[pid]=[p.anchorage.position.lat_deg,p.anchorage.position.lon_deg,p.nation,""]
json.dump(o,open(sys.argv[1],"w"))
