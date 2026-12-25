# The prize that followed her captor ashore (carried fault 221)

*Package 134's builder, 22 December 2026. For the lead and the reader. The player's page is `docs/primer/27-the-prize.md`.*

## 1. What was wrong

In `data/scenarios/prize-home.yaml`, as shipped, the frigate Amazon takes the brig Deux Frères home to Falmouth in company, and the brig was cast away in every play. Three seeds on the trunk (1fb32c39):

| Seed | The prize strikes | The Amazon anchors |
|---|---|---|
| 7 | 18:54, under Trefusis Point | 17:52 |
| 11 | 19:24, west of Pendennis | 17:28 |
| 42 | 17:16, on the Black Rock | 17:45 |

**The cause, read in the code and seen in her own log:**
- **In company she has no plan.** Every two minutes her book gives `keep your station` (`freesail/orders/station.py`), which steers by the leader's bearing, distance and heading. It reads no land.
- **Her rules do see the land, and are overruled.** Three of them say "put her about": the offing, land ahead, and the captain's own danger ahead. Each was refused ("She is not close-hauled") or undone by the next station order. At seed 42 two were refused and two undone in the last twenty minutes, and the last came too late.
- **A leader at anchor still has stations about her,** which swing with her head. The prize sailed after hers.
- **No order freed her.** A ship that left her set was not told so. Her captain stayed `in company`, with the same book, and kept her station on her late leader.
- **Her account was four miles out.** Her books for a passage, for beating, for lying to and for shelter each take a bearing of the land every glass. The one for sailing in company did not.

**Its family is its own.** It is not carried fault 149, since no plan is laid at all. It is kin to 198: a course steered by something other than a plan, with nothing asking whether there is water there. The guards of fault 170 do not touch it. On their tree she did the same to the minute at all three seeds.

## 2. What she does now

1. **A ship let go from her set is told so** (`Squadron.leave`, `Captain.leave_company`). His book of `in company` is struck, and at his next judgement he lays a passage of his own from where she is.
2. **A prize is let go off her port** (`Squadron._own_way_in`): within two leagues of the outer road of the port she is sent to, by her own account. She is let go anywhere if her leader has come to an anchor or is within a port. *Prizes at full detail only:* no convoy, no squadron, no far ship.
3. **She joins the port's track where she is** (`Planner.joining_the_track`), at the farthest mark in that she can reach by a line clear of the land and the dangers by a mile. The whole track would have sent her ten miles back out to sea. *Only the port's own marks, and only for a ship let go from her set.*
4. **She goes no farther than the outer road** (`Planner.no_farther_than_the_road`), and anchors within half a mile of it. My first build sent her on for Carrick Road; at seed 7 her eight hands were five minutes bringing her to, and she drove upon the Black Rock in that time. She lies in port there for the prize court.
5. **In company she takes the bearings of the land** (`data/captains/prize-master.yaml`), as in those other books.

**The three figures are judgements:** two leagues, the distance at which the captains' books count the land to leeward near, and more than an hour's sail; a mile, the berth a captain gives a charted danger; half a mile, so that the anchor is down before the rock, which lies half a mile within the road.

## 3. What becomes of her

`prize-home` as shipped, no order given, sailed to midnight:

| Seed | She parts company | At anchor in the outer road | The Amazon anchors | At midnight |
|---|---|---|---|---|
| 7 | 16:31 | 17:20, in 15 m | 17:52 | both at anchor |
| 11 | 16:17 | 17:10, in 16 m | 17:28 | both at anchor |
| 42 | 16:26 | 17:14, in 15 m | 17:45 | both at anchor |

**Her eight hands do bring her to an anchor, at all three seeds.** *It did not hold beyond the nine seeds of this section: see section 9.*

**Six more seeds** (1 to 6), the same: let go between 16:07 and 16:42, at anchor in or by the outer road between 17:00 and 17:30, both ships at anchor and neither ever aground at midnight. At seed 3 she brought up farthest in, four cables beyond the road and to the westward of the rock, in 12 m.

## 4. What the player is told

- When she is let go: "Deux Frères parts company, to make her own way into Falmouth." With her leader gone into another port: "Deux Frères parts company, Amazon being gone in: she makes for Plymouth alone."
- If a ship of his company takes the ground: "The prize Deux Frères has taken the ground.", once. She is neither "a straggler" nor "regained her station" while she is on it.
- If she goes down: "The prize Deux Frères has gone down; her people are in the water and her boats." It was "A merchant brig has gone down".

