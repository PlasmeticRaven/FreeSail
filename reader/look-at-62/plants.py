# ruff: noqa
"""Each fault planted in turn in a copy; tests/test_pinned_sky.py run on it: red or not."""
import subprocess, sys, os
from pathlib import Path
R=Path.cwd(); PY=sys.executable; W='freesail/core/world.py'; C='freesail/world/crews.py'; H='freesail/world/hulls.py'
P=[
 ("the plane by the hull followed",W,'''        first = self.first_hull
        here = getattr(first, "_position", None)
        if here is None:
            return None
''','''        first = self.own
        here = getattr(first, "_position", None)
        if here is None:
            return None
'''),
 ("the plane from the player's ship",W,'''        first = self.first_hull
        here = getattr(first, "_position", None)
        if here is None:
            return None
''','''        first = self.players
        here = getattr(first, "_position", None)
        if here is None:
            return None
'''),
 ("her own easting taken for the plane",H,'        if first is not self and pos is not None:','        if False:'),
 ("the coast by the current hull",W,'        pos = self._place_of_weather(x_km, y_km)\n        if pos is None:\n            return None\n        found','        pos = self.place_of_plane(x_km * 1000.0, y_km * 1000.0)\n        if pos is None:\n            return None\n        found'),
 ("the coast's trend by the current hull",W,'        pos = self._place_of_weather(x_km, y_km)\n        if pos is None:\n            return None\n        from','        pos = self.place_of_plane(x_km * 1000.0, y_km * 1000.0)\n        if pos is None:\n            return None\n        from'),
 ("a sleeping hull has the followed one's",C,'world.weather_of(hull)','(world.hulls.get(world.followed) or world.players).conditions'),
 ("a hull awake has the followed one's",W,'self.conditions = self._last_conditions = self.weather_of(self.own)','self.conditions = self._last_conditions = (self.hulls.get(self.followed) or self.players).conditions'),
 ("old weather kept as news, awake",W,'self.conditions = self._last_conditions = self.weather_of(self.own)','self.conditions = self.weather_of(self.own)'),
 ("old weather kept as news, asleep",C,'hull.conditions = hull._last_conditions = ','hull.conditions = '),
 ("the plane slides with the first ship asleep",C,'        dyn.x, dyn.y = float(dyn.x) + east, float(dyn.y) + north\n','        pass\n'),
 ("the air of the first hull",W,'self.wind.air_mass = self.conditions.air_mass\n            elif','self.wind.air_mass = own.wind.air_mass\n            elif'),
 ("a far ship's wind by the current hull",'freesail/world/ships.py','world.weather_plane(self.position) if hasattr(world, "weather_plane")','world.plane_of(self.position) if hasattr(world, "plane_of")'),
 ("a squadron's wind by the current hull",'freesail/world/squadrons.py','world.weather_plane(pos) if hasattr(world, "weather_plane")','world.plane_of(pos) if hasattr(world, "plane_of")'),
 ("the regime's wind by the current hull",'freesail/world/regimes.py','world.weather_plane(pos) if hasattr(world, "weather_plane")','world.plane_of(pos) if hasattr(world, "plane_of")'),
]
P=[P[5],P[8],P[12],P[13],('the eye moves the plane',W,'        own.ship.x, own.ship.y = own.ship.x + east, own.ship.y + north\n','')]
for name,f,a,b in P:
    subprocess.run(["git","checkout","-q","-f","HEAD"]); p=R/f; s=p.read_text()
    if s.count(a)!=1: print("NOT PLANTED",name,s.count(a),flush=True); continue
    p.write_text(s.replace(a,b)); r=subprocess.run([PY,"-m","pytest","-q","-p","no:cacheprovider","--slow","-n2","tests/test_pinned_sky.py"],capture_output=True,text=True,timeout=600,env=os.environ|{"PYTHONPATH":str(R)})
    bad=[l.split("::")[1].split(" ")[0] for l in r.stdout.splitlines() if l.startswith("FAILED")]; print("red  " if bad else "GREEN",name,"|",len(bad),bad[:3],flush=True)
subprocess.run(["git","checkout","-q","-f","HEAD"])
