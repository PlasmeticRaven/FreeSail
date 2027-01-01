# ruff: noqa
"""A game with foreign-built ships met, hailed, boarded, spoken through by name, one left and met
again, saved at four points, with who everybody is. argv: out dir. Run on the trunk or here."""
import json, os, sys
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.core import replay
from tests.test_knowledge import world_at
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
w = world_at({"lat_deg": 49.5, "lon_deg": -5.5}); facts = {}
def who(v): return sorted((p.id, p.name, str(p.role), str(p.home), str(p.hull)) for p in v.registry.persons())
def crews(v): return {k: [s.name for s in h.ship.extra["crew"].sailors] for k, h in v.hulls.items() if h.ship.extra.get("crew")}
def put(name):
    replay.save_to_file(w, out / f"{name}.json", checkpoint=True)
    facts[name] = dict(tick=w.clock.tick, who=who(w), crews=crews(w), log=[(e.tick, e.kind, e.text) for e in w.log], hers={k: [(e.tick, e.kind, e.text) for e in h.log] for k, h in w.hulls.items()}, state=json.loads(json.dumps(w.state(), default=str)))
    (out / "facts.json").write_text(json.dumps(facts, default=str)); print(name, w.clock.tick, {k: h.people.captain.name for k, h in w.hulls.items() if h.people.captain}, flush=True)
def wo(x):
    e = w.world_order(x, "t"); print("  ", x[:70], "->", e.data["result"], e.text[:150]); return e
def do(x): e = w.submit(x); print("  ", x, "->", e.kind, e.text[:170]); return e
do("heave to"); w.run(30)
wo('ship: a corvette "X" of Britain at 49 30.3 N 5 30 W, bound for Falmouth'); wo('ship "X": intent bound for Falmouth')
wo('ship: a merchant brig "Nancy" of France at 49 30 N 5 29.6 W, bound for Brest'); wo('ship "Nancy": intent bound for Brest')
wo('ship: a topsail schooner "Gull" of Spain at 49 36 N 5 30 W, bound for Ferrol'); wo('ship "Gull": intent bound for Ferrol')
w.run(61); x, n, gull = (w.vessels.find(k) for k in ("X", "Nancy", "Gull")); put("met")
from freesail.agents import Fake, Harness, SamplingPolicy
from freesail.agents.agent import captain, officer
from freesail.agents.fake import call
from freesail.agents.model import Reply
for hull, make, whose in ((x.crew, captain, "a made-up captain of the X"), (w, officer, "a made-up officer of ours")):
    h = Harness(hull, make(SamplingPolicy.in_lockstep(300, "urgent"), world=hull), Fake([Reply(calls=(call("journal", note="We lie by."),)), Reply(calls=(call("stand_by", until="a notable event"),))], loop=True), save=lambda *_: None); h.model_name = whose; h.start()
w.run(20)
for v in (x, n):
    c = v.crew.people.captain.name; wo(f"say as {c}: Good day to you, Mr Pearce."); wo(f'ship "{v.name}": order heave to')
do("hail her: what ship is that?"); do("hail the Gull: what ship is that?")
mate = [p.name for p in x.crew.people.people][1]; wo(f"person: {mate} of the X comes aboard as a visitor"); wo(f"seat: nobody as {mate} for 3 samples")
w.run(600); do(f"say to {x.crew.people.captain.name}: I thank you"); do("steer SE"); do("fill away"); do("steer SE"); do("say to Mr Pearce Then pass the word to him, we make sail"); do("hail x: what news")
wo('ship "X": intent bound for Plymouth'); put("spoken"); w.run(1800); put("half an hour")
wo('ship: a corvette "Yule" of France at 49 31 N 5 20 W, bound for Brest'); w.run(1200); put("late")
