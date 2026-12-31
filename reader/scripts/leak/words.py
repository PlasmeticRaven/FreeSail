# what the caller shows when the read fails: a cut file, a spoiled one, a refused name
import sys,os,pathlib,tempfile,gzip
sys.path.insert(0,os.getcwd())
from freesail.core import replay as R
from freesail.api.session import ship_factory
from tests.test_reckoning import at_rest
w=at_rest(49.6,-5.2); w.run(30); d=pathlib.Path(tempfile.mkdtemp(dir=os.environ['S']+'/lkw')); R.save_to_file(w,d/'a.json'); cp=R.checkpoint_path(d/'a.json'); raw=gzip.open(cp).read()
def show(t,b):
    gzip.open(cp,'wb').write(b); g,r=R.load_report(d/'a.json',ship_factory); print(t,'|',r.how,'|',r.checkpoint,'|',g.log.digest()==w.log.digest())
show('whole',raw); show('cut in half',raw[:len(raw)//2]); show('spoiled',raw[:len(raw)//2]+b'\xff'*50+raw[len(raw)//2+50:]); show('refused name',raw.replace(b'freesail.world.lookout',b'freesail.world.lookoux',1))
