# ruff: noqa
"""Plants in the piece's lines, one at a time, and the two test files run on each. python plants37.py (in a copy of the tree)"""
import subprocess, sys
p="freesail/agents/harness.py"; s=open(p).read()
SK="        if any(h._is_captains and not h.agent.released for h in others):\n            return  # taken while he is away, and another has her: the marks are his who has her\n"
ST="        cap.stand_in = cap.seated\n        cap.station_paused = bool(cap.seated and self.agent.paused)\n"
plants={
 "the mend out (no stand-in on a visit)":(ST,"        if not cap.seated:\n            cap.stand_in = cap.station_paused = False\n"),
 "the prize's marks not let alone":(SK,""),
 "the pause not told":(ST,"        cap.stand_in = cap.seated\n        cap.station_paused = False\n"),
 "fault 391 undone (the letting go on a visit not told)":(SK,SK+"        if self.agent.released:\n            return\n"),
 "let go at home not told":("        a = self.agent\n        cap.seated = not a.released\n","        a = self.agent\n        if a.released:\n            return\n        cap.seated = not a.released\n"),
 "home, she keeps the stand-in":("        cap.stand_in = bool(cap.seated and not a.deck)\n","        cap.stand_in = cap.seated\n"),
}
for n,(a,b) in plants.items():
    assert s.count(a)==1,n
    open(p,"w").write(s.replace(a,b))
    r=subprocess.run([sys.executable,"-m","pytest","-q","--slow","-n","2","-p","no:cacheprovider","--tb=no","tests/test_captain_away.py","tests/test_visitor_ashore.py","-k","captain_away or lets_his_station_go"],capture_output=True,text=True).stdout
    print("==",n); print("\n".join(l[:170] for l in r.splitlines() if l.startswith("FAILED") or " passed" in l or " failed" in l),flush=True)
open(p,"w").write(s)
