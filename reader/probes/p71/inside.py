"""V70: the launch lying on her oars by a ship under bare poles: how far from the ship's middle, by the minute."""
from gs import *; from freesail.world.geo import bearing_and_distance
for hv in (False,True):
    w=world("frigate-36"); w.run(5)
    if hv: w.submit("set plain sail"); w.run(300); w.submit("heave to"); w.run(900)
    w.submit("go to the launch"); own=w.first_hull; out=[]
    for k in range(6): out.append(round(bearing_and_distance(w.own.position,own.position)[1])); w.run(20)
    print("hove to" if hv else "bare poles",w.own.ship.name,out)
