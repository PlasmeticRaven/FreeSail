"""Fault 135: every legs_for call in each scenario and regatta course, its plan by the
trunk's rule (old) beside the in-port rule (new). Usage: measure135.py OUTDIR HOURS"""
import json, sys, os, glob
from multiprocessing import Pool
from pathlib import Path
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
OUT = Path(sys.argv[1]); HOURS = float(sys.argv[2])

CYC, ARR, STOP = [], [], []
def legs_words(legs):
    return [f"{l.words} [{l.kind}]" for l in legs]

def install(rec):
    from freesail.world import captains as C
    orig = C.Planner.legs_for
    def wrapped(self, intent, start, departing="", figures=None):
        new = orig(self, intent, start, departing, figures)
        old = orig(self, intent, start, departing, None)
        key = (str(intent.kind), str(intent.destination), departing, round(start.lat_deg, 3), round(start.lon_deg, 3))
        tick = getattr(getattr(self.world, "clock", None), "tick", None)
        rec.append({"key": key, "tick": tick, "same": legs_words(old) == legs_words(new),
                    "old": legs_words(old), "new": legs_words(new), "fig": figures is not None})
        return new
    C.Planner.legs_for = wrapped
    f = C.Planner._fewest_that_serve
    def few(self, start, marks, end):
        got = f(self, start, marks, end)
        CYC.append([m[0] for m in marks]); return got
    C.Planner._fewest_that_serve = few
    a = C.Planner.arrived
    def arr(self, port, at, figures):
        got = a(self, port, at, figures); ARR.append(bool(got)); return got
    C.Planner.arrived = arr
    n = C.Captain._land_in_the_way
    def nw(self, p, leg):
        t = self._business.get("way_tried"); got = n(self, p, leg)
        if got: STOP.append(["near", self.world.clock.tick, self.name, self.intent.words, [self._business.get(C.NO_WAY), t, leg.words], C.plain_position(self.world.position)])
        return got
    C.Captain._land_in_the_way = nw
    from freesail.world import brains as B
    fp = B.FarCaptain._plan
    def fpl(self):
        got = fp(self)
        if got: STOP.append(["far", self.world.clock.tick, self.vessel.name, self.intent.words, got, C.plain_position(self.vessel.position), self.state, self._departing])
        return got
    B.FarCaptain._plan = fpl

def job(item):
    kind, path = item
    rec = []
    install(rec)
    try:
        if kind == "scenario":
            from freesail.world.scenarios import begin, load_scenario, make_scenario_world
            sf = load_scenario(path)
            w = make_scenario_world(sf)
            begin(w, sf)
            end = w.clock.tick + int(HOURS * 3600)
        else:
            import regatta as RG
            c = RG.load_course(path)
            if not c.intent:
                return path, {"skip": "no intent"}
            w = RG.course_world(c, intent=c.intent)
            end = w.clock.tick + int(min(HOURS * 3600, c.time_limit_s or HOURS * 3600))
        while w.clock.tick < end:
            w.run(min(600, end - w.clock.tick))
        err = None
    except Exception as e:  # noqa
        err = repr(e)[:300]
    seen = {}
    for r in rec:
        k = json.dumps([r["key"], r["old"], r["new"]])
        if k not in seen:
            seen[k] = r
    return path, {"calls": len(rec), "error": err, "plans": list(seen.values()), "cycles": CYC, "stopped": STOP, "arrived": sum(ARR), "asked": len(ARR), "via": sum(1 for r in rec if " via " in str(r["key"]))}

if __name__ == "__main__":
    items = [("scenario", p) for p in sorted(glob.glob("data/scenarios/*.yaml"))]
    items += [("course", p) for p in sorted(glob.glob("data/regatta/*.yaml")) + sorted(glob.glob("data/regatta/situations/*.yaml"))]
    OUT.mkdir(parents=True, exist_ok=True)
    items = [it for it in items if not (OUT / (Path(it[1]).stem + ("" if "scenarios" in it[1] else ".course") + ".json")).exists()]
    if len(sys.argv) > 3:
        items = [it for it in items if any(x in it[1] for x in sys.argv[3].split(","))]
    with Pool(int(os.environ.get("NPROC", "8")), maxtasksperchild=1) as pool:
        for path, res in pool.imap_unordered(job, items):
            (OUT / (Path(path).stem + ("" if "scenarios" in path else ".course") + ".json")).write_text(json.dumps(res, indent=1, default=str))
            print(path, res.get("calls"), res.get("error"), sum(1 for p in res.get("plans", []) if not p["same"]), flush=True)
