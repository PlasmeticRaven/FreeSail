# Verdict 45: three small hashes of the ships session, 26 December 2026

| Hash | Tip read | Verdict |
|---|---|---|
| The anchoring | d932eee0 (code of be31428e and f70064f0) | **PASS** |
| The first five minutes | a6f1499d (code of a0467928) | **PASS**, one should |
| Told whoever has the deck | 431f7d58 (code of 5422291d) | **PASS**, two shoulds |
| The mended test in `test_crews.py` | d932eee0 | **PASS** |

The old tips (d5307c25, 9b05298b; aa505e83; 0ffc3973) were read first. What is told here from them is marked.
The trunk beside them is 0335b5bf.

## 1. The anchoring

**My must of d5307c25 is mended, by sailing and not by `demote` in my hand** (`meet.py`). The brig is met at
her anchor, we leave her to the southward, she weighs asleep, and is met again: no anchor down, nine sails, 7.2
knots, nothing dragging. On 9b05298b the same road still gave the bower down and dragging.

**The ordinary road played** (`leave.py`). The Raven met at her anchor at full detail, we weigh and stand to the
eastward till she sleeps. She lies there two hours asleep, and met again she lies there still, 99 metres from where
she began in all. On the trunk she was 7.7 miles off.

**Asked: is there a road by which a ship is taken up at her anchor and not laid by `crews.promote`? Yes, one:
`crews.station_world`.** A ship within the range that has no World yet is made at full detail there by
`make_hull` alone (`crews.py`, `full = ...`). It is the road of `--ship` at a door and of a seat in another ship. The
tender with `--crewed-cap 3` and `--ship Raven`: no anchor down, four sails set, three miles off in the hour
(`door.py`). NOT A MUST: the trunk does the same, the shipped file has a cap of nought (there she sleeps, and
keeps her place within 44 metres), and any ship in the range for a minute has been laid already. Mend tried, and
she lies: `crew = promote(parent, vessel) if full else make_hull(parent, vessel)`. The other callers of
`woken_at_her_anchor` (the take-up, the boarding) come to `promote`; so, by reading alone, does a load that puts the player aboard.

**Asked: number 3 by play (told to weigh asleep, nothing put by).** NOT REACHED BY SAILING: she sleeps no nearer
than 2.8 miles from us, and there she did not answer our signal. The rule is held by its test: with
it taken out, that test fails.

**Asked: a captain's station held, asleep and awake** (`held.py`, a scripted station, no model).
- Anchored asleep by its order, met: at her anchor. Told to weigh asleep, met: none down. Weighed awake, asleep,
  met: none down. All right. (On the trunk she is met with no anchor down in the first.)
- EDGE, the trunk the same: anchored AWAKE, she does not keep her anchor when she falls asleep. Her far plan is
  still the voyage: 3.5 miles in the half hour. The brig anchored by the director "for a watch" does so too.
- The ship the player leaves at her anchor for another, asleep and met again: at her anchor.

**Trunk saves:** by the checkpoint the same, and ten minutes on. By the replay a game in which a ship at anchor had come
to full detail parts, and says so with the ship and the ticks. Nothing is lost.

EDGES, none holds it:
- A trader lying in port to load, met near (Plymouth, `lying.py`): she waits for a "brought up" that no event
  says of a state, and lay there the 14 hours played; far off she sails in ten. The trunk was worse (adrift, "in distress" in
  three hours). With that said to her she sends for the prices, and is refused her coal: her purse holds nothing.
- The director's order to the Raven runs out in half an hour and she anchors where she is: 2.5 miles out, in 21 fathoms.

## 2. The mended test: PASS

1. **What it protects is all there still.** The two lines come before the first assertion, and no assertion is touched. The
   eight cases I count (four men, two places) pass on the hash; without the two lines all eight fail, and on the
   trunk all eight pass. (The brief says twelve; I find eight.)
2. **Can play reach a plan of "anchor" at sea? Yes, and it is no fault there.** The Raven ordered to steer south, or
   hove to, or to weigh, asleep: when the order runs out she comes to an anchor where she is (`plan.py`), so plan
   and place agree, she is met at an anchor, and the refusal is true. The test's own state, a ship lifted out of
   port into 98 metres with her anchor plan, I reached by no order.
