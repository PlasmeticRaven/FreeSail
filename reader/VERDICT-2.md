PASS WITH FINDINGS: both my musts and the three findings raised or ruled on are mended where I named them, and I found no new must; four shoulds remain, the first two being her colours served a little before the lookout has them, and a twilight sun that still gives her place within about a mile.

Read at 92170387 (`claude/pkg-135-sea`) against 2ae7b70e; Linux, Python 3.13, 4 cores. The sails' keys left alone.

**For the lead first:** `tests/test_window_and_never_a_hand.py` is in the slow tier. A fast run of that file runs nothing ("1 deselected"), so your 1,050 did not try it. I ran it with `--slow`: it passes, and it catches.

## In plain words

- Another ship is no longer sent to the page with her guns' names, her weight or her hidden wounds.
- A nation first seen at sunrise now wakes whoever waits for it.
- There is a real test now that looking never changes the game. I broke that rule five ways; it caught the four that touched her log or her sailing.
- Guns that were not fired are not heard.
- After sunset, and before dawn, the page can still work out where the ship is to about a mile, from a sun nobody can measure.
- When the clock meets a fault, the player is now told, and can save.

## My findings, by letter

| Finding | State | By my own try |
|---|---|---|
| MUST 1, another ship's books | **Cured** as named; two things can still be reckoned (below) | OBSERVED |
| MUST 2, colours first seen at sunrise | **Cured** | The same cutter: `notable colours.changed`, and both "her colours change" and "she hoists her colours" match it. The old condition put back fails the new case. OBSERVED |
| S1, a window and never a hand | **Cured** | Plants below. OBSERVED |
| S3, guns not fired are not heard | **Cured** | Ours says "No gun fired for the signal ..."; the next ship's log has no word of it, with the guns secured and at quarters. Put back as it was, five cases fail. OBSERVED |
| S4, the sun by night and in thick weather | **Partly** | Night cured. Twilight and the squares' edges are not: S-2, S-3. OBSERVED |
| The settings, `Charts.md`, the stale reference | As the report says, by reading and by `test_settings.py`; not tried by hand | INFERRED |

**MUST 1, my cases again.** In `squadron` and `encounter`, `name`, `kind_words`, `pounder`, `displacement_kg`, `gm_m`, `rating_kn` and `condition` are all gone. The brig of war's and the merchant brig's drawings now differ in the number of guns, which ports have one, three ports' places by a tenth of a metre, and the launch's kind and length. An eye close by could tell all of those.

**One level further down, what can still be reckoned:**
- **Her calibres.** Across the 24 ship files there are 18 different gun outsides (length, breech, muzzle, to the millimetre), and each belongs to one calibre only. The 32-pounder carronades of the "brig" two miles off are still there for whoever keeps the table. You ruled the outsides stay, and the report says this plainly. See the first may.
- **Her underwater body, roughly.** The drawn stations go down to the keel: summed, they give the cutter 106 tons (her books 106), the corvette 449 (470), the frigate 1,448 (1,270), the brig 303 (413).

## MUST

None.

## SHOULD

**S-1. Her colours are served before the lookout has made them out.** OBSERVED; there since step 6, and I missed it in my first reading.
- **Where:** `freesail/api/viewer_ships.py`, `FLAGS_M = 4_000.0`, used in `_seen`. The lookout reads colours at 2 miles, 3,704 m (`COLOURS_MADE_OUT_NM`, `freesail/world/ships.py:108`).
- **What I saw:** at 3,824 m the lookout has `made_out` 1, `nation` None, "a cutter, standing to the southward". The page is served "French colours, the tricolour".
- The 4,000 m is the pilot's distance by your nudge 203, so I do not call it a must. It is a nation not yet made out, all the same.
- **Least mend:** serve `flags`, `hoists` and `dressed` where her `made_out` is 2 or more, and drop the distance.

**S-2. The sun in twilight gives her place.** OBSERVED.
- **Where:** `freesail/core/sun.py`, `served_to_her`, between the horizon and `SERVED_NIGHT_DEG`.
- **How closely,** fitted from what is served alone, 25 places at each line; her run by log and compass taken as known, longitude counted from the meridian she began on:

| What is fitted | Minutes | Latitude out, middle and worst | Longitude out, middle and worst |
|---|---|---|---|
| June dusk, 0 to 7° under, at rest | 60 | 0.8 and 2.0 miles | 0.6 and 1.9 |
| June dusk, at 6 knots | 60 | 1.0 and 2.2 | 0.7 and 2.1 |
| December dusk | 51 | 0.6 and 2.6 | 0.4 and 1.3 |
| its first five minutes alone | 5 | 2.6 and 7.9 | 2.1 and 5.8 |
| behind cloud at noon, inside one square | 60 | 34 and 53 | 21 and 39 |

- In the game itself, `squadron` from ten past eight in the evening, 50 minutes: 0.1 and 1.0 miles.
- **For the weighing:** a clear forenoon hour gives as much (0.8 and 0.6 miles in `squadron`), and that is as you ruled it. So twilight adds nothing on a clear day; it is a sun no eye can measure, which is the ground S4 stood on.
- **Seven degrees is right for the night's edge.** The builder's reason for not using 18 is sound.
- **Coarser steps cure it poorly:** at one degree of altitude and five of bearing, 12 and 12 miles; at two degrees, 40 and 38, and the light would then move in jumps.

