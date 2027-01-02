# Report: package 154, sight across land, the ships

Branch `claude/pkg-154-sight-across-land`, from the trunk at d8c4ce49. The brief is `docs/dev/briefs/Brief-Package154-SightAcrossLand.md`; the ground is the chart session's page at 1e596725e. Line numbers are the trunk's at d8c4ce49.

# Step 0: before anything is built (31 December 2026)

Nothing of the game is changed. "Read" means read in the code. "Tried" means run on this machine, with scripts kept outside the repository.

## 0. What the lead is asked to settle

1. The design of the one function (section 2), and its place: a new file, `freesail/world/sight.py`.
2. The words (section 3): four new sentences.
3. A sail behind the land is **shut in, not lost**: for thirty minutes the lookout keeps her name, what was made out of her and her key, and a captain keeps his chase (sections 3 and 4).
4. Four places that judge sight by a distance of their own (section 1, B): do they become calls of the one function in step 2? I propose yes.
5. **The cost (section 6): by my first measure step 2 stands at the brief's stop line, not well under it.**
6. One function of the chart's reader, to be agreed with the chart session (section 2).
7. Four truth numbers: one for step 1, three for step 2.

## 1. (a) Every place that decides or reads whether a ship is seen

### A. Where the rule itself is written today

| Place | What it decides | One rule today? | After step 1 | The land in step 2 |
|---|---|---|---|---|
| `ships.py` 2458, `Vessels.strangers_of` | a far captain's own look; also who shares a prize (`prize_court.in_sight_at_strike`) | a copy | calls it | yes |
| `ships.py` 2680, `Vessels.in_sight`, a sail | every awake lookout's look; `crews.HullView.in_sight` calls it for another crewed hull | a copy | calls it | yes |
| the same, a light by night (2727) | her lantern beyond her hull's loom: three miles, by night only | written there alone | calls it, asked of her light | yes: a light behind a head is not seen |
| the same, a sound in fog (`_sound_of`) | bell, gun and drum | hearing | stays | no: sound is not stopped here |
| `orders.py` 5070, `_horizon`, for `_doubt_ship` | whether a ship put into the world would have been seen: the same sum for a sail 30 m high | a third copy | calls it | yes: a ship put behind a head appears from nothing in nobody's sight |
| the same, for `_doubt_mark` | the same of a mark | the same copy | takes its reach from it | no: marks are 78a's second step |

The two copies in `ships.py` hold the same sum: the least of the visibility, the horizon, a boat's own limit, and by night a mile. They differ around it, and step 1 keeps each difference: a far captain has no lights and no sounds from `strangers_of`, and looks by the player's visibility; an awake lookout's eye is her ship's as she stands, a far one's is her file's.

### B. Places that judge sight by a distance of their own

