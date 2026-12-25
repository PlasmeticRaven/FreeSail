# ruff: noqa
"""An older save's spent court, the least mend tried in a copy: python trial_court30.py <copy>.
A day come and gone with no sentence and no job left is set again."""
import sys
p=f"{sys.argv[1]}/freesail/world/prizes.py"; s=open(p).read()
o='''    if rec.get("court_due") is not None:
        return
    salvage'''
n='''    if rec.get("court_due") is not None:
        waits = any(j.kind == "prize_court" for j in getattr(hull.dealings, "jobs", ()))
        if waits or tick <= int(rec["court_due"]) + 60:
            return  # an older build's court never sat, and its job was spent: set again
    salvage'''
assert s.count(o)==1; open(p,"w").write(s.replace(o,n))
