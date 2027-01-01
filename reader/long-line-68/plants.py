# ruff: noqa
"""Parts of package 148's successor 76f915597 taken out in turn; its own tests and the two changed files run on each."""
import subprocess, sys, os
from pathlib import Path
R=Path.cwd(); S,RM,RP,U=[R/"freesail"/x for x in ("world/seats.py","agents/remote.py","core/replay.py","ui/server.py")]
P=[
 ("the order said again does not wait",RM,"            if asked or waiting:\n","            if asked:\n"),
 ("the clock given back while another hold stands",RM,"        if self._stand_downs or self._clock_was is None","        if self._clock_was is None"),
 ("the owner's word on the clock not heard",RM,"        if ran and said == self._clock_said():","        if ran:"),
 ("a game run by hand is not his word",U,'        """Advance n ticks now, then hold."""\n        with self.lock:\n            self.clock_said += 1\n','        """Advance n ticks now, then hold."""\n        with self.lock:\n'),
 ("the spent seat left to the look",RM,"                    seats_mod.stand_down_spent(parent, key)\n","                    pass\n"),
 ("the spent seat no input",S,'            inputs.append({"tick": world.clock.tick, "seat_spent": key})','            pass'),
 ("the exit not told to one already asked",RM,'                elif seat.last_word in ("asked", "given") and seat.last_word_why:\n                    # being','                elif False:\n                    # being'),
 ("a held order never given leaves no trace",RM,'        inputs.append(entry | self._said_at(world, waits))\n\n    def _clock_back','        pass\n\n    def _clock_back'),
 ("where it was said forgotten",RM,'        return {} if said == int(world.clock.tick) else {"said": said}','        return {}'),
 ("the last outcome for every turn",S,'    result, words = told[min(before, len(told) - 1)]','    result, words = told[-1]'),
 ("a refusal judged anew",S,'    if result == "refused" and words.startswith(_REFUSED):','    if False:'),
 ("once and never again",S,'seat.get("started") == _station_mark(world, key, seat):','seat.get("started") is not None:'),
 ("started without end",S,'    if held and played != "done" and seat.get("started") == _station_mark(world, key, seat):','    if False:'),
]
for name,f,a,b in P:
    subprocess.run(["git","checkout","-q","-f","HEAD"]); s=f.read_text()
    if s.count(a)!=1: print("NOT PLANTED",name,s.count(a),flush=True); continue
    f.write_text(s.replace(a,b))
    try: r=subprocess.run([sys.executable,"-m","pytest","-q","-p","no:cacheprovider","--slow","-n2","--maxfail=3","tests/test_last_word_never_cut_short.py","tests/test_orders_replayed_in_their_turn.py","tests/test_directors_last_word.py","tests/test_seat_again.py"],capture_output=True,text=True,timeout=900,env=os.environ|{"PYTHONPATH":str(R)})
    except subprocess.TimeoutExpired: print("TIME LIMIT",name,flush=True); continue
    bad=[l.split("::",1)[1].split(" - ")[0][:95] for l in r.stdout.splitlines() if l.startswith("FAILED")]; print("red  " if bad else "GREEN",name,"|",len(bad),bad[:2],flush=True)
subprocess.run(["git","checkout","-q","-f","HEAD"])
