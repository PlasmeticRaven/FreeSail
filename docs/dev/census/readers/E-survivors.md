# E: the survivors of pass 2

Source: census/trial2.csv (46 lines, 44 data rows, when the read started and again at the end). Its header names commit 41c740a5; `git diff 82053599 41c740a5 -- freesail tests` is empty, so line numbers are trunk's. Each mutant's `before` text was checked against the file at its line and column (all 17 match).

Read (17): not reached M010, M066, M081; lived M014, M018, M072, M039, M052, M029, M071, M078, M080, M084, M085, M032; timed out M013, M036.

---

## Not reached

### M010: freesail/physics/sails.py:1561
- before: `return SHEET_LOAD_FRACTION * force_kn` (the `d is None or d.side_sign == 0.0` guard in `_sheet_load_kn`)
- after: `return (SHEET_LOAD_FRACTION / force_kn)`
- Equivalent: **yes**. `_sheet_load_kn` has a single caller, `_apply_loads` line 1597, and that call sits inside `if d is not None and d.side_sign != 0.0` (line 1592). So the guard's branch can never run. grep finds no other caller in the repository.
- Test: none possible. The branch is dead code. No slow-tier test can reach it either.

### M066: freesail/orders/gunnery.py:1753
- before: `whole, rest = whole + 1, 0`
- after: `whole, rest = (whole - 1), 0`
- Equivalent: **no**. `_barrels_words` takes `rest = round(lb - whole*100)`, which comes out at 100 whenever the powder is within half a pound below a whole barrel (for example 199.6 lb). Charges of a third of the shot weight leave fractional powder in real play.
- Player sees: with about 199.6 lb of powder below, the gunner's report on `fill cartridges` / `cease filling` says "1 barrel below" when it should say "2 barrels below". At 99.6 lb it says "no powder below".
- Test: none. tests/test_filling.py and tests/test_practice_orders.py check only whole-pound figures ("1 barrel and 80 pounds", "2 barrels and 74 pounds", "1 barrel"). The test needs to assert `gunnery._barrels_words(199.6) == "2 barrels below"` (and 99.6 gives "1 barrel below").
- grep: `fill cartridges|cease filling|guns.fill_order` appears only in test_filling.py and test_practice_orders.py. Neither file is in DAY_FIXTURES or SLOW_TESTS, and no slow test uses a near-barrel figure. No slow-tier test reaches the branch.

### M081: freesail/ui/server.py:1998-2005
- before: `f"A model's door connects to http://localhost:{args.port} (docs/agents/Harness.md)" + ("; the clock waits..." if args.lockstep else ...)`
- after: the same with `-` in place of `+`
- Equivalent: **no**. str minus str raises TypeError in `main()`, before `uvicorn.run`.
- Player sees: `py -m freesail.ui.server` crashes at start with a TypeError traceback and no game is served. The harbour launcher, `py -m freesail`, is a different `main` and is unaffected.
- Test: **KILLED (settled by hand after this read).** With M081 applied, tests/test_known_truths.py::test_truth_7_611_the_maker_opens_the_file_it_checked_from_whatever_folder_it_was_started fails on its own (exit 1, 3.9 s). That test is fast-tier. It starts `LiveGame(tmp_path, module="freesail.ui.server")`, which runs `python -m freesail.ui.server` in a subprocess (tests/own_page.py:124). Coverage does not follow subprocesses, so pass 2 recorded the line as "not reached". That was a blind spot in how pass 2 picked tests, not a hole in the suite. No other test calls `freesail.ui.server.main`: test_server.py:694 only reads its source, and test_downloads.py drives `freesail.__main__`.

## Lived

### M014: freesail/world/tide.py:721
- before: `return (hours_ut + pos.lon_deg / 15.0) % 12.0`
- after: `... % 13.200000000000001`
- Equivalent: **yes for the game**. `Tide.establishment_at` has no caller in freesail/ or tools/; only tests/test_tide.py:76 calls it. At Falmouth the sum is about 4.7 h and never wraps. The method's own result would differ only where the sum wraps (below 0 or at 12 and over).
- Test: none needed for play. A test of the method would need a place whose sum wraps, such as a small `hours_ut` west of Greenwich.

### M018: freesail/orders/grammar.py:698
- before: `if key == "reefs":`
- after: `if (key != 'reefs'):`
- Equivalent: **no**. `_said` gives the words in the refusal "'<verb>' says how already; '<x>' contradicts it" (line 340).
- Player sees: "double reef the fore topsail, one reef" is refused with "'1' contradicts it" instead of "'1 reef' contradicts it". A "close reef …" clash reads "'1 reef'".
- Test: tests/test_orders.py line 631 (`(F, "double reef the fore topsail, one reef", no(["says how already"]))`) checks only the phrase "says how already". It should also check `"'1 reef' contradicts it"`.

