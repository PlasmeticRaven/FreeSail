"""Which shipped day can package 134's work in gate 8b touch: a day sailed with no orders on the tree it is
started in, and each time one of the mends does anything written down: the prize (221, 372), the anchor's order
(313), "gone in", the ship asleep out of her set (395), the captain without ground (374). A day with nothing
written down is a day none of them moved. day8b.py OUT.json SCENARIO HOURS"""
import sys, os, json, time
sys.path.insert(0, os.getcwd())
import freesail.world.captains as K, freesail.world.squadrons as Q, freesail.world.brains as B, freesail.world.prizes as P
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
out, scen, hours = sys.argv[1], sys.argv[2], float(sys.argv[3]); t0 = time.time()
EV = []; W = {}
def tick(): return int(W["w"].clock.tick) if "w" in W else -1
SEEN = {}
def note(kind, who, *more):
    k = (kind, str(who)); SEEN[k] = SEEN.get(k, 0) + 1
    if SEEN[k] <= 12: EV.append([tick(), kind, str(who), *[str(m)[:160] for m in more]])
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
if hasattr(Q.Squadron, "let_all_go"):
    la = Q.Squadron.let_all_go
    def all_go(self, world):
        note("404 all let go", self.name, self.commander, [getattr(Q._body(world, m), "name", m) for m in self.others()]); return la(self, world)
    Q.Squadron.let_all_go = all_go
SETS = set()
import freesail.evolutions.runner as R
def named(self): return getattr(getattr(self, "world", None), "ship", None) and self.world.ship.name
if hasattr(R.Runner, "_let_be_for_the_anchor"):
    lb = R.Runner._let_be_for_the_anchor
    def let_be(self, ship, work):
        if work: note("313 cast let be", ship.name, [i.evo.id for i in work])
        return lb(self, ship, work)
    R.Runner._let_be_for_the_anchor = let_be
    ww = R.Runner._work_gives_way_to_the_anchor
    def way(self, ship, inst, crew, got):
        r = ww(self, ship, inst, crew, got)
        if r: note("313 work held", ship.name, inst.evo.id)
        return r
    R.Runner._work_gives_way_to_the_anchor = way
if hasattr(R.Runner, "_let_casts_be"):
    lcb = R.Runner._let_casts_be
    def casts_be(self, ship, work, order):
        if work: note("313/413 cast let be", ship.name, order, [i.evo.id for i in work])
        return lcb(self, ship, work, order)
    R.Runner._let_casts_be = casts_be
    ww = R.Runner._work_gives_way_to_the_anchor
    def way(self, ship, inst, crew, got):
        r = ww(self, ship, inst, crew, got)
        if r: note("313 work held", ship.name, inst.evo.id)
        return r
    R.Runner._work_gives_way_to_the_anchor = way
if hasattr(Q.Squadron, "_leader_gone_in"):
    gi = Q.Squadron._leader_gone_in
    def gone(self, world, vid, times=1.0):
        r = gi(self, world, vid, times)
        if r: note("gone in", getattr(Q._body(world, vid), "name", vid), r, times)
        return r
    Q.Squadron._leader_gone_in = gone
if hasattr(K.Captain, "_lie_short") and hasattr(K.Captain, "_stands_on") and hasattr(K.Captain, "_lies_to"):
    ls = K.Captain._lie_short; so = K.Captain._stands_on; lt = K.Captain._lies_to
    def lie(self, why, p):
        r = ls(self, why, p); note("374 lies short", self.world.ship.name, "anchor" if r else "heaves to", why); return r
    def stands(self, leg, dist, p):
        r = so(self, leg, dist, p)
        if r: note("374 stands on", self.world.ship.name, leg.words, round(dist, 2))
        return r
    K.Captain._lie_short = lie; K.Captain._stands_on = stands
    if hasattr(K.Captain, "_lies_to_first"):
        lf1 = K.Captain._lies_to_first
        def first(self, why, p):
            ground = self._no_ground(p) is None; r = lf1(self, why, p)
            if r: note("374 lies to first", self.world.ship.name, "over ground, the shore close" if ground else "no ground", why)
            return r
        K.Captain._lies_to_first = first
    ng = K.Planner.no_farther_than_the_road
    def nof(self, legs, figures=None):
        r = ng(self, legs, figures); note("221 no farther", getattr(self.world.ship, "name", "?"), r[-1].kind if r else ""); return r
    K.Planner.no_farther_than_the_road = nof
sf = load_scenario(f"data/scenarios/{scen}.yaml")
w = make_scenario_world(sf, seed=None); W["w"] = w; begin(w, sf)
PL = []; far = set()
FALSE = {}
def false_state():
    """Fault 374's measure: a captain "at anchor" or "in port" by his state while nothing holds the ground."""
    for h in list(w.hulls.values()):
        cap = getattr(h, "captain", None); st = getattr(cap, "state", None)
        if st not in ("at anchor", "in port") or getattr(h, "position", None) is None: continue
        x = getattr(h.ship, "extra", None) or {}
        if getattr(h, "at_anchor", False) or x.get("aground") or x.get("moored") or x.get("mooring"): continue
        r = FALSE.setdefault(f"{getattr(h.ship, 'name', h.id)} | {st}", {"from": int(w.clock.tick), "minutes": 0, "way": 0.0})
        r["minutes"] += 1; r["to"] = int(w.clock.tick); r["way"] = max(r["way"], round(abs(float(getattr(h.ship.dyn, "u", 0.0) or 0.0)), 2))
    for v in w.vessels.vessels:
        if getattr(getattr(v, "crew", None), "awake", False): continue
        st = getattr(getattr(v, "brain", None), "state", None)
        if st in ("at anchor", "in port") and v.speed_kn > 0.5:
            r = FALSE.setdefault(f"{v.name} (far) | {st}", {"from": int(w.clock.tick), "minutes": 0, "way": 0.0})
            r["minutes"] += 1; r["to"] = int(w.clock.tick); r["way"] = max(r["way"], round(v.speed_kn, 1))
while w.clock.tick < hours * 3600:
    w.run(60); false_state()
    for q in w.squadrons.sets: SETS.add((q.id, q.commander, len(q.members)))
    if w.clock.tick % 300: continue
    for v in w.vessels.vessels:
        c = getattr(v, "crew", None)
        if c is None or not getattr(c, "awake", True): far.add(v.name)
    if w.clock.tick % 3600 == 0: PL.append([w.clock.tick, w.log.digest()[:16], sorted([v.name, round(v.position.lat_deg, 6), round(v.position.lon_deg, 6)] for v in w.vessels.vessels)])
json.dump({"scen": scen, "events": EV, "counts": {" | ".join(k): n for k, n in SEEN.items()}, "places": PL, "false": FALSE, "far": sorted(far), "sets": sorted(SETS), "digest": w.log.digest(), "log": [[e.tick, e.kind, str(e.actor or ""), str(getattr(e, "ship", "") or ""), e.text] for e in w.log], "wall": round(time.time() - t0)}, open(out, "w"))
print(scen, round(time.time() - t0), "s", w.log.digest()[:16], "far", len(far), "sets", sorted(SETS), "events", len(EV), "FALSE", json.dumps(FALSE, ensure_ascii=False), json.dumps(EV, ensure_ascii=False)[:1500], flush=True)
