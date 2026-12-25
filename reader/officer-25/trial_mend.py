# ruff: noqa
"""The reader's trial mend, on a scratch copy: python trial_mend.py <copy>. The captain's words to a
station are taken in their turn from that ship's own log (told ones whoever's voice: his, or a
standing order's); the named ones' own words from the inputs of that tick; from his seating on."""
import sys
p = sys.argv[1] + "/freesail/world/reports.py"; s = open(p).read()
a = s.index("    since = max((x.tick for x in getattr(agent, \"leavings\", None) or ()), default=-1)")
b = s.index("    vocab, lapsed = load_vocabulary(), [g.said() for g in named if g not in dated]")
new = '''    turns: list[tuple[str, Any, str]] = []
    dated = set()
    world, mine = world_of(ship), str(getattr(getattr(agent, "station", None), "name", "") or "")
    hulls = (getattr(world, "hulls", None) or {}).values()
    own = next((h for h in hulls if getattr(h, "ship", None) is ship), world)
    said: dict[int, list[str]] = {}
    for x in getattr(world, "inputs", None) or ():
        if x.get("order") and x.get("actor") in (None, "captain"):
            said.setdefault(int(x.get("tick") or 0), []).append(str(x["order"]))
    unkept = -1
    for e in reversed(list(own.log) if own is not None else []):
        d = e.data or {}
        if e.kind == "agent.stationed" and d.get("station") == mine and d.get("seating"):
            break
        if e.kind == "agent.told" and d.get("station") == mine and not d.get("kept"):
            if d.get("speaker") == "captain":
                unkept = e.tick
                break
            w = str(d.get("words") or "")
            if d.get("speaker") is None and left and _plain(left[-1]) == _plain(w):
                turns.append(("told", None, left.pop()))
            continue
        texts = []
        if e.kind == "agent.deck" and d.get("station") == mine and ("allowed" in d or "disallowed" in d):
            texts = [t for t in said.get(e.tick, ()) if (said_to(ship, t) or ("",))[0] == mine]
        elif e.kind == "order.rejected":
            to = said_to(ship, str(d.get("order") or ""))
            texts = [str(d["order"])] if to and to[0] == mine and to[1] == "may not" else []
        for t in reversed(texts):
            _s, kind, words = said_to(ship, t)
            if kind == "tell":
                continue
            try:
                grant = read_grant(ship, None, words)
            except OrderError:
                continue
            want = "allowed" if kind == "may" else "disallowed"
            if e.kind == "agent.deck" and d.get(want) != grant.verb:
                continue
            kept = grant if grant in named else Grant(grant.verb)
            if kept in named or kind == "may not":
                turns.append((kind, grant, words))
                dated.add(kept)
            break
    turns.reverse()
'''
open(p, "w").write(s[:a] + new + s[b:])
