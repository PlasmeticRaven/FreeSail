import sys,gc,os,time,io,collections,pickle
sys.path.insert(0,os.getcwd())
from freesail.core import replay as R
from freesail.core.world import World
from freesail.api import session as SS
sys.path.insert(0,'tools')
from checkpoint_names import scenario_world
w=scenario_world('data/scenarios/squadron.yaml',1); 
def rss(): return int(open('/proc/self/statm').read().split()[1])*4096/1e6
def cost(tag):
    gc.collect(); t=time.perf_counter(); b=R.checkpoint_bytes(w); p=time.perf_counter()-t; t=time.perf_counter(); c=R._Unpickler(io.BytesIO(b)).load(); q=time.perf_counter()-t; r0=time.perf_counter(); R._rebind(c); r=time.perf_counter()-r0; del c; gc.collect()
    # what the bytes are: each hull's log and the rest
    logs=sum(len(pickle.dumps(h.log._events)) for h in w.hulls.values())
    print(f'{tag}: tick {w.clock.tick}, hulls {len(w.hulls)}, events {sum(len(h.log._events) for h in w.hulls.values())}; copy {len(b)/1e6:.1f} MB of which logs {logs/1e6:.1f}; write {p*1000:.0f} read {q*1000:.0f} rebind {r*1000:.0f} ms',flush=True)
print(sys.version.split()[0])
w.run(300); cost('early'); w.run(5400); cost('later')
base=rss(); out=[]
say=sys.argv[1]
for i in range(41):
    e=w.world_order(say,'the driver')
    if i==0: print(e.text[:160]); first=rss()-base
    if i%10==0: gc.collect(); out.append((i+1,round(rss()-base)))
print('rss over the start after n orders:',out)
gc.collect(); print('Worlds alive',sum(type(o) is World for o in gc.get_objects()), 'readers',sum(type(o) is R._Unpickler for o in gc.get_objects()))
import ctypes; ctypes.CDLL('libc.so.6').malloc_trim(0); print('after malloc_trim',round(rss()-base))
n=len(w.world_orders); print('world_orders kept',n, 'bytes of one',len(pickle.dumps(w.world_orders[-1])))
