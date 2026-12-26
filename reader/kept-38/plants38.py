# ruff: noqa
"""Plants in the piece's lines, one at a time. python plants38.py (in a copy of the tree)"""
import subprocess, sys
H,C,G="freesail/agents/harness.py","freesail/world/captains.py","freesail/world/signalling.py"
plants={
 "S1's lines out":(H,"        if self.agent.released and any(","        if False and any("),
 "the hold not laid":(C,"        if not self.left or self.over_head_until is not None:\n            return\n","        return\n"),
 "no watch kept":(C,"        why = self.may_not_lie(p, self.left_at) if lying else","        why = \"\" if lying else"),
 "no word at home":(H,"            a.notices.append(told)","            pass"),
 "signals of long past obeyed":(G,"LONG_PAST_S = 360","LONG_PAST_S = 10**9"),
 "a signal from before he left counted":(C,"signalling.signalled_since(self, p.tick, since)","signalling.signalled_since(self, p.tick, -1)"),
 "let go, not taken up":(C,"            if let_go:\n                self._afresh()\n",""),
}
for n,(p,a,b) in plants.items():
    s=open(p).read(); assert s.count(a)==1,(n,s.count(a)); open(p,"w").write(s.replace(a,b))
    r=subprocess.run([sys.executable,"-m","pytest","-q","--slow","-n","2","-p","no:cacheprovider","--tb=no","tests/test_captain_away.py","tests/test_signal_long_past.py"],capture_output=True,text=True).stdout
    print("==",n); print("\n".join(l[7:170].split("::")[-1] for l in r.splitlines() if l.startswith("FAILED")),flush=True)
    open(p,"w").write(s)
print("done")
