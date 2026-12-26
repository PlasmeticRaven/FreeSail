from scene import *
from tests.test_captain_away import BELLS

out = Path(sys.argv[1])
w, x, h = taken()
h.model = Fake([BELLS], loop=True)
x.captain.take_up_again()
w.run(600)
g = openit(w, out / "w.json", "awake old captain, below in her")
y = g.vessels.find("X").crew
for _, s in harnesses_of(g):
    if not s.agent.released:
        s.model = Fake([BELLS], loop=True)
a, b = len(x.log), len(y.log)
for i in range(int(sys.argv[2])):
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
for n, z, k in (("live", x, a), ("opened", y, b)):
    L = [e for e in list(z.log)[k:] if e.actor.startswith("captain's rule") or "aground" in e.kind]
    print(n, "rules lines", len(L))
    [print("   ", e.tick, e.kind, e.text[:110]) for e in L[:6]]
print("faults", w.fault, g.fault)
