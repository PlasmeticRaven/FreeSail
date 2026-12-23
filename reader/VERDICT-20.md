**PASS.** No must, no should, two mays. On the saves, the replay, the stream and the tests, the cure of carried fault 282 does what its builder says, and in one point it is gentler than the builder says: **not one stream moves, not even the woken ship's own.**

Read: 27222192 on the stage 276a89c6 (tree ba02e444), beside the trunk 5fdbe0dc and the gate's build a945f8c2. Python 3.11, four cores, scratch copies; no real model. TRIED = I ran it and saw it. READ = I read it and reasoned. "By the acts" is by the stations' acts; "by transcripts" is by the recorded replies.

**My scene.** The frigate hove to, with two brigs, the X and the Y, both crewed. The X is taken nine miles off and brought back, twice, at set ticks. The same ticks are used in play and in every load. She sleeps at 2220 and 5820, and wakes at 3540 and 7020. How far out she believes herself, in miles:

| | trunk | with the cure |
|---|---|---|
| at her second waking | 2.17 | 0.00 |
| at her third | 2.85 | 0.00 |
| at 8000, sixteen minutes awake | 2.60 | 0.28 |

## What you asked

**a. The stream: true. TRIED.** I compared every random stream of all three ships, old beside new, at twelve ticks from 1900 to 8000.
- **All are the same at every tick, the X's own "reckoning" stream among them.** The trunk drew that same one figure too, in the same second, a moment later. The cure draws it earlier and does not add one.
- The Y's account, log and streams never differ, nor do the frigate's. Only the X's own log and account do.
- **The same seed twice** gives the same game. **Saved at 3000 (asleep), at 7079 and at 7080,** and loaded by the checkpoint: the same at that tick and when run on to 8000. By replay: the same from 3000 and from 7079. (My run was cut off before the replay from 7080.)
- With a model aboard the frigate and another aboard the X, seated right through her sleeps: saves at 3000, 3540, 6500, 7020 and 7600 load the same by transcripts and by the acts, journals and all.

**b. Saves. TRIED.**

| what is loaded on the stage | what is said | what differs |
|---|---|---|
| a save of the trunk, or of the gate's, at 8000, without its checkpoint | "It was written by another build, and is replayed from its orders", and that it parted between tick 3240 and tick 3561, "in the X's log" | the X's log alone |
| the same, loaded to 3000, before her second waking | another build's; no parting | nothing |
| the same (the trunk's and the gate's), with the checkpoint | "The checkpoint was written by another build ... and is read by this one: the game goes on from where it was saved, under this build's rules" | nothing at that tick |

- The parting is truly at 3540, inside the span that is told, and nothing is told elsewhere.
- **A checkpoint of the trunk, or of the gate's, taken while she sleeps:** her next waking is right, 0.0 miles out. So a game already going is cured from its next waking on.
- **One thing the report does not say:** an older save *with* its checkpoint is not replayed at all. It is taken up as it stood, and a ship woken wrongly before the save stays out until something sets her account right. That is as it should be. The report's "is replayed from its orders" holds only without the checkpoint, as in the case it tried.
- **The stage's own save, loaded to a tick inside a sleep:** the same by both roads at 3000, and by transcripts at 6500; at 3539, a second before her waking, the X's account is the same by both.

**c. `last_step_tick`.** It is in the checkpoint, and came back the same. A plain save does not hold it, and need not: the replay makes it again, and it was the same at every tick I compared (TRIED). A save made at the end of the very second she wakes, 3540 and 7020, loads the same by both roads (TRIED). Who else reads it: I went through every place that does, and the report's list is right and leaves none out (READ). A save written *inside* that second I did not try.

**d. The tests. TRIED, each planted by itself:**

| taken out or changed | what fails |
|---|---|
| the first line, `bring_up()` | the ship woken again (1.5 miles), and the stream's test |
| the second line, `last_step_tick` | the ship who sleeps at her noon (13.0 miles) |
| the draw moved to the frigate's stream | the stream's test |

So each line is held by a test of its own, and the stream's test does its work. **The slow mark is exact:** it names one test, which exists and is left out of the fast run. For the fast half, see Y1.

**e. "No pin moved": I found none moved. TRIED.** Eleven files, slow ones in, **300 passed, none failed**: crews, checkpoint, boarding_checkpoint, weigh_signals_checkpoint, determinism, replay, pins, reckoning, squadrons, replies_placed and clock_fault.

**f. The four scenarios.** Nothing on the side of the saves or the replay makes any of them untrue. I sailed one, `encounter`, on the stage to 39,600 ticks (11 hours): the Renard is woken again twice, at 24,720 and 39,180, as the report says for the cure. Replayed from its save, she wakes at the same ticks and every ship's log is the same (TRIED). The other three I did not sail.

## MAY

**Y1. One of the two fast tests may be over the line.** "A ship who sleeps at her noon" took 23 and 28 seconds here, and the stream's 11 and 12. The rule is five seconds on the build machine. My machine is slow, and tests that have long been in the fast run took up to 127 seconds beside them, so I cannot say it is over. It is worth one look at the time on the cloud, and a mark if it is.

**Y2. The report's section 2 may say more.** The figure drawn is the one the trunk drew in the same second, so no stream moves at all. That is a better reason than the one given for why no other ship's day is touched.

## Not checked

- The known truths whole, the other files, both tiers, Windows, and the floors of speed.
- The sailing side, which is the chart's reader's.
- `convoy-six`, `squadron` and `dispatches-falmouth`.
- A save written inside the second of a waking.
- Package 138 together with this.
- Any real model, and any saved game of the owner's.
