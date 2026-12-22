# The regions' proving scenarios marked as demonstrations

*The builder's report. Branch `claude/pkg-90-demonstrations`, cut from the trunk at a99d0b48. The brief: nudge 318, on the owner's word of 22 December 2026.*

## 2026-12-22: `a15c2bdd`, its checks running

**The hash is `a15c2bdd7c5d2d50f5a4c3d280e1ee8958eb1734`.** It isn't named yet: the fast tier on Linux and Windows is queued on it (run 50967358824), and the outcome goes under a new heading below.

**For the lead to rule on: `falmouth-to-corunna` is left unmarked, and it is one of the five that no longer arrive** (carried fault 190). It isn't a region's, so by the brief I left it. A player who picks it is told nothing. If it should be marked too, that is one more head and one line moved.

### What is marked

**Fifteen of the sixteen are the regions' own:** agincourt-sound, azores, biscay-north, biscay-south, bona, canaries, channel-east, madeira, mahon, morocco, portugal, spithead, strait, tarragona and the-faro. Each was made with a block of the chart, to sail its water.

**The one left is `falmouth-to-corunna`.** It came from package 45, to answer the owner's question whether a game may start at Falmouth and sail to Madeira, and it crosses several regions. A regatta course and two regatta situations also start from it (`data/regatta/`).

### Where the mark is

| Place | What it says |
|---|---|
| The file's head, first lines | "A DEMONSTRATION OF THE REGION, not a finished scenario: left to her own orders, she may not arrive." Then why, and that it is to be made again. |
| The harbour's lists: a shelf of their own, **Demonstrations**, last of the shelves shown | The shelf's name stands over them in the begin panel's list and in the scenario maker's. |
| The line under the list, for the one chosen | "Demonstrations. The frigate from off Cape Trafalgar through the Strait to Gibraltar. Made to show the region, not a finished scenario: left to her own orders, she may not arrive." |

**The list is made in `client/harbour-shelves.yaml`.** It holds each scenario's shelf and its line, and only the harbour's page reads it. So no `name:` is changed and no code is touched.

**Why a shelf as well as the line.** The scenario maker's list shows the shelves and the names, and no line, so a mark in the line alone would never be seen there. It leaves two on the Passages shelf, `naval-cruise` and `falmouth-to-corunna`. If the lead would sooner keep all seventeen under Passages, the entries move back in that one file, the test's shelf goes with them, and the maker's list then shows no mark.

**The words** are the lead's, a little changed. "Left to her own orders" is there because she does arrive if the player sails her in.

### What it does not touch

- Read as data, every scenario in `data/scenarios/` is the same as on the trunk: only comments were added. No `.orders` file is changed.
- **A save's rules stamp moves,** since it hashes every file under `data/`, comments too. Any merge that touches `freesail/` or `data/` moves it, so this costs nothing beyond an ordinary merge.
- It does not meet the credits' hash (c5a5875c): a trial merge of the two has no conflict. `freesail/ui/harbour.py` and the harbour's page are not touched here, so this is built on the trunk.

`docs/design/Design-Harbour.md` has one line added under its table of the shelves, to say what stands now.

### The test

`tests/test_harbour.py::test_a_region_s_demonstration_says_so_where_a_player_picks_and_no_other_scenario_does` is fast (about a second) and needs no browser. It reads every scenario of the game and holds that three things agree, both ways: the mark at the head, the shelf, and the words in the line. It keeps no list of names, so a scenario made again later loses all three together or fails.

I put five faults in, one at a time, and each was caught: a marked file's head taken out, one line without the words, a head marked that the list doesn't mark, another scenario's line given the mark, and the shelf hidden.

### Tests run on `a15c2bdd`

- **Both tiers, with Chromium here: 83 passed.** `test_harbour`, `test_page_keys`, `test_page_credits` and truth 7-402 (the list by its shelves).
- **The fast tier: 166 passed.** `test_scenarios`, `test_range_audit`, `test_chart_audit`, `test_mends_109`, `test_downloads` and `test_words_and_waits`. Their 12 slow tests were not run here, as no order or setting is changed.
- None was skipped or failed. Lint and format are clean over the whole tree.

