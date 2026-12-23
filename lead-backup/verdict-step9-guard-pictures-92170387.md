FAIL: by the letter of the brief's own rule, two things of the broken second still reach a save (both small, both in the guard); everything else in the guard held under my tries, and the pictures pass.

Hash 92170387, read 22 December 2026. My probes are beside this file; pictures in `pics/`. "Tree" is `wtSea9`.
If the lead rules that MUST 1 stays carried (the builder names it in the report, section 15) and that MUST 2's figures are for the reader only, this is a PASS WITH FINDINGS.

# MUST

**1. A save written inside the second that then breaks stays on the disk, with its checkpoint.**
- Where: `freesail/core/replay.py:83` (`save_to_file`), `freesail/core/fault.py` (`stopped`, which strikes the record in memory and not what was already written), `freesail/agents/harness.py:5186` (`_save`, called inside the tick by a stand-down or an opt-out).
- OBSERVED (`p3.py`): the encounter, a scripted watcher that stands down at tick 60, and a fault later in the same tick. The game is held at 59. The saves folder holds `freesail-seed7-tick60.json` (its end tick is 60) and `freesail-seed7-tick60.checkpoint`.
- OBSERVED: where the fault comes again on the replay, that save cannot be loaded at all: the load raises the bare error. Where it does not come again, the save loads by replay, with tick 60 done whole.
- OBSERVED, and it softens this: that checkpoint cannot be read ("AttributeError: world"), so nothing sails on from it. That is luck and not the guard. It is so of every checkpoint made inside a tick, without any fault, and on 2ae7b70e too (`p4.py`). It wants an entry of its own in the carried list.
- INFERRED: a reply by a door comes between two ticks and is not touched by this. A station run inside the tick is.
- The builder says this in the report ("A saver inside the tick") and left it. It is still against the ruling, "no checkpoint is made of a world left part-way".
- Least mend: `save_to_file`, called while a second is in hand, notes its path on the World; `stopped` then takes away the checkpoint and writes that save again from the struck record. A test like `p3.py`.

