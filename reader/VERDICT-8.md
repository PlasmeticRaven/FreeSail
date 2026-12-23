# The reader's eighth verdict: 85e1b035 and 95073bde

**85e1b035 (the reasoning effort): PASS, no must. 95073bde (long results in parts): PASS WITH FINDINGS, two musts: two tests of the fast tier fail at it, and two long results asked for side by side lose one of them, the brief among them, while the model is told nothing is lost.**

The mend of fault 262 does its main work: every station's brief, and the director's, comes whole, in parts, byte for byte. **Not shown by anything here: that the real program hands its model a part of 24,000 characters whole.** No real program was started. The owner's next seat is the proof.

The stage `claude/trial` at af88b860 (tree 0c00a2bc) already holds both: merging 95073bde into it changes nothing. So both musts are in the stage now.

## 95073bde

### MUST

**M1. Two tests fail at this commit, in the fast tier.** OBSERVED, twice, the second time alone; both pass at 85e1b035.
- `tests/test_pictures.py:447`, `test_the_mcp_bridge_returns_the_chart_and_the_ships_view_as_images_that_are_not_blank`
- `tests/test_sail_keys_doors.py:498`, `test_the_chart_and_the_ships_view_drawn_for_a_model_hold_no_id_in_labels_or_words`

Each has a client of its own that calls `readings` and then `chart`; the chart call now brings part 2 of the brief, and no picture. The bridge does what it says; the tests were not brought along, and neither file is in the builder's run as I read section 41. Least mend: both read the first result to its last part (`Whole` does it).

**M2. Two long results asked for at once: one is lost, and the model is told it is not.** OBSERVED through the protocol. `served` (`mcp_server.py:844`) writes the one slot `_parts` over whatever is there. Both calls pass `next_part` before either has parts, so the second to finish drops the first's.
- `get_brief` and `library` (the grammar, whole) sent together: each came as its part 1 ("Nothing of it is lost: call any tool for part 2"). Every later part was the library's. Parts 2 and 3 of the brief never came, the first sample among them, and the next call was run. That is fault 262 again, by another road.
- the catalogue and the grammar together: the grammar's parts 2 to 5 were lost, and the next part read "Part 2 of 9 of the result of library", which a model holding "Part 1 of 5 of the result of library" may join to it.

Before this commit both results were handed over whole. Side-by-side calls are ordinary for a model; two *long* ones are rarer (I judge that, I did not measure it). `get_brief`, `readings` and `state` sent together lose nothing (OBSERVED). Least mend: a queue in place of the slot, each result's parts served to its last before the next one's; and a test that sends two together.

### SHOULD

**S1. A way out that does not end the seat drops the unread parts, and says nothing.** OBSERVED. `next_part` (line 827) drops them before it is known whether the model leaves.
- `hand_over` refused in words (an officer who has not the deck; a call with no note): the seat goes on, two parts of the brief are gone, and the next `submit_order` was run ("setting the jib").
- `hand_over` *taken* at the captain's station keeps the station ("the deck given back, the station kept"): the same loss.

So an order can be run on a brief half read, which the commit says cannot happen. Least mend: keep the parts, and drop them only when the answer says the station is released.

**S2. "taken at once" is not always so for `stand_down` and `hand_over`.** OBSERVED. Where a turn has opened since the last result, `_unread_turn` answers first: "Your call to stand_down was not run". It happens in ordinary play: `stand_by` returns, a long library page is asked for, a turn opens, `stand_down` is sent. Likewise after a call the client cut off. The rule is older than this commit; the promise in `PART_MORE` (line 331) is new, and the unread parts are dropped as well. `opt_out` was taken at once every time. Least mend: let the two pass the unread turn while parts are pending, or do not promise it.

**S3. One road passes the limit: a tool the bridge does not list.** OBSERVED: a first call to an unlisted name (`brief`) at the captain's station brought the whole brief in one result of 51,966 characters. `_Server.call_tool` (line 1791) uses neither `next_part` nor `served`. Mid-parts such a call is also run rather than answered with the next part. Whether the real program forwards such a name I do not know. The report's "every result of every tool" is not true here. Least mend: the same two lines in that road.

**S4. Copies no test in the bridge's own file caught.** `hand_over` left out of the ways out; the token in an argument given null, mid-parts; a result of exactly 24,000 parted. The first two are ways out and want a line each.

### MAY

- **A comment is not strictly true** (line 312): "no token is shorter than a character". A character outside plain ASCII can take several tokens. The briefs held 17 to 22 such characters and the library's longest page 23, so nothing passes the limit for it.
- A result with pictures is not parted whatever its words' length (`served` passes what is not text alone). INFERRED; the chart's words were 540 characters.
- The session's pane shows "model calls journal" for a call that was not run. INFERRED from reading.

