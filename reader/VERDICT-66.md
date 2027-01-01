# Verdict 66: package 152's tip (8044b600f)

**8044b600fc106e2e6efb6718be3cd4c6abb68fa8: PASS. The must of Verdict 64 is mended, and no leaving I tried is laid
to a model that did not say it. One edge, where a sentence of the report says more than is so.**

The two commits above 25efbcff9 (d3103c72c, 8044b600f); what is beneath them I passed before. Tried against
c2868c11a and the trunk 24bb47386 where it matters. Python 3.11. Every model is a stand-in; no program of any maker
was started.

## OBSERVED

- **My three steps,** by `opt_out` and by the token: asked, and no deck. For good: refused. The chain of three
  leavings is the builder's test; I read it and ran it, and it fails without the mend.
- **Fault 593 again:** sixteen scenes over the two roads, nobody with the deck. The six scenes of an earlier save,
  the `stand_down` sent back for its note, and the captain's order or the owner's `unseat` before the note: as in
  Verdict 64.
- **Whose word it is.** Model A has the station (save 1), is relieved by B (save 2), and A relieves B (save 3).
  - A leaves from its second seating: saves 1 and 3 ask it, or refuse it if it was for good. B is seated in any.
  - B leaves: save 2 asks it, or refuses it. A has its station and deck in save 1, and is seated in save 2.
  - The same model at another station, or in another game of the same program: not touched.
- **An old key.** After a new program of the same model has the seating, the old chat's leaving ends nothing of it,
  is not remembered, and leaves both saves as they were. The same where the newer game's save is opened first.
- **What the desk keeps of keys:** in memory only. Two keys, nine files: in none of them, nor in the log, nor in the
  station's transcript.
- **The owner's sentences and the brief** have the trunk's digest. No consent file is touched.

## Edges

- **"One for good is refused in every save of that station that this program has seated a door in" is too wide.**
  OBSERVED: in a save where the OTHER model has the station, and which is opened and that model stood down, the one
  that left for good is seated, not asked, without the deck. The save has the other's mark, and the word is kept by
  the marks of the one who said it. It is so on c2868c11a and on the trunk too. Least mend: the sentence ("in every
  save where it has that station"). To close it is more: the word asked by the model's name and game, not its key.
- **An act that does nothing.** Where a leaving was answered with a yes at ANOTHER station, each later asking for a
  station writes a `left_after` in the first station's transcript, "after this save was made", though no save was
  opened. No line comes in the log, nothing is saved, and both replays give the play's log.

## Plants: five, all caught

| Plant (by `test_game_replaced.py`) | Failed |
|---|---|
| an older leaving answered yes hides the new one | 2 |
| the word is kept for its own key alone | 4 |
| the word is laid to whoever was there before | 1 |
| every station is one line | 1 |
| a new seating begins a new line | 36 |

## What ran

Slow tests in, none failed: **1,001** over eleven files (game_replaced, session_kept, last_word, mcp_server,
kept_seat, claude_door, agent_api, consent, leaving_for_good_holds, token_doors, director_door).

## Not checked

The director's own station; the wide set and Linux's run (RULE 11); the join with package 148's line.

## Probe: whose word it is

`at` is a new program's first call at a station, `relief` the captain's stand-down, `how` a save opened and a model
asking there.

```python
B="made-up-model-of-the-relief"
def yesrec(s,m): consent.Record(m,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(s.g.tmp/"consent")
def save(s,n): p=sv_(s)/f"{n}.json"; replay.save_to_file(s.g.driver.world,p); s.g.driver.tick(60); return p
def how(s,p,m): openit(s.g,p); h=s.g.driver.world.agents.get(OFFICER); o=h.model_name if h else None; b,f=at(s.g,"officer",m); h=s.g.driver.world.agents[OFFICER]; return f"{'A' if m==WEIGHTS else 'B'} -> {b.phase}, deck {h.agent.has_deck}, station's {'A' if h.model_name==WEIGHTS else 'B'}"
GOOD=("opt_out",{"reason":"Enough.","final":True}); PLAIN=("opt_out",{"reason":"Enough."})
def relief(s):
    w=s.g.driver.world; w.submit(f"stand down the {OFFICER}"); w.tick()
print("== A seated (save 1), relieved by B (save 2), relieved by A again (save 3); one leaves; each save opened, each model asks")
for who in "AB":
  for nm,word in (("for good",GOOD),("plain",PLAIN)):
    s=S0(); yesrec(s,B); p1=save(s,"s1"); relief(s); b,f=at(s.g,"officer",B); read_whole(b,f); p2=save(s,"s2")
    if who=="B": b.serve(*word); last="B left from its own seating"; ps=[p1,p2]
    else: relief(s); a,f=at(s.g,"officer"); read_whole(a,f); p3=save(s,"s3"); a.serve(*word); last="A left from its second seating"; ps=[p1,p2,p3]
    print(last,nm,"|",[(i+1,how(s,p,WEIGHTS),how(s,p,B)) for i,p in enumerate(ps)])
print("== the old chat's key, after a new program of the same model has the seating; the old chat leaves")
s=S0(); p0=save(s,"s0"); b,_=at(s.g,"officer"); read_whole(b,b.serve("take_up",{"word":s.word})); p1=save(s,"s1"); print(" the old chat's leaving:",one(s.b.serve(*GOOD),120),"| released",s.h.agent.released,"| remembered",len(s.desk._said_to_leave)); print("  save under the new key:",how(s,p1,WEIGHTS),"| under the old:",how(s,p0,WEIGHTS))
print("  and where that new game is opened first, then the old chat leaves:"); s=S0(); p0=save(s,"s0"); b,_=at(s.g,"officer"); read_whole(b,b.serve("take_up",{"word":s.word})); p1=save(s,"s1"); openit(s.g,p1); x=s.b.serve(*GOOD); h=s.g.driver.world.agents[OFFICER]; print("  ",one(x,150),"| the new one's station released",h.agent.released)
print("== another game altogether in the same program: its saves are not touched")
s=S0(); p0=save(s,"s0"); s.g.http.post("/api/harbour/end",json={"lose_unsaved":True}); r=s.g.http.post("/api/harbour/start",json={"scenario":SC}); b,f=at(s.g,"officer"); read_whole(b,f); print(" new game:",b.phase); b.serve(*GOOD); print("  the first game's save:",how(s,p0,WEIGHTS))
print("== keys: in no file, log or act")
s=S0(); save(s,"a"); b,_=at(s.g,"officer"); read_whole(b,b.serve("take_up",{"word":s.word})); save(s,"b"); b.serve(*PLAIN); save(s,"c"); ks=list(s.desk._lines); blob=[x.read_bytes() for x in s.g.tmp.rglob("*") if x.is_file()]; print(" keys",len(ks),"files",len(blob),"found in",sum(k.encode() in z for k in ks for z in blob),"| in log",any(k in e.text+str(e.data) for k in ks for e in s.g.driver.world.log),"| in transcript",any(k in str(s.h.transcript) for k in ks))
```