**The key of her loss.** It was `action.enemy_sunk` for every ship. It is now:
- **`prize.lost`** for a prize of the player's ship. The key was there already, for a prize retaken, so the player's standing order `at a prize lost` answers it;
- **`squadron.lost`** for another ship of a set he sails in (`at a ship lost to the convoy`);
- `action.enemy_sunk` for every other ship, as before.

*What else reads the old key:* the court martial, where the judge advocate reads "the log of the action" (`court.LOG_KINDS_READ`: every line under `action.`, and three of the prize's). That is the log of the ship the court sits on, for her own loss. So a prize that founders is no longer read to it, and should not be: it is no part of the action in which that ship was lost, and a prize retaken, under the same `prize.lost`, never was read. The reading is tried by `tests/test_court.py::test_the_court_martial_sits_by_the_form_hears_the_accused_reads_the_log_and_gives_its_verdict`, which passes; no test reads a prize's loss to a court, then or now. Nothing else in the code names the key; `docs/agents/Harness.md` and the technical specification mention it in passing.

## 5. What else changes

**Who is let go from a set, and what she does now that she did not.** The telling reaches one kind of ship only: one at full detail whose captain is in the state `in company`. A far ship, and one in any other state, is as she was.

- **By order:** `squadron "...": detach <ship>`, `join` (another set), `dissolve`; and the signal to part company, or for the convoy to disperse. She lays her own passage by the intent she has. Before, she went on keeping her station on the ship she had left. No shipped scenario, course or situation gives any of these.
- **By herself:** a member beyond the flags' reach, one whose set is dissolved, a prize retaken or restored. The same.

**The tests in which a ship leaves a set** (every call recorded over `test_prizes`, `test_prize_court`, `test_prize_scenarios`, `test_squadrons`, `test_water`, `test_captive`, `test_company_moved`, `test_far_action`, `test_signals`, `test_relations` and `test_business`, slow ones too: 230 passed, none failed):

| Test | Who leaves, and why | Is her captain told? |
|---|---|---|
| `tests/test_captive.py::test_the_prisoners_are_landed_to_the_agent_at_brest_and_a_cartel_brings_the_captive_home` | **the player's own ship,** a prize of the French Medusa: let go off Brest by the new rule | **yes: she makes her own way into Brest under her French prize master.** The test's own claims hold |
| `test_prize_court`, three tests | the prize restored, or retaken | no: her captain was not in the state `in company` when she left |
| `test_prizes`, the prisoners' rising | the prize retaken | no, the same |
| `test_far_action`, `test_relations`, `test_squadrons` | far ships: gone, retaken, the set dissolved, parted | no: far ships |

**No other ship's plan changes.** `joining_the_track` and `no_farther_than_the_road` are asked only of a captain who has just been let go from his set.

**The 49 shipped scenarios,** six hours each beside the trunk, ship for ship: 47 are the same whole. In the other two the player's log is the same, and every ship's place; only the prize's own log is longer, by the bearings she now takes: `prize-home` (the Deux Frères, 1,118 lines to 1,187) and `captive` (the player's Amazon, a prize in it, 1,702 to 1,762). No pin moves.

**`captive.yaml` sailed on past the six hours, to thirty.** The player is a prisoner in the French frigate Didon, and the player's own Amazon follows her as her prize. On the trunk the Amazon goes ashore near Roscoff at 02:15 in the night. With this hash she did not, and was at sea at the end of the thirty hours. *That is not the rule's doing:* on both trees she loses sight of the Didon at 20:05, and nothing here lets her go for that. Her bearings changed her small doings, and she stood off to the north-west instead of in to the land. The danger is there still.

## 6. Not mended, for the lead

