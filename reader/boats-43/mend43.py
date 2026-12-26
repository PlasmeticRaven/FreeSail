# ruff: noqa
"""A mend tried: the boat's second is passed over only where a station's own order manned her. python mend43.py (in a copy of the tree)"""
p="freesail/world/boats.py"; s=open(p).read(); a='''    hull.__dict__["manned_tick"] = int(world.clock.tick)
'''; assert s.count(a)==1
open(p,"w").write(s.replace(a,'''    from freesail.core import acts

    if acts.acting_station(world):
        hull.__dict__["manned_tick"] = int(world.clock.tick)
'''))
