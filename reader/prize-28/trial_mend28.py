# ruff: noqa
"""The reader's trial mend: the far plan of a ship let go from her set joins the port's track where she
is, as her own captain's does: python trial_mend28.py <copy>"""
import sys
p=sys.argv[1]+"/freesail/world/brains.py"; s=open(p).read()
o='''        if self._departing:
            legs = self._weighed_from(legs)
        plan = _plan_of_legs(legs)
'''
assert s.count(o)==1
s=s.replace(o,'''        hers = getattr(getattr(self.vessel, "crew", None), "captain", None)
        if (getattr(hers, "_business", None) or {}).get("from_company"):
            legs = Planner(self.world).joining_the_track(self.vessel.position, legs)
'''+o); open(p,"w").write(s)
