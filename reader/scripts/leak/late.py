import sys,os,io,gc
sys.path.insert(0,os.getcwd())
from freesail.core import replay as R
from freesail.core.world import World
sys.path.insert(0,'tools')
from checkpoint_names import scenario_world
w=scenario_world('data/scenarios/squadron.yaml',1); w.run(600); b=R.checkpoint_bytes(w)
seen=[]; o=R._Unpickler.find_class
class T(R._Unpickler):
    def find_class(s,m,n): seen.append((m,n)); return super().find_class(m,n)
T(io.BytesIO(b)).load(); first=[]; [first.append(x) for x in seen if x not in first]; late=[x for x in first if x in R.ADMITTED][-1]; print('refusing',late)
old=R.ADMITTED; R.ADMITTED=frozenset(set(old)-{late})
def rss(): return int(open('/proc/self/statm').read().split()[1])*4096/1e6
for i in range(3): R.trial_copy(w)
gc.collect(); a=rss()
for i in range(10): assert R.trial_copy(w) is None
gc.collect(); print(sys.version.split()[0],'ten copies refused leave',round(rss()-a,1),'MB, one copy is',round(len(b)/1e6,1),'MB in bytes; Worlds',sum(type(x) is World for x in gc.get_objects()))
