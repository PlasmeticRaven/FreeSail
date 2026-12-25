"""SCRATCH: the ruled line, and the board's time begun again at the waking (for a board empty at her sleep)."""
import freesail.world.crews as K
def install():
    O=K._to_full
    def f(vessel):
        n=vessel.crew.navigation
        if n is not None: n.bring_up(); n.reckoning.last_step_tick=vessel.crew.clock.tick
        O(vessel)
    K._to_full=f
