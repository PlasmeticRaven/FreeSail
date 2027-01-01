"""A trunk game saved half way through a tack and with two wears waiting, opened here (argv: save|open PATH)."""
import sys

from play import give, scene

from freesail.api.session import ship_factory
from freesail.core import replay

what, path = sys.argv[1:3]
for name, where, orders in (("tack", "starboard", [("tack ship", 60)]),
                            ("two wears", "road", [("steer SE by S", 30), ("steer SE by S", 30)])):
    if what == "save":
        w = scene(where, aweigh=240 if where == "road" else 0)
        for o, gap in orders:
            w.submit(o)
            w.run(gap)
        replay.save_to_file(w, f"{path}-{name[:3]}.json")
    else:
        w, how = replay.load(f"{path}-{name[:3]}.json", ship_factory)
        r = give(w, [("steer SE by S", 30)], after=1500)
        print(name, str(how)[:200], r["mode"], r["target"], r["head"], r["kn"], "aground", r["aground"])
