from scene import *

out = Path(sys.argv[1])
w, x, h = taken()
w.run(1800)
g = openit(w, out / "k.json", "half an hour on, still in her")
y = g.vessels.find("X").crew
a, b = len(x.log), len(y.log)
for i in range(6):
    w.run(3600)
    g.run(3600)
    print(
        i + 1,
        "h live",
        m(x),
        w.vessels.find("X").position,
        "| opened",
        m(y),
        g.vessels.find("X").position,
        flush=True,
    )
print(
    "live rules lines",
    len([e for e in list(x.log)[a:] if e.actor.startswith("captain's rule")]),
    "opened",
    len([e for e in list(y.log)[b:] if e.actor.startswith("captain's rule")]),
)
for n, z, k in (("live", x, a), ("opened", y, b)):
    print(n)
    [print("   ", e.tick, e.actor, e.kind, e.text[:150]) for e in list(z.log)[k:][:14]]
print("faults", w.fault, g.fault, [e.text for e in y.log if "aground" in e.kind])
