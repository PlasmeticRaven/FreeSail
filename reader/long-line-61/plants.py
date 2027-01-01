# ruff: noqa
"""Each fault planted in turn in a copy; the seats' and the last word's files run on it."""
import subprocess, sys, os
from pathlib import Path
R=Path.cwd(); PY=sys.executable; S='freesail/world/seats.py'; RM='freesail/agents/remote.py'; DI='freesail/agents/director.py'; H='freesail/ui/harbour.py'; RP='freesail/core/replay.py'
P=[
 ("a waiting seat ended at the look",S,'        if not here and seat.get("waits") is not None and seat["waits"] == _leavings(h):','        if False:'),
 ("the book not asked whether it stands",S,'    return bool(h.agent.released) and _leavings(h) == int(entry.get("leavings", _leavings(h)))','    return True'),
 ("the harbour's offer after a word",H,'        if how:\n            # never offered','        if False:\n            # never offered'),
 ("the harbour starts a door after a word",H,'                if seats_mod.left_by_a_word(world, key, seat):','                if False:'),
 ("the owner's Stop a drop",H,'        if by_owner and door.seat and door.by == "the director":','        if False:'),
 ("an API door past the kept seat",RM,'            if not director_seat and door == "api":','            if False:'),
 ("no reason asked of an unseat",DI,'        if m is not None and not (m.group("note") or "").strip():','        if False:'),
 ("the clock not held for the last word",RM,'        was = bool(running())\n        hold()\n','        was = bool(running())\n'),
 ("the clock not let go after",RM,'                if waits["running"]:\n                    self.clock[1]()\n','                if False:\n                    self.clock[1]()\n'),
 ("the replay gives the order where the director said it",DI,'            if road == ACT and (int(world.clock.tick), text) in held:','            if False:'),
 ("a new game's station stood down by the old order",RM,'                if waits["world"]() is not world_of(world):\n                    continue','                if False:\n                    continue'),
 ("the spent seat not asked",RM,'                if not seats_mod.spent_or_nearly(seat.parent, key):\n                    continue','                if True:\n                    continue'),
 ("a taken station keeps the last word's mark",RM,'        seat.last_word = seat.last_word_why = ""  # a station','        pass  # a station'),
 ("own stand-down put back by a new seat",S,'    if mine and mine[-1].how == STOOD_DOWN and','    if False and mine[-1].how == STOOD_DOWN and'),
]
for name,f,a,b in P:
    subprocess.run(["git","checkout","-q","-f","HEAD"]); p=R/f; s=p.read_text()
    if s.count(a)!=1: print("NOT PLANTED",name,s.count(a),flush=True); continue
    p.write_text(s.replace(a,b))
    try: r=subprocess.run([PY,"-m","pytest","-q","-p","no:cacheprovider","--slow","-n2","tests/test_seat_again.py","tests/test_directors_last_word.py","tests/test_director_door.py"],capture_output=True,text=True,timeout=420,env=os.environ|{"PYTHONPATH":str(R)})
    except subprocess.TimeoutExpired: print("red? (hung)",name,flush=True); continue
    bad=[l.split("::")[1].split(" ")[0] for l in r.stdout.splitlines() if l.startswith("FAILED")]; print("red  " if bad else "GREEN",name,"|",len(bad),bad[:2],flush=True)
subprocess.run(["git","checkout","-q","-f","HEAD"])
