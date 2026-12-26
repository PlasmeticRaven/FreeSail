# Carried fault 282: a ship woken a second time believed herself miles from where she was

Ruled by the lead on 23 December, 07:37 and 07:56 UTC, of package 134's builder, as a commit of its own under fault 170's guards. The scripts are outside the repository.

## In brief

- **The fault.** A crewed ship put to sleep far off keeps her log-board in hand. At every waking after her first, the hours she had slept were run on at her last logged speed in her first second awake. She was six miles out after an hour's sleep.
- **The cure.** Two lines in `crews._to_full`: her board is laid down before her account is set, and her next one begins at her waking.
- **How it was found.** With fault 170's guards in, the smack Friendship ran ashore by the Mewstone in a day of dispatches-falmouth. She had been woken 17.6 miles out and was steering by it.
- **What moved.** No pin. Four of the 49 shipped scenarios play out otherwise in a day, and in one of them an enemy cutter that was taken now gets away (section 5).

## 1. How far out they woke

| Case | Before | With the first line alone | With both |
|---|---|---|---|
| Woken a second time, an hour asleep | 6.0 miles | 0.0 | 0.0 |
| Woken a third time, an hour asleep | 6.3 | 0.0 | 0.0 |
| Put to sleep at her noon, two hours asleep | 13.0 | 13.0 | under a quarter of a mile |
| dispatches-falmouth, a day: seven wakings of three ships, a minute after | 6.1 to 55.9 | not measured a minute after | 0.1 at the most |

Her first waking was exact and is unchanged: she has no board from before it.

**Why the second line.** Her noon is worked on the first second of a minute, and ships are put to sleep on that same second. Her board is then empty, and laying it down does nothing. The time asleep was still counted from her last second awake.

## 2. The stream drawn

Laying a board down draws one figure, the steering's error, from the waking ship's own "reckoning" stream. That stream is seeded from the world's seed and her own id. No other ship's stream is drawn from, nor the player's, nor any other of her own. An empty board draws nothing. `test_fault_282_a_waking_draws_one_figure_from_her_own_reckoning_and_from_no_other_ships` holds it.

## 3. What else reads `last_step_tick`

| Reader | For a ship just woken |
|---|---|
| The hours on her traverse board (`_working`, `_account_with`) | Changed, and right: counted from her waking, not from before her sleep. Tested. |
| The tide her master allows (`_tide_from`) | Changed, and right. The tide of a board begins where the board does. `bring_up` clears `_tide_from` with the board, and on an empty board it is clear already. Tested over the quarter of an hour when the tide is first summed. |
| The slate's board in hand, "from" (`_in_hand`) | Changed, and right: it says her waking, as the slate itself does. Tested. |
| The slate begun late (`_slate`, `begin_slate`) | Not reached. It is for a checkpoint older than package 40b, and setting her position begins the slate already. |
| The doubt's own copy of the reckoning | No change: only the size of the doubt is read from it. |
| The kept account's key (`_state_key`) | Changed, so that the kept account is worked afresh. |

Two things near it are as they were. "Made good since the departure", and her run since noon, take in the whole of her sleep at her last logged speed (section 8). The last heave of the log from before her sleep is used until her next one, a tenth of a mile in ten minutes.

## 4. The pins

**None moved.** Of the known truths whole, with their slow tests, on a18f8ce5, every one passes as it is written but six floors of speed, which this machine does not hold on the trunk either (section 7).

Seven of them put a ship to sleep and wake her again, and so run the changed lines: truths 7-240, 7-320, 7-321, 7-360, 7-385, 7-400 and 7-484. What they hold to is the date in words, the ship an observer follows, the damage and the senses carried across a sleep, the number of ships awake at once, and the boats' loads. None of it hangs on where a ship believes herself at a later waking. No test pinned a ship woken a second time in the wrong place, which is why the fault stood.

## 5. The 49 shipped scenarios for a day, on the cure alone

No orders given, 24 hours, each at its own seed.

**Four change. At the shipped seeds the same ships take the ground at the same hours in all 49.** The trunk's side is a945f8c2, the cure's c30ee019.

That is no rule. The cure's second reader sailed other seeds of `dispatches-falmouth` for a day on each tree. Three went the day through (a fourth, seed 9, was stopped by carried fault 315), and all three part: at seed 1 the Hope takes the ground at 24.0 hours on the trunk alone; at seed 3 the Nancy takes it a second time, at 21.9, on the cure alone; at seed 5 the Fortitude does at 19.2, by Penlee, on the cure alone. The Fortitude comes to grief because she now arrives: on the trunk she woke 30 miles out and stood off from Plymouth again. So more traders may be met ashore about Plymouth.

