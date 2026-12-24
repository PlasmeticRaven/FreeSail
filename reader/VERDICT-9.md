PASS WITH FINDINGS: no must on the cure. It cures the thing, whole, and the days it changes are the truer for it. One should stands apart from it: a crash of the game, older than the cure, met while sailing the seeds.

The ninth reading, 23 December 2026: the cure of carried fault 282, 27222192. Sailed on the stage at 276a89c6, beside the trunk it stands on, 5fdbe0dc. TRIED means I ran it and saw it. READ means I had it from the code. *A word on the trees:* the stage's own first parent, c655b4f6, is an older trial of another stack. Against the trunk the stage differs by the cure alone, so I used the trunk.

## FINDINGS

**S1, a should, NOT THE CURE'S: the game falls over when a far-off ship takes a prize that has no captain of her own.** TRIED on both builds, the same tick on each.
- `dispatches-falmouth` at seed 9, no orders given, 15.23 hours (tick 54,840): the French Hasard takes the schooner Prosperous. `World.run` raises `ValueError: 'keep company with the Hasard' is no intent a captain knows`, and the day ends there.
- *Why:* where the captor has no port open to him, the prize is given those free words. `prizes._give_intent` takes them as free for a ship who has a brain, but for one with none it makes a `FarCaptain` that reads them strictly.
- *Mend:* the same fall-back in the other branch. I did not try it, nor see what the served game shows a player when it happens. It wants a fault number of its own.

**M1, a may.** The report's "the same ships take the ground at the same hours in all 49" holds for the four I sailed at their own seeds. It is not a rule. At other seeds of the dispatches it parts both ways (part 2). The report could say "at the shipped seeds".

**M2, a may, older.** Her "run since noon" takes in the whole of her sleep at her last logged speed. After three hours asleep it stood at 24.6 miles on both builds, where she had logged half a mile. Her place, her doubt and her slate are right. The report's section 8 calls it "the last board from before her sleep"; it is the sleep itself that is counted.

**M3, a may, older.** A ship who went to sleep with her topsails reefed wakes with them reefed, though her far body has been sailing "under plain sail". The Amazon's consorts did so at all their wakings in `squadron`, on both builds. `crews._set_sail` sets plain sail and does not shake out the reefs.

## 1. DOES IT CURE THE THING? YES. TRIED.

How far out each ship's account was as she woke, miles. Whole days, 24 hours, at the shipped seed:

| scenario | woken again, trunk | out as she woke | woken again, cure | out as she woke | at most ten minutes on |
|---|---|---|---|---|---|
| dispatches-falmouth | 7 | 6.1 to 56.0 | 7 | 0.0 every time | 0.31 |
| encounter | 5 | 1.2 to 15.9 | 2 | 0.0 | 0.09 |
| convoy-six | 1 | 19.8 | 1 | 0.0 | 0.12 |
| squadron | 10 | 2.7 to 14.9 | 7 | 0.0 | 0.33 |

- **The first waking is unchanged:** 0.0 on both, and the same a minute and ten minutes on, ship for ship.
- On the trunk the error does not heal: ten minutes after waking it was as great.

**Her place, heading and sail as she wakes.** TRIED in `squadron` to 13.7 hours and `encounter` to 10.9, both builds.
- **Place and heading are her far body's to the metre and the degree** at all 9 later wakings on the cure and 12 on the trunk. The cure touches neither. The sail is as it was too (M3).
- **What her captain does next is what changed.** At 13.63 hours the Medusa wakes in nearly the same water on both, her station bearing about 145 true, not four miles off. Five minutes on, the trunk's Medusa heads 026, away from it. The cure's heads 136, for it, and at 14.0 hours she is a mile nearer while the trunk's is a mile farther.

## 2. THE DAYS THAT PLAY OUT OTHERWISE. TRIED.

**`encounter`: the Renard gets away because she knows where she is.** I read her captain's log on both.
- On the trunk she wakes at 10.88 hours, 11 miles out. In that same second her captain believes he has reached his station and settles to keep it. The frigate finds her at 11.53. She runs, heaves to at 12.30 for a cast of the lead with the frigate close, is hit twice, and strikes at 12.53.
- On the cure she wakes exact, knows she is short of her station, and stands on for it under way. The frigate finds her at 11.75. She runs by the same rule and the same orders, and is never hit.
- So it is right that it changed. Whether she is caught on a given night is still partly luck: on the cure too she heaves to for a cast in the middle of the chase, at 13.12, and is not punished for it.
- **It does not make the scenario harder that I can see.** At six other seeds, fifteen hours each, she was taken on neither build.

**`convoy-six`: the privateer finds the convoy, and that is her trade.** On the trunk the Vengeur turned away by a false place, and was 6.5 miles off by 12 hours. On the cure she is among the merchantmen from 11.0 to 12.7. Three straggle a mile to a mile and a half, for that cause, and are back: the six lay within half a mile of each other at every hour I read. None is taken, none aground.

**Ships aground.** At the shipped seeds: the same ship at the same hours, the Speedwell at 22.9 in the dispatches, none in the other three. At other seeds of the dispatches, a whole day each:

