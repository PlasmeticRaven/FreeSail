# ruff: noqa
"""The mend taken out, whole and in part: python plants35.py <letter> <copy>"""
import sys
n,d=sys.argv[1:]; M="freesail/world/movement.py"; R="freesail/core/replay.py"
P={"A":(R,"                    report.words += movement.with_no_captain_at_load(world)\n",""),            # never called
"B":(M,' or str(hid) in held:\n            continue\n        cap.seated',':\n            continue\n        cap.seated'),   # whoever has the station is unmarked too
"C":(M,"held = {str(ship) for ship, station in posts if station.name == CAPTAIN}","held = {str(getattr(s.world, 'id', '')) for s in seats if not s.agent.released and s.station.name == CAPTAIN}"),  # one away on a visit is not counted
"D":(M,"    seats += [s for h in hulls.values() if (s := h.__dict__.get(\"player_seat\")) is not None]\n",""),   # the player's seat is not counted
"E":(M,"        cap.seated = cap.stand_in = cap.station_paused = False\n        then","        hull.record('notable','agent.stopped','The station was let go.')\n        cap.seated = cap.stand_in = cap.station_paused = False\n        then"),  # written in her log
"F":(M,"posts = [own_post(s) for s in seats if not s.agent.released]","posts = [own_post(s) for s in seats]")} # one let go counts as held
f,o,r=P[n]; p=f"{d}/{f}"; s=open(p).read(); assert s.count(o)==1,(n,s.count(o)); open(p,"w").write(s.replace(o,r))
