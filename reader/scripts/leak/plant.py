# two assertions that fail without the mend on every Python: the memo empty; the reader gone with no collection
import sys,os,io,gc,weakref
sys.path.insert(0,os.getcwd())
from freesail.core import replay as R
from tests.test_reckoning import at_rest
b=R.checkpoint_bytes(at_rest(49.6,-5.2)); gc.collect(); gc.disable()
u=R._Unpickler(io.BytesIO(b)); u.load(); m=len(u.memo.copy()); r=weakref.ref(u); del u; print(sys.version.split()[0],'memo',m,'reader alive with no collection:',r() is not None)
