"""Roads to a course lost, a course given late, or the error that stopped the game."""
import sys

from play import give, scene, show

HELD = [("steer SE by S", 45), ("steer W by N", 30)]  # at sea, in the wear: W by N held
G = [
    # a course held or waiting, and the captain belays
    ("belay that, held", "starboard", HELD + [("belay that", 0)]),
    ("belay all work, held", "starboard", HELD + [("belay all work", 0)]),
    ("belay the wear, held", "starboard", HELD + [("belay the wear", 0)]),
    ("steady, held", "starboard", HELD + [("steady", 0)]),
    ("over held: a shape", "starboard", HELD + [("shape a course for Ushant", 0)]),
    ("over held: points", "starboard", HELD + [("bear away two points", 0)]),
    ("over held: lie a-try", "starboard", HELD + [("lie a-try", 0)]),
    ("over held: full and by", "starboard", HELD + [("keep her full and by", 0)]),
    ("over held: a tack by name", "starboard", HELD + [("tack ship", 0)]),
    # manoeuvres by name that are neither tack nor wear
    ("boxhaul, then a course", "starboard", [("boxhaul", 20), ("steer S", 0)]),
    ("boxhaul waiting, then a course", "starboard",
     [("reef the topsails", 2), ("boxhaul", 10), ("steer S", 0)]),
    ("wear short round, then a course", "starboard", [("wear short round", 20), ("steer S", 0)]),
    ("held, then boxhaul", "starboard", HELD + [("boxhaul", 0)]),
    ("fill away, then a course", "starboard", [("heave to", 300), ("fill away", 5),
                                               ("steer SE", 0)]),
    ("held, heave to, fill away", "starboard", HELD + [("heave to", 400), ("fill away", 0)]),
    # the fifth: her sailing ended while a going about waits
    ("waiting, lie a-try", "road", [("steer SE by S", 20), ("lie a-try", 0)]),
    ("waiting, scud", "road", [("steer SE by S", 20), ("scud", 0)]),
    ("waiting, heave to", "road", [("steer SE by S", 20), ("heave to", 0)]),
    ("heave to, a shape, a steer", "road", [("heave to", 5), ("shape a course for Plymouth", 5),
                                            ("steer SE by S", 0)]),
    ("waiting, moor", "road", [("steer SE by S", 20), ("moor", 0)]),
    ("waiting, come to an anchor", "road", [("steer SE by S", 20), ("come to an anchor", 0)]),
    ("waiting, get under way again", "road", [("steer SE by S", 20), ("get under way", 0)]),
    ("waiting, furl all sail", "road", [("steer SE by S", 20), ("furl all sail", 0)]),
    ("by name then heave to then", "road", [("wear ship", 10), ("heave to", 10),
                                            ("steer SE by S", 0)]),
    ("waiting, strike the colours", "road", [("steer SE by S", 20), ("strike the colours", 0)]),
]
for name, where, orders in G:
    if len(sys.argv) > 1 and sys.argv[1] not in name:
        continue
    try:
        r = give(scene(where, aweigh=240 if where == "road" else 0,
                       work=None), orders)
        show(name, r)
    except Exception as e:
        import traceback

        print("## ERROR", name, type(e).__name__, str(e)[:300], traceback.format_exc()[-600:])
