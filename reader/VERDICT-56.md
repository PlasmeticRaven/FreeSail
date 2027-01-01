# Verdict 56: the owner's three sentences on a held stand-by (62c7a189e)

**PASS. No must. One should: the fifth new test is green for the wrong reason, and a tried mend is
below.** The owner's words are in the right place, whole, and the game does what they say.

Read: what the two commits above the merge 1ac8a3852 add (7677b9d30 and 62c7a189e: the constant, the
opening, one new test file, one line in `test_outside_door.py`, two pages). Python 3.11. The commits
beneath on that branch (fault 526 and its edges) are NOT read here.

## The words (READ, and tried by plants)

- One constant, in the first command-line door's opening in both launches, once, after the freedom to
  decline. In the code it is nowhere else: not at the other command-line door, not in the invitation
  the two share, not in the bridge's instructions, not in the stand-by tool's own words.
- The constant, the test's own copy and the report's quotation agree. I did not find the sentences
  written out in the trunk's documents, only the owner's "I do approve the Codex-door sentence"
  (nudge 856). **So please hold the constant once against the text the owner was shown.**
- It sits well beside the sentence before it ("a stand_by call may return while the game is still
  waiting, and may be given again"): that is the return at four hours.

## Each clause against the game

| The clause | How it stands |
|---|---|
| one call, held; nothing reaches the model, nothing can be sent | the owner's own seeing; no test can show it of the program |
| a word said; an urgent event; stood down from outside; a fault | OBSERVED: each ends a held call, and not with the wait made deaf |
| what you stood by for | **OBSERVED by my own probe; the new test does not show it (the should)** |
| four hours at the longest | OBSERVED: the launch gives the bridge that ceiling |
| yours again the moment it returns | OBSERVED, the ceiling made short: the next call, a leaving, is run |

## SHOULD: the fifth test does not show what it says

`test_what_it_stood_by_for_ends_the_call_that_is_held` lets four hours run and sees the held call
return with the turn open. But the call returns in the watch's first second, for another reason: its
first line is "Your turn is open: sample at Morning watch (04:00) (**the deck, given by the
captain**)". With the game made deaf to the hour stood by for, the test is still green (5 passed).

