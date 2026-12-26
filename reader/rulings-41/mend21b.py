# ruff: noqa
"""A mend tried: the standing book, the stations bound and the director's block are said by the orders, the inputs and the journals. python mend21b.py (in a copy of the tree)"""
p="freesail/core/replay.py"; s=open(p).read()
for a,b in(('    **dict.fromkeys(("standing_orders", "stations", "director", "crewed_settings"), SAME),\n','    "crewed_settings": SAME,\n    **dict.fromkeys(("standing_orders", "stations", "director"), SAID),\n'),):
    assert s.count(a)==1; s=s.replace(a,b)
open(p,"w").write(s)
