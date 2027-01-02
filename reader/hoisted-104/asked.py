# ruff: noqa
"""Under a director's seat: the coxswain's model left once by its own word, is seated again and asked again; she is hoisted in before it answers. And what a model with no seat is asked to be, and where its yes puts it."""
import base; globals().update({k: v for k, v in vars(base).items() if not k.startswith("__")})
from tests.test_agent_api import At
NEW = "another-made-up-model-7"
def sit(w, ship, boat): return f"ship {[(n, h.model_name, h.station.person, h.agent.state) for n, h in ship.agents.items()]} | launch {[(n, h.model_name, h.agent.state, h.agent.released_reason) for n, h in boat.agents.items()]} | seats {[(k, s['what'], s.get('hull'), s.get('admitted')) for k, s in director_seats(w).items()]}"
for when in ("before he answers", "after his yes"):
    g, ship, boat, p = start(); w = g.world; a = At(g, "captain", model_name=WEIGHTS); print("#####", when, "| first:", a.asked.json().get("phase")); g.driver.tick(3); a.reply("", ("opt_out", {"final": False, "reason": "For now."})); g.driver.tick(61); print("  seat again:", _order(g, _seat("coxswain")).text[-200:])
    a = At(g, "captain", model_name=WEIGHTS); print("  asked again:", a.asked.status_code, a.asked.json().get("phase"), "|", str(a.asked.json().get("words"))[:260])
    if when == "after his yes": r = a.reply("", ("answer", {"text": "Yes."})); print("  yes:", r.get("phase")); 
    n = len(w.log); print("   ", sit(w, ship, boat)); _aboard_again(g, ship); g.driver.tick(3); print("  hoisted:", str(boat.id) not in w.hulls, sit(w, ship, boat))
    if a.asked.status_code != 200: print("  refused:", a.asked.text[:300]); continue
    r = a.yes_and_the_drill(); print("  answers yes:", r.get("phase"), "|", str(r.get("words"))[:400]); print("   ", sit(w, ship, boat)); print("   lines:", _seat_lines(w)[-2:]); print("   inputs:", [json.dumps(e)[:160] for e in w.inputs if "seat_admitted" in json.dumps(e)][-2:]); g.driver.tick(70); print("   a minute on", sit(w, ship, boat), _seat_lines(w)[-1:])
p = folder(); g, ship, boat = _in_the_launch(p); w = g.world; w.scenario.director["models"] = [WEIGHTS, NEW]; print("##### a model never asked; the director's order:", _order(g, f"seat: {NEW} as coxswain for 50 samples").text[-260:])
a = At(g, "captain", model_name=NEW); t = json.dumps(a.asked.json()); import re; print("  what it is asked:", [t[max(0, m.start() - 120):m.end() + 160] for m in re.finditer(r"launch|coxswain|Lawson|Bowen", t)][:5])
_aboard_again(g, ship); g.driver.tick(2); r = a.yes_and_the_drill(); print("  then:", r.get("phase"), sit(w, ship, boat)); t = json.dumps(a.reply("", ("state", {}))); print("  told:", [t[max(0, m.start() - 160):m.end() + 160] for m in re.finditer(r"Captain Bowen", t)][:3])