| Place | What it does | Proposed |
|---|---|---|
| `combat/action.py` 363, `_witnessed` | every captain within 8 miles (a mile when it is not day) and the visibility "had the firer in sight", and holds her a pirate | step 2: the one function, with 8 miles as a further limit |
| `combat/action.py` 574, `_watch_struck` | "has struck her colours!" within 4 miles by the truth, whatever the light, the weather or the land | step 2: only where the lookout has her in sight. **This changes nights and fogs too**, so it wants the lead's word |
| `combat/action.py` 151, `target_of` | the guns' mark by the truth, a sail's sight never asked (a cask's is) | step 2: no mark while she is hidden. Today, inside gunshot, only thick weather could hide one |
| `api/prize_readings.py`, `_where_words` | a prize's bearing and miles by the truth within 20 miles, else "out of sight" | step 2: only while in sight; else "out of sight" |
| `lookout.py` 1048, `between_looks` | a sail's guns run out between two looks: asked of sails of the last look only | through the last look; at most a minute late. Leave |
| `combat/far_action.py`, `minute` | two far ships fire by range alone | not sight, but shot crosses land today. A fault for the lead to number |
| `combat/far_action.py`, `_guns_heard` | guns heard 12 miles, flashes 15 | hearing, and a loom in the sky. Leave |
| `signalling.py` 208, `_hear_fog_guns` | a gun heard in fog | hearing. Leave |
| `dealings.py` 696, `_boat_in_sight` | the pilot's boat in the lookout's sightings, or within hail | the first half through; the second is the voice. Leave |
| `hail.py`; `ships.py` `_promote_and_hail`, `_deliver_to_hulls` | within four cables: the voice | leave |
| `combat/marks.py`, `sightings` | the practice cask, within a mile | not a ship. Leave |
| `squadrons.py` (stragglers, stations, cover, cutting out), `relations.still`, `business.py`, `crews.py` | who keeps company, who is near, who is awake: distances, not sight | leave |

### C. Places that read the answer, and need no change of their own

All of these take the lookout's `sightings`, `_sails_seen` or `strangers`, or a captain's `p.strangers`, and so follow the one rule at once:

- **the lookout's own:** hails, made out, the glass and its words (`_glass_line`, `glass_on`, `make_out`), colours, making ready, steady bearings, the names of sails;
- **readings and events:** `in sight`, `the strangers`, `a sail in sight`, `a stranger in sight`; `a sail sighted`, `a sail made out`, `a sail lost`, `a signal seen`, `a signal read`; the officer's reports to the cabin (`reports.py`);
- **orders that name a sail:** chase, engage, make her out, signal to, hail, keep station, board, the door's keys (`sail_keys.in_sight_by_key`);
- **signals:** the near reader by the sightings, the far reader by `p.strangers`; answers, the private signal, the colours held before an enemy;
- **captains:** every stimulus that speaks of a stranger or an enemy, near and far; a commodore's book (`squadrons._set_perception`);
- **far lines let into the player's log** (`ships._seen_from_her_deck`, `Vessels.spoke`);
- **the view and the pictures:** `viewer_ships` draws only `the strangers`.

`squadrons._read_commanders_signals` is the one reader of signals that asks nobody: a set forms on its commander's hoist wherever its ships are, fog and night included. A squadron's far ships keep station by the truth. I propose to leave both: they are the set's own machinery, not a claim that anybody saw.

**The director's `truth`** tells all by design and stays.

**What a save holds of sight:** on the lookout, `sightings`, `_sails_seen`, `_sail_said`, `_sail_known`, `_sail_ident`, `_sail_raised`, `_chases`; on a captain, `_stranger`, `_chase_log`, `recognised`, `spoken_ids`; on a ship under orders, `extra["station"]`; on a prize, who was in sight at her strike.

### D. The other sessions' branches

Read whole in `freesail/`: `claude/ships-glass` (2607bf20) changes `lookout.py` alone (`narrowed`, `read_sail_words`). `claude/ships-night-signals` (98e3c772) changes `lookout.py`, `_sails`, seven lines, and `signals.py`, `_fit_for_a_signal`. **Neither touches `ships.py`: the lead's reading is confirmed, and step 1 is free.** Step 2's words go into `_sails`, beside the seven lines, so that part waits for the night signals' merge. That branch also makes a ship seen by her light alone readable, so the light's answer matters more once it is in.

## 2. (b) The one function

A new file, `freesail/world/sight.py`, about a hundred and fifty lines when step 2 is in. It is new because the rule belongs to no asker: `ships.py`, `orders.py` and `combat/action.py` all call it.

```
reach_nm(eye_m, height_m, visibility_nm, daylight, within_nm=None) -> float
    today's sum, once: the least of the visibility, geo.horizon_nm, a limit of her own
    (a boat's two miles), and a mile when it is not day.

sees(eye_m, body, distance_m, visibility_nm, daylight, line=None) -> str
    BEYOND    past that reach
    WHOLE     in sight, no land in the way
    TOPSAILS  in sight, her deck hidden and her masthead showing over the land  (step 2)
    SHUT_IN   within the reach, and the land stands over her masthead            (step 2)
```

- `body` gives her masthead's height, her deck's height and her own limit. `line` carries what the land's question needs: the chart, the two places and the tide.
- **Step 1 builds `reach_nm` and `sees` with the first two answers only.** `strangers_of` and `in_sight` keep their own forms of answer and ask `sees`; `_horizon` takes its reach from `reach_nm`.
- **Step 2 adds the walk below it in the same file.** Nothing else calls the walk.
- **A light** is asked by the same function with the lantern's three miles for its reach. I propose it is seen unless she is `SHUT_IN`.
- **The order inside:** reach first, so a ship beyond it costs what it costs today; then the land.
- **The curve** is `geo.HORIZON_NM_PER_ROOT_METRE`, read and not copied. `horizon_nm` is not changed.
- **The tide** is the observing hull's own (`tide_height_m`); for a far captain's look, that of the ship the game follows, as the visibility is.
- **The two cells the ships float in are left out of the line.** The heights are of the surface, quays and houses with it, and a boat's eye two metres up at a quay would otherwise see nothing at all.
- **Heights only from the 3" layer** (key "2"). Outside a built piece it holds nothing, so there the land hides nothing.

**Wanted from the chart's reader,** which has only a private way to a whole tile (`HeightLayer._array`) and the fine `value(row, col)`: one public function, `HeightLayer.greatest(ty, tx)`, giving the greatest heights of a tile at 4 and at 32 cells, or None where there is no tile, made at first asking and kept when the tile is let go. If the chart session would rather not, a public `tile(ty, tx)` is enough, and I keep the levels in `sight.py`.

## 3. (c) What is said when a sail passes behind the land

Today she would be said to be "out of sight", and when she opened again within thirty minutes **nothing would be said at all**: the hail is given only after thirty minutes unseen (`LOOKOUT_REPEAT_MIN`), and `_sails` then takes up her level in silence. After thirty she is a new stranger, her name lost. Either is wrong for a consort who passed behind a head for ten minutes.

**Proposed: she is shut in, not lost.** For thirty minutes from the last sight of her the lookout keeps her name, what he had made out, and her key at the door. Seen again in that time, she opens as herself. After it she is let go in silence, and is a stranger if she comes back. No distance or bearing of her is given meanwhile, and `the strangers` does not list her.

| When | Today | Proposed |
|---|---|---|
| she goes behind the land | The brig on the larboard bow is out of sight. | The brig on the larboard bow is shut in behind the land. |
| only her topsails show | (nothing) | The brig on the larboard bow shows her topsails over the land. |
| she opens again | (nothing within thirty minutes) | The brig opens clear of the land on the larboard bow. |
| the same, first sight of her | the hail | the hail, unchanged |
| the officer's report below | the brig on the larboard bow lost sight of | the brig on the larboard bow shut in behind the land |
| keeping station | Keeping station on the Venus: she is not in sight from the masthead. | Keeping station on the Venus: she is shut in behind the land. |
| over the horizon, by night, in fog | ... is out of sight. | unchanged |

- "Open" is the period's word for a mark that clears another, and the chart's own sources have it ("just open of the Lazaretto Point", Purdy 1826, in `balearics.yaml`). "Shut in", its opposite, I give from memory and found nowhere in the project's references; the game already says it of a fog ("The fog has shut in thick."). If the lead wants no word without a source, "is hidden by the land" says the same.
- The land is not named: the lookout does not know which head he looks past unless he has it by name.
- **The kinds stay**, so every stand-by and standing order still answers: shut in is `lookout.sail_lost` with `shut_in: true`, routine; opening is `lookout.sighting` with `opens: true`, notable as a sail sighted is.
- **At a head's edge** a sail may come and go. In one pinned day, below, the pilot's cutter does it several times in twenty minutes. Each change is said once, and not again within ten minutes unless the last word said is no longer true at the end of them.
- **With only her topsails over the land** she is in sight: her bearing, her distance, her colours and her signals as today, for they fly aloft. The glass says nothing of what is done on her deck, and her guns are not seen run out.

## 4. (d) A captain whose chase, consort or flagship goes behind a head

**What today's code would do** (read, not tried):

| Case | Today, with a ship suddenly not in sight |
|---|---|
| a chase, or a stranger closed, near or far | `stranger lost` is true in the first minute: he gives her up and goes back to his passage or station (`kings-ship.yaml` 320 and 323, and the like in the privateer's, the cruiser's, the revenue's and the commodore's books). When she opens he takes her for a new stranger: at a ragged head, up and down by the minute |
| a ship he runs from | the same row: he turns back to his passage in the first minute, with the enemy behind the head |
| in action | `enemy out of range` waits ten minutes, then the action ends. Meanwhile a far ship's course follows the enemy **by the truth** (`Vessel._target_of`), and a near captain takes the next enemy |
| the flagship, a crewed ship | says she is not in sight every glass, and holds the course she has. Straggler and lost are judged by distance, as before |
| the flagship, a far ship | keeps station by the truth: nothing changes |
| signals | not read while she is hidden; one still flying when she opens is read then. Right as it is |
| a commodore's book | `enemy lost` rearms the rule, and the signal for the enemy is hoisted again each time she opens |

**The least rule I propose, one for all of them:** *a ship that goes behind the land in his sight is shut in, not lost. He stands on for where she would be, and looks for her to open, for thirty minutes; then she is lost.*

1. It lives in one place, the captains' shared judgement (`Judgement._stimulus`, `stranger lost`), and serves near and far, chaser and chased. The thirty minutes are the lookout's, one number.
2. While she is shut in, a far ship's chase or flight steers for a **reckoned** place, her last seen place run on by her last seen course and speed, and never for the truth. That is one change in `Vessel._target_of`.
3. A crewed captain's helm stays as it is. He does not turn to another sail while the thirty minutes run, unless it is an enemy his book has him engage or run from.
4. He is not told whether she is still behind the head or gone over the horizon beyond it: for thirty minutes both are the same to him.
5. A commodore's `enemy lost` waits the same thirty minutes, so his signal is not hoisted again at every opening.
6. The dangers of the land come before any chase, as now.

**Found by the way:** I read no question of the land in a far ship's chase leg (`Vessel.tick`, 1109 to 1150): she steers straight for her chase whatever lies between. The land's question makes that more visible and does not cause it. For the lead to number.

## 5. (e) Saves

- **A checkpoint** goes on from where it was, by the new rule. A ship held in sight that the land now hides is said to be shut in at the first look, which is true, and is kept thirty minutes like any other. Whatever I add to the lookout or a captain is read with a default, so an older checkpoint opens. The coarse levels stay with the chart, which a checkpoint leaves out and reads again at load (`replay.py` 1337 and 1690), so no save grows.
- **A replay under the same build** is unchanged. The fingerprint of the rules covers `freesail/`, so a save of an earlier build is known for one, and the load already says that it is replayed "from its orders under this one's rules" and where the log may differ.
- **What can part in such a replay:** an order that names a sail now hidden would be refused where it was once obeyed. That is by reading the order and not the replay, and is not tried; step 2 will have a test of it.

## 6. The first measures

**The cost, tried** on the game's own `strangers_of` and the page's scene made again (200 ships about the Lizard and Falmouth, by day, 15 miles' visibility; 15,510 lines a ship's minute). By the clock, with other work on the machine, the best of five:

| | a ship's minute |
|---|---|
| today's look | 115 ms |
| the walk as the page has it, on the game's reader | 133 ms more |
| the walk tuned: distance taken from the caller, each ship's place on the grid worked once, each pair's coarse land walked once for both ships | 80 ms more (5 millionths of a second a line) |

- The two walks gave the same answer on every line. 2,422 ships were hidden and 29 showed topsails only.
- **So the page's "less than half" does not hold for the far look.** Its figure for today's look was 14.5 millionths a ship seen; I measure 7.4. A hidden ship saves her share of the look, about 18 ms here, so step 2 stands at about **1.5 times today's look, which is the brief's stop line.**
- Three lines in four (11,578) have no land under them in the coarsest cells, so a quicker "no land here at all" is the next thing to try. I would bring the counted instructions with step 2, and stop for the lead's word if they pass the line.

**Which pinned days would move, tried** with a counter outside the game that asks the land of every sail the day's lookouts and far captains have in sight, and changes nothing. Twelve pinned days were set to run:

**Four of the twelve would move.** The counts are minutes in which today's lookout has a sail in sight and the land would hide her ("hidden") or leave her topsails alone showing. All twelve tests passed with the counter in place, their digests as they are pinned.

| Day | Sails behind the land |
|---|---|
| the merchant passage (`GATE_5C_MERCHANT_DIGEST`) | Falmouth's pilot cutters: hidden 4 minutes between ticks 18120 and 19020, topsails 13; hidden 13 between 20640 and 21480, topsails 2. Brest's: hidden 63 between 103860 and 107580, topsails 2; hidden 8 between 116340 and 126900, topsails 1 |
| the fake captain's merchant passage (`GATE_6A_FAKE_CAPTAIN_DIGEST`) | the same cutters at the same ticks |
| the schooner on an intent (`GATE_6A_INTENT_DIGEST`) | Falmouth's: hidden 5 between 19560 and 20520, topsails 11; hidden 8 between 22260 and 23040, topsails 7. Brest's: hidden 56 between 106140 and 115740 |
| the naval cruise (`GATE_5C_CRUISE_DIGEST`) | Plymouth's: hidden 11 between 8880 and 14340, topsails 1; hidden 2 at 10260. `ship-12`: hidden 2 at 14400 |

The other eight have no sail behind the land and should not move: `TRIAL_STATION_STRANGER`, `TRIAL_STATION_GALE`, `TRIAL_TRADE_STRANGER`, `TRIAL_TRADE_THICK`, `GATE_5A_DAY`, `GATE_5B`, `GATE_5B_THICK` and `GATE_5B_SCHOONER`.

- Nearly all of it is pilots' cutters under their own shore, and no chase and no enemy is among them. **So these twelve days do not try section 4 at all:** step 2 needs a scene of its own for a chase behind a head.
- The count is of the days as they are sailed now. A day that parts early may meet others later.
- Other tests hold days that these twelve do not, and are not counted yet.

## 7. What step 1 will be

`freesail/world/sight.py` with `reach_nm` and `sees`; `Vessels.strangers_of`, `Vessels.in_sight` and `orders._horizon` asking it; and a test that a sail at the reach's edge gets the same answer from all three, by day, by night, in thick weather, and for a boat. No behaviour changes and no pinned day moves. It can begin at once, and is not held by the rulings on (c) and (d).

## 8. The lead's rulings on step 0 (31 December 2026, 22:13 UTC)

1. The design is adopted as in section 2: a light is seen unless she is shut in, and the two cells the ships float in are left out of the line (to be said in the primer).
2. The words are adopted as in section 3, and the kinds with them. **The source of "shut in"** is the lead's memory, not checked and not a citation: the period's word for one mark hiding another, the opposite of "open", and by that memory so in Smyth's *Sailor's Word-Book* (1867). If a reader finds it otherwise, "is hidden by the land" stands instead.
3. The captains' one rule is adopted as in section 4, with two scenes: a chase behind a head, and a consort ten minutes behind one who opens as herself.
4. The places of section 1, B, become calls of the one function in a hash of their own after step 2 (step 2b): `_witnessed`, `target_of`, `_where_words` and `_watch_struck`, the last with its change by night and in fog.
5. The chart's reader gets one public accessor, `HeightLayer.tile(ty, tx)`, in a small commit of this package; the levels are made and kept in `sight.py`.
6. Truths: 7-1155 for step 1; 7-1156, 7-1157 and 7-1158 for step 2.
7. The stop line is read by the counted instructions, not the clock.
8. The two faults are numbered. **554** (two far ships fire on each other with land between) is this package's, in step 2b. **555** (a far ship's chase steers straight over the land) goes to package 134; the reckoned place must not make it worse.

