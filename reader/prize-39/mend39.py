# ruff: noqa
"""A mend tried: as a prize master is put into her, her old captain's marks go with the hold. python mend39.py (in a copy of the tree)"""
p="freesail/world/prizes.py"; s=open(p).read(); a="        captain.her_captain_is_back(let_go=True)\n"; assert s.count(a)==1
open(p,"w").write(s.replace(a,a+"        captain.seated = captain.stand_in = captain.station_paused = False  # till he is told anew\n"))
