# loads of one file, over and over: the Worlds left. And of one written of a ship and not of her game, and of one refused.
import sys,os,gc,io,gzip,json; sys.path.insert(0,os.getcwd())
from pathlib import Path
from freesail.core import replay; from freesail.core.world import World
n=lambda:(gc.collect(),sum(isinstance(o,World) for o in gc.get_objects()))[1]
t=os.path.basename(os.getcwd())+' '+sys.version.split()[0]
F=Path('tests/fixtures/saves/m5c-cutter-tick34091.checkpoint'); a=n()
for i in range(8): replay.read_checkpoint(F)
print(t,'loads of a save: 8, Worlds left',n()-a)
from tests.test_between_hulls import _brig_alongside
w,_v,x=_brig_alongside(); b=replay.checkpoint_bytes(x); a=n()
for i in range(8): game,ship=replay._Unpickler(io.BytesIO(b)).game(); del game,ship
print(t,'of one written of a ship: 8, Worlds left',n()-a, '| a trial tried from aboard her:',type(replay.trial_copy(x,raising=True)).__name__)
import pickle; bad=pickle.dumps([w.clock.tick,os.getcwd]); 
for what in (bad,b[:len(b)//2]):
    try: replay._Unpickler(io.BytesIO(what)).load(); print('read?')
    except Exception as e: print(t,'refused:',type(e).__name__,str(e)[:90])
