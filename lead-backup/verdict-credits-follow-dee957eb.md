**PASS WITH FINDINGS.** No musts. Nine of the ten points are done as the report says, and the tenth, a count in a report, I did not check. The five mended or added tests are PASSED by name.

Read: dee957eb as staged over d2c8e652, tree 35f4d0ad. My copies had the same tree. OBSERVED: I ran it or read it. INFERRED: reasoned.

## In plain words

- The address split by a tab is now seen, everywhere I tried it.
- The eight scenarios are the same as data; only comments at their heads changed.
- Each of the seven heads tells the truth: the named test loads that scenario and sails her to the end the head gives. I ran them all, and they passed.
- The stated limit of the no-network test is a little too narrow: some more addresses in a script are not seen. The old test missed them too.

## MUST

None.

## SHOULD

**S1. The stated limit does not say all that a script can hide.** `tests/test_server.py`, the comment over `WEB_ADDRESS`. It names an address put together from pieces, in escapes, or with backslashes. OBSERVED: these are none of those, the test said nothing on a page without credits, and Chromium asked for the address (caught here, so none left the machine):

| In a script | Why it is not seen |
|---|---|
| `fetch(" //name/a")`, `fetch(" ///host.org/a")`, `fetch(" //%65vil.org/a")` | A space between the quote and the strokes. With `//host.org` or `https:` it is seen |
| `"<img src=//name/a>"`, `"<img src=///host.org/a>"` | No quote right before the strokes |
| `style.background = "url(//name/a)"` | The same |
| `import("data:text/javascript,import%20%27https%3A%2F%2Fhost.org...")` | Written in percent signs; "in escapes" may be meant to cover it |

Most need a host whose name has no dot, or three strokes, so they are unlikely. No file of the client has any. Least mend: say in the comment "or one whose strokes do not stand right after a quote, or that is in percent signs". Or see them: I tried a pattern that also takes strokes after a quote and a space, and after `=` or `(`. It tells the first three rows and finds nothing in the client's thirteen scripts.

## MAY

- **M1.** On a page without credits, a script that Python does not see open hides a split scheme: `<script/>fetch("ht<tab>tps:host/a")</script>`, and the same after `<!-->`. Chromium asked. OBSERVED. A whole address there is seen, and so is all of it on the harbour's page. Least mend, tried: on such a page, look also at the whole text with tabs and line ends taken out. Both are then told, and every page still stands.
- **M2.** The demonstrations' test does not hold the end that a head names. A head that said "she anchors at Toulon" passes, and so does a truth 7-294 whose checks on the anchoring are taken out. OBSERVED. Today every head is right (question 3). A reader is the guard; the test's description could say so.
- **M3.** The new test on leave also lets by "All gave their blessing" and "They are licensed to the game". The first is of the kind it says it misses. Adding "licensed to" would catch the second.
- **M4.** St Helier's level given to Dover in both places passes, as the test's own words say.

## 1. The ten points

| Point | Done? | How I know |
|---|---|---|
| Demonstrations 1: the test sees all three faults | Yes | Plants below |
| 2: the mark on `falmouth-to-corunna` said as the lead's ruling | Yes | Read in her head, the shelves' file and `Design-Harbour.md`; each says it is the owner's to overturn |
| 3: the Passages line | Yes | Read; it fits the one scenario there, the frigate to her station off Ushant |
| 4: the count of slow tests, 95 and not 87 | Not checked | A correction to a report; I did not count |
| 5: "may not arrive" gone from seven | Yes | Read in head and line; the other nine keep it |
| Credits 1: my S1 | Yes | Below |
| 2: a claim of leave | Yes | Plants below |
| 3: the refusal says what to do | Yes | Read, and held by the test |
| 4: the client's kinds of file | Yes | An `.svg` planted there: caught |
| 5: the tab and the list agree on Ifremer; Jersey "not clear" | Yes | Read; plants below |

**My S1.** All seven of my forms, and the builder's two finds, are told in the credits, elsewhere on the harbour's page, and on the game's page. Eleven new forms of mine in styles, attributes and handlers are told too: a carriage return in the scheme, three splits in one address, a split between the strokes, capitals, a control character first, a space first, an import by `url`, a font, and a refresh to a name with no dot or with a percent sign. A form feed is not passed over by a browser and loads nothing, so letting it stand is right.

**The other limit in the comment** (an attribute not in the list, whose scheme and strokes do not show) I did not manage to pass.

## 2. The mended tests

**`test_client_has_no_network_dependencies`: PASSED.**
- *Before:* no address, seen where it stands whole. *Now:* also one split by a tab or a line's end, in a style as written and as read, with any host; and only four kinds of file.
- *Does anything caught before now pass?* None of the 66 plants of my last rounds. I also put 60,000 random strings through the old checker and the new, in seven places each. The new let by a few that the old told, and every one I looked at has a `*`, then a tab or line's end, then the strokes. No browser takes a host's name there (INFERRED), so no catch is lost.

