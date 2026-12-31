import sys,os,io,gc,time,collections
sys.path.insert(0,os.getcwd()); sys.path.insert(0,'tools')
from freesail.core import replay as R
from checkpoint_names import scenario_world
w=scenario_world('data/scenarios/squadron.yaml',1800)
def med(f,n=7):
    L=[]
    for _ in range(n): gc.collect(); t=time.perf_counter(); f(); L.append(time.perf_counter()-t)
    return sorted(L)[n//2]*1000
b=R.checkpoint_bytes(w); rd=lambda: R._Unpickler(io.BytesIO(b)).load(); wr=lambda: R.checkpoint_bytes(w)
print(sys.version.split()[0],f'write {med(wr):.0f} read {med(rd):.0f} ms',end='; '); gc.disable(); print(f'collector held off: write {med(wr):.0f} read {med(rd):.0f} ms'); gc.enable()
gc.collect(); keep={id(o) for o in gc.get_objects()}; c=rd(); C=collections.Counter(type(o).__module__+'.'+type(o).__name__ for o in gc.get_objects() if id(o) not in keep); print('things in a copy',sum(C.values()),C.most_common(12))