## 2026-12-22, later: `4db8d559` replaces `a15c2bdd`, with `falmouth-to-corunna` marked too

**The hash is `4db8d5598acc7bdb39e85dfa9a4fa8566aa74195`.** It isn't named yet: the fast tier on Linux and Windows is queued on it (run 50969662842). The trunk at 6b82b97c is merged last; the trunk has since gained three commits, all documents.

By the lead's ruling (nudge 319) all sixteen are now marked. Where this section and the one above differ, this one holds.

### `falmouth-to-corunna`'s own words

It is a passage and no region's own, so it doesn't say that it is.

| Place | What it says |
|---|---|
| Its head | "A DEMONSTRATION OF A PASSAGE ACROSS THE REGIONS, not a finished scenario: left to her own orders, she may not arrive." Then that it was made to prove the chart's blocks joined in play, and is to be made again. |
| Its line | "An American schooner from Falmouth round Ushant and across the Bay for Corunna, by your own courses. Made to show a passage across the regions, not a finished scenario: left to her own orders, she may not arrive." |

### Which shelf each stood on before

**All sixteen stood under Passages.** All sixteen now stand under Demonstrations, in the order they had: channel-east, spithead, falmouth-to-corunna, biscay-north, biscay-south, portugal, strait, madeira, azores, canaries, morocco, mahon, tarragona, agincourt-sound, bona and the-faro.

**One stays under Passages, not two: `naval-cruise`.** The other of the two was `falmouth-to-corunna`, before the ruling. `naval-cruise` stays because it wasn't made to prove a region. It is the frigate Amazon's cruise from Plymouth to her station off Ushant (package 36), it doesn't say of itself that it is not a gate's, and it isn't one of the five in carried fault 190.

So the Passages shelf holds one game until the sixteen are made again.

### The test

It now holds two kinds of mark, a region's and a passage's, and each file's line must match its own head. I put four more faults in, and each was caught: `falmouth-to-corunna` with its head taken out, its line given the region's words, its head given the region's words, and the scenario put back under Passages.

### Tests, on 4db8d559

- **Both tiers, with Chromium here: 83 passed.** The same files as before.
- **The fast tier: 166 passed,** the same files as before, **and 128 more** in the seven files that name the regatta, since a regatta course and two of its situations start from this scenario. Their slow tests were not run here: read as data, every scenario is the same as on the trunk, and no `.orders` file is changed.
- None was skipped or failed. Lint and format are clean over the whole tree.
- A trial merge with the credits' hash, c5a5875c, has no conflict.

## 2026-12-22, last: `4db8d559` is named; every check on it is green

**The hash is `4db8d5598acc7bdb39e85dfa9a4fa8566aa74195`, on `claude/pkg-90-demonstrations`.** Nothing but this report has changed on the branch since.

**The fast tier, both systems (run 50969662842), every job read:**

| Job | Passed | Skipped | Failed |
|---|---|---|---|
| Linux, shard 0 (with lint and format, clean) | 3,239 | 15 | 0 |
| Linux, shard 1 | 4,500 | 15 | 0 |
| Linux, shard 2 | 3,348 | 8 | 0 |
| Windows, shard 0 | 3,238 | 16 | 0 |
| Windows, shard 1 | 4,499 | 16 | 0 |
| Windows, shard 2 | 3,347 | 9 | 0 |

Shard 0 has one expected failure on each system, and so has the credits' hash. The skips are of three kinds:

- **No browser in the cloud:** 30 on each system, in `test_harbour`, `test_page_keys` and `test_ship_gl`. All three files ran here with Chromium on this same hash, both tiers, and nothing was skipped: the first two among the 83 above, and `test_ship_gl` since then (46 passed).
- **An old commit the cloud's checkout lacks:** 8 on each system, in the hull tests.
- **"The trial's launcher is bash":** 3 on Windows alone, in `test_downloads`. They passed on Linux.

