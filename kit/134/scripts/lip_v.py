"""An experiment, no code of the branch: what a heave-to that goes ahead of the waiting bracing (V=brace), or of that and the sail being set (V=set) would do at Lipari."""
import sys,os; sys.path.insert(0,os.getcwd())
from freesail.evolutions import runner as R
V=os.environ['V']; o=R.Runner.start
def start(self, ship, evo, *a, **k):
    eid=getattr(evo,'id',evo)
    if eid=='heave_to':
        work=[i for i in self.instances if i.evo.id=='brace' and i.waiting or V=='set' and (i.evo.id=='brace' or i.evo.verb==R.SET_VERB)]
        if work: self.belay(ship, work); print('BELAYED', [i.inst_id for i in work])
    return o(self, ship, evo, *a, **k)
R.Runner.start=start
exec(open(os.path.join(os.path.dirname(__file__),'lip.py')).read())
