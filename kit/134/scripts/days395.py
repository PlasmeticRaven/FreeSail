"""Which shipped day can the prize's must (a sleeping captain told), 372's three, or 395 touch: a day
sailed with no orders on the tree it is started in, and each time one of them does anything written down.
days395.py OUT.json SCENARIO HOURS"""
import sys, os, json, time
sys.path.insert(0, os.getcwd())
import freesail.world.captains as K, freesail.world.squadrons as Q, freesail.world.brains as B, freesail.world.prizes as P
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
out, scen, hours = sys.argv[1], sys.argv[2], float(sys.argv[3]); t0 = time.time()
EV = []; W = {}
def tick(): return int(W["w"].clock.tick) if "w" in W else -1
def note(kind, who, *more): EV.append([tick(), kind, str(who), *[str(m)[:160] for m in more]])
def marks(cap): return [l.name if hasattr(l, "name") else str(l)[:40] for l in cap.legs[cap.leg_i:]]
if hasattr(K.Captain, "told_asleep"):
    ta = K.Captain.told_asleep
    def told(self, intent, words):
        note("told asleep", getattr(self.world.ship, "name", "?"), "was " + str(self.intent_words), "now " + str(words), marks(self), [k for k in self._business if k in ("from_company", "parted", "covering")])
        return ta(self, intent, words)
    K.Captain.told_asleep = told
if hasattr(K.Captain, "_strike_his_marks"):
    sm = K.Captain._strike_his_marks
    def strike(self):
        if self.legs: note("marks struck", getattr(self.world.ship, "name", "?"), self.state, marks(self))
        return sm(self)
    K.Captain._strike_his_marks = strike
if hasattr(Q, "_lay_her_own_way"):
    lw = Q._lay_her_own_way
    def lay(world, body):
        was = list(body.plan or []); lw(world, body)
        if list(body.plan or []) != was: note("395 way laid", body.name, body.plan)
    Q._lay_her_own_way = lay
if hasattr(B.FarCaptain, "_let_go_off_her_port"):
    lg = B.FarCaptain._let_go_off_her_port
    def let(self, legs):
        r = lg(self, legs)
        if r: note("let go off her port", self.vessel.name, r)
        return r
    B.FarCaptain._let_go_off_her_port = let
lf = B.FarCaptain.lies_for_the_court if hasattr(B.FarCaptain, "lies_for_the_court") else None
if lf:
    def lies(self):
        r = lf(self)
        if r: note("lies for the court", self.vessel.name)
        return r
    B.FarCaptain.lies_for_the_court = lies
ol = Q.Squadron.leave
def leave(self, world, vid, why=""):
    b = Q._body(world, vid); note("leaves her set", getattr(b, "name", vid), why, "awake" if getattr(getattr(b, "crew", None), "awake", False) else "asleep"); return ol(self, world, vid, why)
Q.Squadron.leave = leave
sf = load_scenario(f"data/scenarios/{scen}.yaml")
w = make_scenario_world(sf, seed=None); W["w"] = w; begin(w, sf)
PL = []; far = set()
while w.clock.tick < hours * 3600:
    w.run(300)
    for v in w.vessels.vessels:
        c = getattr(v, "crew", None)
        if c is None or not getattr(c, "awake", True): far.add(v.name)
    if w.clock.tick % 3600 == 0: PL.append([w.clock.tick, w.log.digest()[:16], sorted([v.name, round(v.position.lat_deg, 6), round(v.position.lon_deg, 6)] for v in w.vessels.vessels)])
json.dump({"scen": scen, "events": EV, "places": PL, "far": sorted(far), "digest": w.log.digest(), "wall": round(time.time() - t0)}, open(out, "w"))
print(scen, round(time.time() - t0), "s", w.log.digest()[:16], "far", len(far), "events", len(EV), json.dumps(EV, ensure_ascii=False)[:1500], flush=True)
