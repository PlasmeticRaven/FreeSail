FAIL: a ship hove to is told "she lies to by ..." while she goes astern for good, with no order named (the lugger in every wind from 20 to 45 knots), and `1945f697` leaves that as it was; the four red tests of `96785262` are mended there, the rule under sail is sound, and both old musts are mended.

Read and sailed: the stage `501a4bfa` (hash `96785262` on the trunk `7ae86f64`), beside a worktree of the trunk. Python 3.13, not 3.11: this machine's 3.11 has no numpy.

## In plain words

- **Under way in a gale, the words now work.** On 612 roads with ten ships, `reduce sail` and the orders it names led each ship to her end. No order named was refused, and every `scud` named ran her before the wind.
- **No lateen ship under way was left going astern** for as long as 100 seconds, on 372 roads by the wind, reaching and running.
- **Hove to, the words are not yet true.** `reduce sail` tells the lugger she "lies to by the jib, and the mizen holds her head up" while she goes astern at up to four and a half knots, for as long as she was watched. It names no order. `take in the mizen` would free her.
- **Four tests that pass on the trunk fail here.** No player is harmed by the cause, but it cannot be merged red.
- **Nothing else has moved.** Six shipped scenarios are the same line for line, and a seventh differs in four lines of wording.
- **The three rulings asked for can go the builder's way.** One of them leaves a gap in what the player is told (SHOULD 1).

## MUST

### 1. Four fast-tier tests are red on `96785262`. OBSERVED. MENDED on `1945f697` (its section below)
- `tests/test_orders.py::test_table`, the rows `[brig: shorten sail]`, `[frigate: shorten sail]`, `[cutter: shorten sail]` and `[schooner: shorten sail]`.
- All four end in "Could not shorten sail: she has no sail set." They pass on the trunk and on `c8934de7`, and fail on `96785262` itself, so the merge did not cause it.
- **Cause:** the refusal with no sail set is new. The table's stand-in ship has no sail set, and its stand-in runner used to accept a reef of a furled topsail.
- **In play nothing is lost:** the brig, the cutter, the frigate and the topsail schooner with no sail set are refused on both trees.
- **Least mend:** give those rows a ship with her topsails set, so that they still hold how many reefs are started (3, 1, 1 and 2). Do not turn them into refusals: that would give up the count. Someone other than the mover passes them.
- The report says the fast tier was left to the push check, and does not mention these.

### 2. Hove to, `reduce sail` says "she lies to by ..." of a ship that does not, and names no order. OBSERVED
**The lugger, the plainest case.** Plain sail in 15 knots, `heave to`, twenty minutes, then the wind given; `reduce sail` till it is refused.
- Every one of the 36 such refusals I met said it: 20, 30, 35, 40 and 45 knots, seeds 7 (steady), 1, 2 and 3 (gusts), hove to before the gale or in it.
- 35 knots, seed 7, second 443: "... she stands under the jib and the mizen, which it leaves on her; she lies to by the jib, and the mizen holds her head up." She lay 86 degrees off going 4.1 knots astern, and the same half an hour later.
- 20 knots, seed 7: 86 degrees off, 2.4 knots astern, the same half an hour later.
- **What serves her:** `take in the mizen`, then `scud`. Four tried (35 kn seed 7; 20 kn seed 1; 40 kn seed 1; 30 kn seed 2): she filled each time, and `scud` then ran her 163 to 167 degrees off at 5 to 8 knots. `scud` alone is refused her, and `wear ship` left her going astern in both cases tried.

**Not the lugger alone:**

| Ship and wind | What is said | What she does |
|---|---|---|
| coastguard tartane, 35 kn, seed 7, hove to before the gale | "she lies to by the jib and the topsail, and the mainsail and the mizen hold her head up", at every `reduce sail` | an hour: 79 to 100 degrees off, 1.3 knots astern in the mean |
| cutter, 40 kn, seed 7 | the like, with no order named in any of 23 refusals from 20 to 45 kn | 60 degrees off, 1.8 knots astern; at others of the 23, up to 4.9 knots ahead |
| polacre, 45 kn, seed 1 | the like | 3.2 knots ahead in the mean, 40 to 102 degrees off |
| polacre of war, 35 kn, seed 7 | the like | 2.0 knots ahead in the mean |
| brig, 35 kn, seed 2 | "she lies to by the main topsail; 'take in the fore topsail' takes it in." | 88 degrees off, 3.5 knots ahead; that order given, 109 degrees off at 4.5 |

