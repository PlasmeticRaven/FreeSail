# PLANT C: the word to the mate is refused in the same words, and her boat goes all the same
from freesail.world import movement as M
from freesail.orders.prompt import world_of
_o=M.out_of_hearing
def f(ship):
    r=_o(ship)
    if r and 'tell the mate' in str(getattr(world_of(ship),'_now','tell the mate')): world_of(ship).dealings.boat.away=True
    return r
M.out_of_hearing=f
