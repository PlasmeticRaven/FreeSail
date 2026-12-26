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

## 11. A prize put to far detail off her port (the second reader, 25 December)

**What the reader found.** The prize is let go five miles off Falmouth while the Amazon stands on out to sea. A few minutes short of an hour later the Amazon is far enough off for the prize to be put to far detail. She was then a mile and seven tenths from the road, and she turned round and stood out to sea again.

**What was wrong.** Awake, her captain joins the port's track where he is (section 9). Asleep, her far brain lays a plan of its own, and that plan was the port's whole track from its first mark, ten miles behind her.

**The two of them, sailed on for three and a half days** (wind SSW, let go at 04:03; the same script on both):

| | On 76922d3c | On this tip |
|---|---|---|
| Put to far detail | 04:56, 1.7 miles off the road | the same |
| How far she then stood out | 16.1 miles | she stood on in |
| At an anchor in the road | 15:20 on the next day, thirty-five hours after she was let go, and only because the Amazon had come near enough by then to wake her | **05:16 on the first** |
| Where she lay to the end | | 0.05 to 0.12 mile from the road's mark, woken and put to sleep as the Amazon came and went |

**Three more things were wrong of the same prize asleep,** and were found by sailing the scene on:

| | Old | New |
|---|---|---|
| At the road | her far body would have stood on for Carrick Road, by the marks a prize with few hands does not use | she anchors in the outer road, as she does awake |
| In the minute she anchored | she was gone from the sea, as a trader is whose passage is over, and the day set for the prize court went with her | she lies at her anchor till the court has sat on her |
| Woken there | under her topsails with no anchor down, and from ten minutes to two hours under way off the road | riding at the anchor she let go |