| Scenario | Woken again, trunk | How far out a minute later | Woken again, cure | How far out | What changes |
|---|---|---|---|---|---|
| `squadron` | Medusa, Nimble, Sparrow: 10 times | 2.7 to 14.9 miles | 7 times | 0.1 at the most | The Amazon's consorts, from 7.6 hours. They are up to 7 miles from where the trunk had them at 15 hours, and 2 at the day's end. The Amazon's log has one line fewer (the Nimble regaining her station at 9.72) and her lights sighted eight minutes later at 11.7. She is in the same place herself. |
| `encounter` | Renard: 5 times | 1.4 to 15.9 | twice | 0.0 | The privateer and the Amazon, from 6.9 hours. They meet again by night at 11.5 hours on the trunk and 11.8 on the cure. **On the trunk the Renard is taken at 12.58; on the cure she gets clear,** chased until 13.7 and far enough off to be put to sleep at 15.7. |
| `convoy-six` | Vengeur: once | 19.9 | once | 0.0 | The privateer, from 10.07 hours. Both ways she runs in on the convoy at 10.6 and is driven off. On the trunk she is out of the way by 11.9. On the cure she is about the convoy until 12.8, and far enough off to be put to sleep at 15.4. The Harpy engages her until 12.5, against 11.1 on the trunk, and three of the six merchantmen are told as stragglers at 11.5; the Two Brothers is told back in her station at 12.8. |
| `dispatches-falmouth` | Fortitude, Friendship, Union: 7 times | 6.1 to 55.9 | 7 times | 0.1 | Three traders and a smack's hours, from 14.7: they are 2 to 6 miles from where the trunk had them at the day's end. The player's log differs from 22.77 hours, by which sail is first sighted. The Speedwell takes the ground at 22.9 on both. |

**The other 45 cannot differ.** The function the cure is in runs only when a ship is woken again, and the runs recorded every call of it: there was none in their day. Two were sailed on the trunk as well (`captive`, `merchant-ship`), and are the same at every hour.

**Why so much from so little.** A ship woken with her account miles out steers for her station, or her port, from a place where she is not. The Renard believed herself 16 miles from her true place at her second waking. Now she steers from where she is.

**Ships who slept with an empty board:** none, in any of the 49, with either form of the cure or without. The second line is held by its test alone.

## 6. A save of the trunk loaded on the cure

A day of dispatches-falmouth was played on the trunk (a945f8c2) for 13.3 hours, past the Friendship's second waking at 13.03, saved without a checkpoint, and loaded by replay.

| Loaded on | What the player is told | The logs |
|---|---|---|
| the trunk that wrote it | "The save is this build's" | all five ships' logs the same, to their digests |
| the cure | "It was written by another build, and is replayed from its orders under this one's rules", and "Its replay parted from the game as it was played between Last dog watch (18:02), tick 46934, and Last dog watch (18:03), tick 46982. From there the Friendship's log is another game's from the same beginning." | the player's log and three others the same; the Friendship's alone differs |

So the replay moves only at a second waking, and the save says so. The rules' fingerprint moves with it, 67d7f3a085d1b12c on that trunk to ca82e78837123045 on c30ee019, since it is taken over all the rules' files.

## 7. The checks

All on a18f8ce5, which is the cure with the trunk of 23 December (edcc8e5c) merged in.

