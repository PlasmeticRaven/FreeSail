# ruff: noqa
"""A mend tried: a save with a pencil mark this game has not is not this game's. python mend21.py (in a copy of the tree)"""
p="freesail/core/replay.py"; s=open(p).read(); a="""    now = dict(_log_blocks(ours))
    for hid, block in _log_blocks(theirs):"""; assert s.count(a)==1
open(p,"w").write(s.replace(a,"""    mine = ours.get("chart_marks") or []
    if any(m not in mine for m in theirs.get("chart_marks") or []):
        return False  # the player's pencil, which is in no log
"""+a))
