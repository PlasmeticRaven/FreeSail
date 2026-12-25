"""590287e1's behaviour on the mended tree: his marks serve every far plan, nobody tells the
sleeping captain, and only `in company` is struck at the parting."""
from freesail.world.brains import FarCaptain
from freesail.world.captains import Captain
FarCaptain._captain_asleep = lambda self: None
FarCaptain._marks_he_had = property(
    lambda self: tuple(self.vessel.crew.captain.legs[self.vessel.crew.captain.leg_i :])
    if getattr(self.vessel, "crew", None) is not None else (),
    lambda self, v: None, lambda self: None)
_enter, _leave = Captain._enter, Captain.leave_company
def enter(self, state):
    legs = self.legs, self.leg_i, self.leg_shaped_tick
    _enter(self, state)
    self.legs, self.leg_i, self.leg_shaped_tick = legs
def leave(self, why=""):
    legs, state = (self.legs, self.leg_i, self.leg_shaped_tick), self.state
    _leave(self, why)
    if state != "in company":
        self.legs, self.leg_i, self.leg_shaped_tick = legs
Captain._enter, Captain.leave_company = enter, leave
