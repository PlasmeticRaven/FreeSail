# Carried fault 404: a convoy whose commodore is done with the sea is let go

Package 134, 25 December. In gate 8b by the lead's ruling of 12:23 UTC: "They are let go when their commodore is done with the sea, and by 395's rule each then makes for the place she is bound to." One commit, above 395. The code is two short functions, one call, one line moved and one added, in `freesail/world/squadrons.py`. Section 5 is the view reader's should on 395; section 6 is a scene of package 75's tests that this commit changes.

## 1. The fault

A ship in company keeps a place marked from the ship that leads: so far from her, on such a bearing. When the leader was gone from the sea there was no such place, and the rule for it was to hold the course she had. Nobody took the lead, no member looked for her port, and no rule ever let her go. **The five merchantmen of a convoy stood on past the port their commodore had just gone in to, over whatever lay there, for as long as the game was played.**

It is the trunk's, and it is so for a ship asleep far off and for one awake with her people on deck.

A leader is done with the sea by any of three roads: she comes in to the port she was bound for; she is sunk; or, a ship of the trade, she crosses the edge of the waters that the game is keeping and is taken off. By the third, on the trunk, the ships astern of her were never taken off in their turn: the rule asks where their leader is bound, and there was none.

## 2. What is done now

Once a minute, when a set has its turn, the game asks first whether the ship that leads it is still on the sea. If she is not:

1. Every other member leaves the set in that minute, by the same road as a ship released by signal (`Squadron.leave`), and so by 395's rule lays her own way: her captain's intent, or the goal she was given.
2. The log of a player who is of the set, or has her in sight, says that she has parted company, as it does of a ship released.
3. The set itself is taken off the sea. Nobody leads it and nobody is of it.

Nobody is given the command. When a leader is detached by order the next ship in the line has it, and that is as it was.

An older save with a convoy already standing on after nobody is put right in its first minute.

## 3. The convoy of five, old beside new

The scene that found it: the brig-sloop Harpy, commodore, and five merchant brigs, all bound for the Start and all asleep far off, begun six miles from it. Three of the five have a captain's judgement of their own, and two have only the goal they were given.

| | On the trunk | Now |
|---|---|---|
| The Harpy comes in | within 3½ hours | the same |
| The five, at 3 hours 28 minutes | two to five tenths of a mile from the Start, in company, standing on | one to two tenths of a mile from it, let go |
| Ten minutes later | standing on | **all five are in** |
| At 4 hours 8 minutes | 2 to 5 miles beyond it | |
| At 6 hours 8 minutes | 9 to 17 miles beyond it, still "in company" | |

## 4. A member whose captain's station is held by a model or by the player

Tried with each, the leader done with the sea while she was in company.

| Who has her captain's station | On the trunk | Now |
|---|---|---|
| Her own captain by the rules, awake | keeps the book of the company, and stands on after nobody | strikes that book in the same minute, lays his passage, and sails it |
| **A model** | the same, and nothing is said to the model | **Nothing is done over the model's head.** She is of the set no more, and is told so at once in a line that wakes a sleeper: "We are of the company no more: the ship that led it is gone. The order to keep our station stands till our captain ends it." She holds the course she had until the model orders something else. When the station is given back to her own captain, he makes for the place she is bound to |
| The player's own ship, a member, with the player's hand on her | keeps a station on nobody | told "We are of the company no more: the ship that led it is gone", and stands on as she was last ordered: the order to keep station is struck, for there is nobody to keep it on |
| A model, and she is asleep far off | stands on after nobody | told the same, and lies to until the model orders her, by the rule for every held ship that has no way laid (395, section 3). Given back to her own captain while she sleeps, she sails for her port within two minutes |

This is the rule there was already for a ship released by signal or detached by order. One hole in it was found by trying the last line, and is mended here: **395's rule left her far captain in the belief that he was in company still.** Detached by an order he was judged again, for the order sees to that; let go by a rule he was not, and when the model gave her back she lay to for ever. His belief is struck now in the moment that she leaves the set (`_lay_her_own_way`).

