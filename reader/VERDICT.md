FAIL as it stands, for two small musts: the view never moved the game in anything I sailed, but a page is served a stranger's gun calibres, displacement and mast condition before her people could know them, and a stranger's nation first shown at sunrise is told as routine, so a waiting station sleeps through it.

Read at 2ae7b70e (`claude/pkg-135-sea`) against 333590d3; Linux, Python 3.13, 4 cores. The game's side only.

## In plain words

- **Looking does not change the game.** With the picture off, on, or asked for all the time, the same game was sailed, saved and replayed.
- **The page is told too much about other ships.** A sail the lookout can only call "a ship", two miles off, is sent to the page as forty guns with every calibre, her weight and her stability. The page needs none of those figures to draw her.
- **One event can be slept through.** A ship first met in the dark, with no colours up, hoists French colours at sunrise. The log calls that routine, and nobody waiting for "she hoists her colours" is woken.
- **Many pages reading at once slow the game's clock but do not stop or bend it.**
- **If a fault ever happens inside the clock, the game freezes and says nothing.** The page still says it is running and still takes orders. This is older than this work.
- **No test I ran would notice if the picture began to change the game.** I made it do so on purpose, and the nine test files I tried all passed.

## MUST

### M1. Another ship's drawing and state give her books, not what is seen
- **Where:** `freesail/api/viewer_ships.py`, `drawing` (`/api/sail/<key>`, and the graphs handed to the painter) and `_rig` (the snapshot's `ships[].snap.spars`). New in this range.
- **What I did:** read the payload in shipped scenarios after two minutes, beside the lookout's words.
- **What I saw (OBSERVED):**

| Scenario | The lookout knows | The page is served |
|---|---|---|
| `squadron` | "a ship", two miles, `made_out` 1 | 40 guns: long 18-pounders, long 9-pounders, 32-pounder carronades; 1,270,000 kg; GM 1.3 m |
| `squadron` | "a brig", two miles, `made_out` 1 | 18 guns: 32-pounder carronades, long 6-pounders |
| `encounter` | "a brig", three miles, `made_out` 1 | 4 long 6-pounders |

  So a page tells the brig of war from the merchant brig when her people cannot.
- **Her spars' `condition` too (OBSERVED):** I set a crewed cutter's mast to 61.5; at 4,508 m the page was served `condition: 61.5`, with `state: "sound"`. Her shot holes are held back past 1,500 m, but a hidden wound in a mast is not.
- **Why the test passes:** `DRAWING_FIELDS` is an exact set of the top level only. It looks at nothing inside `guns`, `hull` or `spars`.
- **Least mend:** filter one level down, by exact sets, for another ship only. Leave out of `guns` at least `name`, `kind_words` and `pounder`; of `hull`, `displacement_kg` and `gm_m`; of `spars`, `rating_kn` in the drawing and `condition` in the snapshot. A search of the client finds no use of `pounder`, `displacement_kg`, `gm_m` or a spar's `condition`. `kind_words` is used once, in the words shown for a gun (`client/projection.js:4871`), which needs a plain word for another ship. `kind` and the lengths are drawn from and must stay. The test should hold the nested sets.

### M2. A stranger's nation first shown at sunrise is routine, and is slept through
- **Where:** `freesail/world/lookout.py`, `_colours_changed`: `if by_hour and (shown is None or last in (None, shown))`. From 689216f0 and c54f2e8b.
- **What I did:** a crewed French cutter whose colours were too far off to read until after sunset, then made out with none flying; then `colours_by_the_hour(rising=True)`. I called the sunrise and did not sail the whole night.
- **What I saw (OBSERVED):** `routine colours.hour The cutter hoists her colours at sunrise: French colours, the tricolour.` None of the events "her colours change", "she hoists her colours" or "she hauls down her colours" matched it. It is the first time anybody aboard has had her nation.
- **Why it matters:** `last` is None because no colours of hers were ever seen, and the code treats that as "the same colours again". On the trunk her colours fly all night, so this could not arise. The owner's word is that a false-alarm wake is better than a slept-through event.
- **Least mend:** `last == shown` for `last in (None, shown)`. I made that change in a copy: the 46 fast tests of `tests/test_signals.py` pass. Add this case as a third to `test_another_nations_colours_hoisted_by_the_hour_are_news`.

## SHOULD

- **S1. Nothing I ran holds the rule "a window and never a hand".** OBSERVED. In a copy I made `viewer_ships.ships` draw on each of the game's random streams. `first-action` watched for 1,500 s then gave 193 log lines for 194, another digest. These passed all the same, fast tests: `test_ships_in_sight`, `test_view_payload`, `test_seaway`, `test_server`, `test_coast_in_sight`, `test_pictures`, `test_parity`, `test_painter`, `test_picture_gl`. *Mend:* one test that sails a scenario with a crewed ship in sight twice, once with a snapshot, a drawing, the coast and a picture asked throughout, and compares the log's digest and the save.
- **S2. The clock's thread has no guard.** OBSERVED, older than the hash. See point 3.
- **S3. The log says no gun was fired, and the next ship hears it.** OBSERVED. In fog with her guns secured: ours, "No gun fired for the signal (three guns, two quick and one slow): no gun of hers is cast loose to fire it."; theirs, `signal.read`, "The cutter fires three guns, two quick and one slow: to tack." On the trunk the other ship hears it too, but nothing there says it was not fired. The new line makes the contradiction plain. *Mend:* a fog hoist is heard from its first gun fired (`Hoist.guns_fired`), or the line says how the signal was passed. This changes play, so it is the lead's to rule.
- **S4. The sun is served by night and in thick weather, when nobody can see it.** OBSERVED. `World.sun_served` gives the bearing to a degree and the altitude to a tenth at every hour. Sixty minutes of it from ten at night in `squadron`, fitted to the sun's known path, gave her latitude within 1.6 miles and her longitude from the starting meridian within 1.0. By day at Roscoff over ninety minutes: 4.9 and 1.4 miles. The report already tells the lead that patience beats the rounding (step 3's questions, item 4), and the figures are the lead's ruling. I did not find the night or the fog weighed there. *Mend, if ruled:* below about 18° under the horizon serve one fixed value; when the sun is hidden, a coarse one.

