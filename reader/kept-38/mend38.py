# ruff: noqa
"""Mends tried. python mend38.py (in a copy of the tree)
1: the hold is for a ship whose captain he still is: one with another master in her is not kept for him.
2: and one taken while he is away is let go of as her new master has her.
3: a prize is of the nation that holds her to her own judgement too (an older fault)."""
def sub(p,a,b):
    s=open(p).read(); assert s.count(a)==1,(p,s.count(a)); open(p,"w").write(s.replace(a,b))
sub("freesail/agents/harness.py","""        if cap.seated:
            cap.her_captain_goes()""","""        bound = getattr(hers, "stations", None) and hers.stations.holder(CAPTAIN)
        his = bound is None or bound.name == self.station.person
        if cap.seated and his:
            cap.her_captain_goes()""")
sub("freesail/world/prizes.py","""    _bind_captain(prize_hull, master)
""","""    _bind_captain(prize_hull, master)
    if getattr(prize_hull, "captain", None) is not None:
        prize_hull.captain.her_captain_is_back(let_go=True)
""")
sub("freesail/world/dealings.py","""        nation = getattr(self.world.scenario, "nation", None)
        if nation:""","""        from freesail.world.prizes import is_prize

        hers = getattr(self.world, "vessel", None)
        if hers is not None and is_prize(hers):
            return str(hers.nation)
        nation = getattr(self.world.scenario, "nation", None)
        if nation:""")