One thing is left as it was: while a model lets the old order stand, the order goes on looking for the leader, and says every few minutes "Keeping station on ship-1: she is not in sight from the masthead."

A prize in company is under the same rule. Her captor gone from the sea, she is let go, or told, as the table has it. Before that, while the captor is in port and still on the sea, 221's rules let her go or tell her holder, and they are as they were.

## 5. The board of a ship with a goal alone

The view reader's should on 395 at 3a5f16c5 (VERDICT-25), ruled into this commit at 13:29 UTC.

A ship let go is laid a new voyage. One with a captain's judgement of her own takes the board that points nearer to it, for `brain._plan` begins every voyage so. One with only the goal she was given had the voyage laid and kept the board she was on, which was the board for her station. The reader let one go by signal with the Start to windward: after four hours she was 70.2 miles from it, where she had begun at 69.5, and her fellows had made five miles. She would have gone about by herself in some seven hours.

**The mend is the reader's:** `body.tack = 0.0` where the goal is laid (`_lay_her_own_way`). She goes about in the same minute.

The test is `test_fault_395_with_a_goal_alone_she_takes_the_board_that_points_nearer`: a place 28 degrees off the wind, and she on the other board. She is on the right one within the minute, and more than three miles nearer an hour on.

## 6. Three tests, and their scene

### Two of package 75

`tests/test_mends_75.py` has three tests that share one scene (`_french_held_hope`). The Hope, a British brig, is taken by a French frigate, the frigate is struck from the sea at once, and the Amethyst, a British frigate, comes up with the Hope. **That is this fault's own case: a ship in company whose leader is gone.** On the trunk the Hope kept station on nobody, standing north-east at six or seven knots, and so came within a quarter of a mile of the Amethyst, who lay six tenths of a mile to the north. Now she is let go and makes sail for Brest, southward and away from him. Where both slept he gained three hundredths of a mile on her in eleven minutes, and the two tests that wait for her to be retaken failed.

The scene is changed, and no assertion is. **The Amethyst lies to the south of her, in her way to Brest,** so that she runs on to him; the distance is the same. The test that she never fights her rescuer now has the ships in the same order as the test of the crewed cruiser, which is the only other change. In both she is retaken at 180 seconds, as she was on the trunk.

**What each test protected, it protects still.** Package 75's three mends were taken out in turn, on 3a5f16c5 with the old scene and on this commit with the new:

| Test | What it protects | Its mend taken out, the old scene | The new |
|---|---|---|---|
| `test_a_far_prize_retaken_by_a_cruiser_of_her_nation_never_fights_her_rescuer` | a change of hands makes every ship forget what she was | caught: the Hope and the Amethyst are paired to fight after the retaking | caught, by the same pairing |
| `test_a_crewed_cruiser_takes_a_far_prize_of_her_nation_back_by_coming_up` | a crewed cruiser may bring a far prize to | caught: she is never retaken | caught, the same |
| `test_a_crewed_cruiser_never_engages_an_enemy_held_prize_of_her_nation` | the near captain asks whether she may be fought, and not only whether she has struck | caught: he goes to engage her | caught, the same |

The last of the three never failed, but it stands on the same scene, and so it was tried with them.

For the first of them a scene was tried with the Amethyst half a mile to the south. It passed, and **it was thrown away, for it passed as well with the mend taken out:** she was retaken at 120 seconds, before he had made the private signal to her, and so he had nothing to forget.

### One of package 128, found by the push check

**The push check of the first hash named here (a36eaf47) was red, and rightly.** `tests/test_far_last_list.py` has the same scene in a test of its own, `test_a_cruiser_who_spoke_a_ship_or_gave_her_up_retakes_her_from_the_enemy`: a British brig taken by a French frigate who leaves the sea, and the Amethyst six tenths of a mile to the north. Both its cases failed. The file was not in the list of this commit's fast tests, which was drawn up by the names of the files and not by who takes a prize in them.

