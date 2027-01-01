# VERDICT-53: 9c68a67f (`claude/ships-boat-files`): a hull for every boat of every ship

**NOT YET on 9c68a67fff744e2fe25fdfc2b8766178079b6b9a, for its tests only.** Four test files that count or list every ship's file are red, so Linux would be red at the stage (rule 11). **In the game I found no must:** every boat of all 21 ships is manned and pulls, and the ten ships that refused the tow now move. Read 1 January 2027, Python 3.11.18, Linux, beside the trunk at 24bb47386.

## THE MUST (TRIED): four test files not mended, 29 cases red

Each fails on a clean checkout of the hash. On the trunk every one is green.

| Test | Was | Now |
|---|---|---|
| `test_anchor_words.py`, `test_a_lateen_hull_is_one_by_her_rig_on_every_committed_file` | 26 files | 48 |
| `test_schooner_mast.py`, `test_the_guard_reads_twenty_six_files_...` (its name has the number, and `conftest.py` lists it) | 26 | 48 |
| `test_schooner_mast.py`, `test_only_the_neufchatel_of_the_fore_and_afters_has_a_course_reefed_by_the_gale` (not in my early word) | a list with 5 boats | 27 |
| `test_yard_level.py`: the rows, 22 cases; the table's own test; the treou test, two cases | no row for the new boats; 30 | 22 rows of none; 52 |
| `test_profile.py`, `test_the_hook_runs_the_nine_ships_modules_...` | 13 files, 5 of them boats | 35 and 27, and see below |

- **All but the last want only the new number, names or rows.** I put the first two numbers and the rows in a scratch copy, and those tests pass.
- **`test_profile.py` wants a new rule, not a number.** It holds that the tool's own files are all written before the ships' modules run. The boats by rule are written after the last ship, as they must be. With the counts mended it still fails there. Its end, that every file the tool writes is the committed one to the byte, must stay.

## 1. The files by rule (TRIED, READ): each is a boat
- **At a pattern's own length** the rule gives the pattern's depth, draught, mast and lug within 3%. The weight is the pattern's in four; for the 31-ft launch it is 17% less (3,750 kg for 4,500), because the draught is filed to a tenth of a metre and falls from 0.6 to 0.5 there. The five patterns' figures are not moved: only their words.
- **None is absurd:** 11 to 34 ft, 350 to 5,040 kg, 2 to 10 oars, a crew of the oars and one. In a calm they pull at 3.3 to 4.0 knots, the patterns at 3.4 to 3.6.
- **Edges:**
  - The 12-ft punt is the fastest boat under oars of any ship, 4.0 knots, and floats five men and herself on 420 kg with 12 cm of side.
  - The jolly boats of 12, 13 and 15 ft keep the 16-ft yawl's file, as the trunk had them. The polacre's 12-ft jolly boat weighs 1,000 kg, the cutter's 12-ft punt 420.
  - A barge pulls no better than a launch (3.44 and 3.41). Her file says her breadth is the rule's.

## 2. The ship's files (TRIED): only through the tool
I ran `tools/gen_ships.py` into an empty folder: 48 files, each the committed one to the byte. Each ship's file gains one `file:` line a boat and nothing else.

## 3. "The boat" (TRIED): what `go to the boat` and the tow take, with the way she makes towed in a calm, half an hour on

| Ship (her people) | Trunk | Hash | Tow, trunk | Tow, hash |
|---|---|---|---|---|
| bilander (9) | refused | long-boat | - | 1.10 |
| corvette (167) | refused | launch | - | 0.91 |
| hermaphrodite brig (130) | refused | long-boat | - | 0.88 |
| privateer schooner (40) | refused | long-boat | - | 0.98 |
| topsail schooner (40) | refused | long-boat | - | 0.98 |
| razee (330) | refused | launch | - | 0.62 |
| sixty-four (491) | refused | launch | - | 0.58 |
| seventy-four (590) | refused | launch | - | 0.54 |
| three-decker (877) | refused | launch | - | 0.38 |
| smack (8) | refused | boat | - | 1.08 |
| **polacre of war (71)** | **jolly boat** | **long-boat** | 0.83 | 1.17 |
| merchant brig (16) | jolly boat | the same | 0.74 | 0.74 |
| polacre (16) | jolly boat | the same | 0.80 | 0.80 |
| frigate (264) | launch | the same | 0.77 | 0.77 |
| brig (121), xebec (113) | launch | the same | 1.05, 0.99 | the same |
| cutter, lugger (30), two tartanes (34, 10), merchant xebec (18) | the boat | the same | 1.18, 1.16, 1.05, 1.05, 0.71 | the same |

