# ruff: noqa
"""Doors for the coxswain's seat after she is hoisted in, by every name and door; what sits where; and a consent conversation under way as she is hoisted in."""
import base; globals().update({k: v for k, v in vars(base).items() if not k.startswith("__")})
OTHER = WEIGHTS + "b"
def state(w, ship): return f"at the ship's captain: {[(h.model_name, h.station.person, h.agent.state) for n, h in ship.agents.items() if n == 'captain']} | aboard {[x[:4] for x in aboard(w)]} | seats {[(k, s['what'], s.get('hull'), 'admitted' in s and s['admitted']) for k, s in director_seats(w).items()]}"
print("##### NO DOOR CAME WHILE SHE WAS AWAY: then each")
for name in ("captain", "coxswain", "Mr Lawson", "the captain", "officer"):
    for ship_ in ("", "the launch", "Amazon", "boat"):
        for kind in ("api", "mcp"):
            g, ship, boat, p = start(); w = g.world; s_ = {"boat": str(boat.id)}.get(ship_, ship_); _aboard_again(g, ship); g.driver.tick(2)
            try: r = api(g, name, s_)[1:] if kind == "api" else (bridge(g, name, s_)[1][:170].replace("\n", " / "),)
            except Exception as x: r = ("RAISED", type(x).__name__, str(x)[:160])
            sits = [(h.station.person, n) for n, h in ship.agents.items() if not h.agent.released and h.model_name == WEIGHTS]
            print(f"  {kind} {name!r} ship {ship_!r}: {str(r)[:230]} | SITS {sits}", flush=True)
print("##### THE SAME WITH ANOTHER MODEL'S NAME, NO SEAT (the trunk's way for a chat)")
for kind in ("api", "mcp"):
    g, ship, boat, p = start(); _aboard_again(g, ship); consent.Record(OTHER, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(p / "consent")
    r = api(g, "captain", "", OTHER)[1:] if kind == "api" else (bridge(g, "captain", "", OTHER)[1][:170].replace("\n", " / "),); print(f"  {kind}: {str(r)[:230]} |", state(g.world, ship)[:200])
print("##### HE SAT, WAS STOOD DOWN, AND HIS DOOR COMES AGAIN")
for kind in ("api", "mcp"):
    for wait in (2, 130):
        g, ship, boat, p = start(); w = g.world; b, t = bridge(g, "captain"); read_whole(b, b.serve("state", {})); b.serve("stand_by", UNTIL); g.driver.tick(20); _aboard_again(g, ship); h = boat.agents["captain"]; g.driver.tick(wait)
        r = api(g, "captain")[1:] if kind == "api" else (bridge(g, "captain")[1][:200].replace("\n", " / "),); print(f"  {kind}, {wait} s after: stood down {h.agent.released} | {str(r)[:300]} |", state(w, ship)[:330], flush=True)
        o = _order(g, _seat("captain")); print("     and the director orders a seat there:", o.text[-200:])
print("##### THE SEAT WITH NO DOOR: seat again, unseat, the launch manned a second time")
g, ship, boat, p = start(); w = g.world; _aboard_again(g, ship)
for o in ("seat again: coxswain", "seat again: captain", _seat("captain"), _seat("coxswain")): print("  ", o, "->", _order(g, o).text[-230:])
from tests.test_seat_kept_while_he_is_away import _into_the_launch
boat2 = _into_the_launch(g, ship); g.driver.tick(5); print("  manned again: same id", boat2.id == boat.id, "|", state(w, ship)); print("  api:", api(g, "captain")[1:], "|", state(w, ship)); print("  sits in the boat:", [(h.station.person, h.model_name) for h in boat2.agents.values()]); print("  unseat:", _order(g, "unseat: coxswain").text[-160:])