The cause is that of the two above. Both ships sleep. On the trunk she is retaken at 180 seconds. Now she runs for Brest at 7.1 knots with the Amethyst after her at 7.0, and he has not come up with her in three hours.

The scene is changed in the same way, and no assertion is: **the Amethyst lies half a mile to the south of her.** She is retaken at 180 seconds, as before. At six tenths of a mile to the south it is 1,020 seconds, for she puts about and runs north from him, and that was not used.

**What it protects, it protects still:** that a change of hands makes a cruiser forget he had spoken the ship, or given up her chase. The two were taken out in turn, on 854cb795 with the old scene and on this commit with the new:

| Taken out of the mend | The case | The old scene | The new |
|---|---|---|---|
| a ship spoken | spoken | caught: she is never retaken, and he goes on with his cruise | caught, the same |
| a chase given up | given up | caught, the same | caught, the same |

With either out, the other case passes, on both.

## 7. The tests of this commit

In `tests/test_company_left_asleep.py`:

| Test | Cases | On the code before |
|---|---|---|
| the convoy comes in after her commodore, and none sails past | 1 | fails |
| let go, they are under nobody and told why | 2: the leader seen to be done, and struck from the sea since | both fail |
| awake, she makes her own way, or her holder is told | 2: her own captain, a model | both fail |
| held and asleep she lies to, and sails on when she is her captain's again | 1 | fails, and fails on 395 with this commit's rule and not its mend |
| with a goal alone she takes the board that points nearer (section 5) | 1 | fails |

**Each part taken out in turn:** thirteen breakages, and each is caught by one or more of these. Nobody let go; only a leader seen to be done; only one struck from the sea already; a leader still at sea counted as gone; the first ship alone let go; the leader made to leave first, as when a set is dissolved; the set left on the sea; nothing said; no reason given; the ship struck from the set and nothing more; her far captain left in his belief; a held ship given a plan; the board left as it was.

## 8. What moves

The 49 shipped days, 36 hours each, were sailed on the tree under this commit (854cb795) and on this one, and set side by side: the player's log line by line, and the place, course and speed of the player's ship and of every ship in full detail.

- **48 are the same.**
- **One moves, the-channel-observed,** late on the second day. At 26 hours and 25 minutes the Nimble comes in to Falmouth, who led the Plymouth convoy. Before, her six merchantmen (the Prosperous, the Speedwell, the Hope, the Betsey, the Union and the Nancy) held the course they had, to the northward: past the port they were bound to and over Cornwall. At 36 hours they were fifty-five to seventy-two miles north of Falmouth, still "in company". Now the six are let go in that minute, within a mile of the port, and each goes in. What the player's day shows of it is little: the Anna Maria sights one sail more, and one of her sails stands a league nearer.

That comparison does not see a ship asleep far off. So the twelve days that have a set at their start were sailed again with every ship on the sea written down each hour, asleep or awake.

**A set is let go in six of the twelve,** each because the ship that led it had gone in or gone from the sea: the Plymouth convoy in `dispatches-falmouth` (seven ships, at 25 hours 25 minutes), `merchant-ship` (four, at 20 hours 51) and `the-channel-observed` (six, at 26 hours 25); the Falmouth convoy in `smack-falmouth` (five, at 35 hours 14); and the prize of the cruiser Rattler in `merchant-brig` (at 9 hours 12) and `merchant-cutter` (at 10 hours 7). In the other six nothing is let go.

**Three of the six were sailed on the tree under this as well,** and every ship that ends elsewhere is one that was let go, but two:

| Day | Before, at 36 hours | Now |
|---|---|---|
| dispatches-falmouth | the seven past Falmouth and over Cornwall, sixty and more miles north of the port, nobody commanding them | all seven gone in to Falmouth |
| the-channel-observed | the six the same, fifty-five to seventy-two miles north | all six gone in |
| merchant-brig | the Hirondelle still at sea, twenty-nine miles from her port | in port at Camaret |

