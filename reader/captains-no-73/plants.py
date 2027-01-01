# ruff: noqa
"""572, 621, 622 and the no: parts taken out in turn, against the package's own files."""
import subprocess,sys,os
from pathlib import Path
R=Path.cwd(); F=lambda x:R/"freesail"/x
H,W,ST,RP,N,T,WO=map(F,("agents/harness.py","agents/watches.py","orders/stations.py","world/reports.py","world/needs.py","agents/tools.py","core/world.py"))
P=[("572 the others not relieved",H,"        relieved = watches.relieve_the_others(world, self, by)",'        relieved = ""'),
("572 a paused one's claim stands",W,"        if other is held or not (a.deck or a.deck_lost):","        if other is held or not a.deck:"),
("572 the relieved not told",H,"        a.notices.append(\n            f\"{has_it} now, and you","        [].append(\n            f\"{has_it} now, and you"),
("572 I have the deck from one alone",ST,'        others = watches.taken_from_the_others(world_of(ship), agent, "the captain")','        others = ""'),
("572 one held over not taken",W,"        if h is not held and h.agent.deck_held_over","        if False"),
("572 two in an older save",RP,"    return out + one_deck_at_load(world)","    return out"),
("572 the next officer not asked below",RP,"            continue  # its model's door gone","            break"),
("572 the next after a sick one",RP,"            or knowledge.is_asleep(world, person)\n        ):\n            continue","            or knowledge.is_asleep(world, person)\n        ):\n            break"),
("621 told by name gives nothing",ST,"            given = _authority_told(agent, station, words)","            given = None"),
("621 to one who has it not",ST,"    if not agent.agent.general:\n        return None\n    return \"agent.deck\", agent.dis","    return \"agent.deck\", agent.dis"),
("622 aye at the prompt as before",WO,"                text = answer_at_the_prompt(self, text)","                pass"),
("622 another man named",RP,"            if named is not None and named[1].lower() not in person:\n                continue","            pass"),
("622 a question answered already",RP,"            if who in answered and not again:\n                continue","            pass"),
("622 a question for ever",RP,"        if now - e.tick > ASKING_LASTS_S:\n            break\n        data = e.data or {}\n        who","        data = e.data or {}\n        who"),
("the no not held over to the model",H,"            if a.forbidden:  # and what","            if False:  # and what"),
("the no lost as he leaves",F("agents/agent.py"),"        self.forbidden = []\n","        pass\n"),
("any word of danger past a no",T,"            if opened and danger_there(world, harness):","            if opened:"),
("turning in below gives no deck",N,"        elif aboard:\n            deck = self._his_deck_as_he_sleeps(p)","        elif False:\n            deck = ''"),
]
T_=["tests/test_captains_no_153.py","tests/test_one_deck_153.py","tests/test_said_to_the_officer_153.py","tests/test_captains_leave_153.py"]
for name,f,a,b in P:
    subprocess.run(["git","checkout","-q","-f","HEAD"]); s=f.read_text()
    if s.count(a)!=1: print("NOT PLANTED",name,s.count(a),flush=True); continue
    f.write_text(s.replace(a,b)); r=subprocess.run([sys.executable,"-m","pytest","-q","-p","no:cacheprovider","--slow","-n2","--maxfail=2",*(T_ if "turning" in name or "leaves" in name else T_[:3])],capture_output=True,text=True,timeout=900,env=os.environ|{"PYTHONPATH":str(R)})
    bad=[l.split("::",1)[1][:95] for l in r.stdout.splitlines() if l.startswith("FAILED")]; print("red  " if bad else "GREEN",name,"|",bad[:1],"" if bad else r.stdout[-150:].replace("\n"," "),flush=True)
subprocess.run(["git","checkout","-q","-f","HEAD"])
