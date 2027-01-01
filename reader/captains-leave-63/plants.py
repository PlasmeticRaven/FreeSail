# ruff: noqa
"""Each mend of 7302dfa2b and 99d215732 taken out in turn in a copy; tests/test_captains_leave_153.py run on it."""
import subprocess, sys, os
from pathlib import Path
R=Path.cwd(); PY=sys.executable; L='freesail/world/leave.py'; RP='freesail/world/reports.py'; N='freesail/world/needs.py'; H='freesail/agents/harness.py'
P=[
 ("should I no asking",L,'r"(?:may|might|shall|should) (?:i|we)|"','r"(?:may|might|shall) (?:i|we)|"'),
 ("can I an asking",L,'r"(?:may|might|shall|should) (?:i|we)|"','r"(?:may|might|shall|should|can) (?:i|we)|"'),
 ("do not do it ends nothing",L,'    return _FORBIDS_IT.match(said) is not None and not _names_an_order(ship, vocab, said)','    return False'),
 ("any do not ends it",L,'    return _FORBIDS_IT.match(said) is not None and not _names_an_order(ship, vocab, said)','    return _FORBIDS_IT.match(said) is not None'),
 ("the guard on terms after the order",L,'        if asked or _ON_TERMS.search(rest) is not None:','        if asked:'),
 ("an asking waits for ever",RP,'    return ASKED_LONG_AGO if now - asked.tick > ASKING_LASTS_S else ""','    return ""'),
 ("the last holder's asking counts",RP,'    if asked.tick < int(agent.stationed_tick or 0):\n        return ASKED_BEFORE\n','') ,
 ("the last holder's asking counts, by the log",RP,'        if e.kind == "agent.stationed" and (e.data or {}).get("station") == mine:\n            return ASKED_BEFORE\n','        pass\n'),
 ("no leave told to nobody",RP,'        if none:\n            return _his_word(ship, agent, words)._replace(note=none)\n','        pass\n'),
 ("the officer not told",RP,'    agent.notices.append(\n        f"The captain\'s yes gives you no leave','    [].append(\n        f"The captain\'s yes gives you no leave'),
 ("the deck to a door that has gone",RP,'    able = not nobody_there and (','    able = ('),
 ("the act not made before an order",'freesail/core/world.py','                held.note_who_is_there()  # before','                pass  # before'),
 ("the act not made at the tick",H,'        self.note_who_is_there()\n        if self._start_at','        if self._start_at'),
 ("turning in gives nobody the deck",N,'            deck = self._to_his_berth(p)','            p.where = self._berth(p)'),
 ("a model captain asleep gives nobody the deck",N,'            return self._to_his_berth(p)\n        return ""','            p.where = self._berth(p)\n        return ""'),
 ("a yes to a released station is leave",RP,'    if agent.released:\n        return ""  # said to a station','    if False:\n        return ""  # said to a station'),
]
K={'should I no asking': 'to_an_asking_for_leave', 'can I an asking': 'asks_no_leave', 'do not do it ends nothing': 'no_or_a_wait', 'any do not ends it': 'no_or_a_wait', 'the guard on terms after the order': 'asks_no_leave', 'an asking waits for ever': 'five_minutes or said_to_be_none', "the last holder's asking counts": 'had_the_station_before', "the last holder's asking counts, by the log": 'had_the_station_before', 'no leave told to nobody': 'said_to_be_none_to_both', 'the officer not told': 'said_to_be_none_to_both', 'the deck to a door that has gone': 'door_has_gone', 'the act not made before an order': 'door_has_gone', 'the act not made at the tick': 'door_has_gone', 'turning in gives nobody the deck': 'turns_in', 'a model captain asleep gives nobody the deck': 'model_captain_asleep', 'a yes to a released station is leave': 'leave'}
for name,f,a,b in P:
    subprocess.run(["git","checkout","-q","-f","HEAD"]); p=R/f; s=p.read_text()
    if s.count(a)!=1: print("NOT PLANTED",name,s.count(a),flush=True); continue
    p.write_text(s.replace(a,b))
    r=subprocess.run([PY,"-m","pytest","-q","-p","no:cacheprovider","--slow","-n2","tests/test_captains_leave_153.py","-k",K[name]],capture_output=True,text=True,timeout=600,env=os.environ|{"PYTHONPATH":str(R)})
    bad=[l.split("::",1)[1].split(" - ")[0][:90] for l in r.stdout.splitlines() if l.startswith("FAILED")]; print("red  " if bad else "GREEN",name,"|",len(bad),bad[:2],flush=True)
subprocess.run(["git","checkout","-q","-f","HEAD"])
