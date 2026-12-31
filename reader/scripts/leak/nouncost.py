import sys,os,io,gc,time,gzip
sys.path.insert(0,os.getcwd()); sys.path.insert(0,'tools')
from freesail.core import replay as R
from checkpoint_names import scenario_world
w=scenario_world('data/scenarios/squadron.yaml',5400)
def med(f,n=7):
    L=[]
    for _ in range(n): gc.collect(); t=time.perf_counter(); f(); L.append(time.perf_counter()-t)
    return sorted(L)[n//2]*1000
def rss(): return int(open('/proc/self/statm').read().split()[1])*4096/1e6
def show(tag):
    b=R.checkpoint_bytes(w); gc.collect(); r=rss(); L=[R._Unpickler(io.BytesIO(b)).load() for _ in range(8)]; m=(rss()-r)/8; del L
    print(tag,f'{len(b)/1e6:.2f} MB written, {m:.0f} MB in memory a copy; trial_copy {med(lambda:R.trial_copy(w)):.0f} ms')
print(sys.version.split()[0]); show('as it is'); 
for h in w.hulls.values(): h.ship.extra.pop('orders.nouns',None)
show('its word tables left out')
