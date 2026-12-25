# ruff: noqa
"""The two mends taken out, whole and in part: python plants36.py <letter> <copy>"""
import sys
n,d=sys.argv[1:]; M="freesail/world/movement.py"; R="freesail/core/replay.py"
P={"A":(R,"                    report.words += movement.with_a_captain_at_load(world)\n",""),        # 433 never called
"B":(M,"        if h.agent.released or not h.started:\n            continue\n        ship, post","        ship, post"),   # one let go counts as there
"C":(M,"post.name != CAPTAIN or cap is None or getattr(cap, \"seated\", False)","cap is None or getattr(cap, \"seated\", False)"),  # any station counts
"D":(R,"        if (module, name) == (_new.__module__, _new.__name__):\n            return self._made\n",""),   # 434: nothing kept back
"E":(R,"    if hers != (int(ship.seed), ship.log.digest()):","    if False:"),      # not held to what it says of her
"F":(R,"        return game, None if game is read else read","        return read, None"),   # the ship handed on
"G":(R,"        if self._top is Hull and isinstance(made, World):","        if isinstance(made, World):")}  # kept back of every file
f,o,r=P[n]; p=f"{d}/{f}"; s=open(p).read(); assert s.count(o)==1,(n,s.count(o)); open(p,"w").write(s.replace(o,r))
