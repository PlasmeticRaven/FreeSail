import sys,gc,io,os,weakref,time
sys.path.insert(0,os.getcwd())
from freesail.core import replay as R
from freesail.core.world import World
from tests.test_reckoning import at_rest
mend=sys.argv[1]=='mend'
if not mend: del R._Unpickler.load
print('==',sys.version.split()[0],sys.argv[1])
w=at_rest(49.6,-5.2); w.run(30); b=R.checkpoint_bytes(w)
class P(R._Unpickler): pass
def t(name,mk):
    gc.collect(); gc.disable(); u=mk(); r=weakref.ref(u) if hasattr(u,'__weakref__') else None
    n0=id(u); refs=[type(x).__name__+':'+(getattr(x,'__name__','') or '') for x in gc.get_referrers(u) if x is not globals()]
    tr='memo traversed' if any(isinstance(x,World) for x in gc.get_referents(u)) else 'memo NOT traversed'
    st=[type(x).__name__ for x in gc.get_referents(u)][:12]
    del u; alive=lambda: r() is not None
    a=alive(); gc.enable(); gc.collect(); print(f'  {name}: referrers {refs[:5]} | {tr} | referents {st} | alive after del {a}, after gc {alive()}')
def ok():
    u=R._Unpickler(io.BytesIO(b)); x=u.load(); return u
def refused(name=('freesail.world.lookout','Lookout')):
    u=R._Unpickler(io.BytesIO(b)); old=R.ADMITTED; R.ADMITTED=frozenset(set(old)-{name})
    try: u.load()
    except R.CheckpointRefused: pass
    finally: R.ADMITTED=old
    return u
t('good read',ok); t('refused read',refused); 
def cut():
    u=R._Unpickler(io.BytesIO(b[:-200]))
    try: u.load()
    except Exception: pass
    return u
t('cut read',cut)
# which late name leaves most