# Step 1: the rule in one place

**What it is.** `freesail/world/sight.py`, new: `reach_nm`, today's sum, and `sees`, which answers `BEYOND` or `WHOLE`. No behaviour changes.

| Function changed | Old | New |
|---|---|---|
| `ships.py`, `Vessels.strangers_of` | the sum written out | asks `sight.sees` |
| `ships.py`, `Vessels.in_sight` | the sum written out | asks `sight.sees`; sounds and lights by night as they were |
| `orders.py`, `_horizon` | the sum written out | asks `sight.reach_nm` |

**The test** is `tests/test_sight.py`, truth 7-1155, eleven cases: the far look, the lookout and the rule give one answer just inside and just outside the reach, by day, in thick weather, by night and for a boat; the doubt of a ship put into the world reaches as far; and `geo.horizon_nm` is called in `sight.py` and `chart.py` alone.

**What fails without the change.** With the three old copies put back beside the new file, the last test fails, and the others pass, as they should where no behaviour changes. Planted faults: the lookout deaf to the night fails the night's case; the far look without a boat's own limit fails the boat's.

Step 1 was named at `ed7b14a29db95845560d4e87d6a435f2f28ba52a`. Run here under Python 3.11: the twelve pinned days of section 6, all passed with every digest as it was; 1,608 tests around the change, the slow ones with them, all passed; the lead's list of guards, 17 passed. Its push check was red by two tests that are not this package's: one holds the year 2026 in its letters and fails on the trunk too since the new year, and one is carried fault 505 by the lead's word.

# Step 2: the land between two ships

## 1. What is built

- **The walk,** in `sight.py` below `sees`: `Ground` holds the two coarse levels, made in memory from a tile at first asking. `HeightLayer.tile(ty, tx)` is the one accessor added to `chart.py`.
- **The lookout's words,** as ruled, each change said once and not again within ten minutes. Shut in, a sail keeps her name, what was made out of her and her key at the door for half an hour from the last sight of her. "Shows her topsails over the land" goes under the kind `lookout.made_out`, routine, with `over_land` true, by the lead's ruling, so that no new kind is made.
- **The captains' thirty minutes** and the commodore's `enemy lost`, as ruled.
- **`give chase` with no sail named, while his chase is shut in,** is refused and the helm stays as it is, in the lead's words: "The chase is shut in behind the land and is not given up yet: to chase another, name the sail."
- **`sight.Ground` is in `LEFT_OFF`** of `tools/checkpoint_names.py`, beside the chart's layers, since no save holds it. The guard that asked is `test_truth_7_999_every_class_of_the_game_is_on_the_list_or_left_off_by_name`: "freesail.world.sight.Ground is ruled on by nobody."

**Functions changed in the neighbours' files:**

| File | Functions |
|---|---|
| `captains.py` | new in `Judgement`: `_watch_the_land`, `_lookouts_eye`, `_shut_in`, `reckoned`, `_where_he_has_her`; changed: `Judgement._stimulus` (`stranger lost`), `Captain.tick`, `Captain._take_possession` |
| `brains.py` | the far captain's minute (`FarCaptain.tick`) and `_work` |
| `ships.py` | new: `deck_height_m`, `_ground_and_tide`, `Vessel.deck_m`, `Vessels.shut_in`, `Vessels.look_for`; changed: `Vessels.strangers_of`, `Vessels.in_sight`, `Vessel._target_of` |
| `squadrons.py` | new: `_enemies_shut_in`; changed: `_set_perception` |
| `lookout.py` | new: `_has_of`, `shut_in`, `_forget`, `_land_word`, `_by_the_land`, `_behind_the_land`, `__setstate__`; changed: `_sails`, `glass_on`; the constant `GLASS_NIGHT_NM` |
| `reports.py` | `_sighting`, `_sail_lost`, `_made_out` |
| `boats.py` | new: `_keeps_her_in_sight`; changed: `tick_boat` |
| `orders/navigation.py`, `orders/station.py` | `give chase`; `_work` |
| `sea.py`, `chart.py` | `Sea.horizon_nm`; `HeightLayer.tile`, new |

**Nothing of the captains' books moved:** no file under `data/` is changed. **Fault 555** (a far ship's chase steers straight over land) is not touched. The reckoned place does not mend it, and by reading does not worsen it: the chase steered straight for a place before and does now, for the reckoned one in place of the true.

**A signal's lights across land:** no rule of their own. They are read from a sighting of her as a sail or a light, and both are asked of the one function.

## 1a. From step 1's first reader, as the first lines of this step

- **The should, taken:** the guard against a second copy now refuses both names, `horizon_nm` and `HORIZON_NM_PER_ROOT_METRE`, in any file but `geo.py`, `sight.py` and `chart.py`: called, read, brought in under another name, or named in a string for `getattr`. Four such copies are tried. `sea.py` has a function of its own by the same name, the sea's horizon under one eye with the figure written out; nothing in the game was found that calls it, only its tests, and it is left.
- **The edge, chosen:** a visibility that is no number shows nobody. The two old copies differed there: the lookout saw nobody, and the far captain saw all. One of them had to change, and nobody is the answer that claims nothing. The weather gives no such visibility, by the reader's reading.

## 1b. From step 1's second reader: five places more that judge by their own rule

My table of step 0 did not have them.

