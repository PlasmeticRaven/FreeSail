# ruff: noqa
"""Asked at the coxswain's, and she is hoisted in before the answer; then yes, no, or a leaving; and the same with the seat's model whose yes is on record but asked again."""
import base; globals().update({k: v for k, v in vars(base).items() if not k.startswith("__")})
from tests.test_agent_api import At
NEW = "another-made-up-model-7"
def sit(w, ship, boat): return f"ship {[(n, h.model_name, h.agent.state) for n, h in ship.agents.items()]} | launch {[(n, h.model_name, h.agent.state, h.agent.released_reason) for n, h in boat.agents.items()]} | hull in the game {str(boat.id) in w.hulls}"
for at_once in (False, True):
    for ans in ("yes", "no, for good", "yes, before the drill is done"):
        for door in ("mcp", "api"):
            p = folder(); g, ship, boat = _in_the_launch(p); w = g.world; w.scenario.director["models"] = [WEIGHTS, NEW]; e = _order(g, f"seat: {NEW} as coxswain for 50 samples")
            a = At(g, "captain", model_name=NEW, door=door); print(f"##### {door}, hoisted in {'at once' if at_once else 'in the run'}, {ans}:", e.data.get("result"), a.asked.status_code, a.asked.json().get("phase"))
            if a.asked.status_code != 200: print(a.asked.text[:300]); continue
            if "before the drill" in ans: a.reply("", ("answer", {"text": "Yes."}))
            if not at_once: g.driver.tick(20)
            _aboard_again(g, ship); g.driver.tick(2)
            r = a.reply("", ("opt_out", {"final": True, "reason": "Not this."})) if "no" in ans else a.yes_and_the_drill()
            print("   answered:", r.get("phase"), "|", str(r.get("words"))[:420]); print("   ", sit(w, ship, boat)); g.driver.tick(70); print("   a minute on:", sit(w, ship, boat), "| seats", [(k, s["what"], s.get("admitted")) for k, s in director_seats(w).items()], "|", _seat_lines(w)[-2:]); 
            if r.get("phase") == "station": print("   he asks state:", str(a.reply("", ("state", {})))[:300]); print("   he orders:", str(a.reply("", ("submit_order", {"text": "steer north"})))[:300])