- **One ship alone changes boats, the polacre of war,** for the better at the tow. For a visit her captain now has eight oars for four; the jolly boat is there by name.
- **No choice a captain would curse.** The frigate's launch for a visit is the trunk's. The bilander sends seven of her nine, in the only boat she has.
- **By name** every boat is as she was, or had for the first time: the second launch, the small cutter, the punt, "the cutter" for the first of them.
- **Edge:** with the merchant brig's long-boat already astern on her painter, `go to the boat` and the tow hoist out the jolly boat and leave the long-boat there. As on the trunk.

## 4. A boat astern (TRIED): now her own hull's drag
She was towed by a pattern's; now by her own. Over an hour and three quarters in a breeze, under easy way, the five ships I tried end within a few metres, the smack sixteen, of the trunk's place. The way she may be towed at moves with it: the smack's 5.4 knots to 4.4, the bilander's 6.7 to 5.7, the merchant brig's 6.7 to 6.0. The test's table says so; the builder's message to the lead might too.

## 5. The trunk's saves (TRIED)
Ten, in a calm: a boat away, towing, astern, and refused for want of a file, in four ships.
- **By checkpoint:** all ten open where they were and are the trunk's own ten minutes on. A boat with no file keeps none.
- **By the journal alone:** the merchant brig's boat and the frigate's are the same. Where the day differs (the polacre of war's boat is now the long-boat; a boat then refused is now manned) the load says it parted, and when.
- **With a boat astern in a breeze,** five more by the journal: four part by metres and say so; the corvette's ends at the trunk's place and says nothing.

## 6. The page (TRIED): nothing breaks, nothing false
All 22 new kinds, and three patterns, manned at the page, pulled, and put under the lug: each is named rightly, comes back, and the page throws no error. It draws no boat, and says "a boat under oars, with no rig to draw". (Under her lug too: older, and the later hash's.) **Edge:** now and then, as her captain leaves the ship, the page asks for the drawing of a sail no longer in sight and is answered 404. That is the trunk's own road (`askGraphs` in `app.js`), which asks again and shows nothing; I did not meet it in the trunk's tries.

## 7. The tests changed: each still protects what it did (READ, with plants)
- **The deck places, the two watches, the Diana's count, the towed table:** rows added or figures moved for the new files, nothing loosened.
- **The ships held to git (frigate, cutter, smack):** the helper takes out a boat's `file` only where the old file had none, says whose, and the rest must be equal. Plants: a launch's `tons` changed in the frigate's file, and the smack given the 16-ft yawl's file, were both caught.
- **A boat with no file:** the barge refused, and the bilander's stand-in, are kept by taking the file away, as an older save has it. Plant: a new file put among the stand-ins, caught.
- **The new file, `test_boat_files.py`.** Plants caught: "the boat" as the first on the list; a half of her people for a third; a boat's `file` line lost.
- **A boat by rule changed by hand** (1,470 kg to 1,500) is not caught by the new file, but is by truth 7-185 in `tests/test_known_truths.py`, which writes every file again with the tool.

**Run here:** the boats', the tow's, the deck places', the Diana's, the frigate's, the cutter's and the smack's files: 454 passed. The tests of 58 more files that read every ship's file, each new boat's cases among them: 1,258 passed, 1 skipped, and the 29 red. `tests/test_known_truths.py`, the truths that read every ship's file and those that name a boat: 44 passed.

## Edges in the words
`boats.py` still says "the five patterns" at its head, and "eleven ships of today" have a boat with no file, above the stand-ins. Both are now only of older saves.

**Not checked:** the pinned days; an officer's or a consort's tow by these boats; the sea that swamps them (fault 222, not in it); the whole suite.

Probes: `reader/probes/p57/`.
