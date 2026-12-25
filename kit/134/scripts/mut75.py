"""Package 75's three mends taken out one at a time: do the three Hope tests catch it, by the old scene (old395) and by the new (c395)?"""
import shutil, subprocess, os
S='/tmp/claude-0/s/216819874483/scratchpad'
M=[("a change of hands forgets nothing","freesail/world/prizes.py","    R.changed_hands(world, vessel)\n","    pass\n","never_fights_her_rescuer"),
("a crewed captor is passed over","freesail/world/squadrons.py","        if crewed and (retake_for is None or str(o.nation) != str(retake_for)):\n            continue","        if crewed:\n            continue","back_by_coming_up"),
("the near captain asks only: not struck","freesail/world/captains.py",'''        return R.still(
            self.world, self._own_vessel_id(), str(s.get("id") or ""), R.MARK, judge=self
        )
''','''        return not s.get("struck")
''',"never_engages_an_enemy_held_prize")]
for tree in ("old395","c395"):
    d=f"{S}/mut75_{tree}"
    shutil.rmtree(d,ignore_errors=True); shutil.copytree(f"{S}/{tree}",d,ignore=shutil.ignore_patterns(".git","__pycache__"))
    for name,f,a,b,k in [("nothing broken",None,None,None,"never_fights_her_rescuer or back_by_coming_up or never_engages_an_enemy_held_prize")]+M:
        if f:
            t=open(f"{d}/{f}").read(); assert t.count(a)==1,(name,t.count(a)); open(f"{d}/{f}","w").write(t.replace(a,b))
        r=subprocess.run([S+"/venv311/bin/python","-m","pytest","-q","--slow","-p","no:cacheprovider","tests/test_mends_75.py","-k",k],cwd=d,capture_output=True,text=True)
        last=[l for l in r.stdout.splitlines() if l.startswith("FAILED") or "passed" in l or l.startswith("E  ")][:2]
        print(tree,"|",name,"|","CAUGHT" if r.returncode==1 else f"exit {r.returncode}","|",[x[:110] for x in last],flush=True)
        if f: open(f"{d}/{f}","w").write(t)
    shutil.rmtree(d)
