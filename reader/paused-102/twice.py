# ruff: noqa
"""Every turn after a resume that follows the game's own pause: is the sentence given twice? With a word of another kind beside it, the same question."""
import os, sys
sys.argv = ["x"]; sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests", __file__.rsplit("/", 2)[0] + "/orders-90"]
from told import *
def show(h, n):
    for t in h.turns[n:]: print("      ", w.clock.tick, t.role, {k: v for k, v in t.content.items() if k in ("reason", "word", "tick")} if isinstance(t.content, dict) else str(t.content)[:130])
for what in ("orders", "orders, he answers while paused", "another word", "nothing"):
    g, w, x = game(); c = door(g, "captain", ""); h = w.agents["captain"]
    for i in range(3000):
        if h.agent.paused: break
        g.driver.tick(1)
        if h.open_sample is not None: c.reply(Reply(calls=(call("submit_order", text="steer E"),)))
    print("#####", what, "paused", h.agent.paused, h.agent.pause_reason, "open sample", h.open_sample is not None, "turns", len(h.turns))
    if what.startswith("orders"): order(w, "captain: intent bound for Plymouth")
    elif what != "nothing": h.add_word("Well done.", "a word from the officer of the watch")
    n = len(h.turns); print("  while paused, he", "answers" if "answers" in what else "is silent"); (run(g, 20, (h, c)) if "answers" in what else g.driver.tick(20)); show(h, n); print("  word waiting:", h.agent.word, "open", h.open_sample is not None); n = len(h.turns); w.submit("resume the captain"); print("  resumed")
    for _ in range(40):
        g.driver.tick(1)
        show(h, n)
        n = len(h.turns)
        if h.open_sample is not None: c.reply(Reply(calls=(IDLE,))); print("    replied at", w.clock.tick, "word left:", h.agent.word, h.agent.state)