- **The game contradicts itself on the polacres.** In the same hour the watch says "Out of her lie on the starboard tack: ... 'Fill away' fills her".
- **Why a must and not the heave-to's fault alone.** How she lies is the trunk's: the same ship goes astern there too, and that can wait. The sentence is this package's own. I sailed the lugger in 35 knots, seed 7, on `c8934de7` too: its words named `reef the mizen`, then `take in the mizen`, and she was sailing at 900 seconds. Must 2's mend took those words away, and here she goes astern to the end. So she is left in trouble with a false comfort and no way out, which is the measure the package was given.
- **Cause:** `storm.lies_by` and `holds_her_to` read the heave-to's record and never how she lies. `test_must_2_...` and `test_a_fore_and_after_hove_to_...` check the record too, so they pass.
- **Least mend, words only:** in `beyond_the_list`, say "she lies to by ..." only when she does (her head and her way read, as the watch's own line reads them). Otherwise say how she lies and name what serves:
  - lugger: `take in the mizen`;
  - coastguard tartane, both polacres, cutter, brig: `fill away`, which had each sailing within twenty minutes in the one state I tried of each (the trader polacre and the polacre of war among them).
- Hold it by a truth that reads her head and her way, not the record.

## SHOULD

1. **The line that names the way out is lost when the gale takes the jib first. OBSERVED.** Polacre, starboard tack, 45 knots, seed 5, gusts, her fore lateen in by the player's order. The jib splits at second 79. She goes astern from 107 for 1,148 seconds, and two `reduce sail`s are accepted in that time with nothing said of it. The trunk does the same for 1,142. That line hangs on the hands taking the jib in. Least mend: say the same orders when the jib she was left with splits.
2. **`scud`'s last line is not held by any test between 90 and 135 degrees, or for sternway past the beam. OBSERVED** by planted fault 6 below. Least mend: one case ending there.
3. **A tartane hove to when the gale comes still has her jib in before her mizen. OBSERVED.** Tartane, 40 knots, seed 7: given `reduce sail` every ten minutes she goes astern from second 605 for 1,751. She was told at 356 "'Wear ship' fills her", and that serves (260 seconds astern in all, then 7.7 knots). The trunk is the same. The claim "never goes astern" is of a tartane under way.
4. **`wear ship`, named to a coastguard tartane fallen out of her lie, did not always serve. OBSERVED.** 45 knots, seed 1: given at once, she was astern for 2,495 of the hour. It served in the other nine of the ten cases I obeyed it in, though in 45 knots the tartane was astern some twenty minutes of the hour first. It belongs with the heave-to's fault.
5. **The brig under plain sail as the gale strikes lies in irons a long time with no order named. OBSERVED.** 35 knots, seed 1, by the wind: `reduce sail` every ten minutes has her sailing at 1,445 seconds; worked more slowly, 2,774. The motion is the trunk's, second for second.

## MAY

1. `_named_serves` in `tests/test_shorten_sail_refusal.py` now takes a reef as done if a sheet has parted, where it wanted the sail set. Name the one ship it is for.
2. The tartanes' second refusal is pinned as either of two endings; each ship's own could be pinned.
3. The brief says the station gale's digest moves for two reworded refusals only. That is true against `c8934de7`, not against the trunk (point 6).
4. Over 40 knots a standing `shorten sail` sets storm canvas on a ship lying at anchor. The trunk does it on the brig and the tartane; the polacres now do it too.

## The nine points

**1. The two old musts: mended.**
- (a) Both polacres from 40 knots are led to the fore storm staysail alone, each order done. The storm line no longer hides what stands.
- (b) Hove to, the fore lateen is kept. What is said there is MUST 2.
- The later ones are mended on every road sailed. No ship was told she scudded while she did not: 434 `scud`s given to copies at the refusals that named it, all past 135 degrees and going ahead.

**2. The rule: it holds.** Seeds 7 steady and 1, 2, 3 in gusts of 0.3; 20, 30, 35, 40 and 45 knots.

| Roads | How many | Orders named and given | Refused | `scud` named | Failed |
|---|---|---|---|---|---|
| Six lateen ships under way, three points of sailing | 372 | 1,167 | 0 | 227 | 0 |
| The same, hove to before or in the gale | 240 | 348 | 0 | 128 | 0 |
| Brig, cutter, frigate, lugger under way | 240 | 1,268 | 0 | 73 | 0 |
| The same, hove to | 160 | 213 | 0 | 6 | 0 |

- The two xebecs' files were taken from `claude/pkg-90-xebec`, since they are not on this tree.
- No refusal fell back to the list's words, and none went in a circle.
- Lateen ships under way: no stretch astern of 100 seconds. In 45 knots there are shorter ones, up to 3.0 knots, in the first order.
- Square-riggers and the cutter: long stretches as the gale strikes (SHOULD 5).
- At anchor's edge (just weighed, at anchor with sail set, coming to anchor; six ships, 35 and 45 knots): each order named was taken, and `scud` was not named at anchor.

**3. The tartanes: the claim holds under way.** 120 roads, three points of sailing: no stretch astern of 100 seconds. Hove to first it does not hold (SHOULD 3).

**4. For the lead's ruling.**
- **(a) The storm staysail in the fore staysail's place: confirm it.** Eight ships, 42 and 45 knots, that staysail alone forward, kept against not kept. The hermaphrodite brig is astern 1,621 seconds kept and 788 not; in gusts 1,617 and 787. On seven others keeping it gains less than 60 seconds on the longest stretch. The one gain is the polacre in 42 knots: 1,707 seconds in all against 1,019.
- **(b) The lone jib taken in by the hands: confirm it, with SHOULD 1.** The 25 minutes is true: polacre, 40 knots, seed 7, 1,503 seconds. She is told what serves in 13 of 18 gales (both polacres, 35 to 45 knots), and obeyed there it ran her every time; in the other five, 42 and 45 knots, the line never came (SHOULD 1). It is far better than the trunk: in 35 knots the polacre is astern 4,954 seconds there and 137 here.
- **(c) The reduction taking a ship out of her heave-to: it is the trunk's.** Brig in 35 knots (steady and gusts), razee, seventy-four and frigate in 45: the same end, the same second and the same canvas on both trees. The brig falls to 90 to 95 degrees off at 2.7 to 3.4 knots. She is sometimes told "hove to no longer". Where she is not, `reduce sail` says she lies to: MUST 2.

**5. Not met, by leave: the table is confirmed.** Both tartanes, 20, 30 and 40 knots, five states of canvas, 60 cases.
- With her topsail in she lies to, but for 40 knots in gusts. Under plain sail she does to 30 knots steady; in gusts at 30, and in 40, she falls out of it.
- With her jib in she goes astern about a knot, and to 20 knots is told "Hove to". With her great lateen and topsail in she is told "Hove to" in every wind while going astern, up to 1.6 knots in 40.
- **For a player it is a nuisance, not a trap.** Where it fails she is told within ten minutes, and the order named then had her sailing in all but one state (jib in, 40 knots in gusts, both ships: 35 degrees off, a knot astern). It can wait for the later hash.

**6. The pins.** Below.

**7. Other ships and other days.** Same seed, the trunk against the stage:

| Scenario | Hours | Lines differing |
|---|---|---|
| lesson-lee-shore, lugger-roscoff, smack-falmouth | 6 | none |
| gate-5a-day, naval-cruise | 12 | none |
| first-passage | 3 | none |
| gate-5b-passage-schooner | 16 | four, words only: three waits "which waits for hands", and "Veered to fifty-nine fathoms." without "brail up the spanker", which she has not got |

- **Saves:** four made on the trunk in 42 knots with orders in hand (brig, cutter, polacre, tartane) load and replay to their own end tick.
- The brig and the cutter end in the same state, words apart. The polacre and the tartane sail otherwise from their first `reduce sail`, as the report says they will.

**8. `tests/conftest.py`.** It adds 31 names to the slow list and 6 to the every-hull list. Every name is a test new to this branch, no name is lost, and outside the two lists the file is identical. No other test is found, dealt or run otherwise.

**9. Faults planted.** Eight, one at a time, in a separate worktree:

| | Fault | Caught by |
|---|---|---|
| 1 | storm staysails counted as sails that bear her off | `test_in_a_gales_gusts_...[polacre-40-14]`, `test_a_jib_alone_forward_...`, `test_her_last_jib_stays_...` (slow) |
| 2 | hove to, only the sails she lies by kept | `test_a_tartane_told_to_heave_to_...`, `test_a_tartane_hove_to_keeps_...` (fast); `test_a_fore_and_after_hove_to_...` (slow) |
| 3 | the tartane's mizen not first for a loaded jib or a storm sail | `test_the_tartanes_great_lateen_...` (fast); `test_a_tartanes_mizen_comes_in_...` (slow) |
| 4 | "may split" never said | `test_a_last_jib_already_drum_tight_...` (slow) |
| 5 | `scud` named with one knot of way | `test_the_refused_heave_to_names_...` (fast) |
| 6 | `scud` said to run her from 90 degrees, sternway or not | **nothing**: not these two files, nor every test in the suite named for `scud` |
| 7 | only the aftermost sail named | `test_a_lateen_ship_going_astern_...`, `test_a_wear_given_up_...`, `test_the_lugger_in_irons_...` (fast) |
| 8 | the kept jib's way out not said | `test_a_last_jib_at_its_limit_...` (slow) |

## The pins

- **`TRIAL_STATION_GALE_DIGEST`: passed.** Both days sailed whole: `ae39c66eeca93425`, 1,749 lines, on the trunk; `1a2908e3c931ca17`, 1,750 lines, on the stage; the same way and heading at the end. What differs:
  - six refusals reworded (11763, 15060, 25124, 28800, 41880, 50040), of which 28800 and 50040 are this hash's;
  - one refusal more (38935);
  - three waits reworded (51559, 56026, 57874).
- **The three tartane pins: passed.** They are not on the trunk; old is `c8934de7`.
  - Truths 7-741 and 7-742, old: "the mainsail, the topsail close reefed and the mizen; 'reef the mainsail' reefs it.", then `reef the mizen`. New: "the mainsail and the topsail close reefed; 'reef the mainsail' reefs it.", then `take in the topsail`.
  - The reduction in `test_lateen_gale.py`: her mizen left set before, taken in now.
  - All three still hold what stands and that the order named is done.
- **The other digests this branch moved** (stranger, thick, gate 5b schooner, 5c cruise, 5c merchant, 6a intent, 6a captain): the 5b schooner's four lines I saw myself. The others I read and did not sail, so I do not pass them.

| File | What the changed assertions held, and hold | Given up |
|---|---|---|
| `test_anchor_words.py` | the order named for no way, in two winds; now four, and by rig | nothing |
| `test_canvas.py`, `test_driver.py`, `test_orders.py` (storm jib) | an unbent sail refused; now with the shift that serves, word for word | nothing |
| `test_orders.py` (four `shorten sail` rows) | the count of reefs started | **red: MUST 1** |
| `test_heave_to_guard.py` | the full guard unchanged; a short one added to the fast tier | nothing |
| `test_known_truths.py` | digests, as above | nothing seen |
| `test_lateen.py` | "the spanker" said where there is none; now nothing said | nothing |
| `test_lateen_whole.py`, `test_polacre.py` | the tack's warning; now with the order that serves | nothing |
| `test_lying_to_canvas.py`, `test_words_and_waits.py` | the waits' words; now what the hands are truly at | nothing |
| `test_tack_reading.py` | `box her off` serves; now `brace sharp up`, with closer figures. That `box her off` also served is no longer sailed there | nothing that is named |
| `test_agents.py` | a chapter's size, 11,480 to 11,750 | nothing |

## Run

- `test_shorten_sail_refusal.py`, `test_lateen_gale.py`, `test_sweeps.py` and `test_rig_words.py`, slow with fast: 269 passed.
- The thirteen files of point 6 but `test_known_truths.py`, fast tier: all passed but the four of MUST 1. Of their slow tier, 109 chosen by the changed tests' names: passed, the station gale among them.
- The fast tier of the other 38 test files that name these orders or `scud` (`test_known_truths.py` left out): 3,551 passed, 1 expected failure.

## Added at the lead's word of 08:28: what else "she has no sail set" changes

**In short: nothing a ship does is lost, nothing raises where it used to pass, and the refusal is right. The four rows keep their whole catch if the table's ship is given her topsails first.**

**Every ship, every state. OBSERVED.** `shorten sail` on all 24 files, 21 states of canvas (bare; topsails, plain sail or all of it loosed, sheeted, in the gear, goose-winged or blown out; going up at 3, 60 and 300 seconds; `furl all` at 30 and 200), in 10, 34, 36 and 45 knots: 2,016 cases on each tree.

| Trunk | Stage | Cases | What they are |
|---|---|---|---|
| the same outcome and the same work | | 1,914 | |
| refused | taken | 32 | the two polacres: her fore storm staysail in 45 knots (must 1's mend), or her mizen lateen loosed |
| taken | taken, with more work | 20 | the polacres' storm staysail, the tartanes' mizen |
| **taken** | **refused** | **50** | below |

- **23 of the 50** are `furl all` in hand, every sail in the gear. On the frigate, the cutter and the tartane, followed to the end, the trunk's order waited and then failed: "Could not reef the fore topsail: The fore topsail is furled; it must be set to be reefed." The refusal is the better answer.
- **The other 27** have the royals left in the gear, a state I forced. The brig brought down by her own orders did not come to it, and is refused on both trees.
- **At bare poles** the trunk refused already in the list's words, up to 40 knots. It took the order only for the table's stand-in runner, which does not ask whether a topsail is set.
- **Loosed or going up** is not "no sail set": the order is taken as before.
- No case raised anything but the refusal.

**Each caller, at bare poles, both trees:**

| Caller | Trunk | Stage | Where the refusal goes |
|---|---|---|---|
| A standing order at sea: brig 35 kn, cutter 36 | refused | refused | One `order.rejected` line, routine, said once a watch for each reason. The next order after `then` is given. OBSERVED |
| The same, polacre 45 kn | refused | **taken**: fore storm staysail set | OBSERVED |
| A standing order at anchor: brig, polacre, tartane, 35 kn | refused | refused | the same line, with no `scud`. OBSERVED |
| The same, 45 kn | brig and tartane set their storm canvas at anchor; polacre refused | the same, and **the polacre sets hers too** | OBSERVED (MAY 4) |
| The rules captain's own order, and his entering "hove to for weather" (frigate, station gale day) | refused | refused | He goes on; an hour later the same sail, heading and way on both. OBSERVED |
| Three stations through the door's `submit_order` (captain, officer of the watch, sailing master) | refused | refused | Returned as the answer. OBSERVED |
| A world order to a far ship (`ship "Nancy": order shorten sail`) | taken | taken, the same words | It never reads this code at far detail. OBSERVED |
| The signal to the convoy to shorten sail | made | made | OBSERVED for the making; I did not see a near ship obey it |
| The director | | | Its orders to ships are world orders, as above. INFERRED |
| A near ship's captain, and a routine | | | They give through `World.submit`, which catches the refusal and returns `order.rejected`. INFERRED from the code |

- **Nothing comes out of the tick,** and no routine or plan was seen to stop.
- **One small change in the log. OBSERVED:** a standing order's refusal is said once a watch for each *reason*, and the reason now names what stands. As her canvas changes, it is said again. That is the station gale's one line more (38935).
- **A wake:** the refusal stays a routine line of the same kind, so I expect none new. INFERRED; no model or agent was run.

**My judgement.**
- The refusal is right for a ship with nothing set. There is nothing to shorten, the words are true, and in a gale at sea they name `scud`.
- **The four rows, given their topsails first, pass unchanged. OBSERVED** on both trees: three, one, one and two `reef_square`, "Not done" still in the frigate's. They catch what they caught, on a ship that could really be given the order.
- Set the topsails and not all plain sail: with plain sail the topgallants come in too, and three of the four counts would have to move.
- **Worth adding:** one row each for the ship with no sail set, refused in these words, so that both halves are held.

## The new hash, `1945f697` (the lead's word of 09:03)

Read on the stage `8151dcf6`. Against `96785262` its game files differ by one comment in `data/evolutions/scud.yaml`, and its tests by `test_orders.py` and `test_tartane.py`. No code moved, so everything above stands for it but MUST 1, which is mended. **MUST 2 stands.**

### 1. `tests/test_orders.py::test_table`

| Row | |
|---|---|
| `frigate: shorten sail` | PASSED |
| `schooner: shorten sail` | PASSED |
| `cutter: shorten sail` | PASSED |
| `brig: shorten sail` | PASSED |
| `frigate: shorten sail (nothing set)` | PASSED |

- **As strong as before.** The counts (3, 1, 1, 2), the evolution and the words are the same ones, now asked of a ship that could be given the order. The whole file: 727 passed. OBSERVED.
- **The state is one the game comes to. OBSERVED.** The frigate, the topsail schooner, the cutter and the brig, `set the topsails` from bare poles and twenty minutes: exactly the group's sails are set and no other. `shorten sail` then reefs the same three, one, one and two, with "Not done" in the reply.
- **The new row holds the refusal.** Faults planted, each in a separate worktree:

| Planted | Rows that fail |
|---|---|
| the refusal taken out whole | `frigate: shorten sail (nothing set)` alone |
| only the refusal with no sail set taken out | the same alone |
| the topsails' reef taken from the list | the four mended rows, and `test_shorten_sail_on_a_ship_under_all_sail` |
| always refused | the same five |

- So the old catch is kept and a new one gained. One ship holds the refusal, which is enough: the words are the same for every rig.

### 2. `tests/test_tartane.py::test_her_heave_to_asks_what_she_carries_and_hove_to_under_plain_sail_she_lies_to`

**PASSED as a pin of the words as they are.** It holds what it held (refused, saying what she lacks), and the clause added.

**The sentence is not true in the state the test sets. OBSERVED.** Tartane, 15 knots, seed 7, her great lateen and mizen set, 37 degrees off and 1.1 knots astern:

| | How she lies |
|---|---|
| Told | "'take in the mizzen lateen' lets her pay off, then 'scud'." |
| Mizen in, 400 seconds | 38 degrees off, 0.7 knots astern |
| Ten minutes more | 37 degrees off, 0.6 astern: she has not paid off |
| `scud`, given then | "Could not bear up: she has not paid off, and lies 37° off the wind, going astern; 'take in the main lateen' lets her pay off, then 'scud'." |
| Both given | 165 degrees off, 2.6 knots, scudding |

- The same in all six tries: `scud` given at once or after ten minutes, seed 3, 25 and 36 knots, and the coastguard tartane in 15.
- **Cause, INFERRED from the code:** `lets_her_pay_off` names the sails abaft her foremast. Her great lateen is on that mast, so it is counted as bearing her off, while it stands near the middle of her and holds her in irons.
- **SHOULD, not a must.** She is told a wrong thing first and the right one second, within a quarter of an hour or so. The trunk named nothing. It is known and carried (fault 218).
- **Least mend:** for a tartane going astern under her great lateen with nothing forward of it, name both lateens, then `scud`. That pair is what served six times of six. When it is mended this pin must move again, and should then be followed by sailing.

### The question of 08:28

My sweep was done and pushed before this word came: it is the section above. **One place the refusal now fires where the order used to be taken:** `furl all` in hand and every sail in the gear (23 cases). On the three ships followed, what the trunk took there failed when its turn came, so nothing is lost.

## Not checked

- The whole suite; the pinned long days of `test_known_truths.py`; the tests over every hull outside the four files.
- Python 3.11 and Windows.
- The other ships of the twenty-four beyond those named here, and the boats.
- Loading a trunk checkpoint as such: the saves were replayed from their journals.
- `reduce sail` with the helm shot away or masts gone.
- Whether `take in the mizen` serves the lugger in 45 knots, or `fill away` the polacres in every wind.