## MAY

- **The coast for a model's picture is read under the World's lock** (`painter._paint_for`, `_coast_read`), so the clock and every page wait for it. With a stand-in canvas at Roscoff it added 1.2 s the first time and 0.4 s after. Only with `--picture webgl`. The page's own ask reads outside the lock. OBSERVED.
- **Each page's ask reads the coast anew.** One answer kept for a tick and a hull would serve every page.
- **Her range is served to a decimetre** where the lookout estimates (3,558.2 m beside "two miles"). The parity table declares the true place as the picture's alone, so this follows the ruling; whole metres, coarser with distance, would draw the same.
- **A stale reference:** `tests/test_view_payload.py`, `test_the_webgl_view_reads_neither_ship_x_nor_ship_y`, still names a test that is gone (point 7).
- **The pilot's coast fixture** has its licence beside it, but `docs/references/Charts.md` does not name it as a second copy of the heights.

## The eight points

**1. Does the view move the game? No, in all I sailed (OBSERVED).**

| Run | Off, and asked for throughout |
|---|---|
| `lugger-roscoff`, `first-action`, `squadron`, 3 hours each | the same log digest, save and place |
| `first-action` 1 h, `lugger-roscoff` 50 min, with seats' WebGL requests built between ticks (stand-in canvas) | the same |
| the same two across a checkpoint, the coast just read | the same |
| `first-action` across sunset, 40 min, checkpoint within | the same |
| the watched saves of `first-action` and `lugger-roscoff`, replayed to 3,600 s | the same as the unwatched |

A comparison of the whole state, field by field, over 10 to 15 minutes found only the reckoning's own lazy notes: the log-line's interval (`_log_interval_h`), an entry `_doubt`, and the order of one table. 1e2280c5's claim holds in what I ran. The salt was fixed for these runs: it is drawn at random and written into the save, by design.

