import sys, os; sys.path.insert(0, os.getcwd())
src = open("/scratch/keep/clog2.py").read().split("for m in range(1, to + 1):")[0]
exec(src)
for nm in ("_no_ground", "_stands_on", "_lies_to_first", "_to_anchor", "_charted_m", "_believes_the_chart", "_no_such_land"):
    f = getattr(CP.Captain, nm)
    def mk(nm, f):
        def g(self, *a, **k):
            r = f(self, *a, **k)
            if fr * 60 <= self.world.clock.tick: print("     ", self.world.clock.tick, nm, "->", str(r)[:110])
            return r
        return g
    setattr(CP.Captain, nm, mk(nm, f))
for m in range(1, to + 1): w.run(60)
