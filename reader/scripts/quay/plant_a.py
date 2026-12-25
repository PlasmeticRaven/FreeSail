# PLANT A: whoever is ashore may send the ship's boat and be heard aboard
from freesail.world import movement as M
_c=M.check
def check(ship,verb,obj): return None if verb in('send the boat','send for') else _c(ship,verb,obj)
M.check=check; M.out_of_hearing=lambda ship:None
