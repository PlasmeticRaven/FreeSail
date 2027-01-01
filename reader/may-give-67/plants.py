# ruff: noqa
"""Parts of 699c81635 and cc6e5d389 taken out in turn, against the package's own test file."""
import os,subprocess,sys
from pathlib import Path
R=Path.cwd(); T,N,RP,K=[R/"freesail"/x for x in ("agents/tools.py","world/needs.py","world/reports.py","agents/kept.py")]
P=[
("may_give not asked",RP,"    if tools.may_give(_hull_of(ship), str(agent.station.name), order):","    if False:"),
("told or allowed by name left out",T,"    if told_order(world, station, text):\n        return True\n    domain","    domain"),
("the deck not wanted",T,"    if wants_the_deck and not holder.agent.has_deck and","    if False and"),
("what is given off watch forgotten",T," and not off_watch_order(world, station, text):\n        return False\n    return not judge",":\n        return False\n    return not judge"),
("the judge not asked",T,"    return not judge(world, station, text)[1]\n","    return True\n"),
("said on any waking on deck",N,"        elif called and (who :=","        elif (who :="),
("said to any man",N,"        if not _is_her_captain(self.world, p):\n            return \"\"\n        for held","        for held"),
("said with the deck the captain's",N,'            if getattr(held.agent, "has_deck", False):\n                name','            if True:\n                name'),
("a yes to a station let go",RP,"    if agent.released:\n        return \"\"  # said to","    if False:\n        return \"\"  # said to"),
]
for name,f,a,b in P:
    subprocess.run(["git","checkout","-q","-f","HEAD"]); s=f.read_text()
    if s.count(a)!=1: print("NOT PLANTED",name,s.count(a),flush=True); continue
    f.write_text(s.replace(a,b))
    r=subprocess.run([sys.executable,"-m","pytest","-q","-p","no:cacheprovider","--slow","-n2","--maxfail=3","tests/test_captains_leave_153.py"],capture_output=True,text=True,timeout=1200,env=os.environ|{"PYTHONPATH":str(R)})
    bad=[l.split("::",1)[1].split(" - ")[0][:100] for l in r.stdout.splitlines() if l.startswith("FAILED")]; print("red  " if bad else "GREEN",name,"|",bad[:2],flush=True)
subprocess.run(["git","checkout","-q","-f","HEAD"])