**2. The clock and the readers.**
- **Reading:** the page's ask takes numbers under the game's lock and reads outside it; `_BLOCKS_LOCK` is never held while a tile is read, and nothing under it asks for the game's lock, so I found no two orders. The snapshot and the drawings are made under the game's lock, so a reader sees whole ticks. The chart's two caches each have a lock.
- **Trying to break it, over HTTP at Roscoff:** the clock lived in every run, and the log and her place were those of an unread game.

| Readers | What happened |
|---|---|
| none | 1,200 ticks in 27.8 s; longest stop 5 s, at the start |
| 1, without rest | 900 ticks in 25.3 s |
| 12, without rest | 252 ticks in 35 s; longest stop 17 s; a coast took 8.5 s on average |
| 3, every other coast raising | the clock unharmed; that ask answered 500 |
| 3, each coast 3 s slow | the clock unharmed |
| 2, each drawing made 1 s slow under the lock | the clock waits: 252 ticks in 35 s |

  The readers shared the game's process, so these are worse than a browser would be. A drawing takes milliseconds in truth. The player is told nothing of a slow clock.

**3. Section 9 is confirmed (OBSERVED).** With a made fault in `World._tick_chart` at tick 30:
- the thread ends with a traceback on the server's own window, and nowhere else;
- the page gets no further message, and `/api/state` still answers 200 with `running: true`;
- "go" answers 200 and does nothing; `start()` does not start it again, since the dead thread is still held; a tick by hand is a 500;
- orders are still answered, accepted and journalled; the log has no word of the fault;
- the save and the checkpoint can be written from part of a tick, with no word of it. Taken up, that one sailed on alike in the few figures I compared; that is luck and not a promise;
- the console has the same bare loop (`ui/console.py`, `_clock_thread`), and a model standing by is never woken, for no tick comes (both INFERRED, by reading).

**The least sound guard** is the builder's, with three things added: catch the exception around the whole of `_tick_owed` (`_tend` and the unattended check are in the same thread); set a "held by a fault" state that go, tick, orders and save all refuse in words; and serve it in the driver's state so that a seat's tools say it too. The hash did not make this worse: 22da1930 closes the one new way in.

**4. What is served.** M1 and S4 are the findings. Names, ids, colours, holes, flags and guns' loads were right in what I read: the cutter's name and id were nowhere in the snapshot. The coast at night keeps to the lookout's rule. The grids' origin comes from the salt by hull and band (read, not attacked); the latitude to a few tenths of a degree that they still tell is said in the report.

**5. Signals and guns.**
- **With no signal gun, the game does change, by her colours alone:** down at sunset, up at sunrise, and hoisted for a shot by night. That is ruled and pinned.
- **A signal's gun touches nothing of her readiness:** loads, guns run out and counts were the same before and after. It takes no powder, which the report says (fault 120).
- **In fog at quarters** the trunk also fired a gun to leeward by a gunnery order; that is gone, as dd5d4a71 says.
- **An enemy** may do nothing new. The new notable line `signal.unfired` is added to games where a signal is made with the guns secured.
- **What no longer wakes:** another ship's colours moved by the sun. That is right for the same colours again and wrong for M2. A strike stays urgent.

**6. The core, with no page open.**
- `world.py`: the sun worked once a minute, the colours looked at each tick, signals' guns fired. `chart.py`: the lookout's rule moved into a function, its figures unchanged. `sun.py` adds and changes nothing older.
- **Trunk saves:** three made at 333590d3 (one across sunset) replay here to their own end, 3,000 of 3,000 ticks, and their checkpoints are read and sail on. The lines that differ are the captain's private signal, which names no ship now (the keys'), and the two colours lines at sunset.
- **Settings:** the trunk's defaults are read whole. A section left empty crashed on the trunk and is refused in words here. A `view` part this build does not know is refused too, and the harbour then falls back to every default, so a file from a later build would lose the player's settings for that session; ignoring an unknown part with a word would be kinder.

**7. The tests.** The nine game-side files I ran whole with their slow tests: 233 passed.