- **A consort who is no prize goes ashore the same way** (carried fault 235). The same passage with a brig-sloop of the Amazon's squadron in the prize's place, on the trunk, no order given: aground at 20:47, 19:23 and 20:48 at the three seeds, between two and three and a half hours after the Amazon anchored. This hash leaves her as she was, by the lead's word. `squadron "...": detach` now serves for her.
- **A prize with no port open to her** (her intent is to keep the captor's company) is let go when he goes in, and lies to where she is. That is carried fault 183: hove to, and nothing after.
- **A prize who loses sight of her captor** goes on by her last course until the land is within three miles (section 8).
- **A ship retaken by her own people keeps the prize's errand.** In that same run the Amazon's 264 prisoners rise at 09:05 the next morning and have her again, and Captain Bowen then sails on for Brest, the enemy's port, his intent still "carry the prize to Brest". Seen here only, since on the trunk she is on the rocks by then; this hash does not touch that code (`prizes.retake`).
- **She does not go in from the outer road.** Nothing sends her a pilot or hands.
- **At far detail** she keeps her station over the land as before, and never strikes (carried fault 198).

## 7. The tests (`tests/test_prize_home.py`)

| Test | On the trunk |
|---|---|
| **Truth 7-1105:** `prize-home` as shipped to 20:00 at seeds 7, 11, 42, 101, 31 and 9001: never aground, at anchor in the outer road, the player told once (slow) | aground at each and never at anchor: at four of them between 17:16 and 19:24; at 101 and 31 at 20:09 and 20:42, after the truth's own end (section 10) |
| **Truth 7-1106:** a ship detached lays a passage of her own | stays in company, no plan |
| What is said of a prize aground, and of her loss | "regained her station"; "A merchant brig", an enemy |
| Only a prize is let go, and only off her port or with her leader gone in | no such rule |
| The port's track is joined where she is, and ends in the road for a prize | no such rule |
| The order to anchor does not wait for the lead (section 9) | it waits behind it |
| A league from the road she is brought to an easy sail, by the wind or free | no such rule |
| An order to her, once let go, does not send her back to sea | (7fbb8f06: the whole track) |
| A prize let go who strikes is spoken of, and not before she is seen | (7fbb8f06: nothing said) |
| A consort who is no prize, aground, is lost to the set as before | lost to it |

## 8. The third condition: the land close (a hash of its own, after the rest)

**What the rule left open.** A prize was let go off her own port, or when her leader had gone in. Two cases met neither:
- **A captor bound for another port.** `prize-home` with the Amazon's intent changed to Plymouth, seed 7: the prize, for Falmouth, was three miles abreast of her as they stood in, and struck by the Mewstone at 23:17, eighteen minutes before the Amazon anchored.
- **A captor lost to sight.** `captive.yaml` on the trunk: the player's Amazon, a prize, lost the Didon at 20:05 and was ashore near Roscoff at 02:15.

**The condition.** A prize in company, at full detail and bound for a port, is let go when the nearest land is within the offing her own book gives it (`offing_nm` in `data/captains/prize-master.yaml`, three miles), by her own account. It is the figure at which that book already said "put her about", and was undone by the next station order. She is told of in the same words as before: "Deux Frères parts company, to make her own way into Falmouth." A prize with no port to make for is not let go for it.

| Case | 7fbb8f06 | With the condition |
|---|---|---|
| The Amazon for Plymouth, seed 7 | led ashore at 23:17 | let go at 22:50, and stands off |
| The same, seed 42 | not sailed | let go at 22:54, and stands off |
| The same, seed 11 | not sailed | let go at 23:06, the Amazon having anchored, and stands off |
| `captive.yaml`, thirty hours | not aground, by chance | let go at 21:40 for Brest, the land close; not aground |
| `prize-home` as shipped, seeds 7, 11 and 42 | at anchor in the outer road | at anchor in the outer road |

**What it does not give her is a clean passage home alone.** In the Plymouth runs she has a head wind for Falmouth. Some miles from the player she is put to sleep at far detail, where a ship cannot strike, and on her long boards she then goes over Cornwall: for some 210 minutes at seed 11 the next morning, 190 at seed 42, and from 15:40 to the end of the thirty hours at seed 7. That is carried fault 198, met by a prize. The condition keeps her from being led ashore beside the player, and no more.

**`prize-home` as shipped, nine seeds** (1 to 7, 11 and 42): the prize at an anchor of her own in or by the outer road before the Amazon anchors, never aground and never over the land. In eight of the nine the land is what lets her go, up to seventeen minutes sooner than the two leagues did. (1 to 6 sailed to midnight, the other three to 21:00.)

**The 49 shipped scenarios,** six hours each: the same whole with the condition and without, 49 of 49, log for log and place for place.

*The first build of it told the player another sentence, with the land for its reason.* Truth 7-1105 holds the words, so the sentence was put back; that truth is a slow test, and the push check does not run it.

## 9. The road again: under easy sail, and an anchor that waits for no cast (the lead's rulings of 22 December, 17:19 and 18:05 UTC)

The lead's reader sailed `prize-home` as shipped at fifteen seeds of its own. At two the prize still ran by the road and struck: at 101 on the Black Rock, and was lost; at 31 on the mud.

**Why.** She had the order to anchor in the right place, half a mile short of the road by her account. But a cast of the lead was in hand, or was itself waiting its turn while seven men braced eight yards. `Come to an anchor` puts off the braces and the sheets by itself, and it waited for the lead. That took five and a half minutes at 101 and seven at 31, at six to seven and a half knots. Once the hands were free the anchor was gone in under five minutes.

**What is new:**
1. **A league from the road, by her account, she is brought to an easy sail, once** (`Captain._ease_in`, `EASY_SAIL_NM`): royals and topgallants off her, and with the wind abeam or abaft it her courses and staysails too, so that she comes in under topsails and jib. *By the wind she keeps her courses.* Without them, in a trial at 101, she could not lie her course.
2. **The order to anchor puts off a cast in hand or waiting** (`Captain._put_off_the_lead`), and all hands are called to the anchor in the same second. **The lead goes on** until then, and after. *This is the captain's own order only.* His book can give the order to anchor by itself, at a sounding within 1.8 miles of the anchorage in water shoal enough ('the anchorage', `data/captains/prize-master.yaml`), and that road does not put off a cast.

Both are for a prize let go from her set, on her last leg to the road. No other ship is touched. *Tried and dropped:* keeping the hands from every small task in the last mile and a half. The stream set her past the road, her course not corrected for it.

**The reader's other points, in the same hash:**
- **An order to her does not send her back to sea.** That she was let go is remembered while she is bound for the same port, through a new intent, an order given over her captain's head, or `carry on` (`Captain._begin_again`).
- **Let go in stays,** her course is shaped again when she is about.
- **A prize let go who strikes is spoken of** until she is at an anchor (`Squadron._sent_in`), though her captor is then alone in his set. The line is kept until she can be seen, and not used up unseen.
- **A consort who is no prize,** aground, is spoken of and then read as before. Beyond the flags' reach she is lost to the set in the same minute, as on the trunk.

### Measured: `prize-home` as shipped, no order given, to midnight

Thirty-four seeds: the reader's fifteen, my nine and ten more. The trunk is a945f8c2.

| The prize ends | Trunk | This branch |
|---|---|---|
| At anchor | none | **34** |
| Aground | 32 | none |
| of those, lost | 4 (seeds 4, 8, 12, 42) | none |
| Still under way at midnight | 2 (77, 88) | none |

She anchors between 17:03 and 17:49, within half a mile of the road's mark (0.06 to 0.43), in 14 to 16 metres.

| The player's own Amazon | Trunk | This branch |
|---|---|---|
| At anchor | 29 | 30 |
| Aground after anchoring, some half a mile inside the road | 5 (3, 10, 17, 53, 9001) | 4 (3, 53, 1805, 9001) |

**The player's own Amazon** takes the ground at some seeds on both trees. She anchors within her swing of the Black Rock by a line of her captain's own book. That is carried fault 243, older than this, and is not mended here. The line lets go by the depth alone, wherever the anchorage lies: that is carried fault 359, and its mend is in this package's order of work.

**On this hash, four of the 34:**

| Seed | Anchor let go | Cable | From the Black Rock then | Struck | The rock's water by the chart |
|---|---|---|---|---|---|
| 9001 | 17:44, eight fathoms | 41 fathoms | 223 m | 18:00, no way on her | one fathom |
| 1805 | 17:21, eight fathoms | 39 | 243 m | 18:16, half a knot | one fathom |
| 53 | 17:19, seven fathoms | 34 | 278 m | 19:05, half a knot | half a fathom |
| 3 | 17:29, seven fathoms | 36 | 257 m | 19:10, half a knot | half a fathom |

- **Where:** at the entrance of Falmouth, by 50 08.6 N 5 02.2 W, about 0.6 mile inside the outer road and over a mile short of Carrick Road, where she was bound.
- **Why:** her captain's standing order 'the anchorage' says to come to an anchor at the first cast in water shoal enough, with Carrick Road under 1.8 miles off by account. That is reached abreast of the rock. She lets go some 250 metres from it with 70 metres of cable out and her own length beyond that. The ebb lays her towards it, the tide falls, and she takes the ground aft, upright and all but still. No sail and no way is on her.
- The order is a line of the King's ship's book for making her port (`data/captains/kings-ship.yaml`), the same word for word on the trunk. This package does not change it.

**Another shipped scenario is mended by it: `captive`.** There the player's Amazon is the prize, sailed by the Didon's prize master while the player is a prisoner in the Didon. On the trunk she keeps her station in the dark, stands on with the land reported ahead at eight cables, and strikes at 02:12, 12.2 hours in, at six knots. On this branch she does not take the ground in the day.

**`prize-home` for a day at its own seed:** on the trunk the prize, the Bom Jesus and the player's Amazon all take the ground, at 8.72, 16.67 and 23.88 hours. On this branch the Bom Jesus alone does, at the same minute.

**The 49 shipped scenarios,** six hours each, 27359ff9 beside the trunk it stood on (a945f8c2), ship for ship and hour by hour: 47 are the same whole. In the other two the player's log is the same, and every ship's place; only the prize's own log is longer, as in section 5's trial and by the same count: `prize-home` (the Deux Frères, 1,118 lines to 1,187) and `captive` (the player's Amazon, 1,702 to 1,762). What is new in this section moves no ship in those six hours.

**The push check, and one failure to say.** On 27359ff9 the second Linux shard failed on one test, `tests/test_picture_gl.py::test_the_picture_is_drawn_within_its_budget`: 1,825, 2,234 and 1,600 ms against its budget of 1,500. It times the painter, which this package does not touch, so I take it for the runner's pace. On c2181301, this package's code with the trunk of 23 December (edcc8e5c) merged in, every job of the check is green, that test among them; but that merge brought changes to the painter too (the ships in view), so the green alone does not prove it.

**The truths,** `tests/test_known_truths.py` whole with its slow tests on c2181301: 908 passed, 8 failed as they are marked to, 7 failed. The seven are all floors of pace, timed on a machine with other work on it: the passage of gate 5b, the merchant passage's start with the dozen ships, the day under systems, the gate's day with the region loaded, the frigate under the starter routines, the convoy of six at far detail, and the far rounds. They were not timed again on a quiet machine, and are left to the stage's run.

**On the trunk of 25 December** (0ff0e0e1, whose last code is be8fab3c, merged in at e04a1ae2 with no conflict). What it brought: the outside door, the settings, the harbour's page, the saving of a game, and the chart's step 0. This package's code reads none of the first four. It does read the chart, and `prize-home` ends beside the Black Rock, so it was measured again:

- **Lint and format** clean.
- **The tests of the files the code is in,** slow ones too (`test_prize_home`, `test_prizes`, `test_prize_scenarios`, `test_squadrons`, `test_water`): all 63 pass.
- **Truth 7-1105** is among them: `prize-home` as shipped to 20:00 at six seeds.
- **The four seeds at which the player's Amazon struck** (3, 53, 1805 and 9001), sailed again. The prize comes to an anchor of her own at all four, between 17:06 and 17:38, never aground. The Amazon still strikes at three of them, at 19:06, 18:02 and 18:01, in the same place and for the same reason. At seed 3 she lets go at 17:38, eight minutes later than before, and lies clear.
- **The push check** on e04a1ae2: all three Linux shards green, 4,657, 3,879 and 4,033 passed and none failed. One failed as it is marked to, and 142 were skipped.
- **Not run again on the merge:** the other truths, and the 49 days. A whole run in the cloud is still to come. It is asked for on 313's branch (`bb391418`), which stands on this hash.

## 10. Six seeds that were one, and a prize a model commands (the lead's reader, 25 December)

### The truth sailed one seed

**Truth 7-1105 names six seeds and sailed seed 7 six times.** Its test wrote the seed on the scenario (`sf.scenario.seed`), where nothing reads it. The world is made with the seed it is given in the call, or with the scenario file's own (`make_scenario_world`). So what section 9 and the list just above say of "six seeds" was true of one.

- **Mended:** each case gives its seed in the call, and first asserts that the world has it.
- **The six as they truly are:** all six pass, sailed on be8aa737 with nothing changed but the test. The prize comes to an anchor of her own in the outer road at every one, and is never aground.
- **What section 7 said of the trunk was more than was so:** "cast away at each". By the script of section 9 the prize does take the ground at each of the six on the trunk, and is lost at one, seed 42. Section 7 now gives the times.
- **The thirty-four seeds of section 9 were truly thirty-four.** They were not sailed by this test but by a script, which set the seed where it is read (`sf.seed`, then `make_scenario_world(sf)`). Its results show it: no two of the thirty-four have the same two times of anchoring.
- **No other test has the fault.** Every test file was searched, on the trunk of 25 December and on each branch of this package, for a seed set in the dead place, and for a test that takes a seed and does not use it. One dead line was found and no false claim: `tests/test_far_action.py:31` writes `w.seed_used`, which nothing reads, in a helper whose callers never give a seed.

### A prize whose captain's station is held

**What was wrong.** With a model at her captain's station the rule still let her go. It struck her book and her station, and laid no passage, since the command was not her own captain's to use. The model was told nothing. The player was told that she made her own way in, and she did not.

**The ruling:** she is not let go by rule. She keeps her book and her station, as on the trunk; what her captor's leaving means is for whoever holds the station to judge, and he is told.

**What is done** (`Captain.held`, `Squadron._own_way_in`, `Squadron._tell_whoever_holds_her`):

- **Held** means a model with the deck, or the player's own hand on her, her captain standing aside. A model whose door has gone silent does not hold her: her captain's judgements stand in then, and the rule is his.
- **Two things are told aboard her, each once,** in her own log:
  - off her port, or the land close: "We are off Falmouth, where we are bound: by our reckoning its outer road is five miles and a half off. If we keep our station we go where Amazon goes. What we do now is our captain's to order." Bound for another port: "The land is close: by our reckoning a mile off, and we are bound for Plymouth. ..."
  - her captor gone in: "Amazon is gone in to Falmouth, and we are bound for Falmouth. What we do now is our captain's to order.", or "Amazon has come to an anchor, ...".
- **The line is urgent, and of a kind that wakes a sleeper.** A model that is standing by is called by an urgent line and by no lesser one. Told in a quieter way it would have read of it at its next bell, some of them after she had struck.
- **The player hears nothing of a way of her own,** since she has none. She stays a member of the player's set, and what is said of her there is as on the trunk.
- **Parted by an order** (`squadron "...": detach`, the signal to part company, the set dissolved) while her station is held: the same fault by another door, and mine, for on the trunk her book was not struck. Nothing of hers is struck now. She is told "We are of the company no more: detached by order. The order to keep our station stands till our captain ends it." This holds for any ship of a set, and not a prize only.
- **The station given up,** her own captain judges again: in company, he is let go by the rule at the next minute; parted meanwhile, he lays her passage.

**She may still be led ashore.** The rule does not save a prize that a model commands and leaves on her station. Sailed so: `prize-home` as shipped, seed 7, a made-up model seated aboard her which only stood by. It was told that the land was close at 16:16, and that the Amazon was gone in at 17:23. She kept her station and struck at 18:24, at eight knots, two hours and eight minutes after the first of the two. On the trunk, with her own captain, she strikes at 18:54. This is the model's own conn, or the player's, which is the game.

**The player as her master.** The player cannot take command of a ship that is in a squadron: the game refuses it (`world/command.py`, "her command is the squadron's"). So the case met in play is an order the player gives aboard her, at which her captain stands aside. That is what the test tries.

| Test | On be8aa737 |
|---|---|
| A prize a model commands is told once and not let go: off her port, the land close, her captor in (three cases, a made-up model seated) | book and station struck, the model told nothing, the player told of a way of her own |
| The player's hand on her is told the same; her command given back, she is let go | nothing told |
| Parted by an order while a model commands her, he is told; the station given up, her captain lays her passage in | her book struck, nothing told |

**Each part was broken in turn, and a test failed for it:** the rule let go a held prize; told every minute; told quietly, so that no stand-by is ended; parted by an order and struck; the player's hand counted for no hold; and her captain, his station given back, left in company with nobody.

**The player's page** (`docs/primer/27-the-prize.md`) says it in three sentences.

**What moves elsewhere:** nothing. The new code is reached only by a ship of a set whose captain's station is held. No shipped scenario seats a model by itself.

### Checked

- **The tests of the files the code is in, with their slow tests,** on be842a78: `test_prize_home`, `test_prizes`, `test_prize_scenarios`, `test_squadrons`, `test_water` and `test_knowledge`. All 116 pass, truth 7-1105 at its six seeds among them.
- **Lint and format** clean.
- **The push check** on be842a78 was still waiting for a machine when this was written.
- **Not run:** the other truths, the 49 days, and the thirty-four seeds again. No prize's station is held in any of them, and what a prize does whose own captain judges is not changed by this section. The whole run is the stage's.
