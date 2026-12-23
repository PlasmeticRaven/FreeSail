# Verdict: 4185f080 (carried fault 189, the harbour test's wait), first reader

**PASS WITH FINDINGS. No must, no should; three mays.**

Read on stage `wt189`, head c62457f5, tree c151229c, over trunk cc3c3ef9b. The stage and that trunk
differ only in `tests/own_page.py` and `tests/test_harbour.py` (diff). Nothing was changed in the stage.

## a. What the test protects, and whether it still does (observed)

It protects two things at its last lines: the game's page opened after the round trip names the ship
of the game started, and no page error was raised. Both assertions stand word for word; only the wait changed.

How tried: the test's own last lines, cut from its source at run time, after starting
directed-passage at the server directly; the round trip itself was left out, and the page's wait was cut from
120 s to 15 s. Plants in `client/app.js`, 3 repeats each. "Before" is the trunk, "after" is the stage.

| Plant | Before | After |
|---|---|---|
| none | 3 pass | 3 pass |
| the first message never taken by the page | 3 fail, name | 3 fail, wait times out |
| no message taken at all | 3 fail, name | 3 fail, wait times out |
| the name's element left empty, snapshot in | 3 fail, name | 3 fail, name |
| the name wrong ("Nobody (cutter)") | 3 fail, name | 3 fail, name |
| the name without the rig | 3 fail, name | 3 fail, name |
| error in the first message, before the name | 3 fail, name | 3 fail, wait times out |
| error in the first message, after the name | 3 fail, errors | 3 fail, wait times out |
| error raised while drawing (after the snapshot is set) | 3 fail, errors | 3 fail, errors |
| error in the next frame | 3 fail, errors | 3 fail, errors |
| error 300 ms later | 0 of 3 caught; 1 failed on the empty name, which is the race | 1 of 3 caught, errors |
| the name written 200 ms after the snapshot | 2 of 3 fail, name | 2 of 3 fail, name |
| "connected" never said | 3 fail, wait | 3 fail, wait |
| the line closed after the first message | 3 pass (not caught) | 3 pass (not caught) |
| control: first message handled 1.5 s late, page sound | 3 FAIL, name | 3 pass |

**No catch is given up.** Everything caught before is caught after. The two late plants depend on timing on both
sides, and three repeats do not measure a rate.

## b. Is the wait true to the page (by reading, borne out by the control)

Yes; the race is gone, not narrowed. In `client/app.js`, "hello", `#ship-name` is written first (about line 986)
and `onSnapshot`, which sets `state.snapshot` (line 911), is called last. Both are in one handler, so the page is
never seen between them. An error before the snapshot leaves it unset, and the wait then fails.
No other wait is needed.

## c. Counts (observed)

The whole test alone, one process, no xdist, stage and trunk run in turn, 8 each; the plants ran
beside it as a second process for part of the time, and other readers were working.

| Tree | Failed | Load (1 min) at each run's end |
|---|---|---|
| stage (the mend) | **0 of 8** | 7.1 to 10.0 |
| trunk cc3c3ef9b | **4 of 8** (runs 4, 5, 6, 7) | 7.6 to 11.0 |

Earlier, same test: 4 of 6 on bca3207b's stage, 2 of 6 with its line out, 1 of 5 on c6a86f18.
All four failures are the same:

    tests/test_harbour.py:2271: in test_in_the_browser_a_game_is_started_and_the_four_scenarios_round_trip
        assert "schooner" in pg.inner_text("#ship-name")
    E   AssertionError: assert 'schooner' in ''

## d. Other tests that wait for "connected" alone (not this commit's to mend)

1. `tests/test_clock_fault.py`, fixture `page` (line 1038), used by
   `test_the_words_stand_above_the_page_while_the_fault_holds`. The one that then reads the page: `band(page)` must
   show no words, no band, buttons live. A page with no game in it also satisfies that. Observed: with the
   first message never taken, that first read passed and the test failed only later, at line 1080. So it cannot
   go red by this race, but its opening check can pass on an empty page. `GAME_IN_THE_PAGE` would mend it.
2. `tests/test_harbour.py`, `test_in_the_browser_the_page_opens_on_begin_and_the_first_game_is_one_button`
   (waits at 2339 and 2357). By reading: it then asks the server, not the page, so it is not open to a false red.
   But its `errors == []` may be read before the last page has handled its first message, so an error there can be missed.

Not affected, by reading: `test_page_keys.py` (waits for the snapshot too); `test_ship_gl.py` `open_page` and the
files that use it (waits for the ship drawn). The other browser files show no wait for "connected".

## e. Findings

- MUST: none. SHOULD: none.
- MAY 1. `tests/own_page.py` line 40, "(carried fault 301)", should say 189; the commit message says 301 too.
  Leave "run 301" at line 35: that is the cloud's run, not the fault.
- MAY 2. An error raised in the first message, before the snapshot is set, now shows as a bare timeout after 120 s
  that does not name the error; before, one raised after the name failed at once on `errors == []`.
  Still caught, but slower and less plain. Printing `errors` when the wait fails would cure it.
- MAY 3. The commit message says the other tests that wait for the word ask "the server or the page's own state";
  the one at d.1 reads what the page shows.

## Commands and what is kept

- Counts: `python3 -m pytest -p no:cacheprovider -o addopts= -q --tb=short tests/test_harbour.py::test_in_the_browser_a_game_is_started_and_the_four_scenarios_round_trip`
  (`rd189/counts.sh`): 16 runs, 12 passed, 4 failed.
- Plants: the same options on `tests/test_zz_tail.py` (`rd189/plants.sh`, `plant.py`, `zz.py`): 15 cases, 2 trees, 3 repeats, 90 test runs.
- d.1: `tests/test_clock_fault.py -k stand_above` with the first message never taken: 1 failed at line 1080.
- Every output is in `scratchpad/rd189/out/` (`c_*` counts, `p_*` plants, `clock_hello_never.txt`).

No whole suite was run, as asked. Not tried: Windows, a second browser, xdist load.
HOME was a decoy; no agent program was started; nothing was pushed.