| Place | What it does | Now |
|---|---|---|
| `boats.py`, `tick_boat` (`_mark_position`) | the coxswain pulls for a ship by where she truly is, fog, night or land | **built.** He looks for her once a minute by the one function, or by night for her light. While he has not her in sight he pulls for where she was last seen, takes her up again if she shows, and come there without sight of her: "The mark (...) is lost sight of; lying on the oars.", the game's own line of before. At the order he is taken to know where she lies. A quay and a position pricked are pulled for by the compass, as before |
| `lookout.py`, `GLASS_NIGHT_NM` | a night's mile of its own | **made one:** it is `chart.NIGHT_LAND_NM` |
| `sea.py`, `Sea.horizon_nm` | the horizon's sum written out again | **made one:** it asks `geo.horizon_nm`; the guard has `sea.py` by name |
| `captive.py`, `cartel_minute` | a cartel steers for the ship that holds her persons by the truth | **left, by the lead's ruling:** no question of sight. She comes by an agreement between the two sides, and goes where she is told the ship lies. A cartel that had to find a ship at sea by eye would often never come, and the person would stay a prisoner |
| `captains.py`, `_take_possession` | a captor judges his distance from a struck ship by the truth | **built, by the lead's ruling** (`Captain._take_possession`, `Judgement._where_he_has_her`). In sight, by his lookout's estimate; shut in, he steers for her reckoned place; lost in the weather or the night, for where he last had her. Come there without her, he does nothing by her true place. Nothing in the books changes, and no new words are said |

- **A gap of this step's own, found while reading for these:** the ruling that the land hides a ship's light by night was not yet built: a light within three miles was seen through a head. It is asked now, with a test.
- **The reader's plant not caught,** twilight taken for day, has its row in the test.

## 1c. The boat played in a fog (tried, once fault 568 was mended)

The launch half a mile from her ship, a fog of a cable come down, the captain in her gives `come alongside`:

- her lookout says "The frigate right astern is out of sight.";
- she pulls for where the ship was when the order was given, has her in sight again at a cable, and is hoisted in ten minutes after;
- **her ship's deck is told,** by the line the game has: her lookout loses the boat as he would any sail ("The boat on the starboard quarter is out of sight."). Before fault 568's second half was mended, he went on seeing her.

What the ship can do to bring her in: **by night a light shown** (`hoist the lights`) counts, since the one function asks for it out to three miles; whether the boat then steers by it is not tried in play. **A gun in fog** is heard by the boat's lookout as a sound, and the coxswain does not steer by a sound: the game does not do that today, and it is not built here.

## 1d. The primer, old beside new

| Chapter | Old | New |
|---|---|---|
| 15, the lookout's words | "... and by day (at night a sail is seen only close aboard, as the land is). From ..." | "... and by day (at night a sail is seen only close aboard, as the land is), and with no land standing between, where the chart has the land's heights. From ..." |
| 15, after the pilot cutter | nothing | two paragraphs: "**A headland hides a ship.** ...", with the lookout's lines, the half hour, the topsails, the tide, the light by night, where the heights are built, and that rocks too small for them and the ground a ship lies on hide nothing; and "A captain who sails by his own judgement does as you would ...", with `give chase` |
| 26, Coming alongside | ended "... with nobody in her and no change to their times." | goes on: "The coxswain pulls for the ship while he can see her. Lost in a fog, in the dark or behind a head, she is pulled for where he last had her, ..." |

## 2. A fault of this step, found and mended

Two ships at one and the same place divided by a distance of nought, and the game stopped with an error. Fifteen thousand random lines had not met it; the test that saves every shipped scenario did, since one of them starts two ships at one place. Mended, with a test that fails without the mend.

## 3. The pinned days that move, old beside new

Four of the twelve, and the four foreseen in step 0. Each was sailed on step 1's tree and on `67c2ba44b`, and the two logs laid line by line. **The new pins are written in the tests for the reader to pass or refuse; no pin is settled by the builder alone.**

| Day | Old | New | Lines | What changed |
|---|---|---|---|---|
| the merchant passage | `3e3f59d4ea4004b0` | `f8070a43cdaad05a` | 3,143, now 3,146 | the lookout's lines alone |
| the fake captain's merchant passage | `0a2ae20df1292f30` | `24256865ab2abd9a` | 3,155, now 3,158 | the same lines |
| the schooner on an intent | `a49527a213ef77e4` | `a6ef22c0aea79c85` | 2,104, now 2,107 | the lookout's lines, and Mr Ray's report of one to the cabin (112680) |
| the naval cruise | `d6bf34f5296b8d4d` | `4e32ea2a6dd12133` | 2,194, now 2,193 | the lookout's lines, the standing orders' that tell of them, and the knock-on below |

**Which ship, behind which land, and when.** The land named is the nearest to the ground that hides most; the ground's height is the walk's.

| Day | Ship | Behind | Ticks | Old line | New line |
|---|---|---|---|---|---|
| merchant (both) | Falmouth's cutter 1 | Pendennis castle and Point, 48 m, 2.6 to 4.0 miles | 18060 to 19020 | lost at 19080 | her topsails over the land at 18060; shut in at 19020 |
| | Falmouth's cutter 3 | Pendennis, 38 to 48 m, 7.2 to 8.4 miles | 20640 to 21480 | lost at 21540 | shut in at 20640 |
| | Brest's cutter 4 | Petit Minou, 36 m, 4.5 to 9.3 miles | 103740 to 107580 | lost at 107640 | topsails at 103740; shut in at 104340 |
| | Brest's cutter 6 | Brest, 45 m, 3.4 miles | 116340 to 116460 | raised at 116340 | raised at 116460; opens clear at 117060 |
| | the same | the same | 126600 to 126900 | lost at 126960 | shut in at 126600 |
| intent | Falmouth's cutter 1 | Pendennis, 48 m, 2.5 to 3.9 miles | 19500 to 20520 | lost at 20580 | topsails at 19500; shut in at 20460 |
| | Falmouth's cutter 3 | Pendennis, 53 m, 7.4 to 9.0 miles | 22200 to 23040 | lost at 23100 | topsails at 22200; shut in at 22980 |
| | Brest's cutter 4 | Point Bertheaume, 56 m, 6.4 to 6.7 miles | 106140 to 106260 | raised at 106140 | raised at 106320 |
| | the same | Petit Minou, 54 m, 3.2 to 9.4 miles | 112620 to 115740 | lost at 115800 | shut in at 112620 |
| cruise | Plymouth's cutter 3 | Penlee Point, 29 m, 2.2 to 2.9 miles | 8880 to 9360 | raised at 8880 | raised at 9420 |
| | Plymouth's cutter 1 | the Citadel, 34 m, 5.1 miles | 10260 to 10320 | lost at 10380 | shut in at 10260 |
| | Plymouth's cutter 3 | the Citadel and Plymouth, 38 m, 11.3 to 11.8 miles | 14220 to 14340 | lost at 14400 | topsails at 14220; shut in at 14820 |
| | `ship-12` | the Citadel, 36 m, 12 miles | 14400 to 14460 | raised at 14400, lost at 14520 | not raised |

- **A line may come after the thing:** what the land does to one sail is said once in ten minutes, so a cutter hidden for three minutes and shown again is not told of each time. At 14820 in the cruise the line comes eight minutes after she was hidden, when she was already past the horizon as well: she is lost, and the last thing that hid her first was the land.
- **The knock-on in the cruise.** The eye's error is drawn from one stream, once a sighting. `ship-12` is not raised now, so every later sail is judged by another draw: the sail of 35340 is at "four leagues" for "three", the brig of 103560 at "three" for "four", and the course led ahead of her differs by one to five degrees at the lines of the chase. No sail after 14820 is raised or lost at another tick.
- **Windows:** one pin of its own moved, the schooner's count of lines, `GATE_6A_INTENT_LINES_WINDOWS`: 2,125, now 2,129. It is laid from a run on the owner's Windows machine on `6141f4be1`, 1 January 2027, 09:05 to 09:16 UTC, Python 3.11.9, in one process with `-o addopts=` (that Python has no pytest-xdist). The count was all that parted; her anchoring, her bringing up and her boat stand. The cruise has one pin for both systems, and passed there. The merchant passage and the fake captain are marked there as expected to fail already (carried fault 88).
- **Why Windows moved by four lines and Linux by three** is not known. Only the count came back and no log. On Linux the three are two "shows her topsails over the land" and Mr Ray's report; the other moved lines take the place of old ones. By reading, the schooner sails a slightly other track on Windows (she anchors in the road 173 seconds later there, by her pins), so a cutter may well show over the land once more; that is a guess, and the daily Windows run will hold the figure.
- The other eight days are as they were, with every digest.

## 4. The cost