| Planted, one at a time | Caught by |
|---|---|
| the view draws on the game's random numbers | **nothing I ran (S1)** |
| another ship's guns served with `loaded` | `test_her_guns_are_served_as_an_eye_sees_them_and_her_rounds_as_they_are_fired` |
| her true name served | `test_her_name_is_served_only_as_the_lookout_has_made_it_out`, and one more |
| ships out of sight served | `test_a_ship_out_of_sight_is_not_served_nor_her_drawing`, and seven more |
| the coast by night as by day | `test_by_night_the_coast_is_served_as_the_lookout_sees_land_by_night` |
| a block put away twice | `test_two_readers_of_one_block_at_once_keep_one_entry` |
| the sun's altitude to a hundredth | `test_the_sun_served_holds_through_its_minute_and_moves_only_on_the_minute` |
| a signal's gun taken from a loaded gun | `test_a_fog_signal_fires_its_own_guns_and_a_gun_to_leeward_ordered_alone_is_as_it_was` |
| an unfired signal never told | the same, and two more |
| false colours not hauled down by the sun | `test_her_colours_come_down_at_sunset_and_go_up_at_sunrise_as_they_were` |

- **Removed:** one, `test_a_true_place_planted_in_the_snapshot_does_not_move_the_sun`. It held the page's stand-in sun, which is gone; the served sun has its own tests. I do not count it a catch given up.
- **Weakened:** the lateen's tack and peak on the good hand (the report puts it to the owner; the drawing's side); the pilot's land points, up to two of 1,599 now allowed one cell off (reported).
- **Skipped or marked to fail:** none of the old ones. New browser tests skip where there is no WebGL2.
- **Pins moved, trunk to tip** (read from the diff, not sailed again by me). The notes give the lines of her colours by the hour for all of them, and one order's words by the keys as well for the first:

| Pin | Lines | Digest |
|---|---|---|
| `TRIAL_STATION_STRANGER` | 819 to 820 | 77e6037f2107c3f8 to ebef78a326bbf017 |
| `TRIAL_STATION_GALE` | 1749 to 1750 | ae39c66eeca93425 to eee052c5279e5ab0 |
| `TRIAL_STATION_LEE_SHORE` | 1591 to 1592 | not asserted |
| `TRIAL_TRADE_STRANGER` | 1354 to 1355 | 0b1dc5860e8812ab to b19cdf22cb1015db |
| `TRIAL_TRADE_THICK` | 429 to 430 | ef35633f381e890a to 874691eb314a7cdd |
| `GATE_5A_DAY` | 683 to 685 | 1ff738c8bf48ed2d to e51b6cee436d8eae |
| `GATE_5B` | 753 to 754 | 6a9b0a33e23385b7 to 462777cb2aaf14fe |
| `GATE_5B_SCHOONER` | 791 to 792 | 12b707c5f095cb57 to d0a0c74f5501b439 |
| `GATE_5C_CRUISE` | 2274 to 2278 | 3072cf0b83a8bee2 to feb705e62627619f |
| `GATE_5C_MERCHANT` | 3151 to 3153 | 9af0040e9721e5bb to 4ff726816de47480 |
| `GATE_6A_INTENT` | 2111 to 2113 | bf2abd9170d3c4b6 to c67b8d961428b7ef |
| `GATE_6A_FAKE_CAPTAIN` | not pinned | 9753920965f6a76c to 3765b77fc3728c71 |

**8. The fixture.** Heights adapted from Copernicus DEM GLO-30 (WorldDEM-30), two tiles; its land and coast lines from the game's chart (EMODnet 2024, CC BY 4.0; GEBCO 2025, public domain). By the licence's words as the repository keeps them, adapting and distributing are free, with the notice, the liability sentence and the same terms passed on. The licence file carries all of these, and its Article 7 and notice match the repository's copy where I compared them. The three sources are credited in the chart's manifest and `data/charts/heights/LICENCE.md`. I did not read the provider's own document.

## Not checked

- The page's drawing, any picture by eye, and the browser tests but for the fast ones of `test_picture_gl` and `test_painter`, which passed here.
- The pinned long days and the whole suite; a night sailed whole from sunset to sunrise.
- A real model at a seat, and a seat's picture taken inside a tick with a real browser.
- The grids attacked for her place; the harbour's new game taken up while readers ask.
- Windows and Python 3.11: all runs were on 3.13.
- The merge with today's trunk.
