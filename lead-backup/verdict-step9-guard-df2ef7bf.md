PASS WITH FINDINGS: one must, of words alone (the list of what a held save keeps of the broken second is not whole, and one sentence beside it is not so). The six commits do what they say, and every fault I planted in the guard is now caught.

Read: d06af508, 00f41198, 110ff849, b567a84f, 5946c33f, 45c00a15, on df2ef7bf. 22 December 2026, Linux, Python 3.11. My probes are in `r2/` beside this file. Must 1 of the first verdict is judged as ruled: carried, fault 236.

# MUST

**1. `OF_THE_BROKEN_SECOND` is not the whole list** (`freesail/core/fault.py:73`).

I broke seconds of my own choosing after all that they do, and set the held save beside the save of the second before. Three things differ that the list does not have. All OBSERVED.

| In the save | When | Tried on |
|---|---|---|
| `stations` (`bound`, `unbound`) | a station bound or unbound in the second | `captive.yaml` as shipped, tick 120: four stations unbound, the captain's bound anew |
| `agents[].deck` | the deck passing at the change of the watch | the encounter begun at 11:55, two officers' stations held, noon |
| `director.budget` | the director sampled in the second | the director's own test game, tick 165: samples 1, then 2 |

And one sentence is not so (`fault.py:78-79`): "Only a station answered inside the tick can" leave in it.
- OBSERVED: in `captive.yaml` the ship is struck, the officer's station is unbound inside the tick (`freesail/world/prizes.py:470`), and it is written `released`. It had answered nothing.
- OBSERVED, with the health's own road called by hand: a holder killed in the second is the same.
- INFERRED from the code: which door holds the station makes no difference, so a model at a door can be let go inside the tick too. The report's section 18 and the tuning notes say the same untrue thing.

No harm to the game that I could see. Each of these saves loads at the second before, with its stations held and the deck where it was. (`captive.yaml` came back with her officer at his station.)

Least mend: the three names on the list with a line each; the sentence made "a station let go inside the second, by its own answer there or by the game: unbound, taken, its person killed". The test cannot see them, since the first action has none: one second each of `captive.yaml` and of a change of the watch would do. No machinery.

# SHOULD