- **What the merge brought:** the crewing pause's mend (65eb5d3f, carried fault 268), the ships in view (carried fault 270), and Brest's and Morlaix's charts and pilots' words. **Nothing clashed.** The pause's mend is in `crews.py` too, in `_crew_scenario` and a new function beside `settings`; the cure is in `_to_full`.
- **The known truths whole, with their slow tests** (`tests/test_known_truths.py --slow`, 922): 908 pass, 8 fail as they are marked to, and 6 failed, every one a floor of speed. They were timed again with the machine quiet, the cure beside the trunk it stands on (edcc8e5c), two rounds each. The two that looked slower on the cure, and the seventy-four's, were then timed four rounds more, the trees taking turns to go first. In ticks a second:

  | Truth | Floor | Trunk | The cure |
  |---|---|---|---|
  | 51, the frigate under the starter routines | 500 | 392, 460 | 565, 493 |
  | the day under systems | 500 | 496, 524 | 538, 504 |
  | the gate's day with the region | 500 | 489, 449 | 482, 467 |
  | the passage | 500 | 588, 604 | 572, 555 |
  | the merchant passage's start | 500 | 877, 963; then 657, 648, 741, 779 | 534, 774; then 667, 784, 694, 669 |
  | 7-159, the convoy of six | 500 | 429, 488; then 413, 425, 434, 407 | 248, 388; then 390, 440, 337, 315 |
  | 7-196, a seventy-four crewed | 60 | passed twice, no figure kept; then 66, 72, 49, 53 | 52, 54; then 73, 51, 53, 55 |

  **This machine does not hold the floors on either tree.** On the trunk five of the seven fell short in one round or another: truth 51, the day under systems, the gate's day, 7-159 and 7-196. On the cure it was the same but for the day under systems, which held. The merchant passage's start held in every round on both, and so did the passage once the machine was quiet. **7-159 came out lower on the cure in five rounds of six.** The second reader timed it six rounds on each tree on a quiet machine: 666 ticks a second at best on the trunk and 680 on the cure, with the same 13,521,476 calls to a thousand ticks. So it was this machine. It could not be the cure's lines: in the last three rows' four rounds more the changed function was counted, and it is not called once; the place of the player's ship, the clock and the length of her log end the same on both trees (for the seventy-four, the crewed ships' too); and nothing else in the game's code differs. No floor was changed. The owner's machine and the cloud's whole run are the judges of them.
- **The slow tests of the files the code is in and of those who use it,** fifteen files run whole with their slow tests: `test_crews`, `test_hulls`, `test_squadrons`, `test_prizes`, `test_between_hulls`, `test_aboard_another`, `test_reckoning`, `test_world_orders`, `test_ships`, `test_brains`, `test_captains`, `test_far_action`, `test_knowledge`, `test_bellerophon`, `test_business`. 543 pass, none fails and none is skipped. The tests of this cure are among them.
- **The push check:** the three Linux shards are green, on c30ee019 before the merge and on a18f8ce5 after it.
- **Left out:** the slow tests of every other file. No real model was seated or questioned.

## 8. Said, not mended

- **The last heave of the log from before her sleep** is used until her next one, ten minutes at the most, a tenth of a mile (section 3).
- **"Made good since the departure", and her run since noon,** take in the whole of her sleep at her last logged speed: 24.6 miles after three hours asleep, on both trees, where she had logged half a mile (the second reader's finding, now carried fault 316). Her place, her doubt and her slate are right.
- **Reefs.** A ship who went to sleep with her topsails reefed wakes with them reefed, though her far body has sailed "under plain sail" since (the same reader's, carried fault 317).
- **An enemy woken again is now a better seaman.** The Renard in `encounter` and the Vengeur in `convoy-six` steer from where they are. In the one day sailed of each, the first is not taken and the second stays longer about the convoy. Whether that makes those two scenarios harder over many seeds was not measured.

## 9. With a prize let go (carried fault 221), sailed together, 25 December

The cure and the prize's way home were built on two branches and had never been sailed as one. A prize is let go for Falmouth five miles off the outer road, seed 7, wind of 13 knots; she is put to sleep and woken twice on her way in. "Out" is how far her account is from the truth in the first second awake, in miles; "ends" is how far from the outer road she lies at her anchor.

| Begun, wind, minutes asleep each time | Without the cure: out | ends | With it: out | ends |
|---|---|---|---|---|
| 01:00, S, 25 | 2.5, 0.4 | 0.05 | 0.0, 0.0 | 0.04 |
| 04:00, SSW, 20 | 2.1, 0.2 | **1.9** | 0.0, 0.0 | 0.1 |
| 04:00, SSW, 35 | 3.8, 1.2 | 0.1 | 0.0, 0.0 | 0.1 |
| 09:00, SE, 20 | 2.0, 1.6 | 0.3 | 0.0, 0.0 | 0.1 |
| 13:00, SW, 15 | 1.5, 1.3 | 0.3 | 0.0, 0.0 | 0.1 |
| 22:00, SW, 12 | 1.2, 1.2 | **1.3** | 0.0, 0.0 | 0.1 |
| 22:00, WSW, 20 | 2.0, 0.2 | 0.1 | 0.0, 0.0 | 0.1 |
| 14:00, WNW, 15 | 1.0, 1.3 | not in: beating, 3.3 off | 0.0, 0.0 | not in: beating, 3.2 off |

**In two of the eight, without the cure, she anchors more than a mile short of the road, reckoning it reached.** With it she comes to the road in every run that comes in. None went aground. In the last row she has the wind nearly ahead and has gained nothing in three hours and a half, with the cure or without it; why was not looked into.

"Without" is the prize joined with the trunk (1cc6bf09), "with" is the tree that is named. One seed, one port.
