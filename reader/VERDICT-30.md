PASS WITH FINDINGS

# The prize's delta: 590287e1 above 76922d3c (carried faults 221 and 372)

Read and run on the stage 37366e57 (tree 4a07ea11), beside 76922d3c and the stage's own trunk parent cb961caf; Python 3.11. No agent program was started and no model's API was called: every model in it is a script. My scripts are in `prize-30/`.

**M3 is closed, and nothing of M1 or M2 is undone. I found no must.** The plan-maker's question has one bad answer (S1): a ship who is no prize can sail across the land. No shipped day brings it on.

## MUSTS

None.

## SHOULDS

**S1. A trader let go from a set, and asleep since, takes up old marks on a later voyage and sails over the land.** (Sailed.) The Nancy, in a convoy, was given the intent "trade 60 tons of coal from Falmouth to Plymouth", detached off Plymouth with three marks still to pass, and put to sleep.

| her voyage | her plan |
|---|---|
| in to Plymouth | right |
| Plymouth to Falmouth | right |
| Falmouth to Plymouth again | begins with "50 18.3 N 4 08.0 W", 35 miles off across the land; the game's own `land_crossing` says "crosses the land on the leg"; 20 minutes out her body is on ground charted 11.6 m above the water |

A control with her captain's memory of being let go struck out: her third voyage is laid right, by the Lizard's offing.
Cause: `let_go_for` compares only the port. Her sleeping captain keeps the intent and the marks of the first voyage, so when she is bound for that port again `_let_go_off_her_port` takes his old marks for hers.
*How far it reaches:* it needs a trader with a captain's intent, in a set, her crew kept, let go and then asleep for two voyages. The merchantmen of the shipped convoys and of the convoys the business draws have a goal and no captain (read), so today a director's order brings it on. That is why it is not a must. A prize cannot meet it: her voyage ends at her port. If carried fault 370 widens this rule to every ship bound into a port, it would be a must there.
*Least mend, tried in a copy (`trial_mend30.py`):* when she is weighing from a port (`self._departing`), do not use his marks. Her third voyage is then laid right, and she is on no land. `test_prize_home`, `test_prize_court`, `test_prizes`, `test_brains` and `test_squadrons`, fast tier, with it: 69 passed.

**S2. By night the lists tell him what the log keeps back.** See "say whether", 1.

**S3. An older save whose court's day has gone: silence is not right, and he need not lose the money.** See "say whether", 2.

## THE TWO "SAY WHETHER"

**1. Is it unearned knowledge that the lists drop her at once? Yes.** (Played, half an hour before midnight, the prize 1.8 miles off and not made out.) She was let go. The log said nothing for the three hours I sailed, as it should. In the same few minutes `the prizes` went from "in company" to "parted", and `the squadron` from "Amazon (the commodore), Deux Frères (a mile and a half out of her station) (a prize)" to "Amazon (the commodore)". So he knows it by asking, and no deck of his could see it. A model at his station reads the same words.
The builder is right that a list must not go on naming as one of his company a ship who is not. The set itself should drop her at once, as it does. It is what he is *told* that should wait.
*Least mend, not built:* while the line is still held back (`parted <id>` in `Squadron.made`), let the two readings say of her "not made out since <hour>", and neither "in company" nor "parted".
*A wider thing beside it, on the trunk too and not this delta's:* `the prizes` gives her true bearing and her distance to a tenth of a mile, out to twenty miles, seen or not ("bearing S by W, 1.8 miles" in the dark; 14.3 miles in another scene). The primer says "where she lies by the lookout". That tells him more than "parted" does, and wants a number of its own. A mend of S2 alone would leave it.

**2. Is silence right where the court's day has come and gone? No.** (Run: a save of 76922d3c in which the day was brought on by hand, opened here by its checkpoint.) An hour on: no job, no sentence, the purse at nothing, nothing said, and `the prizes` still names her "parted".
Better than telling him once is to let the court sit. *Least mend, tried in a copy (`trial_court30.py`):* in `prizes._court_minute`, where her day is past, no sentence is on her record and no `prize_court` job is left, set the day again. Her log then says again that the court "will sit on her in 7 days"; when the new day came she was condemned and £2,143 was paid into the purse. The same five files with it: 69 passed. It is safe for a save whose day is still to come, since the job is still there. *If you would rather not:* tell him once, at the load, that no court sat on her.