1. **After an exit in the clock's thread, a new game in the same server never runs, and nothing says so.** This is the answer to "is it worse than it sounds": yes.
   - OBSERVED: the next game was taken up by `replace_world` (the harbour's road), and `go` was given. The state says running, no fault, and the tick stays 0. `Driver.start` (`freesail/ui/server.py:1056`) makes no new thread while the old one's name is kept. That is fault 205 again, in a sound game, until the server is started afresh.
   - OBSERVED, in the broken game itself: `hold`, the speed, the easing, `state`, `save x` and a page opened all go by with no fault said. Only `go`, a tick or an order says it. The thread's own end prints nothing for an exit.
   - Still rare: I know of nothing in the game's rules that raises one. So a should. If you count a silent game a must wherever it comes from, it is one.
   - Least mend: `_clock_thread` catches the exit, says it by `_held_now`, and lets it go up; and `start`, or `replace_world`, makes a thread where the old one is dead. A few lines.
2. **The sun's test does not hold that the page's own loop moves the sun** (`tests/test_ship_gl_frame.py:602`). It counts the loop's frames; the easing is held by drawings made by hand. OBSERVED: I planted a loop that draws on with the sun standing still. The new test passes it. The old one passes it too, so nothing is lost, but it is what the test's words promise. One line: the suns drawn while the one snapshot stands are not all the same.
3. **"Anything in the shape of a key is taken out" is more than is so** (`docs/agents/Harness.md:241`). OBSERVED with made-up strings: the shapes of the two services the API door knows, a bearer's line and a plain key header are taken out. Five others stay in the file: two forms of another maker's, a code host's, a cloud's, and a key in an address or a variable. So does the door's own key header when it is printed as a dictionary, which is how Python most often prints one (`freesail/agents/api.py:149` wants the colon straight after the name). Say "the shapes of key the doors know", and let the pattern take a closing quote.

# MAY

1. Where the fault's file cannot be written, the whole error goes to the error stream unscrubbed (`fault.py:300`, `console.py:536`). OBSERVED.
2. A save whose *order* raises on the replay, not a tick, still ends in Python's bare words. OBSERVED. As before, and not what was asked.
3. The words of a failed load in the harbour end on a line for the command line. The harbour's page has no word of its own for how to do it there (INFERRED).

# YOUR SEVEN, IN ORDER

**1. Must 2's words.** Not whole: the must above. The other way about, nothing is on the list that does not differ: I saw each one differ. Of the two the test found:
- *a station that left in the broken second:* the figures are said rightly, and a load has it at its station again (OBSERVED). Who can leave so is said wrongly.
- *the count of a Python order whose file is not there:* said rightly. OBSERVED: fired first in the broken second, 120; the save loaded at 119 lists it, belayed, with a count of 1 and a last tick of 120.

**2. Must 1's words.** Clean. `fault.py` says "Nothing is promised here of how it loads". `Harness.md` says that such a save stays, and "load your own, not that one". "Loads as any other" is said only of `save NAME`, and that is true. I found nothing else a player reads that speaks of it (searched: the primer, `docs/agents`, the readme, the page).

**3. The shoulds.**
- **A load that meets a fault:** mended. OBSERVED by me at `--load` and at the console's `replay`; the harbour's and the terminal's door by the builder's test, which types the line each gives. The words have the tick, the ship's time, the file and the line. A fault at tick 1 gives `--until 0`, and that loads. A load that already had `--until 150` is told 90. A name with an apostrophe and spaces is quoted rightly for a shell.
- **The game in hand:** after a failed replay at the console, the encounter ran 300 seconds on beside one never disturbed: same log, same state.
- **Said once:** mended. My plant of the old way is caught.
- **The window last:** mended. My plant is caught by four tests.
- **An exit said:** said at the next `go`, tick or order, once, with the file. What is left: SHOULD 1.
- **The three plants that got through before:** all caught now. The unattended check outside the guard, 1 test; the World not held at an interrupt, 7; the driver swallowing one, 3.
- **Eleven more plants, each caught:** the catch narrowed to the tick; the state not served; the seat not woken; an exit never said; the file not scrubbed; `--until` one second late; the console letting its game go; a row off the list; the load's file over the play's; and the two above. No plant in the guard got through.

**4. The key.** A made-up key of the two services' shapes in an error's words: not in the file, the log, the save, the fault's words on the page, or the window. Python's traceback prints no locals, so a key held only there reaches nothing (OBSERVED: none in the file). What is left: SHOULD 3 and MAY 1. And a line that the broken second itself wrote with a key in it had already gone to the open page. That is any line, and as before.

**5. The mended test.** It is in `tests/test_ship_gl_frame.py`, not `tests/test_sun.py`.
- **It protected, and protects:** held, the sun stands to the bit; running, it is never past the suns served; it is eased; the page draws it between snapshots.
- **On a loaded machine** (others' work beside mine, load about 7): with the view sound the old failed 2 of 2, the new passed 2 of 2. When the load fell, both passed.
- **The builder's five plants:** the new catches all five. The old failed all five here too, but on this loaded machine it failed the sound view as well, so I cannot confirm by my own runs that it passes the three steps a minute.
- **Three of mine:** the sun creeping while held, caught; the sun jumping back at each snapshot, caught; the loop with a still sun, passed by both (SHOULD 2).
- **Does anything the old caught now pass?** Nothing I found. By my reading, no. I pass it as one of the two readers, with SHOULD 2's line wanted.

**6. The five points.** So, all five.
- *Twilight above 7 degrees:* changed. OBSERVED: with her true place put two degrees north and her account left, the sun served at 4.4 and at 6.0 degrees under does not move; at noon it does, by two degrees.
- *The night's fixed value:* stands (OBSERVED at 8.4 and 41 under).
- *The roll's period:* changed, to the file's stability. By reading, and by the builder's test, which floods her with twenty tons; I did not run that test by itself.
- *Truth 7-147 and the seaway's test:* no line differs from 92170387 (compared).

**7. Pins.** None moved in the six. No digest and no count is touched. The one bound taken away is the sun test's "three frames in each of two snapshots", and it stands old beside new in the tuning notes. The half share is as it was. One name is added to the list of slow tests.

**Runs, on a clean copy of df2ef7bf with `--slow`:** the guard's file, the frame's file and the window's test, 80 passed.

# NOT CHECKED

- The other five commits (af852ba6, 2b475d90, ed8d4e2f, 3cf8c2c4, ea5a5fff), but for the sun and the roll in point 6. I tripped over nothing in them.
- The harbour's page and the terminal's door at a failed load, by my own hand; the bridge and the local runner after these commits.
- A door's own model let go inside the tick: read, not run. My stations were scripted ones.
- The old sun's test on a quiet machine, plant by plant.
- `player_ship`, a station's cadence and the hulls' other blocks as further things a broken second might change: I did not find a second that changes them, and I did not try every kind.
- Windows; Python 3.13; the whole suite; the pictures of 45c00a15's siblings, and the polacre's clew.

Nothing was pushed or changed in the repository or in the tree given. My copies are removed.
