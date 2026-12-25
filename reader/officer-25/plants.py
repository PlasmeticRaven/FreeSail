# ruff: noqa
"""The mends undone one by one in scratch copies: python plants.py <n> <copy>."""
import sys
n, d = sys.argv[1:]; R="freesail/world/reports.py"
P = {
 # M1: to whom the word was said is not asked
 "1": (R, "if to is None or to[0] != mine:", "if to is None:"),
 # M2: a model captain's words in the log are not looked for, and an undated grant stands
 "2": (R, 'and (e.data or {}).get("speaker") == "captain"', 'and (e.data or {}).get("speaker") == "nobody"'),
 # M2, the other half: a grant with no date is given again instead of lapsing
 "3": (R, "        for kind, grant, words in turns:\n            if kind == \"told\":", "        turns = [(\"may\", g, g.said()) for g in named if g not in dated] + turns\n        for kind, grant, words in turns:\n            if kind == \"told\":"),
 # S1: the bare yes, the order read only where the question gives one
 "4": ("freesail/agents/harness.py", "order = leave.named_in(ship, load_vocabulary(), question)", "order = next((h.text for h in leave.orders_in(ship, load_vocabulary(), question) if h is not None), \"\")"),
 # the load does not say it, nor hear at the door
 "5": ("freesail/core/replay.py", "report.words += reports.heard_at_load(world)", "pass"),
 # a station nobody holds is told
 "6": (R, "            if a.released:\n                continue  # nobody's, and what he allowed ended as it was left\n", ""),
}
f, old, new = P[n]; p=f"{d}/{f}"; s=open(p).read(); assert s.count(old)==1, s.count(old); open(p,"w").write(s.replace(old,new))