| seed | on the trunk and not on the cure | on the cure and not on the trunk |
|---|---|---|
| 1 | Hope, 24.0 h | none |
| 3 | none | Nancy a second time, 21.9 h (both have her at 12.3) |
| 5 | none | Fortitude, 19.2 h |

- I looked at these. On the cure the Fortitude woke exact and stood in for Plymouth, and struck by Penlee as traders there do. On the trunk she woke 30 miles out and stood off again. **She comes to grief because she now arrives.** That is the fault of the captains in port, known already.
- So more traders may be met ashore about Plymouth on the cure. It is no cause to hold it.

## 3. THE SECOND LINE. TRIED.

| case | trunk | cure |
|---|---|---|
| asleep, and woken one second before her noon | 0.93 out, 1.31 twenty minutes on | 0.00, then 0.30 |
| woken in the second of her noon | 0.94, 0.98 | 0.00, 0.22 |
| woken a second after it | 0.94, 0.98 | 0.00, 0.22 |
| slept and woken twice, 0, 1, 20 and 59 seconds between | 0.13 at most | 0.04 at most |

- Her noon is still worked, once, in each.
- *What else reads it.* I found the readers the report's section 3 lists, and no other: the board's hours, the tide, the slate's board in hand, the doubt, the kept account's key, and `bring_up` itself. The waking's tick is right for each. READ.
- With a board in hand the second line changes nothing, for `bring_up` has set it. It is for the empty board alone, as the report says.

## 4. PINS

**None moved that I tried.** Every line compared with the trunk's as I had it on edcc8e5c: the merchant passage 3238f4ed0f59a9d2, gate 6a's intent df452077bf7d1012, truth 78 5ab38507d792a633. No line parts. TRIED.

## 5. TRUTH 7-159'S PACE: THE CURE DOES NOT SLOW IT. TRIED.

Six rounds each, turn about, the machine otherwise quiet. Best of three thousands, ticks a second:

| | rounds | best |
|---|---|---|
| trunk | 651, 666, 650, 649, 648, 620 | 666 |
| cure | 639, 551, 674, 627, 680, 655 | 680 |

- **The work is the same to the call.** Under the profiler a thousand ticks made 13,521,476 function calls on each, and the logs end at one digest. The changed function was not called.
- Single thousands dipped as low as 280 on the cure and 505 on the trunk. The dips are the machine's. The builder's five of six were chance, or the machine.

**The other floors.** Two rounds each, one test at a time, on 24 December, on a slower and less even machine than the day before.

| truth | trunk | cure |
|---|---|---|
| 51, the starter routines | fell short twice, 489 and 336 | twice, 365 and 490 |
| the day under systems | twice | twice |
| the gate's day with the region | twice, 343 and 300 | twice, 434 and 330 |
| the merchant passage's start | held twice | held twice |
| 7-159, the convoy of six | twice, 372 and 262 | twice, 466 and 299 |
| 7-196, a seventy-four crewed | held once, fell short once | fell short twice |

This machine holds the floors on neither tree. Each tree differs from itself more than from the other. The sixth, the passage's own pace, I did not run. The owner's machine and the cloud must judge the floors.

## 6. THE SEEDS OF THE DISPATCHES. TRIED.

*One correction:* the eleven seeds are package 150's. Mine in the sixth verdict were eight seeds of the smack's scenario.
- I ran seeds 1 to 6 and 8 to 11 for three hours on both builds: **the same digest at every seed.** No ship is woken a second time in three hours, so the cure cannot touch it.
- She is ashore at 2 (0.33 h), 4 (0.42) and 8 (0.57), as the builder says, **and at 10 (0.68)**, by the Black Rock, at 50.1429 N 5.0314 W. Seed 7, whole, not ashore.
- Later in the day, at seed 5, she takes the ground at 18.57 hours on both.

## 7. PLANTED. TRIED.

- Without `bring_up()`: 2 fail, `..._a_ship_woken_again_believes_herself_where_she_is` and `..._a_waking_draws_one_figure_...`.
- Without the second line: 1 fails, `..._a_ship_who_sleeps_at_her_noon_wakes_where_she_is`.
- Each line is held.

## RUN

On the stage, Linux, Python 3.13, `--slow`:
- `tests/test_crews.py`: **30 passed**.
- `tests/test_determinism.py`, `test_hulls.py`, `test_squadrons.py`, `test_replay.py`: **57 passed**.
- Truths 7-240, 7-320, 7-321, 7-360, 7-385, 7-400, 7-484, which put a ship to sleep and wake her: **7 passed**. Truth 7-159, run with them three at a time, failed on speed alone, 406 ticks a second.
- Sailed: four scenarios for a whole day on each build; `encounter` at six other seeds; the dispatches at ten seeds for three hours, and four of those for the whole day (seed 9 stopped by S1). No file of the game was changed but in a throwaway copy, put back.

## NOT CHECKED

Saves and replays, which are the other reader's. The other 45 scenarios. The rest of the truths and the slow tier. The eleventh of package 150's seeds, if it is not among mine. Windows. `encounter` with a player giving orders.
