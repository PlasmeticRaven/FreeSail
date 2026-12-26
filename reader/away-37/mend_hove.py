# ruff: noqa
"""A mend tried: a course that lies across the wind is refused a ship hove to in the words a plain course is. python mend_hove.py (in a copy of the tree)"""
p="freesail/orders/navigation.py"; s=open(p).read()
a="    if judged.branch in COURSE_MANOEUVRES:\n        params: dict"
assert s.count(a)==1
open(p,"w").write(s.replace(a,"    if judged.branch in COURSE_MANOEUVRES:\n        if verbs.lying_to(ship):\n            raise OrderError(\"She is hove to; fill away before giving her a course.\")\n        params: dict"))