### What was asked, point by point

**(a) Byte for byte.** Yes. Sailed twenty minutes: watcher 39,880 characters in 2 parts, master 45,693 in 2, officer 48,635 in 3, captain 52,241 in 3, director 45,710 in 3. Catalogue 192,311 in 9; grammar 111,487 in 5. No part passed 23,364. Exactly 24,000 comes whole; 24,001 in two; a line longer than a part, blank lines, carriage returns, and text that looks like a part's own heading all come back the same.

**(b) A parted wake from `stand_by`.** The game takes the turn as open and unanswered; the snapshot says the floor is the model's. In lockstep the clock did not move until the last part was read and the answer sent; at the default pace it runs on, as it does while any model thinks. A `say` sent mid-parts was not run, wrote no note, and left the same turn open; said again after the last part, it was taken. A captain's question asked between the parts is not in them, and comes with the next call that is run. The wakes were parted at a limit I lowered for the probe.

**(c) A part never asked for.** The next session's first call brings the brief from its beginning. `get_brief` mid-parts brings the next part and does not start again; after the last, it gives the brief afresh.

**(d) The four ways out.** `opt_out` (with and without `final`) and the token were taken at once at every station tried, with nothing of the leaving lost; `stand_down` too, where no new turn had opened. `hand_over`: S1. The consent brief is 20,085 characters and comes whole; no consent word moved (`consent.py` is unchanged).

**(e) Other clients.** A client that never cut anything now reads a captain's first result in three calls where it was one. Any program that calls the bridge in a fixed order and does not read the parts gets a part where it looked for an answer; M1 is that, in our own tests.

**(f) Verdict 7's limits.** Instructions are 1,484 and 1,448 bytes, under 2,048.

**The helper `Whole`.** I looked for a call it hides and found none. Each older test I traced met parts once only, at its first long result, and the extra calls are the helper's own `state`, which the bridge does not run. A part that arrives in answer to some later call fails its count rather than passing. The changed stdio test asserts what it did.

**The figure 24,000** stands on its reasons, the comment above aside. **The served words** are plain and true but for M2, S1 and S2.

## 85e1b035

**The command line, as a stand-in's launch shows it.** Nothing chosen: `-c model_reasoning_effort="medium"`. A word in Settings, or for one session: that word, in small letters. `unset`: nothing said, and nothing else differs. A session's own choice does not change the Settings.

**Nothing but one plain word gets through.** Thirty values tried at the start road. Blanks inside, a quote, a semicolon, a new line, a null byte, a leading dash, a list, a table, a number, and 33 letters were each refused in words with nothing started.

**The page.** In a browser: the setting shows `medium`, keeps `High` as `high`, refuses `two words` in words and leaves what was kept, and takes empty as `medium`; the start form sends its own word. No page error.

**The settings file.** One written by the gate's build (a945f8c2) reads, with `medium`; and the gate's build reads one written by this, passing the new field over.

**The merge.** The one clash in `settings.py` keeps both sides whole: the view's parts and hull lights, and the effort's words.

### MAY
- "The reasoning effort for this one session" stays in its field after a start, so the next session takes it too unless it is cleared. OBSERVED after a refused start.
- `true` sent as a JSON boolean is taken as the word "true" (`harbour.py:3192`). The page cannot send it.
- The setting's name in the program is taken from the outside reviewer's build, as the code says. Not shown here.

## What ran

Python 3.13, stand-ins only; the mark my stand-ins leave if ever started was never written.
- At 95073bde, fast and slow: `test_mcp_server`, `test_token_doors`, `test_agent_api`: 205 passed. `test_outside_door`, `test_claude_door`, `test_settings`, `test_pictures`, `test_clock_fault`, `test_sail_keys_doors`, `test_harbour`: 359 passed, **2 failed** (M1).
- At 85e1b035, fast and slow: `test_outside_door`, `test_settings`, `test_claude_door`: 211 passed. Fast only: `test_token_doors`, `test_agent_api`, `test_pictures`, `test_sail_keys_doors`: 128 passed.
- Ten faults planted, seven caught. Effort, four of four: the page's word ignored; the pattern let out; the word unquoted; the settings' effort dropped. Parts, three of six: caught were parts kept after a way out, the limit at 40,000, and a part that answers the turn; the other three are S4. The parts' copies were run against the new tests of `test_mcp_server.py` only.

## Not checked

The real program of either maker, any real model, and any count of tokens. The whole suite. `test_mcp_server` and `test_harbour` at 85e1b035 by itself. Windows. A parted wake at the true limit of 24,000. A client that cancels a call in the instant a part is handed to it. The effort's effect on a session.
