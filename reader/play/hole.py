"""The builder's worse case (its own test's scene) and two small changes to it: the enemy under British colours; the enemy gone to another
quarter of ours since the words were read. Reads and prints."""
import os, sys; sys.path.insert(0, os.getcwd())
from tests.test_sail_by_name import _fight, _mark_of, _point
from freesail.world.signals import vessel_locker
def go(title, sails, false=False, quarter="on the starboard bow"):
    w = _fight(*sails)
    if false:
        c = vessel_locker(w.vessels.get("sail-1")).colours; c.nation, c.adjective = "britain", "British"; w.run(60)
    print("==", title); [print("    ", i["id"], i["words"][:150]) for i in w.readings["strangers"]["items"]]
    line = f"the frigate {quarter}, bearing {_point(w, 'sail-2')}, distant five cables"
    for o in (f"engage {line} to starboard", f"lay her aboard: {line}"):
        e = w.submit(o); print("   ", o, "->", e.kind, "| mark", _mark_of(w) or "-", "|", e.text[:260])
F, B = ("frigate", "france"), ("frigate", "britain")
go("the builder's case: the enemy closed, her French colours flying", ((*F, 33.0, .18), (*B, 31.0, .5)))
go("the same, the enemy under British colours", ((*F, 33.0, .18), (*B, 31.0, .5)), True)
go("the same, her French colours flying, but she bears now abeam", ((*F, 85.0, .18), (*B, 31.0, .5)))
go("the same, and she bears right ahead", ((*F, 0.0, .18), (*B, 31.0, .5)))
