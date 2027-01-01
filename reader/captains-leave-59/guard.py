# ruff: noqa
"""(v) what the guard after the order holds back: the_one_asked with it and without it."""
import sys
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import re
import tests.test_captains_leave_153 as T
from freesail.world import leave
from freesail.orders.vocabulary import load_vocabulary
w,h=T._seated(); never=re.compile(r"(?!)"); real=leave._ON_TERMS
class Half:  # the guard after the order alone taken out: a clause with no asking keeps it
    def search(self,x):
        import inspect; return None if "rest" in inspect.currentframe().f_back.f_code.co_varnames and x==inspect.currentframe().f_back.f_locals.get("rest") else real.search(x)
A=["may I tell the master to shape a course if the wind heads us?","may I tell the lookout to hail the deck when he sees the land?","may I ask the master whether we weather the point?","may I make the signal to chase or to tack?","may I make the signal: strange sail or land?","may I say to the watch they may go below when the sail is made?","may I send the boat to the brig or the ship?","may I shape a course for Brest or Ushant?","may I steer for the brig if she shows her colours?","may I note in the log that we tacked before noon?","may I write a standing order: when the wind heads us tack ship?","at eight bells may I tack ship?","may I call the captain if it blows?","may I take in the royals before the squall?","may I send for the carpenter or his mate?"]
for a in A:
    leave._ON_TERMS=real; x=leave.the_one_asked.__wrapped__(w.ship,load_vocabulary(),a) if hasattr(leave.the_one_asked,"__wrapped__") else leave.the_one_asked(w.ship,load_vocabulary(),a)
    leave._ON_TERMS=Half(); y=leave.the_one_asked.__wrapped__(w.ship,load_vocabulary(),a) if hasattr(leave.the_one_asked,"__wrapped__") else leave.the_one_asked(w.ship,load_vocabulary(),a+" ")
    print(f"{a!r:75} with {x!r:45} without {y!r}", "  <== DIFFERS" if x!=y else "")
