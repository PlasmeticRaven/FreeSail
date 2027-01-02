# ruff: noqa
"""518's successor: the whole turn at the chat door, for the captain with another word beside it, abed, in a boat, and given it twice."""
import os, sys
sys.argv = ["x"]; sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests", __file__.rsplit("/", 2)[0] + "/orders-90"]
from told import *
def chat(ship):
    cl = GameClient("http://localhost:8000", "captain", http=g.http, ship=ship); br = M.Bridge(cl, MODEL, wait=0.0, slice_s=0.05, tell_owner=lambda t: None); read_whole(br, br.serve("state", {})); br.serve("stand_by", {"until": "eight bells"}); g.driver.tick(70); return br
def show(br, what):
    g.driver.tick(2); s = str(br.serve("state", {})); print("##", what); [print("   |", l[:260]) for l in s.splitlines() if any(k in l for k in ("rders are changed", "tells you", "You: ", "Well done", "orders, changed", "Your turn is open"))]; br.serve("stand_by", {"until": "eight bells"}); g.driver.tick(61)
for ship, pre in (("X", 'ship "X": '), ("", "captain: ")):
    g, w, x = game(); br = chat(ship); hull = x if ship else w; h = hull.agents["captain"]
    order(w, pre + "intent bound for Plymouth"); show(br, f"{ship or 'our own'}: alone")
    h.add_word("Well done.", "a word from the officer of the watch"); order(w, pre + "intent bound for Falmouth"); show(br, "a word before it")
    order(w, pre + "intent bound for Plymouth"); order(w, pre + "intent bound for Falmouth"); h.add_word("Well done.", "a word from the officer of the watch"); show(br, "twice and a word after")
    order(w, pre + "intent the hour has come; the captain of the Nancy, she bears up"); show(br, "free, with commas")
    for t in ("the captain goes below", "captain below", "captain: go below"):
        e = w.submit(t); print("  ", t, "->", e.text[:120])
    w.run(30); order(w, pre + "intent bound for Ushant"); show(br, "after going below")
