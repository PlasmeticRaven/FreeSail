# ruff: noqa
"""426 where his ship is another's as he is seated again: our officer has her as a prize, or she is given
back after; who has her, and what he has as he is put aboard. Run on both trees."""
import os, sys
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import Fake
from freesail.agents import tools as T
from freesail.world import movement, prizes
from tests.test_captain_away import _his_ship_and_he_away, _marks, BELLS
from tests.test_ship_lost_in_the_replay import _held_by
for case in ("taken, then seated again", "seated again, then taken", "taken, seated again, given back"):
    w, x, h = _his_ship_and_he_away("heave to"); O = "officer of the watch"; ours = _held_by(w, O, "our officer")
    def let(): h.door_act("stand_down", "to rest", "its own word"); h.reseat(Fake([BELLS], loop=True), identity="another", door="mcp")
    def take(): prizes._put_master(w, w.stations.holder(O), w.own, x, {})
    def show(t): c = x.captain; print("  ", t, "marks", _marks(x), "| hers", h.station.name, h.agent.deck, h.visiting, h.agent.state, h.no_post, "| ours", ours.station.name, ours.agent.deck, ours.agent.state, "|", list(x.agents), flush=True)
    print("##", case)
    if case.startswith("taken"): take(); show("taken"); let()
    else: let(); take()
    show("both"); w.run(60)
    if "given back" in case:
        try: prizes.retake(w, w.vessels.find("X"), by="the test", how="retaken"); show("retaken"); w.run(60)
        except Exception as e: print("   ", type(e).__name__, str(e)[:200])
    e = w.world_order(f"person: {h.station.person or 'Mr Bradley'} comes aboard the X"); print("    ", e.text[:160]); show("home"); w.run(120); show("two minutes on")
    print("    his order:", str(T.call(h.world, h.station.name, "submit_order", {"text": "steer west"}))[:130], "| ours:", str(T.call(ours.world, ours.station.name, "submit_order", {"text": "steer west"}))[:130]); show("after")
