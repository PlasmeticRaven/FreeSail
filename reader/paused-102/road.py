# ruff: noqa
"""Paused by the game's own road (the same reply over and over, a nudge, and again), resumed by the order; saves at each step by each road. And the next to hold the
station of one let go with the word waiting."""
import os, sys
A0 = sys.argv[1:]
sys.argv = ["x"]; sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests", __file__.rsplit("/", 2)[0] + "/orders-90"]
from told import *
A = A0
HOW = "empty"
def stuck(change):
    global g, w
    g, w, x = game(); c = door(g, "captain", ""); h = w.agents["captain"]
    k = 0
    for i in range(6000):
        g.driver.tick(1)
        if h.agent.paused: break
        if h.open_sample is not None: c.reply(Reply(text="", calls=()) if HOW == "empty" else Reply(calls=(call("submit_order", order="steer E"),)))
    print("paused:", h.agent.paused, h.agent.state, h.agent.pause_reason, "at", w.clock.tick, h.agent.samples)
    if change: order(w, "captain: intent bound for Plymouth")
    roads(w, "paused"); n = len(h.turns); print(w.submit("resume the captain").text[:200]); run(g, 5, (h, c))
    for t in h.turns[n:]:
        if t.role == "data": print("   TURN", t.content.get("reason"), "|", t.content.get("word"))
    roads(w, "resumed"); run(g, 100, (h, c)); roads(w, "later")
for HOW in ("empty", "repeat"):
    for ch in (False, True): print("#####", HOW, "changed", ch); stuck(ch)
if "next" in A: print("##### THE NEXT TO HOLD IT")
for ship, pre, paused in () if "next" not in A else (("X", 'ship "X": ', True), ("X", 'ship "X": ', False), ("", "captain: ", True)):
    g, w, x = game(); hull = x if ship else w; c = door(g, "captain", ship); h = hull.agents["captain"]; run(g, 90, (h, c))
    if paused: h.pause("the owner's word")
    order(w, pre + "intent bound for Plymouth"); h.stand_down("leave", by="the captain"); order(w, pre + "intent bound for Ushant"); run(g, 30); c2 = door(g, "captain", ship, "b"); h2 = hull.agents["captain"]; n = 0; print("  another holds it:", h2 is not h, h2.agent.state); run(g, 90, (h2, c2))
    for t in h2.turns: 
        s = json.dumps(t.content, default=str)
        if "orders are changed" in s or "intent" in s: print("   ", t.role, t.content.get("reason") if isinstance(t.content, dict) else "", "| word:", t.content.get("word") if isinstance(t.content, dict) else "", "|", [s[max(0, m - 60):m + 120] for m in [s.find("The intent")] if m >= 0])
