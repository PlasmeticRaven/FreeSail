# ruff: noqa
"""The player at the officer's post, the coxswain's seat gone with the launch, and its door: the ship's captain's is not the player's own. Then the launch towing, a model her coxswain, the tow cast off."""
import base; globals().update({k: v for k, v in vars(base).items() if not k.startswith("__")})
from freesail.agents.seat import seat_player
from tests.test_seat_kept_while_he_is_away import _seated
p = folder(); g, ship, _ = _seated(p, ""); w = g.world; w.scenario.director["seats"] = 4; seat = seat_player(w, "officer", door="console"); print(seat.submit("go to the boat").text[:200]); boat = w.own; print("own", getattr(boat, "boat_id", None), [seat.submit(x).text[:80] for x in ("out oars", "give way")]); g.driver.tick(30)
print("seat:", _order(g, _seat("coxswain")).text[-200:], [(k, s["what"], s.get("hull")) for k, s in director_seats(w).items()]); print("come aboard:", seat.submit("come aboard").text[:160])
for _ in range(900):
    if not [x for x in w.hulls if "launch" in x]: break
    g.driver.tick(1)
print("hulls", list(w.hulls), "| player at", seat.station.name)
for kind in ("api", "mcp"):
    r = api(g, "captain")[1:] if kind == "api" else bridge(g, "captain")[1][:200].replace("\n", " / "); print("  door", kind, str(r)[:330], "| aboard", aboard(w), "| seats", [(k, s["what"], s.get("admitted")) for k, s in director_seats(w).items()])
print("  officer's door, the player's own post:", api(g, "officer")[1:])
p = folder(); g, ship, _ = _seated(p, ""); w = g.world; w.scenario.director["seats"] = 4; print("##### TOW:", g.driver.submit("tow her with the boat to the E").text[:200]); boat = next((h for k, h in w.hulls.items() if "launch" in k), None)
if boat is not None:
    c, ph, wd = api(g, "captain", str(boat.id)); print("  door by her id:", ph, wd); print("  seat:", _order(g, _seat("coxswain")).text[-220:])
    hs = list(boat.agents.values()); g.driver.tick(30)
    for o in ("cast off the tow", "belay the tow", "recall the boat"):
        e = g.driver.submit(o); print("  ", o, "->", e.text[:160]); 
        if str(boat.id) not in w.hulls: break
    print("  gone", str(boat.id) not in w.hulls, [(h.station.name, h.agent.released, h.agent.released_reason) for h in hs])
