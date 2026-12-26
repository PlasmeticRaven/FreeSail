from scene import *
from tests.test_captain_away import BELLS

out = Path(sys.argv[1])
w, x, h = taken()
h.model = Fake([BELLS], loop=True)
x.captain.take_up_again()
w.run(600)
g = openit(w, out / "en.json", "awake")
y = g.vessels.find("X").crew
for _, s in harnesses_of(g):
    if not s.agent.released:
        s.model = Fake([BELLS], loop=True)
a, b = len(x.log), len(y.log)
for q in (w, g):
    q.submit("set plain sail")
    q.submit("steer south")
    print(
        q.world_order(
            'ship: a frigate "Renommee" of France at 49 33 N 5 30 W, bound for Brest'
        ).data.get("result")
    )
for i in range(3):
    w.run(2400)
    g.run(2400)
    print(
        (i + 1) * 40,
        "min live",
        x.captain.state,
        m(x),
        w.vessels.find("X").position,
        "| opened",
        y.captain.state,
        m(y),
        g.vessels.find("X").position,
        flush=True,
    )
for n, z, k in (("live", x, a), ("opened", y, b)):
    L = [
        e
        for e in list(z.log)[k:]
        if "captain" in e.actor or "aground" in e.kind or "order" in e.kind
    ]
    print(n, len(L))
    [print("   ", e.tick, e.actor, e.kind, e.text[:120]) for e in L[:7]]
