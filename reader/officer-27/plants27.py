# ruff: noqa
"""The mends of 6793141e and 74764ff9 undone one by one in copies: python plants27.py <letter> <copy>."""
import sys
n,d=sys.argv[1:]; R="freesail/world/reports.py"; Y="freesail/core/replay.py"; C="freesail/core/acts.py"
P={
"A":(C,'        if d["kind"] == "agent.said":\n','        if False:\n'),
"B":(Y,'                except ReplayRefused:\n                    from freesail.world.reports','                except ZeroDivisionError:\n                    from freesail.world.reports'),
"C":(R,'''"from this save. It is to be asked for again."
        )
        out.append(said)
        a.notices.append(said)''','''"from this save. It is to be asked for again."
        )
        out.append(said)'''),
"D":(R,'        a.bidden, a.leaves, a.ordered, a.heard_upto = [], [], [], 0\n        a.allowances = {}\n        a.__dict__.pop("grants", None)\n        said','        said'),
"E":(Y,'report.words += [f"{why[0].upper()}{why[1:]}.", *no_leave_at_load(world)]','no_leave_at_load(world)'),
"F":(C,'        words = re.sub(r"^\\[[^\\]]*\\]\\s*", "", str(text))','        words = str(data.get("text") or "")'),
}
f,o,w=P[n]; p=f"{d}/{f}"; s=open(p).read(); assert s.count(o)==1,(n,s.count(o)); open(p,"w").write(s.replace(o,w))
