# Verdict 64: package 152's line above a1133bbe6 (25efbcff9), carried fault 593

**25efbcff9de45b2d9b9c1af6a8ac56bc5e9bbe70: NOT YET, for one must of consent that is one condition long. Its
mend is tried and below. Fault 593 itself is mended on both roads, and my must on c2868c11a is mended. The
must that stands is no worse than the trunk; it is worse than c2868c11a, two commits down.**

One verdict for 3e91c49aa, c89379a94, c2868c11a, c6c2e9c86 and 25efbcff9. Tried against a1133bbe6, c2868c11a
and the trunk's second merge, 24bb47386. Python 3.11. Every model is a stand-in; no program of any maker was
started.

## THE MUST: a model's second leaving is hidden by its first, though that was answered with a yes

Played at the chat door, in one program:

1. The model leaves plainly. A new program of it is asked, says yes, is seated, and has the deck.
2. The owner saves. Then the model leaves plainly again, or by the token.
3. That save is opened, and a new program of the same model comes.

| Hash | The new program |
|---|---|
| **25efbcff9** | **seated with the deck, and not asked** |
| c2868c11a | asked, and without the deck |
| a1133bbe6, and the trunk | seated with the deck, not asked |

A leaving for good is refused there, rightly.

**Why.** `Desk._what_was_said_since` passes the remembered word by where `leavings_on(h)` holds any leaving of
that model's. An old one, answered since with a yes, counts as well, and hides the new one. The report says
that "a plain leaving is asked again"; here it is not.

**The least mend, tried.** An old leaving that was answered with a yes does not count:

```diff
-                    x.how == harness_mod.OPTED_OUT and (x.final or not left[2])
+                    x.how == harness_mod.OPTED_OUT
+                    and (x.final or not left[2] and x.asked != consent.YES)
```

With it:

- both scenes are asked again, without the deck;
- a no given after the leaving is held to, and is not put again;
- no line is written twice by asking;
- `test_game_replaced.py` is green, slow in, 212 tests.

The test to add: the three steps above, by `opt_out` and by the token.

## What is right (OBSERVED)

- **Fault 593, my eight scenes on each of the two roads** (the save opened in the same program; the program
  started again): for good refused, a plain one and the token asked, after a `stand_down` seated by its yes.
  Nobody has the deck.
- **The API's door and the runner's,** twelve scenes: the same. **The captain's station,** eight scenes: the same
  (a captain has the deck by the station, whenever seated).
- **The chain** (the save opened, the same chat seated again, it leaves, the first save opened once more): right by
  all four ways.
- **My must on c2868c11a is mended.** A `stand_down` sent back for its note, and the model stays: no false line in
  the log, and the deck is its own again.
- **The roads beside it.** Between the `stand_down` and the note, the station is let go by the captain, or by the
  owner's `unseat`: a `stand_down` after that is not remembered as the model's own; an `opt_out` after it is,
  rightly.
- **The six scenes of an earlier save, and the trunk's six,** are as the builder says. It is nowhere worse than
  the trunk, and better in two:

| The save was made with the model seated; then it ... | Opened in one program | The program started again | The trunk, both |
|---|---|---|---|
| left for good | refused | seated, not asked, with the deck | seated, not asked, with the deck |
| left plainly, or by the token | asked | the same | the same |
| stood down | seated, not asked, with the deck | the same | the same |

  The bridge's window says: "Consent is on record for ... yes and the drill passed. The station follows." The
  brief comes first in each.
- **The refusal's new words** can be read: "left this game for good at ..., at the officer of the watch's station:
  Enough. (said at ..., after this save was made, and written here as it was opened)".
- **The mark.** Eleven wrong keys end nothing, the mark itself and its digest among them. A key ends the seating it
  was given for, and no other: of two stations of one model, the officer's word leaves the captain's as it was.
  The key is in no save I looked at. A save given to another person gives them nothing to leave with.
- **Replay.** After each way of leaving the game went on for 900 seconds, was saved, and replayed by transcript,
  by acts and by checkpoint with the log as played. (Tried on c2868c11a.)
- **Four askings write no second line.** (Tried on c2868c11a.)
- **The owner's sentences and the brief:** the same digest as on the trunk. No file of `docs/agents/consent/`,
  nor `docs/agents/ConsentBrief.md`, is touched.
- **My edge of Verdict 63** is mended (READ): another ship's captain is told the scenario and no ship.

## Edges

- A save whose mark was changed by hand to letters outside ASCII makes `_opens` raise, and the call fails.
- READ: "after this save was made" is the order in which things were done, not the game's time. Where an earlier
  save was opened and the word said there, a later save can be told of a word with an earlier time in it.

## Plants: six on c2868c11a, by `test_game_replaced.py`, all caught

| Plant | Failed |
|---|---|
| the mark stays when another is seated | 1 |
| a mark fits any key | 3 |
| the key itself is the mark | 48 |
| the World that was put away is not told | 8 |
| a plain leaving undoes one for good | 4 |
| no mark at a take-up | 1 of its own; the run also had failures of my own making (its files went from under it) |

## What ran

Slow tests in, none failed, over eleven files (game_replaced, session_kept, last_word, mcp_server, kept_seat,
claude_door, agent_api, consent, leaving_for_good_holds, token_doors, director_door): **992** on 25efbcff9, and
988 on c2868c11a.

## Not checked

- The director's own station: my probe did not seat it. The harbour's launched sessions on this line, but by the
  builder's tests.
- The wide set, and Linux's run (RULE 11). A real client, a real model, a real command-line program.

## Probe: the must

`S0` is a chat door seated with the deck by a stand-in, `yes` a new program that answers the consent question with
a yes, `new` a new program's first call, `openit` the harbour's own opening of a save.

```python
def yes(s):
    b,f,l,t,sd=new(s.g); assert b.phase=="consent",(b.phase,f[:200]); read_whole(b,b.serve("answer",{"text":"Yes."})); return b
print("== a model left PLAINLY, was asked, said yes, was seated again with the deck; then leaves a second time")
for n,c,a in WAYS:
  for road in ("a save made with it seated","the closing's save, opened a second time"):
    try:
        s=S0(); s.b.serve("opt_out",{"reason":"First."}); b=yes(s); s.b=b
        if not s.h.agent.has_deck: s.g.world.submit("you have the deck")
        b.serve("stand_by",{"until":"eight bells"}); h=s.h; st=(h.agent.released,h.agent.has_deck,h.agent.seatings)
        if road.startswith("a save"):
            p=sv_(s)/"before.json"; replay.save_to_file(s.g.world,p); s.g.driver.tick(300); x=b.serve(c,a)
        else:
            seat=s.seat; then(s,"ended"); p=seat.saves[-1]; openit(s.g,p); s.g.driver.tick(300); x=b.serve(c,a)
        openit(s.g,p); nb,f,l,t,sd=new(s.g); w=s.g.driver.world
        print(n,"|",road,"| before",st,"|",one(x,70),"| A NEW PROGRAM:",l,"| leavings",len([e for e in w.log if "left the game" in e.text or "opted out" in e.text]))
    except Exception as e: print(n,road,"ERR",repr(e)[:250])
```
