# memory after N world orders on one game: mem28.py GAME N [trace]. The process's size, the Worlds alive, with the collector as the game leaves it and then after gc.collect()
import sys,os,gc; sys.path.insert(0,os.getcwd())
g,N=sys.argv[1],int(sys.argv[2]); trace='trace' in sys.argv
from pathlib import Path
from freesail.core import replay
from freesail.core.world import World
from freesail.world.scenarios import load_scenario,make_scenario_world,begin
F=Path('tests/fixtures/saves')/(g+'.checkpoint')
if F.exists(): w=replay.read_checkpoint(F)[1]
else: sf=load_scenario(f'data/scenarios/{g}.yaml'); w=make_scenario_world(sf); begin(w,sf); w.run(300)
rss=lambda:int(open('/proc/self/statm').read().split()[1])*4096/1e6
def worlds(): return sum(isinstance(o,World) for o in gc.get_objects())
gc.collect(); w.world_order('what is this','r'); w.world_order('ship "Nobody": intent bound for Falmouth','r'); gc.collect()
if trace: import tracemalloc; tracemalloc.start()
r0,peak=rss(),0; k0=worlds()
for i in range(N):
    e=w.world_order('ship "Nobody At All": intent bound for Falmouth' if i%2 else f'aboard: a sealed packet, in the hold, from the Custom House no {i}','r'); assert e.data['result']==('refused' if i%2 else 'done'),e.text
    peak=max(peak,rss())
r1,k1=rss(),worlds(); t1=tracemalloc.get_traced_memory()[0]/1e6 if trace else 0; gc.collect(); r2,k2=rss(),worlds(); t2=tracemalloc.get_traced_memory()[0]/1e6 if trace else 0
print(os.path.basename(os.getcwd()),sys.version.split()[0],g,N,f'orders: size {r0:.0f} -> {r1:.0f} MB (peak {peak:.0f}), after a collection {r2:.0f}; Worlds {k0} -> {k1}, then {k2}',f'traced {t1:.1f}, then {t2:.1f} MB' if trace else '')