**2. `save NAME` in a held game keeps a few figures of the broken second.**
- Where: `freesail/core/fault.py`, `_hull_struck` and `_record_struck`; written by `World._save` (`standing_orders`, `agents[].last_sample_tick`).
- OBSERVED (`p1_diff.py`, `p5.py`): the held save set beside the save of the same game a second earlier, field by field.
  - `standing_orders`: an order that fired in the broken second is written `fired: 1, last_fired_tick: 120` in a save that ends at 119. In the encounter at tick 300, five orders are written for two, because a book was loaded in that second.
  - `last_sample_tick`: 300 in a save that ends at 299.
  - Nothing else differed: 3 games, 26 ticks chosen for having a new kind of line. (The first pass over the encounter broke in another hull's part of the second; these figures are from the second pass and the passage.)
- OBSERVED: no harm to the game. The save loads, and at tick 400 has the clean game's log and the clean game's book. The one reader of these figures that I found is the list of Python orders whose file is absent (INFERRED).
- `fault.py`'s opening words say that the broken second "is in no save". This is not so.
- Least mend: keep each order's name, count and last tick, and each station's last sample tick, before the second, and put them back in `stopped`. Or rule these two fields as the reader's, and say so in `fault.py`.

# SHOULD

1. **A load whose replay meets a fault tells the player nothing useful.** OBSERVED (`p3.py`): with `--load`, the bare error goes out of `start_world`, a traceback. The console's `replay` raises out of `handle_line`, which ends the console and loses the game in hand. INFERRED: the harbour says "The game could not be started: " and the Python words (`harbour.py:1124`). No tick is named, no file is written, and `--until` is not spoken of. The World has the fault by then, so the words can be made: which second, and "load it with `--until N`".
2. **A fault whose words change is said ten times a second.** `console.py:524` tells "the same fault" by its error's text. OBSERVED: `_tend` raising with a count in its message wrote 255 urgent notices in one short run, on the window and to the page, and rewrote the file each time (`run_tendvary`). Judge by the kind of error and the tick, or say nothing more while the clock is already held by one.
3. **If the server's window cannot be written, nobody is told.** `console.py:533` speaks to the window before the stations and the page, and outside their `try`. OBSERVED with a broken pipe there: the clock is held and the thread lives, but no line and no snapshot go to the page. INFERRED: no station is told either. The served state does have the words when next asked. Put it last, in the same guarded loop.
4. **`SystemExit` in the clock's thread is still the old silence.** OBSERVED: the thread ends, `driver.fault` is None, the state says running with no fault, and a tick by hand then says an empty line, since `fault_words` is "". The World itself is held. I found no `SystemExit` raised by the game's own rules, so it is unlikely. Mend: `_say_fault`, finding the World stopped and no words, calls `_held_by` first.
5. **Three plants no test in `tests/test_clock_fault.py` sees:** the World not held at an interrupt (`except Exception` for `BaseException`, `world.py`); the driver swallowing an interrupt; the unattended check left outside the guard. Each wants a line.
6. **No seat is told of a fault between two ticks.** By design, and said. But the ruling is "every seat", and a waiting model waits on. The lead's to rule.
7. **`test_the_sun_drawn_holds_with_the_clock_and_runs_between_the_suns_served`** (`test_ship_gl_frame.py`) failed once in my loaded run ("eased between, not stepped", 6 drawn against 4 served + 2) and passed 3 of 3 alone. It leans on the machine's speed. The report does not name it.

# MAY

1. The page and the console's `state` show the half-moved world under the last whole tick's number. OBSERVED: her place at "299" is that of 300, about a metre on; at the console, heading 357 while held and 358 when the save is taken up. The last whole snapshot could be served.
2. `Save x`, with a capital, is refused in the browser while held and taken at the console.
3. The fault's file has the error's own message as it came. If a message held a key, the file would too, and Harness.md says to send it with the save. A line saying to look it over first would do.
4. While held between two ticks, a tick by hand runs the game on, but the band still says "held" until `go` (INFERRED, `Driver.tick`).
5. At five degrees under the horizon the sky is already near full night: darker than civil twilight is. It is the pilot's light and not this hash's.

# PART ONE

**1. Four places, by the real server, a page in Chromium and a stand-in seat over HTTP** (`drive.py`, `srv.py`; all OBSERVED).

| Where | Page | Seat | go, tick, order | Save |
|---|---|---|---|---|
| Her own step, after she has moved (tick 20) | band, urgent line, go and tick put out | its open wait ends; each reply gives the words, nothing run | the words; the tick stays 19 | tick 19, no checkpoint |
| Half-way, after the ships, guns and water (tick 40) | the same | the same | the words; stays 39 | tick 39, no checkpoint |
| `_tend` | band: "held ... between two seconds ... 'go' runs it on" | not told | orders and ticks run; go runs on | with a checkpoint: the world is whole |
| The unattended check | the same | not told | the same | the same |

- The real console, given lines on its input (`con.py`): the words at the fault, and again at `go`, a tick and an order; the save says that it is of the last whole second; `replay` takes it up. All OBSERVED.
- Of the half-moved world: not journalled. Saved: MUST 1 and 2. Checkpointed: MUST 1 alone. Served: yes, MAY 1.

**2. The save while held.** OBSERVED (`p2.py`): fault at tick 300, saved at 299. The older checkpoint of that name is taken away. It loads by its journal. State, log and every hull's log are the clean game's at each of 300 seconds after. The real server's own held save also loads and runs 300 seconds on.

**3. Taken up again?** After a broken tick, never: `go` gives the words and the clock stays. That is right. The way on is save, load, go; a fault that comes every time comes again, and `--until` is the way round, which Harness.md says and the page does not. After a fault between two ticks `go` runs on, as it should.

**4. The fault's file.** `freesail-fault-seed<S>-tick<T>.txt` beside the saves; the console without a desk writes it where it was started. It holds the tick, seed, scenario, number of inputs, build, system, the lines struck out and the traceback. No world and no variable's value; the machine's paths, yes. A seat's words name neither the file nor a path (OBSERVED). The page does show the path, which is the player's.

**5. The replay's part.** The code only refuses the checkpoint. What the player is told at the load: SHOULD 1.

**6. Does it hide a fault?** `KeyboardInterrupt`, `SystemExit` and `GeneratorExit` in a tick by hand all go up unchanged, and the World is held (OBSERVED). In the clock's thread `SystemExit` ends it unsaid (SHOULD 4). The driver catches `Exception`, so an `AssertionError` in the game's tick is caught, written and said: right. A test's own thread is not touched by it (INFERRED). The other broad catches (`written`, `_leave_stopped`, the page's last snapshot) each say or keep something; the last raises as before where the game is not stopped.

