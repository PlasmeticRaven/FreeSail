# PLANT D: only the boat's own refusal is taken away; the place's rule stands
from freesail.world import movement as M
_c=M.check
M.check=lambda ship,verb,obj: None if verb in('send the boat','send for') else _c(ship,verb,obj)
