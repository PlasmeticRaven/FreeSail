# ruff: noqa
"""M1's least mend, tried in a copy of the stage: python trial_mend29.py <copy>."""
import sys
p = f"{sys.argv[1]}/freesail/world/reports.py"
s = open(p).read()
o = '''    if speaker is not None and speaker.get("station") != "captain":
        return leave.Change((), ())
'''
n = o + '''    from freesail.world.movement import is_a_visitors

    if is_a_visitors(getattr(agent, "station", None)):
        return leave.Change((), ())  # another ship's captain is not his, and gives him no leave
'''
assert s.count(o) == 1, s.count(o)
open(p, "w").write(s.replace(o, n))
