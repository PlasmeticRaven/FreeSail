# a save written by the other tree, opened here as the game opens it: cross28.py WRITE|READ FILE
import sys,os; sys.path.insert(0,os.getcwd())
from freesail.core import replay; from freesail.api.session import ship_factory
from tests.test_between_hulls import _brig_alongside
if sys.argv[1]=='WRITE': w,_v,_x=_brig_alongside(); w.submit('send the boat to the X with the master'); w.run(240); replay.save_to_file(w,sys.argv[2]); print('wrote',w.log.digest()[:16]); w.run(300); print('and goes on',w.log.digest()[:16])
else: w,r=replay.load_report(sys.argv[2],ship_factory); print(os.path.basename(os.getcwd()),'opens it by',r.how,'|',r.checkpoint,'|',w.log.digest()[:16],'boat away',w.dealings.boat.away); w.run(300); print('and goes on',w.log.digest()[:16])