## WHAT WAS ASKED

**1. M3: closed.** Let go off Falmouth, the Amazon standing on out to sea, the prize put to sleep or left awake as the range had it:

| wind, hour | put to sleep | at anchor | farthest off after |
|---|---|---|---|
| as begun, 04:00 | 52 minutes in, 1.4 miles off | 67 minutes | 1.4 |
| SSW, 22:00 | 57 minutes, 1.7 | 77 minutes | 1.7 |
| north, 04:00 | 62 minutes, 4.3 | 187 minutes | 4.3 |
| onshore, 24 knots, 04:00 | 37 minutes, 1.5 | 52 minutes | 1.5 |
| west, 26 knots, 13:00 | 62 minutes, 3.0 | 107 minutes | 3.0 |
| east, 22:00 | after she had anchored | 92 minutes | 0.1 |

None struck, none stood out again. Each lay within a fifth of a mile of the road's mark till I stopped, four to six hours in, with the court's day set. I did not sail the eight days.

**2. M1 and M2: not undone.** *M1:* truth 7-1105 passes at its six seeds. *M2:* a scripted model at her captain's station keeps her book and her place in the set, is told once that she is off her port, and is told of a parting by order. After an hour with no reply, off her port, she is let go a minute later, and her log now says why: "We are of the company no more: to make our own way into Falmouth." My V28 shoulds: S1 mended in the log, and see "say whether" 1; S2 and S3 mended.

**3. The plan-maker.** *Whom does `_let_go_off_her_port` touch?* Only a ship with a kept crew whose captain was struck from "in company", or whose hand was off him when she left the set, and who is still bound for the same port (read). For every other ship it gives nothing, and the trunk's plan is laid.
- Every ship's place, state and plan each ten minutes, and the player's log, stage beside trunk: `convoy-six`, `squadron` and `blockade` six hours, `portugal` and `biscay-north` four: the same in all.
- With the set dissolved at ten minutes, four hours: `convoy-six` and `blockade` the same. `squadron` differs, as it did on 76922d3c, which is the same as this tip there in every place, plan and line: on the trunk her consorts stay "in company" with no set, which is the old fault.
- A merchantman detached awake, bound for Plymouth, and put to sleep: on the trunk she has no plan and is gone from the sea within the hour. Here she sails on by her own marks. Better than the trunk.
- An order of the director's that changes her intent, asleep, lays the plan afresh from where she is. The stale marks are met only by S1's way.

**4. The test that was changed** (`tests/test_prize_court.py`) gives up nothing. Every old assertion stands, and the new lines go on to the court's day, the sentence and the purse. `tests/conftest.py` names six new cases as slow, all six of M3's sailed scenes; the fast tier leaves them out, and holds the rule by `test_fault_221_asleep_she_is_sent_to_the_marks_her_captain_had_still_to_pass`.

**5. 372.** Held by its two tests: with the mend undone one fails. *Saves:* this tip's, made while she lay asleep in the road with the court's day set: by checkpoint, by replay and never saved, an hour and a half on, the same place, the same job and the same two logs.

**6. The mends undone (`plants30.py`),** against `test_prize_home.py` and `test_prize_court.py` without the truths, stopping at the first failure. All nine are caught: the far plan not her own; the anchor not laid in the road; the far prize done with the sea as she anchors; woken with no anchor down; her captain's marks not used; joined again and her station not taken up; told again without standing well off; the parting told unseen; the court looking from her own deck.

**Tests run.** Stage, with their slow tests, 2 workers: `test_prize_home`, `test_prize_court`, `test_prizes`, `test_squadrons`, `test_prize_scenarios`, `test_conftest_lists`: 83 passed. `ruff check .` clean.

## NOT CHECKED

- The eight days; the builder's seventeen seeds and its two shipped days again; the other shipped days and the truths at large.
- S2's mend (not built). S1's and S3's beyond the tests named.
- Saves with a held prize (read in the report only; the local reader has the saves).
- Told again after standing well off, and the player's own hand on her: by the builder's tests, not in play.
- A prize brought in to a port where no court sits for her captor: awake she lies there for good, and asleep she now does too (read, not tried).
- A gale on shore in the road, which the primer now warns of.
