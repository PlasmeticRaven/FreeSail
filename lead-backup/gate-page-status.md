# Gate m8a: the page checked against the build (wtFive at 0e08d291)

By reading only; nothing was run. Commits marked "in" were checked with `git merge-base --is-ancestor`. "CF n" is entry n of the trunk's CarriedForward-M7.md; "Engine", "View", "Chart" and "Xebec" are docs/design/Report-Package90-Engine, -Package135, -Package147 and -Package90-Xebec. Test names show that a test exists, not that I saw it pass.

Not in the build: package 138's a4345a44 and its later tips, the prize (7fbb8f06), the planner's guards (c0d051d3), 139, 149.

## A. What is new

1. **Lying in her port: IN THE BUILD.** af57885a in. The page's remainder (a road too shoal for her) is right.
2. **Fault 161: IN THE BUILD.** 453ba644 (the lead's 10350184 cherry-picked): `_cache_lock` on both caches of world/chart.py; tests/test_chart_two_readers.py. The view's half is in with step 9 (View section 9).
3. **Fault 137 and the words: IN THE BUILD** (3978faf4). tests/test_shorten_sail_refusal.py: `test_reader_2_reduce_sail_given_again_chooses_the_next_lateen`, `test_must_2_a_polacre_hove_to_keeps_what_she_lies_by_and_is_told_it`, `test_the_refused_heave_to_names_what_puts_her_before_the_wind`. Storm canvas: tests/test_lateen_gale.py `test_38_7_...`; the frigate's storm mizzen: tests/test_driver.py. The bilander's "topmast staysails": orders/resolve.py, step 2a. CF 137 still ends "Not mended until that hash is named again and passes"; nudge 412 has the pass. I did not find a test for each other ship's storm sail.
4. **The xebec: IN THE BUILD** (11b9f969): data/ships/xebec.yaml, merchant-xebec.yaml. Weighing: `test_xebec_2_at_her_weighing_no_jib_is_named_and_she_is_got_under_way_under_her_lateens`.
5. **Fault 160: IN THE BUILD** (X-9, fbef42f4). tests/test_lateen_trim.py. Nudge 418: both xebecs came round 94 of 94, none of 64 before. A tack ordered with the wind abaft the beam now luffs ANY ship up first (Engine, last section).
6. **The sails' keys and `follow`: IN THE BUILD** (3cf8c2c4). api/sail_keys.py; `FOLLOW_REFUSED` in ui/server.py; `--follow` in ui/console.py; tests/test_follow_out_of_play.py. Also in: `engage`, `chase`, `lay her aboard` are refused for our own consort.
7. **The chart: IN THE BUILD** (10058c32, 5b38584c). Bas 3.6 m at the datum; Aix 8.7 m, 7.1, 13.6; the 74 and three-decker berthed in 8.7 m. "Four named marks" is step 2b-i alone (Pendennis, Drake's Island, the Star Castle, Brest's castle). Step 2b-ii also moved fourteen marks and added five at Bas (Chart, "The marks moved").
8. **The view: IN THE BUILD, one part not by default.**
   - Note 1: `test_the_land_keeps_its_shape_as_she_moves`. Note 4: `test_a_whole_lateens_reef_lies_along_her_yard`. Note 7: `test_another_ships_colours_moved_by_the_hour_say_so_and_wake_no_station`.
   - **PARTLY: a seat's picture.** Drawn by the new view only if the game is started with `--picture webgl`; otherwise today's picture (server.py; View sections 1 and 10).
   - The page's view is also asked for: `?view=webgl` on the address; key g turns it off and on when the cursor is not in the order line (client/app.js; nudge 416).
9. **The outside door: PARTLY.** Leftovers and closing: in (aa6c7220). Fault 169: in; `test_a_way_out_sent_beside_a_held_call_is_taken_at_once_and_the_held_call_ends`. **Effort per door: NOT IN THE BUILD** (CF 157): built at 1fe3ba77, reverted at 7db4a6cb; settings.py gives neither command-line door an effort. The `--effort` in harbour.py belongs to the API door.
   - **The Claude command-line door: IN THE BUILD** (dad5a8ed; agents/claude_cli.py). One real seat ran on the owner's machine on 22 December, on 64356088, started by the ships session (nudges 412, 417). Later commits had stand-in runs only. Not tried on the real program: `stand_down`, `opt_out`, `ask_owner`, other stations, a running clock.
10. **Package 138: PARTLY.** On the trunk: 3a9231a9 (stations replay to their own end), f2a710bd (the words), c9a70ff2 (a checkpoint after a boarding). **Fault 148 STILL SO:** a loaded game saved again and loaded again can double a visiting station's orders; and a game with stations from another build, loaded and saved again, can part at its first act. core/world.py still uses the process-wide `STATION_ACTORS`; no truth 7-997 in tests/.
11. **Faults 163, 177, `decline the pilot`: NOT IN THE BUILD.** `Vessel._ship_target` (world/ships.py) still falls back to the player's ship. `decline the pilot` exists as before and does not say whose boat she is.

## B. Known before you start

| Fault | State | Evidence |
|---|---|---|
| 170 | STILL SO | captains.py still stops at "the same headland again: no way round by this rule". The guards are not in either, so the game's own captain can still go ashore on a line he has said crosses the land |
| 168 | MENDED | 2d66906f, merged 834c1245 |
| 135 | STILL SO, the remainder | CF 135 |
| 153, 154 | STILL SO | no mend recorded; `_masters_tide` still used |
| 163, 174, 172, 173, 165, 164 | STILL SO | no mend recorded or found; `_senior` still never asks if the officer is aboard |
| 167 | STILL SO | placed after the gate. I did not check each of the nine lines |
| 155, 156 | STILL SO | `_casualties` still takes the first fit; 149 not in |
| waking (139) | STILL SO | 139 not in |
| 175, 176 | STILL SO | placed after the gate |
| 186 | MENDED | orders/signals.py line 473; tests/test_sail_keys_orders.py line 320 |
| 182 | STILL SO | the page's remedies stand in CF 182 |
| 185 | MENDED | truth 7-1023. Two hours in 30 knots: frigate 1,665 m left alone, 958 with `veer cable`, 327 with `let go the small bower`. 196 and 197 mended too (Xebec section 52; X-9) |
| 207, 208 | STILL SO | Engine, the 96785262 section's carried list |
| 215 | STILL SO | no change to his rules found. Whether X-9 alters "three of five": could not tell; no later sailing found |
| 217 | MENDED | `like_to_miss_stays`, read by `put_about_choice`; `test_217_a_xebec_with_no_main_is_worn_off_a_lee_shore_and_told_why`. 70 wears of 72 came round |
| 213 | STILL SO, one part CHANGED | the cure was taken back and the refusal's words stand. But a tartane kept full and by in 8 to 30 knots now heaves to on 216 roads of 216 (168 before) |
| 218 | STILL SO | Engine: "stays carried" |
| 190 | STILL SO | the sixteen are now marked as demonstrations (9867d80c) |
| 221 | STILL SO | 7fbb8f06 not in; its reader failed it on three musts. Keep it on the page with the two-order remedy |
| 159 | STILL SO | two `skipif` marks on tests/test_downloads.py |

**No number:**
- **The lateen's low clew: CHANGED, mended in part.** The yard still swings. By the owner's yes ("Yes, the foresail fix by raising the clew by about half a metre is fine.") a clew is never let below the height it is cut at (ed8d4e2f). Polacre's fore: 1.68 to 2.15 m at 60 degrees of sheet, 1.29 to 2.15 at 85. The xebec's fore gains too; the tartane does not.
- **`give chase`: STILL SO.** orders/navigation.py steers one course when given.
- **A game with a model seated loads by replay: could not tell in general.** A checkpoint may hold a seated station (`Harness` is in core/checkpoint_names.py). Replay is still the road after a drafted book (204), for a save by a station's own door (223), and for one made while lateens are being shifted (nudge 418).
- **Leeway: STILL SO.** freesail/physics is unchanged since 834c1245.

**New faults the walk may meet:**

*At sea*
- **191:** a schooner under her own captain can go ashore in Carrick Road in a southerly wind. No remedy given.
- **248:** left to her own captain a ship is cast away on the Isle of Bas from the north-east (12 of 12); does not arrive at Morlaix; at Dartmouth anchors in the Range. Serves: bring her in by hand. **Walk step 3 asks for that approach.**
- **247:** the lookout gives the Roche Piguet's bearing when she is under water. Serves: turn by the English Castle. (Her English name now answers.) A bearing asked aboard is by compass. Going east at the shipped seed: Castle on 090; when the Isle Verte bears 122, Pierre Blanche on 112; east when the Castle bears 042. Another seed can put her ashore on these.
- **228:** told "she will float as it makes" near the top of the tide, she may not.
- **243:** in `prize-home` the frigate can swing on to the Black Rock (one seed).
- **203:** an anchor ordered after `get under way` may be let go under sail.
- **244, CHANGED:** in 7 or 8 knots a tartane is refused a tack she could make; the refusal now names `wear ship`.
- **245:** in three states of a ship out of her lie in a gale, no sure order is named.
- **233:** the King's xebec under `scud`, wind right aft, is warned over and over. Serves: `steer two points to starboard`.
- **230:** a wear ordered the moment a tack ends goes into irons. Serves: five minutes to gather way.
- **180:** "Scudding before it" can be said of a ship going astern. The words' follow-up worked on `scud`; whether all of it is cured, could not tell.

*The view*
- **242:** rocks and islets the grid lacks are not drawn (Eddystone, Longships, Gull Rock, the two churches of Bas). Twelve marks are low or gone from afar and jump at about 1.1 miles (Mewstone, Drake's Island, Mount Batten among them).
- **246:** the xebec: mizzen yard through the after bulwark, pendant through the main sail, stern platform and beak not drawn, pale specks.
- **193, 194:** the wale ends square; orange stubs at yardarms.
- From two miles the marks of Bas are hard to tell from the shore (View section 21).
- "A first passage" has no coast; the console shows one failed load. **Walk step 1 says "nothing on the page errs".**

*A model seated*
- **232:** a save from the page wakes every seat.
- **239:** "show the officer's journal" gives it to every model aboard.
- **231:** a station changing hands can show another's notes.
- **216:** a seat on a lost ship waits in silence.
- **250:** apparent wind and "eight bells" read oddly.

*Saves*
- **226:** a game saved before milestone 5c's end may open and then stop.

*Mended, so not for the page:* 181, 188, 196, 197, 205, 209, 214 (words that name what serves; why square rigs are caught aback stays carried), 217.

## C. Rulings

- **Item 4, the lateen's reef: SETTLED.** They differ. The oblique reef along the yard is built, by the owner's word of 22 December, "For the reef, we can go with the "along the yard" for lateens." (View section 10; pictures `s9-10-lateen-reefed-...`). The record (packages' file, line 15389) held it as relayed "until the owner confirms it to me"; I found no such confirmation. The xebec has no reef band.
- **Item 5, tab and notice: IN THE BUILD, two words loose.** client/harbour.html lines 497 and 498 and tools/bundle.py `licences_readme` name Puertos del Estado, eOceanic (crediting the UK Hydrographic Office), visitMyHarbour, bateaux.com, Ifremer, Figaro Nautisme, Jersey, Concarneau's museum. No leave is claimed (`test_no_leave_is_claimed_to_a_player`). But "cited and kept" is said of Puertos del Estado alone, the others being "to be resolved if it ever goes commercial"; and "other works" are left to the repository, so not each source is named.
- **Item 13, Brest: MOVED, AND A PERIOD PLAN HAS SOUNDINGS.** data/ports/brest.yaml: 48.3848 N 4.4961 W. Bellin 1773: a brasse and a half at the mouth, three within. Built 3.9 m at the datum, mouth 1.4, joined to the Bay; limit 15.4 feet. A frigate floats with 0.6 m; a 74 grounds by 1.2. The pilot's words still say "the ships of the line moor in the Penfeld".
- **Item 14, the waters:** 25 waters joined; none stopped for want of a source. Six stretches rest partly on judgement: heads of the Percuil, Lynher, Laira and Stonehouse creek; the last mile to Truro; Sutton Pool. Time, by commits: step 4 closed 00:16 on 22 December; waters built 01:48; readers' findings mended 12:53; tip 16:26. About sixteen hours, credits and readings included; no stated cost found.
- **Item 16, more heights: NO PROPOSAL FOUND.** Only sizes (Chart, A7): whole chart 177 to 218 MB, likeliest 182; channel-mid 4.7 to 5.8, channel-east 10.9 to 13.6, biscay-north 5.5 to 6.9, strait 1.2 to 1.5. CF line 367: the lead proposes the order.

## D. Not in this build

All five **CONFIRMED NOT IN**, as far as reading shows: I found no code for sight cut off by the land or the land's shelter, and no merge of 78a or 78b; View section 10 puts loosed against set after the gate; marks and dangers wait for the owner's yes (ruling 17).

**Heights:** the manifest gives them to two regions: channel-west (48 to 51 N, 7 to 3 W, with 1-second harbour pieces) and, in mediterranean-west, Cartagena's piece only. East of 3 W none is built.

## THINGS THE PAGE SAYS THAT ARE NOW WRONG

1. **Line 35, the pilot's boat, letters and convoy (163, 177):** not in. Move to "not in this build". Ruling 12's "built before the gate" is wrong too.
2. **Ruling 12 and ruling 27, "the two guards of this gate":** the guards (c0d051d3) are not in.
3. **Line 33, effort per door, "medium unless you say otherwise":** not in; reverted.
4. **Line 34, saved games:** true of a first load of this build's own save. Fault 148 stands for a game loaded, saved and loaded again.
5. **Line 80, the low clew "is not mended":** mended in part, with the owner's yes.
6. **Line 78, `put her about` (217):** mended; strike.
7. **Line 75, the dragging advice (185):** mended; strike "accepted and then dropped". The dragging itself (182) stays.
8. **Line 73, hailing by a false name (186):** mended; strike.
9. **Line 68, to and fro between two marks (168):** mended; strike.
10. **Line 74, the chart "not yet merged", "back with its builder":** it is in the build. Its figures agree with the chart's report.
11. **Ruling 13, the mooring "in a hole", four fathoms, a metre round it:** no longer so; two fathoms, joined to the Bay, a frigate's berth. The choice offered there falls away.
12. **Ruling 4:** already chosen and built; ask at most for confirmation.
13. **Line 32, "a seat's picture drawn by the same view":** only with `--picture webgl`. Ruling 2 should say both views are asked for today.
14. **Line 31, "four named marks":** true of one step; fourteen more moved, five added.
15. **Line 17, the Claude door:** it is in. Say the one real seat was started by the ships session on the owner's machine, on an earlier commit.
16. **Line 79, the tartanes:** add that kept full and by, to 30 knots, she now heaves to.
17. **Line 23, "only the first is merged":** out of date.
18. **Line 84, "a game with a model seated loads by replay":** too broad; see B.
19. **Ruling 5's last lines, "name each source ... say the figures are cited and kept":** looser than the tab; see C.
