import sys
P={"the station does not go with him":("freesail/world/movement.py","                h.move_to(hull, station, home)\n","                pass\n"),
"the ship he left still has him":("freesail/agents/harness.py","            del agents[self.station.name]\n        self.world = hull\n","            pass\n        self.world = hull\n"),
"the player's ship had by every deck again":("freesail/api/sail_keys.py","    return {observer, str(getattr(ship, \"id\", \"\") or observer)}\n","    return {observer, str(getattr(ship, \"id\", \"\") or observer), 'the ship'}\n"),
"a station's guess not marked in its act":("freesail/core/acts.py","    if passed_over is not None:\n","    if False:\n"),
"an input's guess not marked":("freesail/core/world.py","            if passed_over is not None:\n","            if False:\n"),
"the replay does not pass over":("freesail/core/acts.py","    if not isinstance(mark, dict):\n","    if True:\n")}
f,a,b=P[sys.argv[1]]; t=open(f).read(); assert t.count(a)==1,t.count(a); open(f,"w").write(t.replace(a,b))
