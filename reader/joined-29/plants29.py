# ruff: noqa
"""The join's own mends undone: python plants29.py <letter> <copy>."""
import sys
n,d=sys.argv[1:]; Y="freesail/core/replay.py"; R="freesail/world/reports.py"; T="freesail/orders/stations.py"; C="freesail/core/acts.py"
P={"A":(Y,"report.words += heard + movement.in_no_boat_at_load(world)","report.words += movement.in_no_boat_at_load(world) + heard"),
"B":(Y,"report.words += heard + movement.in_no_boat_at_load(world)","report.words += heard"),
"C":(R,"        if a.general:\n            said +=","        if False:\n            said +="),
"D":(T,'        speaker = speaker or (_visitor_speaking(ship) if not by else None)\n        held = _held(','        held = _held('),
"E":(C,'        if d["kind"] == "agent.said":\n','        if False:\n')}
f,o,r=P[n]; p=f"{d}/{f}"; s=open(p).read(); assert s.count(o)==1,(n,s.count(o)); open(p,"w").write(s.replace(o,r))
