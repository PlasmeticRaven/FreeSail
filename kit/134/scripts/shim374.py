"""The old captain, with the two names that 374's tests import (nothing in the old code calls them)."""
from freesail.evolutions import scripts
from freesail.world import captains
def no_anchoring_here(ship):
    from freesail.ship.parts import ground_tackle
    tackle = ground_tackle(ship); anchor = tackle.by_words(None) if tackle is not None else None
    return scripts.cannot_anchor(ship, anchor, scripts._water_depth(ship))
scripts.no_anchoring_here = no_anchoring_here
captains.LIES_TO_GLASS_S = 1800
def _lie_short(self, why, p):
    self._waiting_at_road = True; self.give("come to an anchor", why=why); self._enter("at anchor")
captains.Captain._lie_short = _lie_short
captains.AT_THE_ROAD_NM = 0.25
_old_road = captains.Planner.no_farther_than_the_road
captains.Planner.no_farther_than_the_road = lambda self, legs, figures=None: _old_road(self, legs)