### M072: freesail/world/prizes.py:1604
- before: `if tick >= int(rec["court_due"]):`
- after: `if (tick > int(rec['court_due'])):`
- Equivalent: **partly**. Ticks step a minute at a time and `court_due` is set on a minute tick, so the mutant sentences a far prize one minute late.
- Player sees: a far prize's sentence comes one game minute later in the log. In practice no player would notice.
- Test: test_prize_court.py::test_a_far_prize_in_her_goals_road_is_sentenced_on_her_record (run through test_known_truths.py::test_truth_7_362…) sets `court_due = w.clock.tick` and then runs 60 s, so either comparison passes. To catch it, set `court_due = tick + 60`, run 60 s, and assert the sentence is there on that minute.

### M039: freesail/world/captains.py:4064
- before: `steps["sail_step"] = 3`
- after: `steps["sail_step"] = 4`
- Equivalent: **yes**. `sail_step` is read only as truthy, `< 2`, `>= 2` and `== 2` (lines 4005, 4024, 4032, 4059), and 3 and 4 give the same answer to all four. Nothing outside captains.py reads it.

### M052: freesail/crew/health.py:1022
- before: `if s is not None and s.hurt == "":`
- after: `... and (s.hurt != '')`
- Equivalent: **no**.
- Player sees: when a man at a station (the player's own person among them) collapses from thirst or hunger, his crew record stays "fit" and at his post on the bill and sick list. If he was already wounded, his wound is overwritten as "sick".
- Test: tests/test_health.py::test_the_water_expended_kills_by_days_with_the_log_explaining_each_death checks the collapse line and the death but not the sailor record. It should check that between collapse and death the captain's sailor has `hurt == "sick"`, `not fit` and `hurt_how == "thirst"`, and that a hurt man keeps "hurt".

### M029: freesail/world/orders.py:5041
- before: `hpa - background >= LOW_DEEP_HPA`
- after: `(hpa - background > LOW_DEEP_HPA)`
- Equivalent: **no (boundary only)**. It changes only a high exactly 12 hPa above the background.
- Player sees: a director who puts a high exactly 12 hPa strong close to the ship, while the glass is not rising, is no longer doubted.
- Test: none. No test exercises the "strong high near her" doubt at all. test_director.py:1670-1673 covers only the season's ceiling. A test needs a high at background+12 within LOW_NEAR_KM on a steady glass, checking that `WO.doubt` contains "out of a glass that has not been rising", and one at +11 that is not doubted.

### M071: freesail/world/prizes.py:1140
- before: `if on is not None and all(on is not h for h in human_hulls):`
- after: `... or ...`
- Equivalent: **partly**. When the player's person is aboard his own hull, both versions give the same message, because the duplicate clause is removed by `dict.fromkeys`. The two differ when his hull id resolves to nothing (`on` is None): `None` is appended as a "human hull" and read with the scenario's nation and the name "the player's ship".
- Player sees: with the player's person in a boat, ashore, or on an unlisted hull, refusing a model the captain's seat of an enemy gains a garbled extra clause ("an enemy of the the player's ship's"). In an observed world it can refuse a seat that should be allowed.
- Test: tests/test_court.py::test_the_adversarial_seat_is_refused_in_words_behind_the_flag_and_admitted_when_turned does not cover a person whose hull is missing. A test needs `adversarial_seat_why` with the person's `hull` not in `world.hulls`, checking the exact reason (or None).

### M078: freesail/ui/server.py:310
- before: `if fn in self._listeners:`
- after: `if (fn not in self._listeners):`
- Equivalent: **no**. `remove_listener` never removes a closed page's listener. A listener already gone now raises ValueError.
- Player sees: after the browser tab is closed or reloaded, the game still thinks a page is open. Old pages keep getting messages, and a model's picture request waits out the paint timeout instead of saying "No browser page is open".
- Test: none checks the removal. A test needs to open and close the `/ws` websocket (or call `add_listener` then `remove_listener`) and check `driver._listeners == []`, or that `Easel.paint` answers "No browser page is open". tests/test_mcp_server.py::test_the_chart_and_the_ships_view_come_as_images_drawn_by_the_open_page checks that answer only when no page was ever opened.

### M080: freesail/ui/server.py:1130
- before: `if size > P.MAX_BYTES:`
- after: `if (size >= P.MAX_BYTES):`
- Equivalent: **no (boundary only)**. A picture of exactly 1,500,000 bytes is refused with 413, while `Easel.post` (line 1096) would accept it.
- Player sees: almost never anything. A picture the page draws at exactly the size limit fails.
- Test: none. No test posts an oversized picture (grep finds "413", "past the bound" and MAX_BYTES only in unrelated files). A test needs a POST to `/api/picture/{pid}` with content-length MAX_BYTES (taken) and MAX_BYTES+1 (413).

### M084: freesail/world/lookout.py:1541
- before: `if v is not None and getattr(v, "name", ""):`
- after: `... or ...`
- Equivalent: **yes**. When v is None, the mutant gives `''` (falsy). When v is not None, it adds `_key(str(v.name))`, and an empty name becomes `""`, which the line's return filters out. `Vessel.name` is a required dataclass field (world/ships.py:645), so the attribute is always there.

### M085: freesail/world/lookout.py:2123
- before: `float(hove.get("sign", 1.0)) > 0`
- after: default `1.1`
- Equivalent: **yes**. Both defaults are > 0. Both writers (evolutions/scripts.py:7623 and 7816) always store "sign" anyway.

### M032: freesail/world/captains.py:2465
- before: `float(th("beating_dwell_minutes", 10))`
- after: default `11`
- Equivalent: **yes in practice**. Every doctrine in data/captains/ sets `beating_dwell_minutes: 10`; only hail.yaml lacks it, and it is not a role. The default is read only with no doctrine loaded, and the beating judgement is not reached before `load_doctrine`.

## Timed out

### M013: freesail/world/tide.py:698
- before: `... for i in range(n + 1)]`
- after: `range(n + 2)`
- Equivalent: **yes**. One more minute's height is computed, but the loop `for i in range(1, n)` reads only up to `heights[n]`, so the extra entry is never used. It only costs time. The 900 s limit comes from the size of the eight test files.

### M036: freesail/world/captains.py:3540
- before: `if off <= BOW_POINTS * 11.25 and ...`
- after: `(BOW_POINTS / 11.25)`
- Equivalent: **no**. The bow sector shrinks from 45 degrees to 0.36 degrees.
- Player sees: a rules-run ship no longer turns away from land close on her bow, only from land dead ahead, so she can stand on into the shore.
- Test: in the slow tier, tests/test_captain_trials.py::test_with_ushant_under_her_lee_she_is_not_left_hove_to_onto_it (station_lee_shore, a DAY_FIXTURE) pins the states, which the docstring says were set by "put about for the land on her bow", plus the line count and digest. It would very likely catch this. In the fast tier I could not find a unit test. One would need a `nearest_land` reading 30 degrees off the bow within `danger_ahead_nm` and a check that `_danger_ahead_by_chart` is True. Whether any fast test fails is unsure.

---

## Second batch

Added on the coordinator's word: M054 (lived), and nine that timed out (M057, M035, M034, M009, M007, M076, M015, M012, M001). Each `before` text was checked against the file at its line and column. Nothing was run.

### M054: freesail/orders/stations.py:1234 (lived)
- before: `elif verb in ("you have the deck", "i have the deck"):`
- after: `elif (verb not in ('you have the deck', 'i have the deck')):`
- Equivalent: **no**. The deck sentences no longer go through `_officer_meant`, so the target stays the officer of the watch. Grants (GENERAL_GRANT/TAKEN) now go to whichever officer has the deck. This only matters on a ship with two or more officer stations; `_officer_meant` returns OFFICER when there are fewer.
- Player sees: in a frigate with several lieutenants, "Mr Pascoe, you have the deck" hands the deck to the first lieutenant instead of Mr Pascoe, and "I have the deck" takes it from the wrong man.
- Test: tests/test_orders_places.py::test_the_deck_passes_among_the_officers_at_the_change_of_the_watch_by_the_bill asserts `e.data["station"] == "second officer"` after "Mr Pascoe, you have the deck", so it would kill this. It is **slow tier** (named in SLOW_TESTS, conftest.py:506). The fast tier has no test with several officers. The fast tier needs a short version: a world with three officer seats, "Mr Pascoe, you have the deck", and a check that the station is "second officer". It needs no watch-change run.

### M057: freesail/world/crews.py:723 (timed out)
- before: `world.clock.tick - vessel.dealing_tick <= DEALING_S`
- after: `(… < DEALING_S)`
- Equivalent: **partly**. It changes only the single tick exactly 1800 s after a dealing. A ship in dealings stops being "held fast" or ranked first one tick earlier.
- Player sees: in practice nothing. A ship he dealt with half an hour ago may drop to far detail one tick sooner.
- Likely catcher: none aimed at it. tests/test_crews.py::test_the_crewed_budget… (line 116) sets `dealing_tick = now` and runs 60 s, far from the boundary. A test needs to set `dealing_tick = tick - 1800`, check `_dealing` is True, and at 1801 check it is False. A log digest pinned on a run with a dealing ending at that tick (fast or slow) might catch it by accident. I could not name one.

### M035: freesail/world/captains.py:3092 (timed out)
- before: `conn = bool(self._business.get("conn_given")) or self._pilot_has_conn()`
- after: `… and …`
- Equivalent: **no**. The captain's book now keeps its `standing order "the leg"` line unless the officer gave the conn and the pilot also has it.
- Player sees: with a pilot conning her in, the rules captain's hourly course line takes the ship back from the pilot and steers her for the outer mark. This is the package 58b fault the comment describes, of being shaped back out of the Goulet.
- Likely catcher: the **slow-tier** pilot tests in tests/test_ports.py (SLOW_TESTS lines 481-489, for example `test_the_pilot_allows_for_the_set_before_his_turn_in_the_goulet_on_the_flood[113000]` and `test_hail_the_pilot_hails_his_boat_in_sight_and_takes_him`) and the pinned Brest passage in test_known_truths. That is inferred, not confirmed. I found no fast unit test of `_book_lines` with the pilot's conn. Such a test needs the `pilot` reading with `conn: True` and `conn_given` unset, and a check that `_book_lines(state)` has no "the leg" line. **Unsure** whether any fast test fails.

### M034: freesail/world/captains.py:2937 (timed out)
- before: `if self.last_judged < 0 and tick < made_at + JUDGE_FIRST_S:`
- after: `(self.last_judged <= 0)`
- Equivalent: **yes**. `last_judged` is only ever -1 (lines 2640, 2860, 2906) or a judging tick. The first judging tick is at least `made_at + 300`, and `made_at` is the clock tick at creation (0 or more). So `last_judged == 0` never happens and the two tests agree.

### M009: freesail/physics/sails.py:1362 (timed out)
- before: `if held < BACKED_DWELL_S:`
- after: `(held <= BACKED_DWELL_S)`
- Equivalent: **no**. Substeps are 0.25 s (integrate.py:40,69), so `held` sums to exactly 10.0. A sail now counts as aback, or as filled again, one substep (0.25 s) later, every time.
- Player sees: almost nothing directly. The "aback" lines and the forces come a quarter-second later, which can move the tick an event is logged on.
- Likely catcher: tests/test_staying.py::test_a_sails_aback_line_waits_out_a_seas_period calls `_record_backed(..., dt=1.0)` ten times and asserts `sail.backed`. Under the mutant it is still not backed after 10.0 s, so this test **certainly kills it**. It is **slow tier** (SLOW_TESTS, conftest.py:419; times-slow-s3 2.67 s). Running it alone would settle M009 in seconds. The fast tier has nothing aimed at it, and only pinned digests might move.

### M007: freesail/physics/sails.py:418 (timed out)
- before: `if stall > 0.0:` (the blend of a stalled or flogging sail's force toward loose-cloth windage)
- after: `if stall > 0.1:`
- Equivalent: **partly**. Flogging sets stall to 1.0, which is unchanged. A studding sail stalled by up to 0.1 (the first tenth of a point forward of its angle) keeps its full lift and its `backed` flag. The shaking load at line 435 is still applied, because that check was not mutated.
- Player sees: a studding sail just forward of its angle pulls a little (up to about 10%) more than it should.
- Likely catcher: none aimed at it. tests/test_studding.py::test_lift_falls_to_nothing_and_the_sail_flogs_forward_of_its_angle (fast) checks only full stall, at six points. A test needs an `off_bow` giving a stall of about 0.05, and a check that thrust ≈ 0.95 × drawing + 0.05 × shake. Pinned digests of studding-sail runs (several are slow-tier, conftest.py:432-436) might catch it by accident.

### M076: freesail/api/readings.py:2857 (timed out)
- before: `if fishery is None or not fishery.catch.lots:`
- after: `… or (fishery.catch.lots):`
- Equivalent: **no**. In a ship with fishing gear the catch now drops out of the hold reading exactly when there is a catch, and an empty catch is added ("; the catch: …").
- Player sees: on the smack, the hold reading leaves out the fish in the well and the hold, and with nothing caught it reports an empty catch.
- Likely catcher: none. No test reads the hold or manifest reading's "catch" or "catch_tons" (grep for "the catch:" in tests finds nothing). test_fishing.py checks `fishery.catch.lots` directly. Readings are not in the play log, so pinned digests will not see it either. I expect this to come out **lived**. A test needs to haul a catch and check that `readings.value("hold")["catch_tons"] > 0` and that its words contain "the catch:", and that a smack with none has no "catch" key.

### M015: freesail/world/tide.py:1046 (timed out)
- before: `return (age_days * minutes_per_day) % (24.0 * 60.0)`
- after: `% (26.400000000000002 * 60.0)`
- Equivalent: **yes**. `minutes_per_day` is 48 (data/tides/establishments.yaml:331, the only value) and the moon's age is under 29.53 days, so the product is under 1418 minutes. That is below both moduli (1440 and 1584), and the remainder is the number itself either way.

### M012: freesail/world/tide.py:176 (timed out)
- before: `u_lunar = -2.14 * math.sin(nr)`
- after: `(-2.14 / math.sin(nr))`
- Equivalent: **no**. The nodal correction of M2 and N2 changes. For June 1805, N ≈ 297° and sin N ≈ -0.89, so u is +2.39° instead of +1.91°: about one minute later on the world's high water. In years when N nears 0° or 180° (about 1811, by the node's 19.3° a year), sin N nears 0 and the tide's phase goes wild.
- Player sees: in 1805, tides about a minute late. In a scenario dated near a node crossing, the world's tide times and streams are badly wrong.
- Likely catcher: nothing tests `astronomical_arguments` or u (grep finds nothing). The tide truths in test_tide.py allow ±20 minutes. Fast or slow log digests pinned on tidal runs might change; that is inferred. A test needs `astronomical_arguments` at a known date checked against a published V+u (or u = -2.14 sin N) to about 0.01°.

### M001: freesail/core/world.py:1013 (timed out)
- before: `Hold(... if hold_spec is not None else 0.0)`
- after: `else 0.1`
- Equivalent: **partly**. Every ship file except the five `boat-*.yaml` has a `hold:`, so only a world or hull built from a boat file changes. Its hold gets 0.1 t of room instead of none.
- Player sees: in a ship's boat taken as a hull, the manifest says "The hold stows 0.1 tons…" instead of "No room for a cargo…", and a world order can put a tenth of a ton aboard her.
- Likely catcher: none found. No test asserts "No room for a cargo", "no hold for a cargo" or `capacity_tons == 0` for a boat. A test needs a boat hull (as tests/test_boat_hull.py makes one), checking that `hold.capacity_tons == 0` and that the manifest reading is None. I did not confirm that a boat hull's manifest reaches the player.

---

**Count:** of 27 read (17 in the first batch, 10 in the second):
- **1 killed** (M081, settled by hand: truth 7-611 fails).
- **9 equivalent:** M010, M013, M014, M032, M039, M084, M085, M034, M015.
- **15 real gaps:**
  - No test anywhere: M018, M052, M066, M071, M078, M076, M007, M012.
  - Boundary or one-tick cases: M029, M080, M072, M057, M001.
  - Fast tier only, a slow-tier test catches it: M054 (test_orders_places deck test) and M009 (test_staying aback-dwell test, certain).
- **2 unsure:** M036 and M035, both real changes probably caught by slow-tier trials or pilot tests, with nothing found in the fast tier.

## Not checked
- Nothing was run by me (by instruction); every verdict here comes from reading the code. M081's kill was settled by the coordinator's hand run. M036 (lee-shore trial), M035 (pilot tests) and every "a pinned digest might catch it" remark are inferences. M009's slow-tier kill comes from reading the test's arithmetic, not from a run.
- Second batch: I did not trace whether a boat hull's manifest (M001) or a several-officer frigate (M054) appears in any fast-tier scenario beyond the greps named. I did not compute the years when sin N is near 0 for M012 beyond a rough estimate.
- For M071 I did not trace how often in play the player's person has a hull id that resolves to nothing.
- For M052 I did not check which readings (the bill, the sick list) show `fit`/`at`. "Shows fit" is inferred from the fields.
- For M013, M085, M084 and M032, any effect through saved state or digests (for example `_business` serialised into a save) was not traced beyond the readers named.
- No rows were added to trial2.csv during the first read (46 lines at the start and at the end). The second batch is the ten ids the coordinator named. I did not re-scan the CSV for other rows.