**The slow tests not run** are the 12 left out of the first six files and the 75 left out of the seven that name the regatta, for the reason given above: every scenario reads the same as data, and no `.orders` file is changed.

**The trunk** is 13 commits past the one merged here (now at 641713fd). They are documents only, and a trial merge has no conflict, so I didn't push again. A trial merge with the credits' hash, `c5a5875c`, has none either, so the two can go in either order.

## 2026-12-22, the follow-up in one hash: `dee957eb`, for the lead's reader; its checks are running

**The hash is `dee957eb4ee59fbfbb6ebb74c41ca31224a140d4`, on `claude/pkg-90-demonstrations-follow`.** The trunk at `ce6fa3c6`, with `8a95274a` and `efe5e437` in it, was merged last. It holds the five points of the demonstrations' reading (nudge 338) and the five of the credits' (nudge 368). Pushed once. **Its fast tier on both systems is run 51082342965 (checks 2381), queued as I write;** I name the hash when it's green. The downloads run (51082313773, number 136) started by itself, as `tools/bundle.py` changed.

### The demonstrations' five points

1. **The test now sees all three faults.** The marked scenarios must be exactly those whose head says "not a gate's". One limit is left, and the test says it: a new region's scenario whose head leaves those words out would still pass unmarked.
2. **The mark on `falmouth-to-corunna` is said to be the lead's ruling,** the owner's to overturn, in her head, in `client/harbour-shelves.yaml` and in `Design-Harbour.md`.
3. **The Passages shelf's line** is now "A ship, a sea and a station to keep, off the mouth of the Channel."
4. **The slow tests not run on 4db8d559 were 95, not 87.** I had left out `tests/test_known_truths.py`. Eight of its 293 slow tests load seven of the sixteen scenarios. (The regatta is named there only in a comment on how the truths are numbered, and no truth there loads it.) The reader has since run the 87 and those truths, and all of them passed.
5. **"Left to her own orders, she may not arrive" is gone from seven,** head and line:

| Scenario | What a test holds, at seed 7 | Truth |
|---|---|---|
| `spithead` | She anchors at Spithead | 7-279 |
| `mahon` | She anchors at the mouth of Port Mahon | 7-294 |
| `tarragona` | She anchors in Tarragona's road | 7-499 |
| `bona` | She anchors under the Fort Genois | 7-519 |
| `the-faro` | She anchors in the road of Palermo | 7-539 |
| `canaries` | She looks into the road of Santa Cruz and stands on | 7-529 |
| `morocco` | She heaves to off Mogador | 7-559 |

Each of the seven heads names its truth. The test asks that the clause is left out only where a head does so, and that the truth named does load her. The other nine keep the clause, as no test sails them to their end. "Not pinned" is put right in the first five; the last two never said it.

### The credits' five points (nudge 368)

**1. An address split by a tab or a line's end (S1).** A browser passes over tabs and line ends anywhere in an address, so the test now takes them out before it looks. That is done in one place, for styles, for attributes it doesn't list, and **for scripts too**: `fetch("ht<tab>tps:host/a")`, with a real tab, had the same gap, and wasn't in the stated limit either.

**A long random trial of my own then found two gaps more, neither in the stated limit.** I confirmed each in Chromium, and both are mended:
- **`@import "/\host/a"` in a style.** Chromium looks ahead for an import and reads its address before undoing the escapes, so a stroke and a backslash name a host there. The test now reads a style both ways.
- **`fetch("//%68ost/a")`.** The test asked that a host start with a letter, and a browser takes a percent sign there.

The reader's forms and these are planted: fourteen more loads in all.

| Random split addresses in Chromium | Opened, as the test let them stand | Asked for a foreign address |
|---|---|---|
| The test of `efe5e437`, 100 seconds | 310 | **39** |
| The new one, two runs of 10 minutes | 1,071 | **0**, and 19 by the stated limit |
| The new one, 10 minutes of the earlier trial's odd pages | 777 | **0** |

