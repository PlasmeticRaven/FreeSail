# Verdict 13b: f611e0a6, a delta on verdict 13 (`claude/pkg-138`, one commit above db055a89)

Verdict 13 was finished and sent before this commit reached me, so this is its own file. I read and played it as before: stand-in seats only, both roads of a load, the builder's branch unchanged.

## The result

**f611e0a6: PASS, no must, three mays.** The new sentence in the fault's file is true of everything I saw. It settles the second should of verdict 13. **The must of verdict 13 stands**: this commit does not touch it, and it is the ordinary way to the very sight that this commit leaves over.

## What I did

A model left in a second that broke, and the leaving made again was made to fail in six places: before the act, at its note, at its log line, at its save, at the stations' record's sync, and at that record's entry. Each was played with a leaving for good and one by the token, on the frigate, and loaded by both roads to the end, to the last whole second, and to the second before. The same script ran at db055a89. The first place was played again on two ships (ours and the X's), with a stand-down too, and at two earlier moments.

| Load to the save's end, act failing before anything | db055a89 | f611e0a6 |
|---|---|---|
| For good, `transcript` | barred, shown at its station | the same |
| By the token, `transcript` | **not asked again** | asked again |
| Either, `acts` | right | right |

In the other five places the station is shown released, and the model is barred or asked again, by both roads.

The builder's older-game case (no acts in the record), which I did not play myself, is in the new test.

## The three questions

**1. Is the sentence true? Yes.**
- *"Its leaving is held to there and in every save":* barred, or asked again, in the stopped game and in every load to the save's end. The next save after such a load, loaded again, had it too, on both ships.
- *"May show it at the station still":* it does, in the one case.
- *"May have other lines of the leaving":* it does, by one line, where the act failed at its note, its log line or the record's entry, by `transcript` only.
- One who left by the token, asked again and answering yes, is not asked a third time in the next save.

**2. Can the remaining case be reached without breaking the act by hand? Not by a broken act, that I can find.** `door_act` writes its entry in the transcript before it does anything to the station. What stands before that is a test of the state, three counts and a number, and the setting back of the station's state. I found nothing there that a broken second would make fail. That is a reading and not a proof.

**But the same sight is reached in ordinary play, by the must of verdict 13**: load to a moment before the model was seated. So what the page shows matters more than this limit's rarity suggests.

**What is then shown is a falsehood that a person would act on.**
- *The stations' table:* "The second officer (...): stationed; the deck the captain's."
- *Another model at the door:* refused, "held by ... (the game was loaded with the station held) ... Stand it down first".
- *The model itself:* refused as having left for good.
- *The loader:* silent about it.

A person would take the station for manned. It stays so as the clock runs, with nobody there. The way out is the one the refusal names, and it works: "stand down the second officer" released it, and the next model was then given its consent question. So the harm is a silent station, not a lost one. I read the table the page is given, and opened no page.

**3. Does anything now name a time that has not come? Nothing new does.** At db055a89 the stopped game's leaving was of tick 30, a second it never finished; now it is of tick 29, with the release, the refusal and the record kept on the game. What is left is the case verdict 13 names, a load to an earlier moment at which the model held no station, which you have ruled on.

## MAY

1. **One moment is a little worse than it was.** For a leaving for good that failed before anything, `--until` at the save's own last tick used to empty the station and say so. It does not now: the leaving is dated to that tick, so `held_to` no longer counts it as later. The model is barred all the same. If `held_to` also emptied a station whose holder is barred by a leaving *at or before* the moment loaded, for good and never seated since, it would close this and the remaining case together. It must spare a model that plays on at a second station. I have not tried it.
2. **The report says of the other lines "the load does not say so". In my runs it did.** On the frigate every `transcript` load whose log had the extra line also said "Its replay parted from the game as it was played between ...". It may be silent for a consort, which I did not try at those places. The report could say "may not say so".
3. **The refusal names the station two ways**: "the officer of the watch of the Amazon's station" from the leaving kept on the game, "the officer of the watch's station" from the station. The first is new to a stopped game's own words for one who left by the token.

## Tests

`test_leaving_in_a_broken_second.py` and `test_clock_fault.py`, slow tier in: 119 passed. The new test's cases ask for the rule, the tick and one record of the leaving, which is what matters. I planted no faults in the mend; my script shows the older build failing what the test asks.

## Not tried

A failure at the note or the log line on a consort; a visitor; a page in a browser; the harbour's own load; the whole suite.