The two: the Medusa in `the-channel-observed`, who had followed those ships to the northward, to make out a stranger, and is now by her cruising ground off the Deadman; and the Saint-Yves in `merchant-brig`, who lies in the same port some twenty yards from where she did.

*In `merchant-brig` this mends the prize and not her captor.* The Rattler is taken out of the sea at the region's edge on both trees, which is carried fault 483.

Nothing new is written in a save.

## 9. Seen beside it, the trunk's, and not mended here

- **A division whose own leader is gone does the same.** Ships detached under a leader of their own keep their station on her; with her gone, and the commodore still there, they hold the course they had. Tried on the trunk: four miles from the commodore in two hours, and opening. What they should do is not what this rule does, for they have a set to come back to.
- **A ship let go while a model holds her awake, put to far detail after it, and given back while she sleeps, lies to for ever.** Tried on the trunk with a ship detached by order. The captain that falls asleep is "in company" still, since nothing of a held captain's is struck, and the far body takes that from him (`fold_back`) with no set to be of. Woken, he goes on.
- **A set dissolved by order leaves each ship under the orders of the one before her.** The first ship is taken out of the set, the next has the command, and so down the line, so that each is left with the name of the last leader as hers (`Squadrons.remove`). They sail for their own ports all the same.

## 10. Checked

On the code of this commit, 25 December, before it was joined with the trunk:

- **The fast tests of what it touches:** sixteen files, 392 passed.
- **With their slow tests,** the files of the sets and the prize (`test_company_left_asleep`, `test_squadrons`, `test_company_moved`, `test_captive`, `test_prize_court`, `test_prize_home`): 204 passed.
- **The guards that read the whole tree:** 15 passed.
- **The trials for a seat that commands by itself,** each situation to its end (`tests/test_trials_144.py`, with the slow ones): in two pieces, by the lead's leave. Here 96 of the 98 passed and none failed, and the run was cut short at two hours. The two that had not ended, the long passage under the rules' captain and under the stand-in for a model (`long-passage-rules`, `long-passage-fake`), were sailed by themselves on the join with the trunk: below.
- **Lint:** clean.

On the join with the one hash of the prize (49498654), the same day:

- **With their slow tests,** the files of the sets, of the prize, of the anchor before the lead and of package 75 (the six above, `test_mends_75` and `test_anchor_first`): 284 passed.
- **The fast tests of eighteen files more:** 668 passed.
- **The guards that read the whole tree,** with every class of the game on its list (truth 7-999): 38 passed.
- **The two long passages** of the trials, the second piece of that file: both sailed to their end twice the same, 2 passed, 34 minutes. So the file's 98 have all passed: 96 before the join and 2 on it. It was not run whole again.
- **Lint:** clean.

On this commit, 26 December:

- **The one test that was red on the push check of a36eaf47** is the third of section 6. With that scene laid anew the push check of this commit (run 51918771223) is green, read by its three logs: 13,595 passed, 144 skipped and 1 expected failure, 13,740 in all, which is the 15,529 collected less 1,789 slow. The skips are 136 that want a browser and 8 an old commit that is not in the runner's clone. The machine of its shard 1 was lost before it gave any result ("The hosted runner lost communication with the server"), and that one job was run again.
- **The slow tests of what it touches,** ten files: 111 passed. Of nine files more that stand beside it (242 slow tests), the first 31 passed and the rest were not run here; they ride the stage's whole run.
- **The guards that read the whole tree:** 38 passed on a36eaf47, the same code.
- **The 49 shipped days:** section 8.
- **Lint:** clean.

**Not run here:** the known truths with their slow tests, two hours for one hash, which ride the whole run of the stage (the lead's rule 9, as amended on 26 December). They were run whole on 854cb795, the commit under this. **Not run:** Windows.
