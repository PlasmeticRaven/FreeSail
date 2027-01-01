"""Reads and prints: processor time of a passage run straight through, nothing read but the log's digest at the end."""
import sys,time; sys.path.insert(0,'.')
from freesail.world.scenarios import load_scenario,make_scenario_world,begin
sf=load_scenario(sys.argv[1]); w=make_scenario_world(sf); begin(w,sf); w.run(600); t=time.process_time(); w.run(int(sys.argv[2])); print('%.2f s'%(time.process_time()-t),'ships',len(w.vessels.vessels),'digest',w.log.digest()[:16])
