# ruff: noqa
"""The mends of 535fc8af undone one by one in copies: python plants26.py <letter> <copy>."""
import sys
n,d=sys.argv[1:]; R="freesail/world/reports.py"; Y="freesail/core/replay.py"
P={
"A":(R,'if data.get("speaker") or data.get("kept"):','if data.get("by") or data.get("speaker") or data.get("kept"):'),
"B":(R,'hers = next((h for h in hulls if getattr(h, "ship", None) is ship), world)','hers = next((h for h in hulls if getattr(h, "ship", None) is not ship), world)'),
"C":(R,'elif e.kind in ("order.accepted", "order.rejected") and','elif e.kind == "order.accepted" and'),
"D":(R,'            taken_again = True\n            break\n','            taken_again = True\n'),
"E":(R,'        data = e.data or {}\n        if e.kind == "agent.stationed"','        data = e.data or {}\n        if e.tick <= max((x.tick for x in getattr(agent, "leavings", None) or ()), default=-1):\n            taken_again = True\n            break\n        if e.kind == "agent.stationed"'),
"F":(Y,'    try:\n        return reports.heard_at_load(world)\n    except Exception as e:','    try:\n        return reports.heard_at_load(world)\n    except ZeroDivisionError as e:'),
"G":(R,'if e.kind == "agent.answered" and answers:','if e.kind == "agent.answered" and answers and False:'),
"H":(R,'if e.kind == "agent.said" and answers and data.get("question"):','if False:'),
"I":(R,'if unkept or not taken_again:','if unkept:'),
"J":(R,"            if a.released:\n                continue  # nobody's, and what he allowed ended as it was left\n",""),
"K":(R,'            if data.get("speaker") == "captain":\n                unkept = True\n                break\n',''),
"L":(R,"        for kind, grant, words in turns:\n            if kind == \"told\":","        turns = [(\"may\", g, g.said()) for g in named if g not in dated] + turns\n        for kind, grant, words in turns:\n            if kind == \"told\":"),
"M":(R,'            if to is None or to[0] != mine:','            if to is None:'),
"N":(R,' or str(actor).startswith(RULE_ACTOR_PREFIXES)',''),
"O":("freesail/world/leave.py",'                out.append(Heard(text, how == ASKS, late, after))','                if how != HOLDS:\n                    out.append(Heard(text, how == ASKS, late, after))'),
"P":("freesail/world/leave.py",'            around = f"{head} {rest} {clauses[k','            if how == HOLDS:\n                k, last = k + used, None\n                continue\n            around = f"{head} {rest} {clauses[k'),
}
f,o,w=P[n]; p=f"{d}/{f}"; s=open(p).read(); assert s.count(o)==1,(n,s.count(o)); open(p,"w").write(s.replace(o,w))
