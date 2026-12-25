# ruff: noqa
"""The delta's mends undone, one at a time: python plants30.py <letter> <copy>"""
import sys
n,d=sys.argv[1:]; B="freesail/world/brains.py"; C="freesail/world/captains.py"; R="freesail/world/crews.py"; Q="freesail/world/squadrons.py"; D="freesail/world/dealings.py"
P={"A":(B,'plan = self._let_go_off_her_port(legs) or _plan_of_legs(legs)','plan = _plan_of_legs(legs)'),
"B":(B,'        road = [("anchor", leg.port) for leg in legs[-1:] if leg.kind == "road"]\n        return _plan_of_legs(legs) + road','        return _plan_of_legs(legs)'),
"C":(R,'brain.lies_for_the_court():','False:'),
"D":(B,'            if self.lies_for_the_court():\n                return\n',''),
"E":(C,'elif of_a_set and self._business.pop("from_company", None):','elif False:'),
"F":(Q,'WELL_OFF_TIMES = 1.5','WELL_OFF_TIMES = 1.0'),
"G":(D,'prize = world_of(world).vessels.get(','prize = world.vessels.get('),
"H":(Q,'elif not his or self._made_out(world, vid):','else:'),
"I":(B,'near.legs[near.leg_i :] or legs)','legs)')}
f,o,r=P[n]; p=f"{d}/{f}"; s=open(p).read(); assert s.count(o)==1,(n,s.count(o)); open(p,"w").write(s.replace(o,r))
