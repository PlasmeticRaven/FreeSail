# ruff: noqa
"""Package 152, the officer's side: each part taken out in turn, against its own two test files."""
import os,subprocess,sys
from pathlib import Path
R=Path.cwd(); H,A,RP,ST,AC=[R/"freesail"/x for x in ("agents/harness.py","agents/agent.py","world/reports.py","orders/stations.py","core/acts.py")]
P=[
("the deck does not come back",H,'            if held["deck"]:\n                a.deck,','            if False:\n                a.deck,'),
("another model has what was held",H,'held["identity"] == identity and not','True and not'),
("the deck given elsewhere is still held over",H,'            if other.agent.deck_held_over:  # given','            if False:  # given'),
("the captain's taking it is not heard",H,'            a.deck_taken_from_it()\n            self.note(f"{By}','            self.note(f"{By}'),
("leaving after the closing keeps it held",H,'            a.end_held_over()\n            a.let_go, a.released_reason','            a.let_go, a.released_reason'),
("a withdrawal after the closing keeps it held",H,'            a.end_held_over()  # it has left','            pass  # it has left'),
("a taking back with nobody there is not heard",RP,'    if not agent.held_over:\n        return ""\n    was = {x.text: x for x in _kept(agent)}\n    change','    if True:\n        return ""\n    was = {x.text: x for x in _kept(agent)}\n    change'),
("a bound with nobody there is not heard",RP,'    if not agent.held_over:\n        return ""\n    fields','    if True:\n        return ""\n    fields'),
("a yes with nobody there gives a leave",RP,'        if x.text not in change.given:\n            now.append(x)','        if True:\n            now.append(x)'),
("the officer of the watch is not he whose deck is held",ST,'getattr(held.agent, "deck_held_over", False)','False'),
("nothing settled at the opening",AC,'        if getattr(hull, "station_acts", None) is not None:\n            _sync(hull)','        pass'),
("a closing said as its own word",H,'            a.let_go = how\n','            a.let_go = ""\n'),
]
for name,f,a,b in P:
    subprocess.run(["git","checkout","-q","-f","HEAD"]); s=f.read_text()
    if s.count(a)!=1: print("NOT PLANTED",name,s.count(a),flush=True); continue
    f.write_text(s.replace(a,b))
    try: r=subprocess.run([sys.executable,"-m","pytest","-q","-p","no:cacheprovider","--slow","-n2","--maxfail=2","tests/test_session_kept.py","tests/test_game_replaced.py"],capture_output=True,text=True,timeout=1200,env=os.environ|{"PYTHONPATH":str(R)})
    except subprocess.TimeoutExpired: print("TIME LIMIT",name,flush=True); continue
    bad=[l.split("::",1)[1].split(" - ")[0][:100] for l in r.stdout.splitlines() if l.startswith("FAILED")]; print("red  " if bad else "GREEN",name,"|",bad[:2],r.stdout.splitlines()[-1][:80],flush=True)
subprocess.run(["git","checkout","-q","-f","HEAD"])
