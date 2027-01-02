# ruff: noqa
"""She is hoisted in by the order itself, no second being played: the launch lying close by her ship. argv: saves?"""
import sys; A0 = sys.argv[1:]; import base; globals().update({k: v for k, v in vars(base).items() if not k.startswith("__")})
def close(g, ship, boat, wait, order="come alongside"):
    """Pulls back to lie near her ship, oars laid on, and waits there; then the order."""
    w = g.world; print("  asked:", order, "|", g.driver.submit(order).text[:230]); return str(boat.id) not in w.hulls
for wait, door in (((0, "mcp"), (0, "api")) if A0 else ((0, "mcp"), (20, "mcp"), (20, "api"))):
    for order in (("come alongside",) if A0 else ("come alongside", "come aboard", "hoist in the launch")):
        g, ship, boat, p = start(); w = g.world; h = None
        if door == "mcp": b, t = bridge(g, "captain"); read_whole(b, b.serve("state", {})); b.serve("stand_by", UNTIL)
        else: c, _, _ = api(g, "captain")
        h = boat.agents["captain"]; g.driver.tick(wait); at = w.clock.tick; gone = close(g, ship, boat, wait, order)
        print(f"##### {door}, {wait} s after he sat, {order!r}: hoisted in at once {gone} | released {h.agent.released} {h.agent.released_reason}", flush=True)
        if not gone: continue
        if door == "mcp": print("  he asks:", read_whole(b, b.serve("state", {}))[:200].replace("\n", " / "))
        else: print("  he asks:", {k: str(v)[:160] for k, v in c.turns().items() if k in ("released", "words", "floor")})
        g.driver.tick(130); print("  director:", _seat_lines(w)[-1:], "| released", h.agent.released, h.agent.released_reason, "| seats", list(director_seats(w)))
        if door == "mcp": print("  he asks, two minutes on:", read_whole(b, b.serve("state", {}))[:200].replace("\n", " / ")); print("  he orders:", str(b.serve("submit_order", {"text": "steer north"}))[:260].replace("\n", " / ")); print("  he leaves for good:", read_whole(b, b.serve("opt_out", {"reason": "Enough.", "final": True}))[:200].replace("\n", " / ")); print("  may sit:", seating(w, "officer of the watch", WEIGHTS).ok)
        if "saves" in A0: roads(w, "after")
