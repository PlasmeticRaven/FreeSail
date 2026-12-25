# ruff: noqa
"""The least mend of the stale marks, tried in a copy: python trial_mend30.py <copy>.
A ship weighing from a port begins a new passage, and the marks her captain had left of an old one are not for it."""
import sys
p=f"{sys.argv[1]}/freesail/world/brains.py"; s=open(p).read()
o="legs = planner.joining_the_track(self.vessel.position, near.legs[near.leg_i :] or legs)"
n="""marks = [] if self._departing else near.legs[near.leg_i :]
        legs = planner.joining_the_track(self.vessel.position, marks or legs)"""
assert s.count(o)==1; open(p,"w").write(s.replace(o,n))
