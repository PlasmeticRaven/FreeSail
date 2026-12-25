"""Writes down each test in which a ship is woken again (crews._to_full), or sleeps with an empty board. Changes nothing."""
import os
def note(what):
    with open(os.environ["WAKE_OUT"],"a") as f: f.write(f"{os.environ.get('PYTEST_CURRENT_TEST','(fixture)')}\t{what}\n")
def pytest_configure(config):
    import freesail.world.crews as K
    O,D=K._to_full,K.demote
    def full(v):
        n=getattr(v.crew.navigation,"_n",None); note(f"woken {v.name} pegged {n} tick {v.crew.clock.tick}"); return O(v)
    def dem(world,v):
        h=v.crew
        if h is not None and h.shape=="full" and h.navigation is not None and h.navigation._n==0: note(f"empty at sleep {v.name}")
        return D(world,v)
    K._to_full,K.demote=full,dem
