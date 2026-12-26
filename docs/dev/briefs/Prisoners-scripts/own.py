from scene import *

out = Path(sys.argv[1])
for mm in (False, True):
    w, x, h = taken(mm)
    old = h.station.person
    t = f"mastermodel={mm}"
    seats(w)
    openit(w, out / f"a{mm}.json", t + " at once, old captain below in her")
    w.run(1800)
    seats(w)
    openit(w, out / f"b{mm}.json", t + " half an hour on, still in her")
    movement.put_aboard(w, next(p for p in w.registry.persons() if p.name == old), w.own)
    w.run(60)
    seats(w)
    g = openit(w, out / f"c{mm}.json", t + " old captain aboard us")
    w.run(3600)
    g and g.run(3600)
    openit(w, out / f"d{mm}.json", t + " an hour later")
    if g:
        print(
            "  on a hour: same log",
            g.log.digest() == w.log.digest(),
            m(g.vessels.find("X").crew) == m(x),
        )
    h.pause("t")
    openit(w, out / f"e{mm}.json", t + " old captain's model paused")