**`test_each_way_of_loading_from_the_web_is_seen_and_a_credit_s_plain_words_are_let_stand`: PASSED.** It asks more: fourteen more loads, and a refusal that says what to do.

**`test_a_region_s_demonstration_says_so_where_a_player_picks_and_no_other_scenario_does`: PASSED.**
- *Before:* every marked scenario says she may not arrive, and head, line and shelf agree; whichever were marked. *Now:* the marked are exactly those whose heads say "not a gate's"; and the words may be left out only where the head names a truth that loads her and looks for her going aground.
- *What it gives up:* the clause is not asked of the seven, where it was untrue.

| Planted | Result |
|---|---|
| `bona` with no mark anywhere | caught |
| `naval-cruise`, a finished one, with all three marks | caught |
| `strait` without the clause, and no truth named | caught |
| `mahon` naming another scenario's truth; naming one that does not exist; its truth taken away | caught, all three |
| `mahon`'s line keeping the clause when her head does not | caught |
| The shelf's title changed | caught |
| Head giving another end; truth emptied of its anchoring | NOT CAUGHT (M2) |

**`tests/test_credits.py`, two tests added: PASSED.** Nothing in the older ones is changed.

| Planted | Result |
|---|---|
| "Seven" streams made nine in both places | caught |
| A stream added to the data and the list, not to the tab | caught |
| Ifremer's Rade de Brest cut from both | caught |
| "eOceanic grants this" in both; "Météo-France has agreed" on the tab alone | caught |
| M3's two; M4's | NOT CAUGHT |

**`tests/test_scenarios.py`:** the change is in the file's opening description alone, and it is true. No check is touched.

## 3. The scenarios

**The same as data: yes, all eight.** Trunk and stage read alike by plain YAML and by the game's own loader, and the files are line for line the same once comments are taken out.

**The seven truths: each loads its scenario, at seed 7, and holds the end its head gives.** I read each and ran it: 12 tests, all passed.

| Head | What the truth asks |
|---|---|
| `spithead`, 7-279 | A third anchoring, within half a mile of Spithead, the pilot gone; never aground |
| `mahon`, 7-294 | Anchored within six tenths of a mile of the mouth, and no dragging through the night |
| `tarragona`, 7-499 | Anchored within six tenths of a mile of the road |
| `bona`, 7-519 | Anchored within six tenths of a mile of the Fort Genois anchorage, by her own book, ordered once |
| `the-faro`, 7-539 | Through the Faro, and anchored within six tenths of a mile of Palermo road |
| `canaries`, 7-529 | Within two miles of her mark off Santa Cruz, then south of 28.30 N |
| `morocco`, 7-559 | Her order "off Mogador" given, and 8 to 25 miles off the town |

One of the tests under 7-519 has the player call all hands, so it is not "her own orders"; the first of them is, and it suffices.

## 4. `tools/bundle.py`

Only the words of one paragraph of the notice changed. I compared the program with the trunk's, part by part: nothing but text differs. So a download holds the same files, and its `LICENCES.txt` says the new sentences, the same as the tab's (held by a test). The scenarios, the shelves' file and the page that go into it have their own new words.

**Reading and writing outside the tree:** nothing new. As before, it writes to the folder it is told, to temporary folders, and to a cache of pinned downloads, by default in the system's temporary folder; and it fetches the pinned Pythons and libraries. The function that changed writes one file, in the folder it is given. INFERRED from reading; I built no download.

## 5. The harbour's words

True, and fit for a player. The Passages line is in the world's own voice. The seven lines now claim nothing false, and "Made to show the region, not a finished scenario." is plain, though not in the world's voice, as such a mark must be. The ruling on `falmouth-to-corunna` is said as the lead's, the owner's to overturn, in all three places; a player sees none of the three, as they are comments and a design note. Her line still says she may not arrive, and no test sails her there.

## Tests run

In my copies:
- `test_credits.py` 27 passed; `test_scenarios.py` 16; `test_downloads.py` 21;
- the two network tests, 2 passed; the harbour's tests on demonstrations and shelves, 4 passed;
- the seven truths, 12 passed, in two runs. I stopped the first run by its process number once its last new test had passed, as the rest repeated the second run's.

## Not checked

- The rest of `test_server.py` and `test_harbour.py`, their slow tests, `test_page_credits.py`, the whole suite, Windows and the cloud's checks.
- The report's count of 95 slow tests, its 30 weakened rules, and its random trials.
- The no-network test under Python 3.12 and 3.13; browsers other than the Chromium here.
- A download as built; whether the other nine scenarios arrive.

## Left and removed

Beside this file: `ev6.py`, `plants7.py`, `data6.py`, and `ev6.txt`, `plants7.txt`, `tests8.txt`, `truths6.txt`, `truths6b.txt`, `bundle_trunk.py`. Removed: my two worktrees. The stage is as I found it.