**The game is right.** With the deck's giving heard first, I saw the call still held half an hour on,
and ended at 08:00 with "(eight bells)". With the hour planted deaf it was held on past 08:00. So the
owner's clause is true; only its test and the report's sentence on it ("tried here with their
scaffold") show less than they say.

Least mend, tried: green as the game is, red with the plant.

```python
def test_reader_what_it_stood_by_for(tmp_path, monkeypatch):
    def settled(folder):
        s = Seated(folder)
        s.g.driver.tick(1)  # the captain's giving of the deck is heard, and its turn answered
        assert "the deck, given by" in s.b.serve("stand_by", {"until": "eight bells"})
        return s

    monkeypatch.setattr("test_held_call_reached.Seated", settled)
    x = Held(tmp_path)
    x.g.driver.tick(4 * 3600)
    assert x.ended(15), "the call was held on"
    assert "(eight bells)" in x.got[0].splitlines()[0], x.got[0][:300]
```

## Edges (they hold nothing)

- **A stand-by ends at a few more things than the sentence names.** By reading: being sent for; for
  the station with the deck, a notable line that speaks of danger; the want of hands for an order it
  gave; a wait for an event at the next eight bells. Each gives the model its turn *sooner* than it was
  told, so nobody is held longer than they agreed to. For the owner, if the sentence is ever opened
  again for "the owner ending the game".
- **`say` holds its call too,** until the next turn, and the sentence speaks of a stand-by alone. By
  reading; the same occasion would serve.

## Plants (the new file run on each)

| Planted | Seen |
|---|---|
| the words left out | red |
| the words in the harbour's launch alone | red |
| the words at the other command-line door too | red |
| one word of the owner's changed | red |
| the words before the freedom to decline | red |
| the bridge started with two hours | red |
| the hour stood by for wakes nobody | **green** (the should) |

## What ran

- The new file, `test_held_call_reached`, `test_outside_door`, `test_claude_door`, slow in: 183
  passed, 1 skipped (the last word's case, which this tree has not).
- `test_mcp_server`, `test_kept_seat`, `test_consent`, `test_consent_promises`,
  `test_leaving_for_good_holds`, slow in, with the new year's mend applied: 351 passed.

## Not checked

The commits beneath; whether any real program keeps the game's tools on direct calls; the harbour's
tests; Windows. No agent program, model or outside service was started.

## Probes

What ends the call, the deck's giving heard first:

```python
import sys, tempfile, pathlib, threading, os
sys.path[:0]=[sys.argv[1], sys.argv[1]+"/tests"]
import test_held_call_reached as T
from freesail.agents import harness
H=next(c for c in vars(harness).values() if isinstance(c,type) and hasattr(c,"_matched_in"))
real=T.Seated
def seated(p):           # the deck given is heard and settled before the stand-by is made
    s=real(p); s.g.driver.tick(1); print("first:", s.b.serve("stand_by", T.UNTIL)[:84]); return s
T.Seated=seated
if sys.argv[2]=="bells": H._matched_in=lambda self,*a,**k: None
x=T.Held(pathlib.Path(tempfile.mkdtemp()))
c=x.g.world.clock; print("held at", c.ship_time, "for", x.h.agent.stand_by.words)
x.g.driver.tick(1800); print("half an hour on: ended", x.ended(2))
x.g.driver.tick(3.5*3600 if False else 12600); e=x.ended(15); print(sys.argv[2], "at", c.ship_time, "ended", e); print((x.got or ["-"])[0][:200]); sys.stdout.flush(); os._exit(0)
```

The plants:

```python
import subprocess, shutil, re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
S=Path("<scratch>"); C="freesail/agents/codex.py"; L="freesail/agents/claude_cli.py"; H="freesail/agents/harness.py"
RET="SEAT_PROMPT + HELD_STAND_BY_WORDS + (ASK_OWNER_WORDS"
P={"the words left out":[(C,RET,"SEAT_PROMPT + (ASK_OWNER_WORDS")],
"the words in the harbour's launch alone":[(C,"HELD_STAND_BY_WORDS + (ASK_OWNER_WORDS if harbour_mcp else \"\")","(HELD_STAND_BY_WORDS + ASK_OWNER_WORDS if harbour_mcp else \"\")")],
"the words at the other command-line door":[(L,"    return SEAT_PROMPT + (ASK","    from freesail.agents.codex import HELD_STAND_BY_WORDS as H\n    return SEAT_PROMPT + H + (ASK")],
"one word of the owner's changed":[(C,"four hours at the \"","two hours at the \"")],
"said before the freedom to decline":[(C,RET,"HELD_STAND_BY_WORDS + SEAT_PROMPT + (ASK_OWNER_WORDS")],
"the hour stood by for does not wake":[(H,"            if part.until_tick is not None and self.world.clock.tick >= part.until_tick:","            if False:")],
"the bridge started with two hours":[(C,"WAIT_CEILING_MAX_S:g","WAIT_CEILING_MAX_S / 2:g")]}
def go(j):
    i,(n,es)=j; t=S/"copies"/f"v{i}"; shutil.copytree(S/"w",t,ignore=shutil.ignore_patterns(".git"))
    for f,a,b in es:
        s=(t/f).read_text()
        if s.count(a)<1: shutil.rmtree(t); return f"{n}: not planted, text not found"
        (t/f).write_text(s.replace(a,b))
    subprocess.run(["bash",str(S/"t.sh"),f"copies/v{i}",f"p63-{i}","200","0","tests/test_held_stand_by_words.py"]); o=(S/"o26"/f"p63-{i}").read_text(); shutil.rmtree(t)
    return f"{n} | {[l for l in o.splitlines() if ' passed' in l or ' failed' in l][-1:]} | {sorted(set(x[:75] for x in re.findall(r'^FAILED .*?::(\w+)',o,re.M)))[:4]}"
shutil.rmtree(S/"copies",ignore_errors=True); (S/"copies").mkdir()
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(go,enumerate(P.items())): print(r,flush=True)
```
