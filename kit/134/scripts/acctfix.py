"""SCRATCH, no build: a ship woken has her account begun afresh at the truth (the board from before her sleep laid
down first), as the captain's own setting of the reckoning does. import and call install()."""
import freesail.world.crews as K
def install():
    O=K._to_full
    def f(vessel):
        n=vessel.crew.navigation
        if n is not None: n.bring_up()
        O(vessel)
    K._to_full=f