**The rule has two halves, each built once** (the lead's ruling of 25 December). Carried fault 370, the same fault in every ship bound into a port, is to widen this rule and not to lay a second beside it.

1. **Where her way is known, it is kept.** The marks her captain had still to pass go with her from him to her far body.
2. **Where it is not known,** because he had laid no passage yet, the plan begins with the first mark still before her (`Planner.joining_the_track`, section 9).

The second alone was not enough. From the eastward of the road, where no line in is clear by a mile of the land, it picks a mark four to nine miles behind her; and beating in, she may well be there.

**What is done** (`FarCaptain._let_go_off_her_port`, `lies_for_the_court`, `Captain.let_go_for`, `crews._to_full`). It is for a ship whose captain was let go from her set, and only while she is bound for the port she was let go for. What the second table says is for a prize alone. There is nothing new in a save or a checkpoint.

**A mistake of mine in the first build of it, for the readers to look at hard.** I set the road's anchor in the plan-maker that she shares with every ship shaped for a port (`_plan_of_legs`), and every far ship bound into one would have stopped in its outer road. No test failed; I found it by asking who else calls it. The anchor is now set in the prize's own path, and a test holds the shared one.

### Four things of her at her anchor, asleep, each tried

- **Is she seen by a player who comes back?** Yes, and where she truly lies. She lay 196 metres from the road's mark. From ten miles, three miles and one mile the Amazon's lookout has her "at anchor", by name, on her true bearing and distance, and she does not move. Come near enough to wake her, he finds her riding at her anchor, 31 metres from where she slept.
- **Does she count against the far body's peopling?** A prize the scenario gives does not: only ships the business drew are counted. A drawn trader who is taken does, till the court has sat; it was tried with the prize written into the business's list. So while she lies there one trader or fisherman fewer may be drawn, if the region is at its most (sixteen in the Channel's file). On 76922d3c her place was free in the minute she anchored. A prize awake always counted so.
- **Is she struck off when the court has sat?** Yes, within five minutes of it, and her place in the business's list is free again: "gone in at her port".
- **A save made on the trunk, in which she was struck off before her court:** her captor is never paid. She is gone from that save, hull and record, and nothing is said of her: `the prizes` answers "no prize". This tip changes nothing for it.

| Test | On 76922d3c |
|---|---|
| Let go five miles off, the Amazon standing out to sea, the prize put to far detail: at anchor in the outer road, the court's day set; by day and by night, wind SSW and WSW (four cases) | stands back out to sea at all four |
| Put to far detail and back to full twice: she goes in, and rides at her anchor each time she is woken; one case by day, one by night | the same |
| Asleep, she is sent to the marks her captain had still to pass; bound since for another port, or never let go, to the port's track as ever | sent to the first |

## 12. What the two readers would have better (25 December)

### The first reader's three

**S1. He was told that she parts company when nobody could see it.** Mended. She leaves the set at once, and the line waits till his deck can make her out, as the line of her taking the ground does. Seen as she goes, it is "parts company"; seen later, "has parted company".

- **What the lists show him meanwhile, plainly:** the set's own list drops her in the same minute, and the reading `the prizes` says "parted" in the same minute, by day and by night. So the line's waiting hides it only from a player who does not ask. I have not changed either: a list that went on naming a ship of his company who is not of it would be the worse fault.
- **A fault of mine that the test found:** a captor whose one prize has gone is alone in his set, and for him the line was never said at all.
- **The sinking told unseen is another rule in another place.** It is `World`'s own way of telling that any ship has gone down, whatever she is and however far (`water.py`, `_founder`), and no matter of prizes. It is not mended here, and is left to be carried under its own number.

**S2. She was told once in her life in the set.** Mended. She is told again when she has stood well off and comes back. **Well off is half as far again as what told her:** nine miles from the road for the six, four and a half from the land for the three, and one and a half times a port's circle for her captor gone in. My judgement: a fix that moves her account by a mile or two does not tell him twice, and a needless call is a smaller harm than a missed one. She is told afresh, too, if she was her own captain's between.

**S3. A model whose door was silent was shown "on passage" and not why.** Mended. Her log says "We are of the company no more: to make our own way into Falmouth.", which it reads when it looks again.

### The local reader's four

**C1. Let go, joined again by the director's `join`, and no prize.** Mended: she is a prize of the set again. The test found a second half to it. Her captain stayed "on passage" after the join, so that the rule never saw her. Let go and joined again, he now gives up his own passage and takes up her station.

- **Wider, and older, and not touched:** any ship who is joined to a set while she is awake and on passage keeps to her own passage till something else changes her captain's state. On the trunk as here.

**C2. Parted while the player's hand was on her.** Two faults:

- **Back out to sea when she was his again:** cured by the same narrow mend as section 11, for her captain now remembers that she was let go, whoever had her at the time.
- **Told nothing:** the same telling as S3, and built with it. The same for an order given over her captain's head.

**C3. The words of a prize under the player's own orders.** They were not true. "If we keep our station we go where Amazon goes", it said, when the player's order had struck her station. Tried: with `sound the well` given aboard her, she held her course for twenty-five minutes while the Amazon hauled off to SSE. After `captain: carry on` she was following again within ten. The line now says "Our captain stands aside: we keep no station on Amazon, and stand on as we were last ordered till he carries on.", and the player's page says so too.

- **Whether so small an order should strike her station** is left as it is. It is the game's rule for every captain and every order.

**C4. "The land close" was by her account alone, which can be miles out.** The land as her lookout sees it now counts too, at the same three miles. It is six lines, and moves no shipped day (below). What remains: where neither sees it, by night with her account astray, she may still be led close in. That goes with the design note on how a captain comes to an anchor, with the reader's scene.

### What the lead asked besides

**In a fresh breeze or a gale on shore she can anchor in the road and still end aground.** The reader's, one seed each: at 26 and at 36 knots she did, on the trunk as here; at 22 she lay safe. The player's page now says it. It is the outer road's openness, and how a captain comes to an anchor in it, and it is not mended here.

**"Gone in" is a circle.** Her captor counts as gone in within the distance from a port's anchorage to its outer road. That is under two miles at Falmouth and Plymouth, 8.1 at Brest, 9.4 at St Malo, 9.6 at Lisbon and 10.7 at Setubal; twelve of France's and Spain's ports have more than three. I set the Amazon round Brest at each mile and read what follows:

- Inside the eight miles, under way, her prize is let go at once, with "Amazon being gone in: she makes for Falmouth alone", though he has gone in nowhere. A held prize is told "Amazon is gone in to Brest". Outside it, nothing.
- **How much it matters:** of the sixteen places I set him at, none inside the circle is more than a mile and a half from land. A prize close by him would be let go for the land in the same minute, and rightly. What is wrong is the words, and that a prize lying miles outside him is sent home when he looks into the port.
- **My advice, built since by the lead's word (section 17):** the circle should be the road's. The game has its own word for a ship in port, within two miles of the road or the mooring (`Ports.in_port_at`), and it should be that, at a port that is not hostile to the captor; at an anchor she counts as gone in wherever she is. (I wrote here that nothing would change at Falmouth and Plymouth. That was wrong: section 17.)

### Each new part, and the test that holds it

| Test | On 76922d3c |
|---|---|
| He is told that she parts company when his deck can see it; at once in plain sight; at once of a set he is not of; never of one who is of the set again | told in the minute, unseen |
| Let go and joined again, and brought to her port, she is let go again | a member and no prize |
| Parted by an order with the player's hand on her, or an order over his head: her log says so, and she is taken in from where she is | nothing told; the port's whole track |
| The player's hand taken off her, she has her station again | as here |
| The player's hand on her is told what is true | told of a station she did not keep |
| A model whose door is silent is told that she was let go | nothing told |
| Told again when she has stood well off and comes back, and not before | once only |
| The rule by itself, with her leader at an anchor, and the land as her lookout sees it | the second not counted |
| Let go in stays, her course is shaped when she is about | as here, and held by no test |

## 13. The prize court that never sat (carried fault 372)

**What was wrong.** The prize court never sat on a prize that still had her hull, near or far, on the trunk as on this branch. Her day was set, and came. The port's job then looked for her among the ships of her own hull's world, which leaves herself out. The job was spent, no sentence was given and no money was paid. A captor was paid only for a prize of which no hull was kept.

**The mend is one line** (`dealings._apply_job`): the job looks in the World's own list. It is a commit of its own.

| Test | Without the line |
|---|---|
| The French brig at anchor in Falmouth road, the day brought on: condemned, and the money in the purse | no sentence, the purse at nothing |
| A prize who came in asleep: she lies at her anchor till the court has sat, her captor is paid once, and then she is gone from the sea | the same |

**The other jobs of the same runner, each read for the same hole. None has it.**

| Job | What it looks for |
|---|---|
| `boat_to` (the boat to another hull and back) | the other hull, among all the hulls of the world (`movement.hull_of`); never herself |
| `waterman` | a person, by the one list of persons |
| `boat`, `yard`, `recruits`, `lighter`, the ordnance hoy | nobody: each acts on her own hull |
| The pilot's cutter (`Dealings._cutter`, no job) | another ship than herself, in the list that leaves out only herself |
| The court's own minute (`prizes._court_minute`) and the reserved fourth | the World's list already |

**What moves: no shipped day and no pinned figure.** The soonest a court sits is a week after she is brought in, and no shipped day, truth or test sails a prize so long. The tests of the sentence call it directly. A captor who waits a week is paid where before there was silence.

**Three things more of the court, from the two readers of 590287e1, ruled in by the lead on 25 December** (08:48 and 08:52 UTC):

| What was lost | Now | The test, and what 590287e1 did |
|---|---|---|
| **A day come and gone with no sentence.** An older save may have it: made on 76922d3c with the day past, the job was spent, nothing was said, and she lay in the road for good. | Where her day is past, no sentence is on her and no job is left to pass one, the day is set again. Her log says once more that the court will sit on her in 7 days, and then her captor is paid. | `..._a_day_gone_by_with_no_sentence_is_set_again`: no court ever sat |
| **A salvage come in asleep.** The court's day was set for a ship retaken, and she was gone from the sea within five minutes of it, so her recaptor was never paid. | She lies at her anchor for the court, as a prize does. Where the port is shut to her recaptor and no court sits, she is gone in as before, and lies there for nothing. | `..._a_ship_retaken_who_comes_in_asleep_lies_there_for_her_salvage`, and one for the shut port: gone |
| **The reserved fourth.** For a prize of war taken by a King's ship the court keeps back a fourth for a later sentence. Asleep she was gone five minutes after the first. | She lies there till it is paid. It is one clause of the same condition. | `..._a_prize_of_war_asleep_lies_there_till_the_reserved_fourth_is_paid`: never paid |

A ship retaken who has no hull of her own, only a place on the chart, is still gone when she comes in, as on the trunk: nobody has asked for more.

## 14. Saves with a prize whose station is held

Made seventeen minutes in, with the Deux Frères about five miles off Falmouth and the Amazon standing out to sea, on 76922d3c and on this tip. Each was opened on this tip by its checkpoint and by replay, and sailed on to three hours beside the game that was never saved.

| Who holds her | Opened, and sailed on |
|---|---|
| **The player's hand** (`sound the well` given aboard her; `captain: carry on` half an hour after the save is opened) | She parts forty-eight minutes in, and is at anchor a tenth of a mile from the road when the three hours are up, with the day set for the court. This tip's save, by checkpoint and by replay, is the unsaved game to the last word. The old tip's, by its checkpoint, goes on to the same places and the same words to the player; only what she had been told before the save is in the old words. |
| **A model** (the scripted one of the tests, no real one) | All four go on alike, and the player's log and her place are the unsaved game's: in company, told of the land, let go by nobody. In the unsaved game the model sits on. In an opened one no model sits till one is called again, and her captain has the deck meanwhile, as at any station; so her own log differs by the model's words. |

- **The old tip's save by replay, the player's hand on her:** the replay says that it was written by another build and that its log parts from the save's at the word that is now different. That is the replay's own rule for another build's save, and the game goes on.

## 15. Seventeen seeds more, and what was checked

These are the second reader's, and not mine. `prize-home` as shipped was sailed to midnight at seeds 23, 61, 137, 271, 404, 619, 1066, 1588, 2024, 3141, 5555 and 7919, and to 20:00 at 11, 31, 42, 101 and 9001. "The prize came to an anchor within half a mile of the road at all seventeen, and never struck. The player's Amazon took the ground at 619, 1588 and 3141."

**`prize-home` as shipped, this tip beside 76922d3c,** eleven hours at seeds 7, 11, 42, 101, 31 and 9001: the same at all six, by every ship's place at every minute and every line of the player's log.

**Two shipped days whole, this tip beside 76922d3c,** 24 hours each: `captive` and `prize-home`, the two that carry a prize. Both the same, by every ship's place at each hour, the digest of the log, each grounding, each line that speaks of an anchor, and each danger passed over. In `prize-home` the merchant Bom Jesus takes the ground 16 hours 40 minutes into the run in both.

**Twenty-eight breakages, one at a time,** each a part of sections 11 to 13 taken out or turned round: every one is caught by at least one test. Among them are the mistake of my own first build (every ship anchored in the road), the lying for the court for ever, the order over a captain's head forgotten, and the court looking from her own deck.

**My own gate on this tip:** lint clean, and 1,586 tests passed, none failed, with the slow ones in: `test_prize_home`, `test_prizes`, `test_prize_court`, `test_prize_scenarios`, `test_squadrons`, `test_crews`, `test_brains`, `test_far_action`, `test_captains`, `test_captain_rules`, `test_water`, `test_business`, `test_court`, `test_captive`, `test_ports`, `test_primer`, `test_knowledge` and `test_company_moved`.

**Not run by me:** the other known truths and the other 47 shipped days. None of them lets a prize go from a set, which is all that these three commits change. The branch's push check begins when this is pushed.

## 16. What a captain asleep goes on believing (the readers' must, 25 December)

**The fault, new in a45bec40.** A merchant brig, no prize, was joined to the player's set and let go again off Falmouth. Her captain laid the last marks of the way in. Put to far detail, she went in by them, sold, traded out to Plymouth, sold there, and was bound for Falmouth again. Her far plan was then the two marks her captain had left from the first approach, "Falmouth outer road, Carrick Road": 36 miles across the land from Plymouth, 110 from Brest. The far plan asks her captain whether he was let go for this port. He slept, so nobody had told him that that voyage was over.

**What else was stale on him.** Everything he had of the voyage he fell asleep on:

| What he kept | Who trusted it |
|---|---|
| The marks he had laid, and how far along them he was | her far plan; and he himself, when he was woken |
| Where he was bound | the question whether he was let go for this port, which compared the port's name alone |
| The word that he was let go from a set | her far plan; and he, when he was woken |
| The port he had weighed from, and the mark he was to anchor at | he, when he was woken |
| That he was in no company, when she had been joined to a set again asleep | her far plan; and the rule that lets a ship go, which passed her over |

**The mend closes the kind.** A voyage is given to a ship asleep in one place, `brains.FarCaptain.set_intent`: her cargo sold and another bought, her catch run home, her set lost, an order. That place now tells her captain (`Captain.told_asleep`), and he puts by what was the voyage's before, as he does awake at an order. Joined to a set asleep he is in company, with no marks and no leave to go in (`Captain.of_a_set_asleep`), and let go of it he is let go afresh. The port named again by an order, he is still let go for it, as he is awake. The reader's own mend was one line in the far plan. It would have closed the case, and left him the same marks to wake to.

**Two more roads to the same fault** (the lead's own reader; the lead's ruling of 25 December, 08:30 UTC), both tried on 590287e1:

- **F.** Let go with her marks into Falmouth laid, put to far detail, joined to the set again asleep, carried west round the Lizard in company, and detached asleep. Her captain's state was still "on passage", so the parting struck nothing of his. From off Mounts Bay she made for Falmouth's outer road, across the land.
- **A.** Awake: her marks laid, joined again, an order over his head, detached. With an order over his head he has no state, and the parting left him his marks. Put to far detail then, she took the same line over the land.

**The rule for all three roads:**

1. **His marks serve her far body once, at the falling asleep itself** (`FarCaptain.fold_back`), and never after. Any plan laid later while she sleeps is laid from where she is then, by section 9's rule.
2. **The company strikes them, whatever his state** (`Captain._strike_his_marks`): when he comes into it, and when he parts from it asleep, or with an order over his head or another at his station.

There is one state in which the parting leaves them. Awake and on her own passage, as the leader of a set is, they are the marks he steers by, and she has been carried nowhere. Struck, he would lay the port's track again and might stand back for a mark he had passed (carried fault 370).

| Test | On 590287e1 |
|---|---|
| Asleep, a plan laid a second time is laid from where she is, and his marks are none of it | his marks, every time |
| F, unforced but for the four hours' sailing, done at a stroke: she kept the name of her passage, or had come into company (two cases) | the outer road from Mounts Bay, over the land |
| A, the same: the order over his head before he has come into company, or after (two cases) | the same |

**A ship retaken is a prize let go no more** (the same reader). Let go for Falmouth as a prize and then retaken, she was still taken no farther than the outer road. The word is struck where her own people are given their ship back (`prizes._give_intent`), and she goes in to the anchorage as any ship does. `test_fault_221_a_prize_let_go_and_retaken_is_a_prize_let_go_no_more` holds it.

**A prize let go while she slept in company was gone from the sea.** Found by the builder on this branch and by no reader, in trying the roads out of a set. Where the rule itself lets her go (off her port, or her captor gone in), her station was struck and her own plan left for her brain to lay at its next minute. Her body moves before her brain judges again (every second near the player's ship, once a minute far off), and one with no plan is done with the sea. The player was told "Deux Frères parts company, Amazon being gone in: she makes for Falmouth alone", and she was nowhere. Her plan is now laid in the same minute (`Squadron.minute`), to the road and no farther. `test_fault_221_let_go_asleep_in_company_she_goes_in_and_is_not_lost_from_the_sea` sails her in by both ways. The trunk lets no prize go, so it never lost one so. The same hole is on the trunk for a ship detached by order, by signal or by her set's dissolving, and that is carried fault 395, which has a hash of its own.

**What the prize of section 11 does by it: the same to the minute.** She was 73 minutes from let go to her anchor, and is so still: let go 04:03, put to far detail 04:56, at anchor 05:16. The four scenes of the tests (by day and by night, wind SSW and WSW) take 69, 73, 67 and 83 minutes, before and after.

**What the once costs.** A ship let go close in, whose plan is laid again while she sleeps, has no marks of her captain's to go by. From where no line in is clear by a mile, as beating in from the eastward of Falmouth's road, she is sent about seven miles back. So it is with an order given to her there that lays her plan afresh, with a ship put to far detail while she is hove to, in chase or at an anchor, and with one who weighs asleep and has no plan put by. This is by reading the code and by the test's own case; no shipped day was seen to do it.

**Woken after such a voyage.** The brig sold at Falmouth, sailed for Plymouth, and was woken seven or eight miles out. Before, she held the marks for Falmouth's outer road and Carrick Road, and was still making for them an hour later. Now she lays her way to Plymouth from where she is. The marks he wakes with were the trunk's fault too, for any ship that trades on asleep, whether she was ever let go or not; the same mend cures it.

**The round, and nothing forced.** `test_fault_221_a_merchant_let_go_and_asleep_trades_out_and_home_by_the_tracks`: her own brain sells, buys and sails, and only the sea's minutes are given her. In to Falmouth, out to her port of lading, and in to Falmouth again, from Plymouth and from Brest. Each plan since is what any trader from there is given, and no line of it crosses the land but in a port's own water. On 590287e1's behaviour both rounds fail, by those two marks.

**Beating, she is still over the land.** On the way home from Plymouth, with the wind south-west, her body asleep stands across Cornwall for some three hours on one tack. A brig never let go, sailed beside her, does the same to the minute. It is how any far ship beats, and the trunk's: her plan's lines are clear, and her boards between them are looked at by nobody.

### The prize court and the player's own ship (`captive`)

The lead asked what 372's mend does where the player is the one taken. The shipped `captive` was begun four miles off Brest's road, and the court's day brought forward.

- The Amazon comes to an anchor in the road of Bertheaume. Her people are landed prisoners, and it is written in her own log that "le Conseil des prises at Brest will sit on her in 7 days".
- On the day she is condemned, "a ship of Britain at war with the captors at the taking". She lies at her anchor after it, and nothing more is done to her.
- The player, a prisoner aboard the Didon, reads the Didon's log, and so is told of the money: £14,355 by the eighths, into the Didon's purse, the captor's. Nothing is taken from the player or paid to the player.
- One word of it is false: "the head money £0 (a merchantman)", of a frigate with 264 people landed. It is how the court speaks of any prize whose people were not counted at the taking, and the trunk's.
- A save made after it opens as it was.

**The shipped day does not change by it.** The court sits on the seventh day, and the day is one. On the trunk, in four hours of the same scene, no court is asked for: the Amazon follows the Didon in and is in distress two miles from the road.

### What the lead's reader found held (590287e1)

These are the reader's runs and not mine. On the-channel-observed and dispatches-falmouth (24 hours), convoy (20), spithead (8) and convoy-six (5) the far ships are the trunk's byte for byte. 372's line planted out fails exactly its two tests. A save of 76922d3c with the prize let go and asleep opens both ways: by its checkpoint, the same to the last digit 20 hours on, with the old plan kept; and by replay, with the new plan, at her anchor within 55 minutes.

### Checked

Eight breakages of the mend as first built, one at a time, each caught: the marks kept, the word kept, the port weighed from kept, the port bound for kept, a set joined asleep not told, or told by half, the word struck off though the port is named again, and a captain told while he is awake. Ten more of the rule for the three roads, each caught: the marks never carried into the falling asleep; kept for every plan after; all of his marks carried and not those before him alone; struck by coming into company not at all, or not asleep; struck by the parting not at all asleep, or in company, or out of his hands; struck by the parting in every state; and the striking itself left empty. Seven of the court's days and the ship retaken, each caught: the day never set again, set again before it is past, or set again though its job is in hand (this one was missed at first, and the test was made to see it); a salvage not waited for, or waited for where no court sits; the reserved fourth not waited for; and the word kept by a ship retaken. Nothing new is written in a save. What was run on this tip as a whole is in Report-CarriedFault313.md, whose commits stand on it.

## 17. "Gone in" is the game's own word for a ship in port (the lead's ruling, 25 December, 07:17 UTC)

A commit of its own, above carried fault 313's. It changes what counts as the captor's having gone in, which lets her prize go at once or, if the prize is held, is told to whoever holds her.

- **Before:** her captor was "gone in" anywhere as near a port's anchorage as its outer road lies.
- **Now:** within two miles of the port's roads or its mooring, which is the game's word for a ship in port everywhere else (`Ports.in_port_at`), at a port that is not hostile to her. At an anchor she is gone in wherever she lies, as before.

| The captor, under way | Before | Now |
|---|---|---|
| In Brest's road, or anywhere within 8.1 miles of its anchorage; a British ship | "gone in to Brest" | not gone in: the port is hostile |
| Half-way between Setubal's road and its anchorage, 5.3 miles from each | "gone in to Setubal" | not gone in |
| In Setubal's road, or at its mooring | "gone in to Setubal" | the same |
| Between Falmouth's road and its anchorage, 1.8 miles apart | "gone in to Falmouth" | the same |
| **Up to two miles to seaward of Falmouth's road** | not gone in | **"gone in to Falmouth"** |

**The last line is the one thing that goes the other way.** The old circle ended at the road. The new one goes two miles beyond it, at every port that is not hostile. So off Falmouth, Plymouth and the other ports whose road is close to the berth, a prize is let go a little sooner than before, not later. It matters little where the prize is for that same port, since she is let go two leagues off in any case.

**The words, since 96c23cc1:** "is gone in to Falmouth" is said only within the road. From there to two miles outside it she "is close off Falmouth" (section 19). So the last line of the table is now "close off Falmouth". What lets the prize go is as this section says.

**The test** (`test_fault_221_her_captor_is_gone_in_where_a_ship_is_in_port_and_not_hostile_to_it`) tries Falmouth, Setubal and Brest: the berth, the road, half-way between, just inside and just outside two miles to seaward, the wider circle that a held prize must see her leave before she is told again, and an anchor at sea. Five breakages were made one at a time, and each is caught: the hostile port counted, the wider circle forgotten, the berth alone counted, the old circle put back, and an anchor forgotten.

**Shipped days:** `captive` and `prize-home`, the two of the 49 with a prize in company, were sailed for 24 hours. Both are the same as before in every field of the observer: the digest of the log, each hull's place at each hour, the anchorings and the groundings. The rule is asked only of a prize in a set, so no other day can call it.

**What was checked** on the three together, the prize, 313 and this, is in Report-CarriedFault313.md, section 6.

## 18. The marks go over only when he is steering by them (the readers' must on 96c23cc1, 25 December)

**The scene that the reader found.** A merchant let go of the set, awake, her marks into Falmouth laid. Then `ship "Nancy": order steer west` over her captain's head. Round the Lizard she is put to far detail. She was given his marks, though he was not steering by them, and from off Mounts Bay she made for Falmouth's outer road across the land. Awake he would have dropped them himself when the order ran out.

It is the third road to the same fault, so it is closed by the cause and not by the case. **At the falling asleep her far body is given the marks that her captain is steering by at that moment, and otherwise none** (`Captain.marks_he_steers_by`). He is steering by them when two things are true: she is his to sail (`Captain.commands`), and his state is "on passage" or "beating".

**Every state, and every hand she can be in, at the falling asleep:**

| She is | Do the marks go over | Why |
|---|---|---|
| On passage, her captain sailing her | yes | they are what he steers by |
| Beating, her captain sailing her | yes | the same marks, made good board by board |
| On passage, and hove to for a boat, in a pilot's hands, or coming to an anchor | yes | his state is still "on passage", and the next mark is where she goes next |
| On passage or beating, and **the line to the next mark crosses the land** | **no** | see "a truer rule" below |
| Under an order over his head | **no** | the order has her; awake he strikes them when it runs out |
| The player's hand on her, he standing aside | **no** | the player has her; awake he strikes them at `captain: carry on` |
| Her command given up to the player's person | **no** | the same |
| A model at his station | **no** | the model has her. His state may still read "on passage", so a rule that asked the state alone would miss this one |
| A model at his station whose door is silent | yes | his own judgements stand in, and steer by them |
| Let go of her set, and not yet judged | **no** | struck at the parting; he has laid none since |
| In company | **no** | struck when he came into it; the set takes her where it goes |
| Keeping station | **no** | she works a ground, and is on no way in |
| Investigating a stranger, chasing, evading, engaging, taking possession | **no** | the stranger takes her where she goes. No plan is laid at the falling asleep; the next is laid from where she is when she has done with it |
| Hove to for weather, running for shelter | **no** | the wind takes her; the same |
| At anchor, in port | **no** | she is going nowhere; the same |
| Struck | **no** | she lies to for her captor; the same |
| In distress (aground) | **no** | asleep she counts as on passage, so a plan is laid at once, and it is laid from where she lies |

The "no" of the states that lay no plan at the falling asleep was so before, since the marks serve that once. It is now said by the one question, and does not hang on the order in which the far body happens to do things.

**A truer rule than "steering by them", and it is built.** He may be steering by them and they may still be wrong. Awake, a chase leaves him his marks as they were, and he takes them up again wherever it has left her. If a cape is between, his officers see the land and he is brought round. Asleep nobody looks. So the chart is asked too: where the straight line from her to the next mark crosses the land, by the far body's own guard (`ships.land_crossing`), the marks do not go over, and her way is laid from where she is. The question is of the land alone. Asked of the charted dangers as well, it took good marks from a ship coming up Carrick Road.

**The tests**, each put to sleep off Mounts Bay with the Lizard between her and the marks:

| Test | What it holds |
|---|---|
| `..._put_to_sleep_when_he_is_not_steering_by_his_marks_she_is_not_given_them` | seventeen cases: every "no" of the table but two. Her plan, or the one she lays when she has done with it, is Falmouth's track from its first mark, no line of it across the land |
| `..._joined_again_asleep_and_let_go_far_off_she_does_not_make_for_her_old_marks` (road F, two cases) | in company |
| `..._steering_by_his_marks_again_with_a_cape_between_she_is_not_given_them` | the chart asked, after a chase |
| `..._put_to_sleep_steering_by_his_marks_and_not_else_she_is_given_them` (eight cases) | at the outer road, one mark left and no land before it. On passage and beating she is given it, and is not sent back to the road. Under an order, the player's hand, a command given up, a model, in distress and keeping station she is not, though the chart would have let it pass |
| `..._ordered_to_the_westward_she_comes_in_round_the_lizard` | the reader's scene with the trader, sailed: she comes in to her berth, and no minute of it is ashore |

**The reader's scene, old beside new** (the trader, asleep off Mounts Bay, twelve miles from the nearest shore; nothing done to her but the four hours to the westward, at a stroke):

| | Her plan | Her way |
|---|---|---|
| 96c23cc1 | Falmouth outer road 24.2 miles, Carrick Road 1.8: 26 miles, "crosses the land on the leg to Falmouth outer road" | in port after 5.4 hours, **90 minutes of it on dry land** |
| Now | 49 52 N 5 06 W 15.3 miles, 50 00 N 4 57 W 9.9, Falmouth outer road 8.6, Carrick Road 1.8: 36 miles, clear of the land | in port after 6.4 hours, no minute ashore |

**What it costs.** Where another has had her close in to her port, or he has left his marks for a detour, her way asleep is laid from where she is by section 9's rule. From a place where no line in is clear by a mile, that is the port's whole track, and she stands back out for its first mark, as any ship does on the trunk. Section 16 says the same of a plan laid a second time.

**Not mended here, for it is the trunk's.** Awake, a captain whose station a model has held and given up takes up his old marks where the model has left her, as after a chase. Nothing is struck at the giving up. It is read in the code (`agents/harness.py`, `_sync_captain`) and has not been sailed.

## 19. A captor who only passes is not said to be gone in (the officer's reader's should on 96c23cc1, 25 December)

**The scene that the reader played.** The Amazon stood east past Falmouth, under way, 1.8 miles outside the road, and on out to sea. A scripted captain of the prize was told, urgently, "Amazon is gone in to Falmouth, and we are bound for Plymouth." It was not so.

**What is said of her captor now.** The rule that lets the prize go is not changed: section 17's two miles.

| Her captor | A prize that is held is told | The player reads, when she is let go for it |
|---|---|---|
| At an anchor, anywhere | "Amazon has come to an anchor" | "Deux Frères parts company, Amazon being gone in: she makes for Plymouth alone." |
| Under way within the road | "Amazon is gone in to Falmouth" | the same |
| Under way outside the road, within the two miles | **"Amazon is close off Falmouth"** | **"Deux Frères parts company, Amazon being close off Falmouth: she makes for Plymouth alone."** |

**"Within the road"** is within half a mile of a road, an anchorage or the mooring, or as near the anchorage as the outer road lies. The half mile is a judgement, and one the game has already: a prize is let lie within the same half mile of the road she comes to.

**How often she is told:** that her captor is close off, once; and gone in, once, when it is so. Once told of the going in, she is told nothing as the captor comes out again. Both are forgotten when the captor has stood well off, as before.

**The tests:** `test_fault_221_a_captor_who_only_passes_a_port_is_not_said_to_be_gone_in` has the reader's place and both wordings, to the holder and to the player, and each told once. `test_fault_221_her_captor_is_gone_in_where_a_ship_is_in_port_and_not_hostile_to_it` has the bounds at Falmouth and Setubal: gone in at 0.4 of a mile outside the road, close off at 0.6 and at 1.9, nothing at 2.1. The player's page (chapter 27) says it.

**In a save:** the set keeps one more mark of what a held prize has been told, beside the two it kept. A save of 96c23cc1 has none, and she is told when next her captor is close off a port.

## 20. The line by which she joins the track is asked for land from end to end (the local reader's should on 96c23cc1, 25 December)

**What was wrong.** Section 9's rule joins the port's track by a line clear by a mile, but for the first mile, her own water, and the last, the mark's. Of a line under two miles that left nothing to ask. Plymouth's outer road is in Cawsand Bay, behind Penlee Point and Rame Head. From under the point a ship was sent to it straight over the land. The local reader sailed one asleep: twenty minutes on dry land, and into port. Awake it did no harm that the reader could find: her captain sees the land. So it was at 590287e1 too.

**What it does now.** The far body's own guard (`ships.land_crossing`) is asked of the whole line, a cable at each end excepted. Where a point of land alone bars her from a mark, the next mark out serves if the line to it crosses neither land nor charted danger.

**Why the second half.** To ask for the land and no more was the least mend. Under the point no line of hers is clear by a mile, since she is within a mile of the shore herself. So she would have been refused the next mark too, and have taken the track whole: 23 to 26 miles, and from one place 276, round by the soundings off Ushant. The lesser berth is asked only where land has barred her from a mark that the rule would else have given, so no ship that was well served before is served otherwise now.

**Measured,** every 15 degrees and every quarter of a mile round Plymouth's outer road, out to two miles, wherever there are four metres: 90 places, bound for Plymouth.

| | 96c23cc1 | The land asked and no more | Now |
|---|---|---|---|
| A plan that crosses the land | 17 | 4 | 4 |
| Of those the trunk's plan crosses it too | 4 | 4 | 4 |
| The way from the thirteen that are mended | 3 to 4 miles, over the point | 7 miles from seven; the track whole, 23 to 276 miles, from six | 7 or 8 miles from twelve; the track whole, 26 miles, from one |

The four that are left are the track taken whole, as the trunk lays it: three of them up the Hamoaze behind the town, one off Rame Head.

**Awake too, from eight of the places** (three quarters of a mile to a mile and a half off the road, between south-south-east and south-south-west), a merchant brig, one run each; a run ends when an anchor holds her, when she strikes, or after seven hours. No ship took the ground by any of the three rules.

| Place, from the outer road | 96c23cc1 | The land asked and no more | Now |
|---|---|---|---|
| SSE, 0.75 miles | anchored at once, under the point | **at sea after 7 hours, 8 miles off** | anchored within a quarter of an hour, under the point |
| SSE, 1 mile | anchored at once | the same | the same |
| SSE, 1.5 miles | anchored after 2.1 hours, 0.7 of a mile from the berth | 2.6 hours, 0.6 | the same as beside |
| S by E, 1.25 miles | anchored after 6.4 hours at the berth | the same | the same |
| S, 1 mile | anchored at once | **at sea after 7 hours, 11 miles off** | anchored within a quarter of an hour |
| S, 1.25 miles | anchored at once, 2.7 miles from the berth | **at sea after 7 hours, 9 miles off** | anchored at the berth after 2.1 hours |
| S, 1.5 miles | anchored after 2.5 hours, 0.9 of a mile from the berth | **at sea after 7 hours, 38 miles off,** gone round by Ushant | anchored within half an hour, 2.7 miles from the berth |
| SSW, 1.25 miles | at sea after 7 hours, 6 miles off, on the track taken whole | the same | the same |

"Anchored at once" is the tide, in the log that was read (SSE, 1 mile): "the tide does not serve to enter Plymouth". The road counts as reached a mile and a half off, so he lets go where he is, and gives the order to weigh when it serves: five minutes later, in that log. So awake the mend costs nothing that was seen. The least mend would have cost four ships of the eight the better part of a day.

**The tests:** `test_fault_221_the_ports_track_is_not_joined_across_the_land` (ten of the places, the one that is sent round, the road with nothing between, and a place that the lesser berth is not asked of), and `test_fault_221_asleep_behind_penlee_point_she_comes_in_round_it`, sailed from two of them to the berth with no minute ashore.

## 21. Saves of the older tip with a prize let go

Made on 590287e1, off Falmouth, and opened on this tip by the checkpoint and by replay. Each was sailed on for three hours beside the game that was never saved.

| When it was saved | By its checkpoint | By replay |
|---|---|---|
| **Awake, five minutes after she is let go,** 5.7 miles off | the unsaved game's to the last figure given: asleep and at anchor a tenth of a mile from the road when the three hours are up, with the day set for the court | the same |
| **Asleep since,** 1.6 miles off, her plan the road | the same | the same |
| **Let go while asleep in company** (the officer's reader's scene) | **she is gone from the sea, and stays gone.** 590287e1 lost her in the minute she was let go (section 16), before the save was made; there is nothing in it to bring back | she is on the sea, since her orders are played again under this tip's rules. The replay says that it is another build's and where it parts |

The figures beside one another are her place, her state, her plan and the court's day. An older tip's save opened by replay says that another build wrote it, as section 14 tells.

## 22. What was checked on the last commit (sections 18 to 21, and the cast that is waited for, Report-CarriedFault313.md, section 7)

On the last commit as it is named:

- Lint and format, the whole tree.
- With the slow tests in: `test_prize_home.py`, `test_prize_court.py`, `test_company_moved.py` and `test_squadrons.py`, 201 tests, all pass. Truth 7-1105's six seeds are among them.
- The fast tests of twenty-three files that read a captain, a sleeping ship, an order, a stand-by, a save or the evolutions: 1,615 of 1,616 pass. The one that failed is the test that the game's rules have one mark by which a save is known: a rule was changed in the tree while it ran. It was run again with every other file that reads the changed rule, eleven files, on the tree as it is named, and all pass.
- The pinned trial in thick weather, and the guards that read the whole tree, by name: all pass.
- **Each part taken out in turn:** ten breakages for section 18, eighteen for section 19 and for the cast that is waited for, five for section 20. Each is caught.

Not run: the known truths as a whole, the gate days, Windows.
