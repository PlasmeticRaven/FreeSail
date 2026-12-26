"""merchant-brig: by which road the Rattler leaves the sea (the stack at the second he is put out), and his last hour."""
import os, sys, traceback; sys.path.insert(0, os.getcwd())
from freesail.world import ships as SH
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sf = load_scenario("data/scenarios/merchant-brig.yaml"); w = make_scenario_world(sf); begin(w, sf)
orig = SH.Vessel.put_out
def put_out(self):
    if self.name == "Rattler" and not self.done:
        print("PUT OUT at", w.clock.tick, "plan", self.plan, "intent", vars(self.brain.intent) if self.brain.intent else None, "state", self.brain.state); traceback.print_stack(limit=8)
    return orig(self)
SH.Vessel.put_out = put_out
while w.clock.tick < 33180:
    w.run(60)
    r = next((v for v in w.vessels.vessels if v.name == "Rattler"), None); h = next((v for v in w.vessels.vessels if v.name == "Hirondelle"), None)
    if r is None: break
    if w.clock.tick > 32400 and w.clock.tick % 120 == 0 or w.clock.tick % 3600 == 0: print(w.clock.tick, [round(r.position.lat_deg, 4), round(r.position.lon_deg, 4)], r.plan[:2], r.brain.state, "prize", [round(h.position.lat_deg, 4), round(h.position.lon_deg, 4)], flush=True)
print("cached brain:", {k: str(x)[:80] for k, x in vars(r.brain).items()} if r else "gone")