**The stated limit** is as it was: in a script, an address written with a backslash. All 19 are of that kind. Only the page's own rule against loads from elsewhere would hold those, and it is booked for after the gate.

Under Python 3.11, 3.12 and 3.13 the client passes, and the reader's forms are told in the credits, elsewhere on the harbour's page and on the game's page.

**2. A claim of leave (S2).** A new test, `test_no_leave_is_claimed_to_a_player`, reads the tab, the notice and the clause. It takes out what they rightly say, and asks that no word of leave is left. The rightful phrases are six and not three: the clause adds two uses that are really allowed (GEBCO's public domain, and Wikipedia's facts), and "do not grant" is taken out so that a bare "grants" can be caught. All of the reader's planted claims are caught but "is content with this", and the test says in its own words that such a claim passes, and so does an untrue figure written in both places.

**3. The refusal says what to do:** "write the page's tags in small letters and their values in double quotes, with no stroke at a tag's end but in <br/>, no < or -- in a comment, and no script or style in the credits".

**4. The client's kinds of file are held:** `.html`, `.css`, `.js` and `.yaml`. A drawing planted there fails.

**5. The tab and the list agree on Ifremer,** and Jersey's terms fit what is said of them. **The cause was that nothing held the two together,** so a new test does: `test_the_tab_says_of_each_source_the_same_streams_as_the_list`. For each of the five pages with streams, the streams named on the tab are the list's, no more and no fewer, and eOceanic's "seven" is counted. It catches "seven" made nine in both places, which the reader had seen pass.

**The words a player reads, the same in the tab and the notice, as you passed them (nudge 373):**

| | Old (`efe5e437`) | New |
|---|---|---|
| Jersey | "present-day pages whose own terms do not grant reuse, or could not be read" | "present-day pages whose own terms do not grant reuse, could not be read, or are not clear" |
| Ifremer | "Ifremer and Figaro Nautisme (the Fromveur's stream)" | "Ifremer (the Fromveur's stream and, through the park's report named below, the way the flood runs in the Rade de Brest), Figaro Nautisme (the Fromveur's stream)" |

### Changed assertions, for the reader to pass by name

| Test | Old | New |
|---|---|---|
| `test_harbour.py::test_a_region_s_demonstration_says_so_where_a_player_picks_and_no_other_scenario_does` | Every marked scenario says "left to her own orders, she may not arrive"; whichever are marked | The marked are exactly those whose head says "not a gate's". Every one says it but those whose head names the truth that sails her to her end, and that truth must load her |
| `test_server.py::test_client_has_no_network_dependencies` | Any files in the client; an address seen where it stands whole | Four kinds of file; an address seen with a tab or a line's end in it, in a style as written and as read, and with any host |
| `test_server.py::test_each_way_of_loading_from_the_web_is_seen_and_a_credit_s_plain_words_are_let_stand` | A refusal names its line | It names its line and says how to write the page; fourteen more loads planted |
| `test_credits.py::test_no_leave_is_claimed_to_a_player` | (none) | New |
| `test_credits.py::test_the_tab_says_of_each_source_the_same_streams_as_the_list` | (none) | New |

**In one place a test asks for less:** the clause on not arriving is no longer asked of the seven, as it isn't true of them. The truth their heads name stands in its place.

### Tests

- **For the demonstrations, six faults planted, each caught,** the three of the reader's among them.
- **For the credits, each of the checker's 30 rules was weakened in turn, and the test fails for every one.** Of 21 faults planted in the words and the list, 20 are caught; the one that passes is the claim named above.
- **209 passed in 3:01 on `dee957eb`, none failed or skipped,** both tiers, with Chromium: the server's, credits', downloads', page credits', harbour's, scenarios' and page keys' tests.
- The trunk has gained only one note since (nudge 384), so I haven't merged it again. Lint and format are clean over the whole tree.
- **The seven truths the heads name were run whole:** 12 tests, all passed in 24:33, on the demonstrations' points joined with `efe5e437`. Nothing they read has changed since.
- **What data changed:** comments only, at the heads of eight scenarios. No `.orders` file and no figure is touched.
