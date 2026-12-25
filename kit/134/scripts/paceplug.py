"""The speed floors' own figures, passed or failed: the floor is a float that writes down what is held against it.
No test is changed: `best >= FLOOR` asks FLOOR.__le__(best) first, FLOOR being a subclass of float."""
import os
class Floor(float):
    def __le__(self, other):
        with open(os.environ["PACE_OUT"],"a") as f: f.write(f"{os.environ.get('PYTEST_CURRENT_TEST','').split('::')[-1].split(' ')[0]}\t{other:.0f}\t{float(self):.0f}\n")
        return float(self) <= other
def pytest_collection_modifyitems(items):
    for it in items:
        m=it.module
        for o in (m, getattr(m,"K",None)):
            for k in ("BUILD_MACHINE_FLOOR","CREWED_FLOOR_TICKS_S"):
                v=getattr(o,k,None)
                if v is not None and not isinstance(v,Floor): setattr(o,k,Floor(v))
