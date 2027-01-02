# ruff: noqa
"""The chat door, his turn open when he is paused and the orders changed: what he reads before and after the resume; and the same with no pause at all."""
import os, sys
sys.argv = ["x"]; sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests", __file__.rsplit("/", 2)[0] + "/orders-90"]
from told import *
def show(br, what): s = str(br.serve("state", {})); print("  ##", what, "| times told in it:", s.count("Your orders are changed: bound"), "|", [l[:150] for l in s.splitlines() if "orders are changed" in l or l.startswith("Your turn") or "aused" in l])
for pause in (False, True):
    for reads in (True, False):
        g, w, x = game(); cl = GameClient("http://localhost:8000", "captain", http=g.http, ship=""); br = M.Bridge(cl, MODEL, wait=0.0, slice_s=0.05, tell_owner=lambda t: None); read_whole(br, br.serve("state", {})); h = w.agents["captain"]; g.driver.tick(5)
        print("##### paused", pause, "| reads it again before he answers", reads, "| turn open", h.open_sample is not None)
        if pause: h.pause("the owner's word")
        order(w, "captain: intent bound for Plymouth"); g.driver.tick(5)
        if reads: show(br, "while paused" if pause else "the turn still open")
        if pause: w.submit("resume the captain"); g.driver.tick(2)
        if reads: show(br, "after")
        for i in range(3): r = str(br.serve("stand_by", {"until": "eight bells"})); g.driver.tick(3); print("    stands by: told in the result", r.count("Your orders are changed: bound"), "waiting", h.agent.word); show(br, f"then {i}")
