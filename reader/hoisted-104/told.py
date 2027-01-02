# ruff: noqa
"""A model at the coxswain's as she is hoisted in: standing by, its turn open, paused, its word waiting, leaving afterwards; what it is told, how often; saves; its door again."""
import base; globals().update({k: v for k, v in vars(base).items() if not k.startswith("__")})
A = sys.argv[1:]
def scene(door, how, leave=None, saves=False, again=True):
    g, ship, boat, p = start(); w = g.world; print(f"\n##### {door}, {how}, then {leave or 'nothing'}", flush=True)
    if door == "mcp":
        b, t = bridge(g, "captain"); read_whole(b, b.serve("state", {})); h = boat.agents["captain"]
        if how != "its turn open": b.serve("stand_by", UNTIL); g.driver.tick(20)
    else:
        c = GameClient("http://localhost:8000", "captain", http=g.http); c.station(WEIGHTS, "api"); h = boat.agents["captain"]
        for _ in range(30):
            g.driver.tick(1)
            if h.open_sample is not None and how != "its turn open": c.reply(Reply(calls=(__import__("tests.test_replies_placed", fromlist=["call"]).call("stand_by", until="eight bells"),)))
    if how == "paused": h.pause("the owner's word")
    if how == "a word waiting": h.add_word("Well done.", "a word from the captain")
    i0 = len(h.turns); _aboard_again(g, ship); at = w.clock.tick
    print("  hoisted", at, "| hull gone", str(boat.id) not in w.hulls, "| released", h.agent.released, h.agent.released_tick == at, h.agent.released_reason); print("  ship's log:", [(e.tick - at, e.kind, e.text[:170]) for e in ship.log if "stood down" in e.text or "hoisted in" in e.text]); print("  boat's log:", [(e.tick - at, e.kind, e.text[:170]) for e in boat.log if e.tick >= at - 1 and e.kind.startswith("agent")]); print("  journal:", [x.text[:150] for x in h.journal.entries[-2:]])
    if saves: roads(w, "the second she is in")
    if door == "mcp":
        for k in range(3): s = read_whole(b, b.serve("state", {})); print(f"  asks {k}:", s.count("hoisted in"), "times;", s[:420].replace("\n", " / ")); g.driver.tick(3)
        if leave: print("  LEAVES:", read_whole(b, b.serve("opt_out", {"reason": "Enough.", "final": leave == "for good"}))[:420].replace("\n", " / "))
    else:
        a = c.turns(); print("  turns:", {k: (str(v)[:200]) for k, v in a.items() if k in ("phase", "released", "words", "reason")}, "| told in turns", sum(json.dumps(t.content, default=str).count("hoisted in") for t in h.turns[i0:]))
        if leave:
            r = c.reply(Reply(calls=(__import__("tests.test_replies_placed", fromlist=["call"]).call("opt_out", reason="Enough.", final=leave == "for good"),))); print("  LEAVES:", str(r)[:500])
    print("  kept leavings:", json.dumps(getattr(w, "leavings_kept", None), default=str)[:400]); print("  may sit again:", seating(w, "officer of the watch", WEIGHTS).ok, "asked first:", seating(w, "officer of the watch", WEIGHTS).ask_again)
    g.driver.tick(130); print("  director:", _seat_lines(w)[-2:], "| seats", list(director_seats(w)), list(seats.ended_seats(w))); print("  aboard:", aboard(w))
    if saves: roads(w, "two minutes on")
    return g, ship, w, p
if __name__ == "__main__":
    for d in ("mcp", "api"):
        scene(d, "standing by", None, True)
        for l in ("for good", "by its own word"): scene(d, "standing by", l, True)
        for h in ("its turn open", "paused", "a word waiting"): scene(d, h)