**7. A game that never faults.** OBSERVED: the encounter, three hours through the driver, on 2ae7b70e and on 9773327b (the guard's commit alone on it): the same log (0461fcf829fb4a38), save (40e8eeab376f3a64), state and hulls' logs. The door's salt and the build's stamp were left out.

**8. Plants** (one at a time; `plants.txt`, `plants2.txt`).

| Planted | Caught |
|---|---|
| The catch narrowed to the tick | yes, 1 test |
| The held state not served | yes, 6 |
| A checkpoint of the part tick allowed (a save is allowed by design) | yes, 6 |
| The journal kept from the part tick | yes, 1 |
| The seat not woken | yes, 1 |
| The words gone from the line | yes, 3 |
| `go` runs a stopped game | yes, 2 |
| An order taken by a held World | yes, 4 |
| The save's end tick the broken one | yes, 13 |
| `_tend` outside the guard | yes, 1 |
| The unattended check outside the guard | **no** |
| The World not held at an interrupt | **no** |
| The driver swallows an interrupt | **no** |

(Plant 11 in `plants.txt` took the unattended check away altogether. It says nothing of the guard; 13 is the true one.)

# PART TWO

**1. The lateens: pass.** OBSERVED on the polacre and the tartane, wind on each side and before it, by the drawn figures and by eye (`pics/polacre_*`, `pics/tartane_*`).
- The tartane's great yard lies at 8.0, 57.6 and 74.8 degrees for sheets of the same. The polacre's fore yard goes from 10.7 to 71.4 in plan for sheets of 8 and 57.9; her steep yard and raked mast make up the difference (INFERRED), and the builder's test holds the swing about the mast.
- On each tack the low end goes to windward and the peak to leeward, and more so as the sheet is eased.
- Reefed, the head lies on the yard's own line, the yard is bare above it, and the clew is higher (polacre 1.71 to 3.95 m, tartane 0.85 to 1.45 m, each at one sheet).

**2. Another ship firing: pass.** OBSERVED at one and two cables, this tree beside 2ae7b70e (`pics/sheet_new_left_old_right.png`).
- The cutter's smoke is 9.0 % larger and her flash 6.5 % (figures); the two pictures cannot be told apart by eye. The smoke lies to leeward and is left behind.
- Her rounds' words are now "a gun" where they told its number: better.
- I saw nothing that an eye could not see. I did not catch the flash itself in a picture (0.15 s); its size and place are from the drawing's figures.

**3. Night and the 7-degree line: pass.** OBSERVED: from 6.97 to 7.13 degrees under, 28 pixels of the view differ, by 7 in 255 at most. With one page open across the change of the served sun, the sky and the water do not move at all. The colours are the same at 7, 13 and 41 degrees under. Night is dark blue with the ship just to be seen; dusk goes evenly from rose to grey to dark. The hour about sunrise I did not picture; the light is worked from the sun's height alone (INFERRED).

**4. Does looking move the game? No.** OBSERVED (`hour.txt`): the encounter, one hour, a page open and asking (217 coasts, 362 ships' drawings, 180 states) against no page. Same log, save, state and hulls' logs.

**5. The two test files.** `test_view_geometry.py`: no difference from bfd4f363 (OBSERVED). `test_ship_gl_frame.py`: with the seaway's setting ignored in `client/app.js:223`, the mended test is red (OBSERVED).

**The view's files with `--slow`:** 1,913 passed, 1 failed: SHOULD 7's, not one of the two the report names. Truth 7-284 passes here, on Python 3.11 (the report says it fails on 3.13). The picture's budget (`test_picture_gl.py`) passed on a quieter machine. So I saw neither of the two named, and one other.

# NOT CHECKED

- The console at a true terminal (prompt and Ctrl-C), and the harbour's page at a failed load: read, not run.
- The bridge, the local runner, the API door and the terminal's door under a fault: by the builder's tests alone (all pass here).
- Lockstep, the director's seats, and a player seated below the captain, while held.
- Windows; Python 3.13.
- The first action's own firing: her enemy never fired in 9,000 ticks, so the rounds above were let off by hand. The privateer schooner's 13.5 % I did not measure.
- A model's picture (`--picture webgl`) of another ship firing, or while held.
- What another ship's drawing tells, the colours, and the signals: the other reader's.

Nothing was changed in the repository or in `wtSea9`. My copies are removed and my servers stopped. Playwright's own browser is not on this machine at the build it asks for; I used the installed Chromium by its path, as the repository's tests do.
