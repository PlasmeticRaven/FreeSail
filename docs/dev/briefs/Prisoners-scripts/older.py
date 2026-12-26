# run under the older tree with "saveonly"
from scene import *

out = Path(sys.argv[1])
for mm in (False, True):
    w, x, h = taken(mm)
    old = next(p for p in w.registry.persons() if p.name == h.station.person)
    x.captain.take_up_again()
    w.run(600)
    openit(w, out / f"r1{mm}.json", f"real older build, master model={mm}, below in her")
    movement.put_aboard(w, old, w.own)
    w.run(60)
    openit(w, out / f"r2{mm}.json", f"real older build, master model={mm}, aboard us")
