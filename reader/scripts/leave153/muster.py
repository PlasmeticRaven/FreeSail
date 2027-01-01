# a ship nobody has mustered, nobody seated: does the asking muster her, and does the deck's word differ
import sys,os; sys.path.insert(0,os.getcwd())
from tests.test_knowledge import world_at
from freesail.world import reports; from freesail.agents import watches
def new(): w=world_at(); return w
w=new(); b=lambda w:w.people._built
print(os.path.basename(os.getcwd()),'mustered at the start',b(w)); watches.held_officers(w); print(' after held_officers',b(w))
w=new(); print(' _ships_state on a ship not mustered:',reports._ships_state(w),'| mustered',b(w))
w=new(); w.run(120); print(' after 2 min with no order',b(w))