**S-3. The hidden sun's squares have edges at known places.** OBSERVED.
- **Where:** the same function, `middle`. The squares are counted from the equator and from the meridian she began on.
- **What I saw:** in fog at 49.999° N the page is served 126° and 54.6°; at 50.001° N, 128° and 53.4°. By the function alone, a ship going north at 8 knots sees the sun drop two degrees in one minute at 50.001° N: her latitude to a cable or two, and a jump in the light. 50° N lies in the Channel. The other edge is the meridian every game begins on, so a ship that starts in thick weather crosses it at once.

**What I would serve, for S-2 and S-3 together:** whenever the sun is under the horizon or hidden, the sun as seen **from the place by her own account**, which the page is served already (`reckoning.lat_deg`, `lon_deg`). It then tells nobody anything they have not got, moves smoothly, needs no squares, and a mile of error in the account is a sixtieth of a degree of sun, which nobody can see. Keep the fixed value below 7°. Where a world keeps no account, the scenario's own place. I have not built or tried this. If the squares stay, their edges should be drawn from the salt and held past the edge, as the coast's bands are.

**S-4. Another ship's roll tells of water in her.** OBSERVED in the arithmetic, on the ship files; not in a flooded ship at sea. See question 1.
- **Where:** `freesail/api/viewer_ships.py`, `ships`, `roll_period_s`.
- **Least mend:** work the served period from the file's own stability (`hull.spec.gm_m`), so that it is the same for every ship of her build.

## MAY

- **Her guns' outsides to a tenth of a metre until she is made out** (`made_out` 3): it would blur most of the calibres where an eye could not measure them. The builder would have to look at the picture.
- **The window's test does not see everything.** It holds the log, the save, her place and the random streams. A look that only left a note in the ship (`ship.extra`) passed. A comparison of the two checkpoints' contents, less the reckoning's lazy notes, would see it.
- **Say in the window test's file that it is slow,** or give it a shorter fast form, so that nobody takes a fast run for a pass.

## The four things not yet passed

**1. The roll to the half second.**
- *Of war or a merchantman?* No. The game's pairs share their figures to the hundredth: brig and merchant brig 7.08 s, the two tartanes 5.92, the two schooners 5.86, the two polacres 5.86. The period cannot part them at any fineness.
- *Deep or light?* Cargo does not touch the stability in this game, so no.
- *Water in her: yes.* The stability falls with loose water, and the frigate stands at 8.24 s, a hair under the step at 8.25. Half a centimetre of loss turns her served 8.0 to 8.5. The brig turns at five centimetres; the cutter, the corvette and the seventy-four hold at ten and have turned by twenty. A ship far gone would show it to an eye; half a centimetre would not.
- *Her stability itself:* the half second leaves 0.97 to 1.19 m for the cutter (1.10) and 0.91 to 1.04 for the brig (0.95).
- *What would not tell:* the dry period, S-4.

**2. Her flash and smoke.** What is served is one number a round, `smoke`, to a tenth. It tells no more than the outsides do already. Alone it is coarser: 0.8 is an 8- or a 9-pounder long gun, or a 32- or 42-pounder carronade; most long guns have a size of their own. It is served only once she has fired, when smoke is there to see. Passed.

**3. Truth 7-147.** Passed.
- *Before, it protected:* a signal in fog goes by gun and not by flag, in the 1796 book's words, is told once, and is heard, read, answered and obeyed by a brig two miles off who cannot see her; and a bell at anchor is heard within the mile.
- *Now:* every one of those assertions stands. It asks one thing more, that no `signal.unfired` was said. The setting was untrue before: her guns were all shotted, so none had fired.
- *Planted, each red:* a fog signal never read by ear; no signal gun fired by the game.

**4. The clock's guard.** The same made fault at tick 30 (OBSERVED):
- **The page:** `running: false`, and `driver.fault` with the words: stopped, by a fault in the game and nothing you did. The clock's thread is alive, at tick 29, the last whole second.
- **"Go", a tick by hand, an order:** "go" and the tick answer 200 with that same state, and the clock does not move. The order is answered with the words, `clock.stopped`, urgent.
- **A save:** written, and says it is the game as it stood at the last whole second. No checkpoint beside it. It loads by replay and sails on to tick 89 as a clean game does, log and place.
- **For the owner:** `saves/freesail-fault-seed7-tick30.txt`.

## Planted, one at a time

| Fault | Caught by |
|---|---|
| `ships` draws on every random stream (S1 again) | the window's test |
| the coast's asking turns her by a ten-millionth of a radian | the window's test |
| the painter writes a line in her log | the window's test |
| a look adds a millionth to another ship's way | the window's test |
| a look leaves a note in `ship.extra` | **nothing** (a may) |
| unfired guns heard again | `test_a_signal_in_fog_is_heard_by_the_guns_fired_and_by_no_others`, five cases |
| the old condition of must 2 | `test_another_nations_colours_hoisted_by_the_hour_are_news[never by day]` |
| the roll to the hundredth | `test_her_roll_is_served_as_an_eye_times_it` |
| a fog signal never read; no gun fired by the game | truth 7-147, both |

## What I ran

- With their slow tests: `test_ships_in_sight`, `test_signals`, `test_signal_guns`, `test_sun`, `test_window_and_never_a_hand`, `test_view_payload`, `test_settings`: 177 passed. Truth 7-147: passed.
- **The two known failures.** Truth 7-284: the same here, it asks for Python 3.11 and finds 3.13. The picture's budget: passed here, with nothing else running.

## Not checked

- The clock's guard beyond the lines above; the sails' keys; the lateen's yard and reef, and any picture by eye.
- `test_clock_fault.py`, `test_server.py`, `test_orders.py`, `test_in_world.py`, the browser's files but for the budget's test, and the whole suite.
- The moved pins; Python 3.11; Windows; the merge with the trunk.
- A real model at a seat when the clock stops.