Counted in instructions, the scene of 200 ships about the Lizard, one minute's look of every ship: 1,416 million without the land and 2,004 million with it, **1.41 times**, twice counted and the same. By the clock on a quiet machine 1.65 times (122 and 201 thousandths of a second). Where the clock's extra goes is step 3's.

## 5. Tests and runs

- **The tests** are in `tests/test_sight.py`, truths 7-1156 to 7-1158: the walk, the lookout's words, the captains', and the coxswain who loses his mark.
- **The gate,** on `67c2ba44b`, Python 3.11, with the slow ones: 46 files of sight, lookout, captains, squadrons, boats, signals, prizes, sail's names, saves, replay, charts, the situations of package 144 and the primer; eight of the twelve pinned days; the lead's guards. 2,988 passed and none failed, when it was stopped at a limit of two hours with two long trials left. Those two, the situations of the long passage and of false colours, were run again on the joined tree: passed.
- **The joined tree,** `d651ba360`, with the trunk's third merge (`3b8de5d7b`) and carried faults 568 and 574 with their successors under it: the twelve pinned days with the new pins, sight, lookout, sail's names, boats, squadrons, the pinned sky, the observer, the checkpoint's rulings and the guards: 1,661 passed, none failed.
- **With carried fault 612's mend under it** (`2acc26a0a`): the sight, the lookout, the ships in sight, the pinned sky and the guards again, 120 passed. That mend moves no pinned day on its own tree; the twelve were not sailed again on this one.
- **Not run:** the whole suite, Windows, and any test in a browser.

# The join: step 2, carried faults 573 and 616, and the night signals of fault 559

Made above the trunk at stage 15 (`361853dea`), of the tip that holds step 2, 616 and 573.

## 1. What met

- **In lines,** one place: `ships.py`, `Vessels.in_sight`, the light seen by night. Both sides are kept: step 2's condition, with fault 559's `_lights_of(v, self)` in it, so that a signal's lights count as hers.
- **In behaviour, where git shows nothing:** `Vessels.look_for`, new in step 2, asks the same function, and would not have known a signal's light. It is given the vessels' list.
- **A light shown from behind a headland is not seen,** an answer's or a night signal's, and a signal answered so stays unanswered; in the open it is seen and taken. Fault 559 has no road of its own for sight.
- **The guard against a second copy does not catch such a line:** it refuses the horizon's sum by its names, and that line compared a distance with `LIGHT_SEEN_NM`. The tests of what is seen do: with the old line kept, three go red.

## 2. What is added, by the lead's rulings

