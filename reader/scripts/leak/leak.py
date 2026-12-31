"""What each road that reads a checkpoint leaves behind. leak.py <mend|nomend>"""
import sys,gc,io,weakref,os,pickle,tempfile,pathlib
sys.path.insert(0,os.getcwd())
from freesail.core import replay as R
from freesail.core.world import World
from freesail.world.hulls import world_of
from tests.test_reckoning import at_rest
from tests.test_checkpoint_of_a_ship import _written_of
from tests.test_between_hulls import _brig_alongside
mend=sys.argv[1]=='mend'
if not mend: del R._Unpickler.load
def rss(): return int(open('/proc/self/statm').read().split()[1])*4096/1e6
def worlds(): gc.collect(); return sum(isinstance(o,World) and type(o) is World for o in gc.get_objects())
def of(name): gc.collect(); return sum(type(o).__name__==name for o in gc.get_objects())
def road(name,f,n=6):
    try: f()
    except Exception as e: print(name,'first call',type(e).__name__,e); 
    a=(worlds(),of('_Unpickler'),of('_Pickler'),of('_CopyPickler'),rss())
    for _ in range(n):
        try: f()
        except Exception: pass
    b=(worlds(),of('_Unpickler'),of('_Pickler'),of('_CopyPickler'),rss())
    print(f'{name:34s} per {n}: Worlds {b[0]-a[0]:+d} readers {b[1]-a[1]:+d} picklers {b[2]-a[2]:+d}/{b[3]-a[3]:+d} rss {b[4]-a[4]:+.1f} MB')
print(sys.version.split()[0],'mend' if mend else 'NO mend')
w=at_rest(49.6,-5.2); w.run(30)
tmp=pathlib.Path(tempfile.mkdtemp(dir=os.environ['S']+'/lkw'))
R.save_to_file(w,tmp/'a.json'); cp=R.checkpoint_path(tmp/'a.json')
road('checkpoint_bytes',lambda:R.checkpoint_bytes(w))
road('trial_copy',lambda:R.trial_copy(w,raising=True))
road('read_checkpoint',lambda:R.read_checkpoint(cp))
road('_replay_copy',lambda:R._replay_copy(w,0,0,[],None))
g,_v,x=_brig_alongside(); g.run(5); p=_written_of(x,g,tmp/'s.json'); sp=R.checkpoint_path(p)
road('read_checkpoint of a ship',lambda:R.read_checkpoint(sp))
b=R.checkpoint_bytes(w)
road('a cut file (failed read)',lambda:R._Unpickler(io.BytesIO(b[:int(len(b)*.98)])).load())
def bad():
    s=set(R.ADMITTED); 
    old=R.ADMITTED; R.ADMITTED=frozenset(s-{('freesail.world.lookout','Lookout')})
    try: R._Unpickler(io.BytesIO(b)).load()
    finally: R.ADMITTED=old
road('a refused name (failed read)',bad)
road('a world order',lambda:w.apply_world_order('nonsense','the driver') if hasattr(w,'apply_world_order') else w._apply_world_order('weather: wind from 200, 12 knots','the driver'))
u=R._Unpickler(io.BytesIO(b)); u.load(); print('memo after load',len(u.memo.copy()), 'ship-top kept', end=' ')
import gzip
f=gzip.open(sp); f.readline(); u=R._Unpickler(f); u.game(); print(len(u._kept),'worlds held by _kept')