3. **The refusal is right.** "She is at anchor; 'heave to' must wait till she weighs." It names what must come
   first. It does not give the order's words (`weigh anchor`): an edge.

## 3. The first five minutes

**SHOULD: the opening line stands in every other ship's log, and there it is untrue.** Each ship with a captain
and an intent that comes to full detail says it in her own log at her first minute: the privateer Renard, "The ship is sailed for
you, to cruise for prizes off the Lizard ...", the merchantman, three consorts of `squadron`. In `captive` it stands
in the DIDON's log, the captor the player is put aboard: "Any order of yours takes her in your own hand", and
every order of his is refused. I read the logs, not the page. Least mend, tried (then the player's own ship alone says it;
the eight tests of the file pass): in `_say_who_has_her`,
`if str(getattr(self.world, "id", "")) != players_id(self.world): return`.

**A save from before the line** (`line.py`; the trunk's `encounter` saved at 0, 1, 30 and 240 s): NOT SAID AT ALL,
by both roads; the replay holds, and at 600 s the logs are the trunk's own. The hash's own four: once, both roads.

**Orders** (`five.py`, `other.py`; the old tip and 0ffc3973): at 0 s and at 30 s he stands aside at once. A question or a
refused order is no hand; a standing order is one; `carry on` gives her back, and an order after it takes
her again. With no opening orders (`dispatches-falmouth`, count 0) and with eight (`encounter`) the count is right.
22 trunk saves and 22 of its own on aa505e83: the same by both roads and five minutes on.

EDGES:
- A count one too many is caught by no test: the driver's line after the opening orders hides it.
- `begun_with` is a new key of the save: where the save names' rulings (a26241ad) are, it will want one.

## 4. Told whoever has the deck

**The master at noon, first** (`told.py`, `acts.py`; read on 0ffc3973, its own code the same). A trunk save of `first-action` before
noon, with and without the player's order, and one in the middle of his work: by both roads the same, he goes
below as he did, and on to the end the logs are the trunk's. The hash's own: he stays on the quarterdeck, and it is said.

**The verdict on the reply.** Told once in every case: the player's deck, the captain's, `carry on` given five seconds after
the reply, and `carry on` three minutes after. A trunk save whose reply had gone unjudged: not judged while the player has her; judged
once when he gives her back, as on the trunk.

**The words** (`words.py`, 22 lines, trunk beside hash): no longer line is swallowed ("captain: stand aside and
steer north", "... until noon", "please ...", in a standing order: refused as before), and no other order changes.

**SHOULD 1: "its replay is the game it was" is untrue of one save.** A trunk game in which `captain: stand aside`
was typed and refused: by the replay the word is now obeyed, he stands aside, and the game parts from there (said, with
the ticks). By the checkpoint it is the same. The word alone of the three has no older saves' rule. Least mend, tried (both
saves then the same by both roads): take the word only where `begun_with` is not None, else the old refusal.

**SHOULD 2: the older saves' rule has no test.** Taken out of the reply, and out of the noon, the six tests pass. One
save with no `begun_with`, over the reply and over noon, would hold both.

EDGES:
- No test catches a longer line swallowed, nor the hail of doubt or the open watch made over the player's head.
- "captain, stand aside" with a comma is in the code and is never reached (nor is "captain, carry on").
- By reading alone: a man of war put in doubt while the player has the deck is not beaten to quarters for when he
  gives her back; the hail is still made.

## What ran

- Tests, slow ones too, on 5422291d: the three new files, take-up, signals, ship changed, both checkpoint files,
  crews: 242 passed, 8 failed, all the one test of part 2, which passes on d932eee0. Ruff clean on 0ffc3973.
- Plants, 22: anchoring 8 of 8 caught; five minutes 5 of 6; told 3 of 8. Those not caught are named above.
- Days of 1,800 s of `encounter`, `squadron`, `convoy`, `prize-home` on d5307c25: the trunk's own.

## Not checked

The page and the harbour as a player sees them; the whole suite; a ship asleep in the minutes her anchor is
catted; a succession of private signals cut short; the merge with the trunk as it stands. No model was called and no agent program started.