- **A ship shut in is answered as shut in, whatever is asked of her** (player B). `Lookout.shut_in_words`, one function: "the merchant brig is shut in behind the land, last seen bearing SE". It answers `the strangers`, `the bearing of` and `where is` her, `give chase`, `make her out`, the glass, `engage`, a hail, a private signal and `pull for` her. It tells the bearing of the last sight of her, never where she is, and no distance, for the same half hour.
- **She opens as what she was made out to be** (player B), and her topsails are said so too, whatever the distance shows of her then.
- **"... shows her topsails over the land, from the masthead."** In a boat the clause is left out.
- **A stated current carries off no ship held by her anchor or the ground** (player B's must on fault 573). The first ship had gone so always.

**Left, for carried fault 619:** a ship asked for by her name still has her distance told and is pulled for, and `send the boat to the brig` takes her for no ship and answers of the shore.

## 3. The pins again, old beside new

Of the twelve days the same four move, and in the lines of topsails alone: five sentences: the merchant passage (18060, 103740; the fake captain's the same two), the schooner on an intent (19500, 22200) and the cruise (14220). "The sail right astern shows her topsails over the land." is now "The Plymouth pilot's cutter right astern shows her topsails over the land, from the masthead." No other line, tick or count is another. No day moves for fault 559's lights or for 573.

| Day | Step 2 | The join |
|---|---|---|
| the merchant passage | `f8070a43cdaad05a` | `2657ed1c316e7c06` |
| the fake captain's merchant passage | `24256865ab2abd9a` | `c1b2f9ec4f967a4f` |
| the schooner on an intent | `a6ef22c0aea79c85` | `fb03b7c19be06a8b` |
| the naval cruise | `4e32ea2a6dd12133` | `aede08d46609ed01` |

The schooner's count for Windows (2,129) is a count of lines, and no line is added or taken.

## 4. Runs

On `13c3a68a1`, Python 3.11, the slow ones in: the twelve pinned days with the new pins; the night signals, sight, one water, the pinned sky, the observer, the lookout, a sail by her name, ships in sight, the boat's orders and her hull, hails, signals, the primer and the lead's guards: **1597 passed, none failed**. By the lead's word of 1 January 2027, 10:20 UTC, no longer suite was run: the stage runs the whole. Not run: Windows, a browser.

---

# The second join: the trunk's seventh merge, and carried fault 565

The trunk at `f96d78994` under the join at `027e2b891`. Git stopped in one file, `freesail/orders/gunnery.py`, in `_mark`, where the guns are laid on a sail by the words for her.

- **No sail in sight.** The engage order still says so, and still says of a ship shut in behind the land that she is, and where she was last seen. Fault 565 does not touch this.
- **Sails in sight.** Fault 565's rule whole, by `Lookout.meant`: of two alike it is asked which, an enemy is taken before a neutral, and a friend is not taken unasked.
- **Where the two meanings met and git showed nothing.** Of a Frenchman and a Dane, both brigs, "engage the brig" is asked which. With the Frenchman gone behind the land the Dane alone answers, and the guns were laid on the Dane. Now a ship kept shut in counts as one the words may mean. If the one left in sight is no enemy, the answer is that the other is shut in and where she was last seen, in the sentence already passed. An enemy left in sight is taken as before, and so is the ship already engaged, and so is a sail named by what belongs to her alone.
- **It is asked in `Lookout.meant`, once,** so the order to lay her aboard has it by the same lines as the guns.

`tests/test_sail_by_name.py::test_the_guns_are_not_laid_on_a_neutral_for_the_enemy_shut_in_behind_the_land` holds it, for the guns and the boarders, and is red without the lines. No new sentence is said.

**Runs,** on the joined tree, Python 3.11, the slow ones in: a sail by her name, the sail keys, ships in sight, the fight, the signal guns, the ship changed, sight, the lookout, the lead's guards, and the four pinned days that package 154 moved, at the pins they had: **564 passed, none failed.** Not run: the other eight pinned days, truth 77, the whole suite, Windows, and any test in a browser.

---

# The third join: the trunk at its thirteenth merge, with the boats and the night signals

The trunk at `44a10808d` under the second join, `3ff21339b`. Git stopped in five files.

## 1. What of the sighting is replaced, and what is left

- **Replaced by `sight.sees`, one rule:** whether a ship sees a ship, which the lookout's look, the far captains' look and the director's doubt of a ship put into the world each reckoned for themselves; and whether a ship's light is seen by night, which the lookout's look and, since carried fault 589, a far consort each asked of `ships.light_seen`. That function is gone.
- **The one rule is whole only with the bundle above this join:** who saw a ship fire under false colours, a ship that strikes, where a prize lies and the guns' mark go by a distance of their own until it is in.
- **Left as it was:** the horizon's own sum (`geo.horizon_nm`), which the rule reads; what is heard in a fog; and the chart's marks, land and lights (`Chart.in_sight`), which ask nothing of the land between (fault 647, the owner's to say).

## 2. Where the two met

- **A light by night (`ships.py`, `signalling.py`).** The far consort's look for a signal's lights (589) asked a distance and the weather. It asks `Vessels.look_for` now: her hull first, then her light as far as a lantern carries, and the land hides either. So a consort behind a head reads no night signal, sailed whole or by her plan; in the open both read it as far as before. `ships.light_has` is the light's part of the question, and the lookout's look asks it too.
- **A ship shut in, and then her light (`lookout.py`), where git showed nothing.** By 588 what is seen of a ship after she is lost is not known for hers. By package 154 a ship shut in is not lost for half an hour, so her light, opening by night with her hull too far to be seen, would have had her sail's key. She is lost from that look: the lookout has a light and no more. A sail let go after the half hour is marked lost too. A ship whose hull opens is known again as before.
- **The captor of a struck ship (`captains.py`).** The boats' side has him fill away first where he lies hove to and she is beyond a boat's pull; this side has him go by what he has of her. Both, so that he fills away for one he cannot see also.
- **The coxswain (`boats.py`).** He looks for the ship he pulls for, and goes alongside her only as he sees her; and another ship's people are taken aboard though the boat's own ship is gone. Git had merged a use of `minute` where the other side had taken the name away: every boat with a mark would have stopped the game. It is put back.
- **The tests of the night signals:** both sides' kept.

## 3. Tests added

In `tests/test_signal_guns.py`: a consort sailed by her plan reads no night signal through a headland, and reads it in the open; a light that opens of a ship shut in is not known for hers. In `tests/test_sight.py`: the captor fills away first. Each is red without its lines. No new sentence is said.

**The director's doubt (the view's reader's must).** As first named, this join said of the doubt what was not so: `orders._doubt_ship` asked the reach alone and never the land. A brig put behind the Lizard was "inside the lookout's horizon" and doubted as appearing from nothing, and the lookout had her shut in and never saw her. The doubt asks `sight.sees` now for a sail's height at the place given, and is silent where she is beyond or shut in; put in plain sight she is doubted as before, in the same words. In `tests/test_sight.py`, both sides of the head.

**What still goes by range alone where a ship is asked after,** searched for through the game's files:

- Mended in the bundle above this join, and not in it: who witnessed a shot, the guns' mark, far ships' fire, colours seen to come down, a prize's place, and a far ship's distance told when she is asked for by her name.
- Left: a ship within four cables is said to be within hail, with her course and her colours, whatever hides her (`ships._promote_and_hail`); her voice carries there and her colours do not. And the director's doubt of a mark put into the world (`orders._doubt_mark`), which is no ship and goes with fault 647.

## 4. Runs

On the joined tree, Python 3.11, the slow ones in: the night signals and the signals, sight, one water, the lookout, ships in sight, a sail by her name, the sail keys, the ship changed, the boats, the fight, the far fight, the prizes, the primer, the lead's guards, the twelve pinned days and truth 77: **2372 passed, none failed**, and no pin moved by the join. Not run: the whole suite, Windows, and any test in a browser.

---

# The fourth join: the trunk at its fifteenth merge, with the tow off the ground

The trunk at `587809b65` under the third join and the mend of the director's doubt.

- **In lines,** one place: two imports of `freesail/world/boats.py`, both kept.
- **In meaning,** two things, both left:
  - The tow off the ground reckons how a ship goes once she floats by the tide's stream, the wind and the boat. A current the scenario states is not in that reckoning. It carries no ship while the ground holds her (carried fault 573's ruling), and it takes her as she lifts: in such a scenario her people may choose a way that the current spoils.
  - A boat pulling back to her ship is told when she has gone down, though land or weather hides her. The same is told to whoever is in the boat as the ship founders.

## Player A's two musts

- **A chase shut in behind a head was given to another sail.** With the Fly chased round the Lizard and hidden, and a merchant brig in the open, "give chase", "give chase to the brig", "make her out" and "the bearing of the chase" all took the merchant. The sail last chased is the chase in hand while the lookout keeps her as shut in (`Lookout.chase_shut_in`), and these are answered of her, in sentences already served; so is "lay her aboard" with nobody named. The other sail is chased by what is hers alone, or by her whole line. A captain by the rules goes by his own judgement of his chase, as before.
- **A consort whose flagship lay behind a head held on for hours.** Her station is kept now on where the flagship would be: where the lookout last had her, carried on by her course and way for half an hour, and from then where that leaves her (`orders/station.py`). Of a flagship hidden from the first it is where she lay as the station was taken up. She says only that the flagship is shut in, and the course she steers. Lost in the weather or over the horizon, a flagship is not steered for, as before. In the player's scene at Falmouth she is a mile and a half off in an hour, where she was five and a half; sent east in a wind from the westward, she is as far off as on the trunk for two hours and nearer after, and takes the ground in the fourth hour, which the trunk's ship does not there. Of that reader's 39 starts round Falmouth and the Lizard 22 end ashore on the trunk and the same 22 and one more here: a consort steers across the land for a flagship behind it, the trunk's own fault 685.
- **Our deck is told of a consort let go.** A sail shut in for half an hour is let go without a word; one of ours is now said to be out of sight.

Left, of that reader's shoulds: a sail said to open clear with no "shut in" before it; a night signal read twice in the minute she opens; "the sail" for a frigate the boat went to, hidden from our deck, which the bundle above calls what she was made out to be.

**The guard (the view's reader).** `tests/test_sight.py` lists who may take `sight.reach_nm`, which asks nothing of the land: `orders.py` alone. It refuses the horizon's figure written out, too. A plain distance compared it cannot catch.

**`World.first_hull_gone`** is called by nobody yet, and nothing is wrong by it today: a first ship that founders is kept by the World as a hull lost, and the weather stands on by her (player B's nineteen hours). It is for the day she is let go altogether, package 151's fourth part.

## Runs of the fourth join

Python 3.11, the slow ones in: sight, the director, the night signals and the signals, one water, the lookout, ships in sight, a sail by her name, the sail keys, the ship changed, the squadrons, the boats, the ground and the tow, the hails, both fights, the prizes, the primer, package 148's seats, the lead's guards, the twelve pinned days and truth 77: **2661 passed, none failed**, and no pin moved by the join or the mends. Player A's scenes of the chase and of the consort were played by that reader's own scripts. Not run: the whole suite, Windows, and any test in a browser.

---

# Steps 2b and 3, with carried faults 554, 575 and 619

One bundle, above the fourth join, by the lead's word of 1 January 2027, 10:20 UTC.

## 1. Each ship by the sky of her own place (575)

- **A far captain looks by the weather and the daylight where he is,** and not by those of the ship the player follows (`World.air_of`, one answer for every ship; `perceive_vessel`, `Vessels.strangers_of`). In an observed world he no longer waits for the morning where the eye is.
- **A ship is seen through the worse weather of the two places,** the eye's and hers, and no farther: in the lookout's look, the far captains', and every question of one ship asked through `Vessels.look_for`. From a clear sky a cutter in a mile's rain was seen at two miles, while she saw nobody. The air between the two is not asked: a shower that stands between two clear places hides nobody.
- **What a signal is read by** (day, night or fog) is where the ship is that reads or makes it.
- **A far consort reads a night signal (589)** by the sky of her own place too: her look for a light asks `Vessels.look_for`, as every look does, with herself as the looker.

## 2. The fights, the witnesses and a prize (step 2b, 554)

| Place | Before | Now |
|---|---|---|
| `far_action.minute` | two far ships fired by range alone, through a head | no round while land stands between an eye at her masthead and the other's deck, by day or night |
| `action.target_of` | a mark laid on through the land | no mark while the land is between; she is the mark again as she opens |
| `action._witnessed` | every ship within eight miles by day, one by night, by the followed ship's weather | who had her in sight by the one rule, and within eight miles; by night her light counts |
| `action._watch_struck` | a ship's colours seen to come down at four miles in any weather, by night, through land | seen when she is in sight, and said then if she struck while hidden |
| `prize_readings._where_words` | a prize's bearing and distance to twenty miles | while the lookout has her; else "shut in behind the land" or "out of sight" |

**A change to be seen in play:** a ship that strikes in a fog or by night beyond a mile is not known to have struck until she is in sight again, and the guns' book goes on with her till then.

## 3. A hidden ship asked for by her name (619)

`hail`, `send the boat to` and `take possession of` a ship too far off told her distance, seen or not; `pull for` was obeyed for her true place. Now, where neither this deck nor, in a boat, her ship's has her in sight: if she is shut in and kept, that is the answer; if nobody has her, nothing in sight answers to the words. **The boat pulls for a ship shut in where she was last seen,** by the lookout's bearing and his judgement of the distance, and takes her up if she shows. Her own ship, and a ship's own boat, are known to lie where they lie.

A sail shut in answers to the name the deck has of her, and not to one that nobody aboard has heard: that told whose name was hers (the view's reader).

A consort out of sight, whose name a stranger in sight has given for his own, is said to be out of sight: "The Active is out of sight.", the lookout's words for a sail lost. "Nothing in sight answers to 'active'", followed by the stranger of that name, was untrue (found by the bundle's own run).

**Left:** `send the boat to the brig`, by her kind, with no such ship in sight, is still answered of the shore.

## 4. A sail lost keeps what was made out of her

"The sail on the starboard bow is shut in behind the land." of a pilot cutter made out an hour before (both readers of the join): in the lines that a sail is shut in, or out of sight, she is called what she was made out to be.

**A stranger on the bearing a ship was lost on** (the play reader of the second join). She was refused by every word, her own line too, till her colours were made out. Given by her whole line, her bearing and her distance, she is now the one meant, where that line was not the lost ship's as well.

**Two shoulds of the view's reader of the third join.** A sail of whom only the topsails show is not seen to run out her guns. A ship gone from the sea while she is shut in is answered of as before, by what she was called as the land hid her, and the deck cannot tell that anything became of her.

## 5. The cost shown (step 3)

`tools/sight_cost.py`, to be run again: two hundred ships about the Lizard, each looking once for every other, by the game's own function, with the land asked and with no ground to ask.

| | No land asked | The land asked | |
|---|---|---|---|
| counted (`--instructions`, valgrind) | 1,466 million | 2,038 million | **1.39 times** |
| by the clock, this machine at one hour | 218 to 222 ms | 373 to 395 ms | 1.7 to 1.8 times |

- **Lines asked:** 15,510 in the look, 78 a ship's minute. Each is 36,863 instructions.
- **Before step 2** is the first column but for fault 575's part, which is in both. On the join, without 575, the clock gave 213 and 218 ms with no land asked: 575 adds nothing it can show.
- **Where the clock's extra goes.** Of 154 ms added, 8 are the asking, with a ground that answers nought at once; 146 are the walk. A line takes 6.0 millionths of a second asked by itself, one after another, and 9.4 within the look. It is no slower by cold ground: a hundred lines repeated take as long as all of them in turn. So a third of the walk's time is lost by being mixed with the rest of the look. That the processor's own caches are the reason is likely, and not proved.
- **A scenario sailed** (`--day`), the merchant ship's, six hours, 34 ships: 169 s of the processor with no land asked and 145 s with it, to the same log. The difference is the machine's: the land does not show. The same for its 24 hours with 575 and without: 645 s and 695 s.

## 6. What 575 changes in a day of the trade

The merchant ship's scenario, 24 hours, 25 ships at the end, on the join and with each ship by her own sky and daylight: six ships end elsewhere, one by 21 miles (a cruiser on her station), the others by half a mile to six. One is engaging who was on passage, and one evades who kept her station. Our own log differs by nine lines, in the order of a minute's sails and in one sail sighted more.

## 7. The pins, old beside new

**None of the twelve days moves for 575, 554, 619 or step 2b** (sailed so before section 4 was built: 12 passed). For section 4's words six move, in the lines "is out of sight" and "is shut in behind the land" and in Mr Ray's report of one; every tick, kind and count the same.

| Day | The join | The bundle | Lines |
|---|---|---|---|
| the merchant passage | `2657ed1c316e7c06` | `d04e2882fc0c4bcc` | 19020, 20640, 26640, 46440, 104340, 126600 |
| the fake captain's merchant passage | `c1b2f9ec4f967a4f` | `7f90d2bce2b0a44a` | the same six |
| the schooner on an intent | `fb03b7c19be06a8b` | `a53c1fc2f3c250b3` | 20460, 22980, 27420, 50160, 112620, 112680 |
| the naval cruise | `aede08d46609ed01` | `2182c51077b213ca` | 10260, 14820, 20580, 23280, 42600, 102360, 112020 |
| the merchant hauls off from a privateer | `ffa9bd03f95016fa` | `9bf1ac5bdd40bf8a` | 57840 |
| the station to seaward, the stranger chased | `13a84c7dcab42a71` | `2a6050446a64e0c8` | 21180 |

## 8. Runs

Above the named successor of the third join (`7a24aaada`), Python 3.11, the slow ones in: each ship's own sky, sight, the director, the night signals and the signals, one water, the lookout, ships in sight, a sail by her name, the sail keys, the ship changed, the squadrons, the boats, the ground and the tow, the hails, both fights, the prizes, the facade's readers, friend and foe, the hulls, the dumb show, package 148's seats, the primer, the lead's guards, the twelve pinned days at the new pins, truth 77 and truth 7-149: **2767 passed, none failed.** Not run: the whole suite, Windows, and any test in a browser.

## 9. Left behind the line

- A launch lying on her oars by a ship at anchor goes off with a stated current, and nobody says so (the view's reader).
- A shower between two ships in clear places hides neither.

---

# The bundle's successor: what the readings and the answers told of a hidden ship

The view's reader's two musts on `888a5e5e9`, and what a search of every reading and every order's answer found beside them.

## 1. Mended

- **`the enemy` and `the range`** read of her as the deck last knew: what she was called; her range and her bearing while the lookout has her; and that she has struck only when it was seen (`lookout.known_struck`). In a fog they gave her true name, range and bearing. What a model's station is woken by is that same reading (`agents/harness.py`), and is mended with it.
- **Her name.** The guns' mark was called by her own name as soon as the lookout lost her, and so was a ship that fired on us unseen. The mark keeps the words the guns were laid by; any other is "the sail".
- **`take possession`** asks first whether anybody has her in sight, by name and with no name.
- **A captain by the rules** went to take possession of a ship whom nobody aboard had seen strike. He waits till it is seen.
- **The guns' mark that changed hands** unseen was told of at once. It is told when she shows.
- **By a name nobody has learnt,** the boat, `keep station` and the private signal are answered of a ship nobody has in sight as they are of a name that is no ship's. `keep station` on such a ship had steered for her true place.
- Her colours seen flying again, a ship may be seen to strike a second time.
- **What is fired at a ship nobody can see** (player B's must). The minute's line tells what went and at whom, "Two shot at a brig-sloop of war.", and neither the fall of the shot, nor what comes down of her, nor who falls to the marines. The data has none of it either. In the minute after she shows, the line is whole again. A spar that went while she was hidden has no line of its own when she shows.
- **Fire from a ship nobody can see** is told by what she was made out to be and the quarter it comes from: "A brig-sloop of war opens fire on us, abeam to starboard." No name and no range. The reply by the tables, with the cap full, is told so too (`combat/far_action.py`).
- **`send the boat to the brig`,** shut in, is answered as shut in, as `pull for` is. **One of ours out of sight,** a prize among them, hailed by her name is "out of sight", where it was "Nothing in sight answers".
- **A ship heard, or known by her light alone,** is no sail to the readings (the view's reader, on `63d103f94`). `the enemy` and `the range` took her range from a drum in the fog and from a lantern at two miles, and she was seen to strike by that lantern. A range and a quarter are given of a sail in sight; her colours, the fall of shot, what comes down of her and whose hands she is in are seen of a ship herself (`Lookout.sees_her`), and no light shows them. The same for the boat sent to her and for where a prize lies. A ship struck unseen is told, as she shows, by what the guns' mark was called, and not as "the sail".
- **She whose station is kept** is still found by the name she was kept by, when she is lost to sight.

## 2. Left, and listed

- **The guns' mark is held to the one rule for the land alone; in fog and by night it is the truth's** (`combat/action.py`, `target_of`). The guns and the small arms go on firing at a mark that the fog or the night hides, by her true place and range. The owner has said they should not: carried fault 686, below.
- **A member of our squadron out of sight:** the reading of the squadron, and the straggler's line, tell by the truth how far she is out of her station (`api/squadron_readings.py`, `_squadron`; `world/squadrons.py`, `_straggler_line`).
- **A prize out of sight:** how many of her prize crew are left, and whether she is in company, are the truth's (`api/prize_readings.py`, `_prizes`).
- **`hail the Renard`, typed at the prompt,** is answered of a sail where a ship is called so, and by the grammar of the hail where none is. A page and a station are refused at their door any name the deck has not had (`orders/signals.py`, `_names_a_sail`).
- **A boat pulling for a hidden ship** loses "the mark" as she ends her voyage with the ship unseen (player B).
- **The director** is served the truth, and is meant to be.

## 3. Player B's scene

At anchor in Carrick Road in a fog of a cable, a French brig-sloop engaged at a cable and lost by veering. She strikes unseen. Played on this tree: her name is in no line and no reading, `the guns` say "at a brig-sloop of war", no shot is told to have struck her, and her colours are told struck as she shows. Saved as she strikes unseen and carried on by all three roads, a quarter of an hour on is the same. A hail into that fog is still answered by a ship nobody sees: carried fault 681, above this.

## 4. Runs

Python 3.11, the slow ones in: a ship hidden and not told of, each ship's own sky, sight, both fights, the captains by the rules and away from their ships, boarding, the prizes, the director, the signals, the lookout, ships in sight, a sail by her name and her keys, the squadrons, the boats, the ground and the tow, the hails, the facade's readers, friend and foe, the hulls, the dumb show, package 148's seats, the primer, one water, the lead's guards, the twelve pinned days, truth 77 and truth 7-149: **2847 passed, none failed.** No pin is moved. Two tests added while it ran (the boat sent to a ship shut in, and our prize hailed) were run by themselves, and passed. Not run: the whole suite, Windows, and any test in a browser.

---

# The bundle's join with the trunk at its twenty-third merge

The bundle's successor (`63d103f94`, with the view's mend and the moved scene above it) and the trunk, with the view's reader's last must mended.

## 1. What met

- **In lines,** one place: `combat/action.py`, `_watch_changed_hands`, and the trunk's `give_up_the_mark`, which `disengage` shares. The trunk's function is kept. What the mark was called is taken before it, for the line that tells of it, and nothing is told of a ship nobody here sees.
- **In behaviour:** `disengage from` a mark that is out of sight, by her kind or her name, is answered "She is engaged with the merchant brig: say 'disengage' to leave off with her." The bare word leaves off with her. Left as it is.

## 2. One rule for a ship only heard, or seen by her light alone

No range at all, and no quarter, in `the enemy` and `the range`; not the ear's guess, said to be one. The lookout gives no distance of a drum or of a light, and the light is not known for hers, so a figure beside them would be the truth's. That she has struck is told of a ship herself in sight. (Section 1 of the successor.)

## 3. One assertion moved, old beside new

`tests/test_crews.py`, a station by kind: a French lugger thirty-five miles off, whom nobody aboard has seen or heard of. `keep station two cables astern of the Belle`, by her true name: old, the order was taken and the ship steered for her; new, it is refused as a name that is no ship's (the successor's section 1, by a name nobody has learnt). By her kind she was refused already, and is still.

## 4. Runs

Python 3.11, the slow ones in, on this join's code: the files of the successor's run, with the observer, the company moved, truth 7-320, the captains, the crews, between hulls, the hail from afar, the boat of a ship that is gone, `disengage` and the far fight's last list: **3156 passed, none failed.** Of these 1,015 passed on a scratch join whose code is this one's to the letter, and were not run twice. No pinned day is moved. Player B's scene in the fog, played with its save, as on the successor. Not run: the whole suite, Windows, and any test in a browser.

---

# Carried fault 681: a ship within hail whom the fog or the land hides

Above the bundle's successor. A ship within four cables was said to be within hail whatever hid her, with her course and her colours: a brig in a fog of a cable's sight, three cables and a half off.

- **Her captain hails whom he sees or hears** (the lead's ruling, 2 January 2027): by the one rule from his own masthead, or in a fog by our bell, drum or gun, the sum the lookout's ears go by already (`ships._sound_of`). Neither seeing nor hearing, the two pass unspoken.
- **Where he has us and we have not him,** he is a voice: "A voice hails us out of the fog, on the starboard bow: 'What ship is that?'", or "from behind the land". The record keeps whose it was; the line as it is sent has no id of hers, and no key. It may be answered as any hail may. It is the log's `hail.heard`, and a stand-by for a hail hears it.
- **As she comes in sight within hail** the line is said as it always was, once, without her hail again.
- **A letter is not lost:** where neither has the other, the ship that carries it keeps by us, and hails when she can (`Vessel._arrived`). By voice: "... she has a letter for the ship."
- **We hail whom we see or hear, too:** by a name nobody here has learnt, a ship unseen and unheard within four cables is not found.
- **On a clear day nothing is changed.** A ship whose captain sails her whole, near us, goes by his own lookout as before.

`tests/test_hail_unseen.py`; a save with a ship unseen within hail goes on the same by each of the three roads.

---

# Carried fault 686: no round at a ship that nobody aboard sees

By the owner's word, 2 January 2027: "Agreed, visibility should matter for aiming ... for now, I am also OK with simply not firing when a target is not in sight." Above carried fault 681.

- **One function says where the guns are laid,** `combat/action.py`, `aim_at`: where she is while the lookout has her by the one rule of sight, by night her light with the rest, and no land stands before her deck; and nowhere else. The great guns and the small arms take it, ours and every crewed ship's. It has no sum of its own.
- **She stays the guns' mark,** and is fired on again as she shows.
- **Two far ships** fight by the same rule: who has the other in sight fires, and who has not is silent, though she is fired on. Neither seeing, no round is fired.
- **What the deck is told** is in words it had: the lookout's line that she is out of sight or shut in, and, asked the range, "the mark is out of the lookout's sight". As the mark is lost, and only if the guns were firing at her of themselves in the ten minutes before: "The guns hold their fire: the mark is out of sight.", once (`action.mark_lost`; the lead's word, 2 January 2027). It serves for the land as for the fog. Where the land stands before the deck and her topsails still show to the masthead, the guns are silent and she is not out of sight: nothing is said until she is.
- **No round goes into a ship who is an enemy no longer** (the play reader's must on the join `798352957`: 82 rounds into a French corvette after she had struck in a fog, and 38 at a British brig after she was retaken). Out of sight there is no mark, and no round. Seen by her light alone she is a mark still, but not once she has struck or is a friend's again: no round is fired, and nothing is said of it. As she shows, what came of her is told, and the fire on her is held, before a round goes.
- **`disengage from the brig`,** the mark out of sight, is taken where the words fit what the mark is called.
- A gun fired by name, with the mark hidden, throws its shot into the sea, as with no mark.

`tests/test_guns_by_sight.py`: both ships in a fog and as it lifts; by night a mile and a half off, her light a mark and her hull none; the far ships, each way; a save by each road.

**Not built: rounds laid on where she was last seen** (the owner's further thought). The lookout keeps that place already, with its bearing (`Lookout.last_place_of`, now for a ship behind the land alone), and `aim_at` would give it. What is wanted beside it: the chance of a hit is worked by range and aspect for a ship that is where the guns are laid, and would have to be lessened, to nothing, by how far she truly lies from that place; a limit to how long it is fired at; a line for the deck, for shot that nobody sees fall; and a word of it in the captains' rules, who would fire so or not. The far fight would want the same.

**A ship that fires does not show herself by it.** By night the flashes of a far fight are told to our deck as far as fifteen miles (`far_action.FLASHES_SEEN_NM`), by a line of the log and no sighting. The rule of sight knows her lantern and her signals' lights, and not her guns. It asks for a ship's light in one place (`ships.light_has`), so a gun fired in the last minute could be a light there: a ship who opened fire would then be seen, and could be fired on. That makes new sightings by night, and is for a hash of its own.

---

# The bundle with 681 and 686 in it

The join `798352957`, carried faults 681 and 686 above it, and two verdicts on the join closed.

- **The play reader's must,** grave: closed by 686, in the section above, and held by a test that fires at a hidden mark after she has struck and after she has changed hands, in a fog and by her light alone, `fire as they bear` among the orders.
- **The view's reader's three orders.** By her light alone, two miles off by night, a brig whose name had been learnt was "beyond hail, 20.0 cables off", "two miles off, beyond a boat's pull", and "has not struck; her colours are flying". `lookout.unseen_by` asks now whether she herself is seen, as the readings do, and they are answered as of a ship out of sight. Within hail on a dark night she is seen, and is hailed. **What follows for our own consort,** two miles off by night, her lantern showing, played beside the trunk: `hail`, `send the boat to` and `take possession of` her are refused on both, the trunk telling how far she is and this that she is out of sight; signals, the station and the chase are answered the same on both. `pull for the Harpy`, from the boat, the trunk carried out and the rule refused: a boat pulls in to our own consort's light again (`lookout.light_of_ours`), as far as a lantern carries, and it is told nothing of her. A stranger's light is not known for hers, and her name finds nobody by it.

## Runs

Python 3.11, the slow ones in: the join's files, with a hail unseen, the guns by sight, the trials of package 144, the relations, the checkpoint and the world's orders: **3944 passed, none failed,** in two sittings on the same code, the first stopped by a limit of two hours. No pinned day is moved. Player B's scene in the fog with its save: both ships fall silent, and as the fog lifts they fight on, and she strikes in sight. Not run: the whole suite, Windows, and any test in a browser.

With the trunk at `230e2167a`, the mend of carried fault 704 and the consort's light in it: the boats, the tow, the ground, the hails, sight, each ship's own sky, a sail by her name and her keys, the signals, the squadrons, the prizes, both fights, `disengage`, the company moved, the observer, the crews, the captains, between hulls, the primer, the lead's guards, truth 7-320 and the twelve pinned days, slow ones in: **2896 passed, none failed.** No pinned day is moved.
