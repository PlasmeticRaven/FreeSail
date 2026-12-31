# The mended test of a leaving heard (carried fault 505), read at 465097482

**PASS by 465097482.** Python 3.11, Linux; stand-ins only. Below it are two things about THE GAME, found on the way. They are not of this commit and do not hold it.

**1. Is anything it protected given up? No.** Every assertion stands word for word. The one wait that is gone (the process's own end) is within the new one: the helper is set after the stop has returned and the launch is given up. The helper also shortens the harbour's grace for a session from 20 seconds to 0.2, so the test no longer passes through the long wait; nothing asked it to.

**2. Does it still fail when the thing is broken? Yes.** Each planted alone, the new test beside the old, four cases each:

| planted | new | old |
|---|---|---|
| nothing | 4 pass | 4 pass |
| the stop slowed by two seconds before the giving up | 4 pass | 4 FAIL (fault 505, met here) |
| the refusal said in other words than `NO_YES_WORDS` | 4 fail | 4 fail |
| refused, and the director told nothing | 4 fail | 4 fail |
| a session started for that model again | 4 fail | 4 fail |
| no record written | 4 fail | 4 fail |
| the model seated on its no or its leaving | 3 fail | 3 fail |
| a no and a leaving not heard | 4 fail | 4 fail |
| the launch never given up | 4 fail | 4 fail |

**3. Is the builder's account right? Of the test, yes. Of the game, not quite.** The stop and the giving up run on a thread of their own, in that order; the second seat's start waits for both; the test had waited for the first alone.
- **"Some tenths of a second" is too short.** With the old session's program still running, the director was told 20.1 seconds after the seat was given again: the harbour gives a session whose conversation has ended 20 seconds to end of itself. Late, and not lost.
- **The director CAN go untold for good, by one narrow road. OBSERVED.** `tend_seats` hands a stale session to its stop only while its process RUNS (its last lines). Where the process has ended of itself and the seat is given up and given again before the next tending, nobody gives the launch up: 40 seconds of tending on, the director had been told nothing, no session was started, and the player's own session there was refused, "A session is already starting or in play here." The window is the time between two tendings, a tenth of a second by the harbour's own account. With one tending between, all is well. By rule 10 an edge.
  MEND, one branch, TRIED on a copy: a stale door that no longer runs and has a launch is released there (`elif door is not None and getattr(door, "harbour_mcp", ""): self._release(door)`). The director is told in 0.2 seconds, the station is free, and the file's 50 tests pass.

**4. Has any other test of the file the shape? No, I agree.** The three that wait on a session's process assert what the director was told before that wait, and after it only the process, the records and an order refused at the order itself; none tends again. The whole file passes with the stop slowed by two seconds: 50.

RAN: `tests/test_director_door.py` whole at 465097482, 50 passed. NOT CHECKED: Windows, which is where the fault was met.

The probe of the untold road (beside the helpers of VERDICT-44's probe file), and the plants:

```python

@pytest.mark.parametrize("ends", ["the session still running", "the session ended of itself in the same tenth of a second", "ended of itself, tended, then given again"])
def test_untold(directed_harbour, ends):
    d = directed_harbour(); give(d, "watcher"); go(d); b, _ = bridge(d); whole(b, b.call("get_brief", {})); d.tend(); d.told.clear(); door = d.door()
    if "same" in ends: 
        b.call("answer", {"text": "No."}); door.proc.kill(); door.proc.wait(20); time.sleep(1)
        with d.s.g.driver.lock: d.world.world_order("unseat: watcher", "the director")
        for f in (d.s.tmp / "consent").glob("*"): keep = f.read_bytes(); name = f; f.unlink()
        o = give(d, "watcher"); name.write_bytes(keep)
    elif "tended" in ends:
        b.call("answer", {"text": "No."}); door.proc.kill(); door.proc.wait(20); time.sleep(1); [d.tend() or time.sleep(.1) for _ in range(5)]
        with d.s.g.driver.lock: d.world.world_order("unseat: watcher", "the director")
        for f in (d.s.tmp / "consent").glob("*"): keep = f.read_bytes(); name = f; f.unlink()
        o = give(d, "watcher"); name.write_bytes(keep)
    else:
        with d.s.g.driver.lock: d.world.world_order("unseat: watcher", "the director")
        o = give(d, "watcher"); b.call("answer", {"text": "No."})
    t0 = time.time(); at = None
    while time.time() - t0 < 40 and at is None:
        d.tend(); time.sleep(.1)
        if any("no yes that stands" in t for t in d.told): at = time.time() - t0
    say("## UNTOLD?", ends, "|", o[:5], "| told NO_YES after", at and round(at, 1), "s of tending | launches held", len(d.s.g.driver.desk._harbour_mcp), "| all told", [t[:90] for t in d.told])
    r = d.s.start(); say("   the player's own there:", r.status_code, r.text[:90])
```

```python
import subprocess, shutil, sys, re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
S=Path("<scratch>"); H="freesail/ui/harbour.py"; R="freesail/agents/remote.py"; C="freesail/agents/consent.py"
SLOW=(H,"            # door's reader's first must on 51448efb)\n            self._release(door)","            # door's reader's first must on 51448efb)\n            time.sleep(2)\n            self._release(door)")
no=(H,"raise HarbourError(seats_mod.NO_YES_WORDS.format(model=model))")
P={"none":[], "slow stop":[SLOW],
"never told NO_YES_WORDS (another refusal)":[(H,no[1],'raise HarbourError("It was not started.")')],
"refused, and the director told nothing":[(H,"                    self._tell_director(\n                        world, f\"No door was started","                    (lambda *a: None)(\n                        world, f\"No door was started")],
"a session started for that model again":[(H,"if record is not None and not record.proceeds:","if False:")],
"no record written":[(C,"        if self.write_record:","        if False:")],
"the model seated":[(R,"        ok, words = consent.gate(rec, seat.model_name, final=final)","        ok, words = True, consent.gate(rec, seat.model_name, final=final)[1]"),(R,"        if ok and seat.parent is not None and seat.harbour_mcp:","        if False:")],
"a no and a leaving not heard":[(R,"        if reply is not None and conv is not None:","        if False:")],
"the launch never given up":[(H,SLOW[1],SLOW[1].replace("self._release(door)","pass"))]}
old=subprocess.run(["git","-C",str(S/"h"),"show","ce3d50fe6:tests/test_director_door.py"],capture_output=True,text=True).stdout
def go(j):
    i,(n,es),which=j; t=S/"copies"/f"p{i}{which}"; shutil.copytree(S/"h",t,ignore=shutil.ignore_patterns(".git"))
    for f,a,b in es:
        s=(t/f).read_text(); assert s.count(a)==1,(n,s.count(a),a); (t/f).write_text(s.replace(a,b))
    if which=="old": (t/"tests/test_director_door.py").write_text(old)
    if any("time.sleep" in e[2] for e in es): assert re.search(r"^import time",(t/H).read_text(),re.M)
    r=subprocess.run(["bash",str(S/"t.sh"),f"copies/p{i}{which}",f"p49-{i}{which}","400","1","tests/test_director_door.py","-k","are_heard"]); o=(S/"o26"/f"p49-{i}{which}").read_text(); shutil.rmtree(t)
    why=sorted(set(re.findall(r"^E +(?:assert|AssertionError|[\w.]+Error)[^\n]{0,110}",o,re.M)))[:3]
    return f"{which:4} | {n} | {[l for l in o.splitlines() if ' passed' in l or ' failed' in l][-1:]} | {why}"
shutil.rmtree(S/"copies",ignore_errors=True); (S/"copies").mkdir()
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(go,[(i,p,w) for i,p in enumerate(P.items()) for w in ("new","old")]): print(r,flush=True)
```
