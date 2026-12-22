**PASS WITH FINDINGS.** No musts. `test_client_has_no_network_dependencies` is PASSED as a mended test, and so are all eight rows of changed assertions.

Read: efe5e437, in the stage `wtCred5` on 7b607b70. My copy's staged difference had the same checksum before and after my plants. OBSERVED: I ran it or read the page. INFERRED: reasoned.

## In plain words

- The must of last time is mended at its cause. A page with credits must now be written plainly from end to end, or no web address in it is let stand. I could not get a script or a style past that.
- An ordinary credit in a paragraph, a list or a table still stands.
- One rare way of writing an address in a style is still not seen, and is not among the limits the test states. The old test missed it too.
- No promise of a replacement is left on the tab, in the notice or in the licences' notes. One stands in the gate's own page, which this hash did not write.
- The sentences you passed stand as you passed them, in the tab and the notice alike.

## MUST

None.

## SHOULD

**S1. An address whose scheme is split by a tab or a line's end, with no strokes, is not seen in a style or an unlisted attribute.** `tests/test_server.py`, `_style_loads` and `_Page.handle_starttag`. OBSERVED: the test said nothing, and Chromium asked for the address (caught here, so none left the machine):
- `<p style="background:url('ht\9 tps:host/a')">`, in the credits, elsewhere on the harbour's page, and on the game's page; the same in `image-set`, and with `&#9;` for the tab;
- `<style>@import "ht\9 tps:host/a";</style>`, on both pages outside the credits;
- `<set to="ht&#9;tps:host/a">` and `<meta http-equiv="refresh" content="0;url=ht&#9;tps:host/a">`.

The old test missed all of these, so nothing is lost. The last two fall under the stated limit ("an attribute not in LOADING"); the styles do not.
Least mend, tried: take tabs and line ends out of a style (after its escapes are undone) and out of an unlisted attribute, then look for an address as well. All seven forms are then told, and every file of the client still passes, under Python 3.11, 3.12 and 3.13. Or add styles to the stated limit.

**S2. A claim of leave can stand, and there are more of its kind than the builder says.** See question 7, with a small test I tried.

**S3. The gate's page still speaks of replacing the figures.** `docs/gates/gate-m8a.md`, item 5: "The chart's builder measures first, then replaces" and "replacing them is the first chart work after the gate". That was the owner's earlier word; the later ruling is "cite the source and keep it". Not this hash's, and yours to correct before the owner reads it. OBSERVED.

## MAY

- **The refusal names the line and shows the place, but does not say what to do.** "no credit's words are let stand, for line 466: <p class='x'>..." leaves a builder to guess. One more clause would serve: "write it in small letters, with double quotes, and no `<` or `--` in a comment". Things a builder would naturally write that are now refused: single quotes, capitals in a tag, `<img .../>`, a comment holding `--` or a tag's name, an `svg` with `viewBox`, a tab inside a tag.
- **Only `.html` files are read as pages.** An `.svg` or `.htm` with an oddly written address is not told. There is none today. A line asserting which kinds of file the client holds would close it.
- **Jersey** stands on the tab among pages whose terms "do not grant reuse, or could not be read". They have now been read and are "not clear", as the list says. "or are not clear" would fit all three.
- **Ifremer** is named on the tab for the Fromveur alone, while the list now adds the Rade de Brest.
- **A stylesheet written as `data:image/...`** is still not told. Chromium loaded nothing from it.

## 1. The no-network test: PASSED

**The rule, as the test decides it** (`PLAINLY`): the whole page, from first letter to last, must be made of plain text; the usual first line; comments that hold neither `<` nor `--`; tags in small letters with attributes in double quotes or bare; and `script`, `style`, `title` and `textarea` with no `<` inside. `xmp`, `iframe`, `noembed`, `noframes`, `noscript` and `plaintext` may not appear. It applies only to a page that has a credits section. A script or style inside the credits stops all words, as before.

**What I tried (OBSERVED):**
- *My five:* all told, in the credits and elsewhere, under Python 3.11.18, 3.12.3 and 3.13.18.
- *All 57 of last time, in three places each:* told, but for the `data:image` stylesheet.
- *Twenty-three new ones:* scripts and styles in `svg`, `math`, `table` and `frameset`; `image` for `img`; a zero byte and a form feed in a tag; a rule for loading ahead of time; and others. Only S1's forms loaded without being told, besides one script handler written in escapes, which the test's limit names.
- *Random pages made of what the rule allows:* 10,934 made, 900 let stand and opened, none fetched.

I found no page it lets stand in which a script's or a style's text passes for a credit's words. A credit's words in a `select` or a `template` stand, and load nothing.

**True credits:** a paragraph, a list, a table with head and caption, `em`, `code`, `abbr`, `hr`, an image of the game's own and an open `details` all stand. The page as it is stands. A live link to a source's site is refused, by your ruling.

## 2. The eight rows, by name

| Row | Verdict |
|---|---|
| `test_client_has_no_network_dependencies` | PASSED |
| `test_each_way_of_loading_from_the_web_is_seen_and_a_credit_s_plain_words_are_let_stand` | PASSED |
| `test_the_list_has_every_place_that_rests_on_a_source_whose_terms_do_not_grant_the_use` | PASSED; it asks more: all fourteen rows, by file |
| `test_every_source_on_the_list_is_named_to_a_player_with_what_is_so_of_it`, the replacement and the naming | PASSED; it asks more |
| The same, "resolved if it ever goes commercial." | PASSED; the owner's words |
| `test_a_data_file_whose_source_asks_for_a_credit_has_it_on_the_tab` | PASSED; the same words, spelt out |
| `GRANT_NOTHING`, in `test_the_tab_says_which_present_day_pages_the_features_rest_on` and `test_the_tab_says_where_the_features_positions_are_from_as_every_files_head_does` | PASSED |
| `test_truth_7_801_the_downloads_ship_the_game_by_its_rule_and_not_the_records` | PASSED |

**Does asking for less in tags give up a catch?** No, by my plants. Every load the old list of tags refused is still told, because the test looks at what a tag's attributes hold and not at its name: `embed`, `object`, `form`, `video`, `input`, an SVG's `image`, `use` and `script`. What is newly let stand is a tag that names only the game's own files.

## 3. The three Trinity House entries: PASSED

Compared as read between b1979b67 and efe5e437: in the two files only these three entries differ, only in `fix` and `source`. Every number in each is the same as before; no position or height moved. The words are the project's own. Against the pages I read last time, what is shared is names, dates and plain terms ("Argand", "first lit"). OBSERVED.

## 4. Truth 7-801

Old: "replaced, wherever that can be done, by levels worked from openly licensed observations" had to be there. New: "cited and kept, and Puertos del Estado is in that one list." must be there, and "replaced" nowhere. It holds what is so today.

I searched the tab, the notice, every note in the licences' folder and `heights/LICENCE.md`: no promise of a replacement is left. OBSERVED. A promise in other words would pass: "Open figures will take their place", put on both, was NOT CAUGHT.

## 5. The new sentences

Both stand word for word as you gave them, in the tab and in the notice. OBSERVED.
- *True by the data:* `constituents.yaml` says the levels are from "eoceanic harbour pages crediting UKHO", and seven streams say "(eoceanic, from NP255)" or its fellows.
- *The UK Hydrographic Office's terms:* the note's two quotations match its own page, and the free licence it offers is there, for a year at a time.
- *EPSG* asks that ownership be acknowledged, and *the park* that author and source be named. Both are done.
- *The new test:* I cut the UK Hydrographic Office from the tab, the notice and the list in turn, and each was caught.

I could not reach eOceanic's page for Falmouth, so that it credits the office rests on the project's record.

## 6. Last time's shoulds and mays

| | Now |
|---|---|
| S1, the limit | Most forms are now seen; the limit is stated; one gap in it (S1 above) |
| S2, `start-point` | Mended: Trinity House planted there is caught. So are eOceanic in a port file and the museum in a third fishing file |
| S3, Jersey | Mended: the quotation is the page's, and the list says "Not clear" |
| S4, "if it ever goes commercial" | Mended, in the tab, notice, clause, notes and list |
| The museum's sentence in `TuningNotes.md` | Out; the facts stay |
| Le Figaro's "substantial" | In, in its own words |
| "do not" and "don't" | One text in both places for the tides' sources, and held by the test |
| A refusal that names the tag | It names the line and shows the place |

## 7. The limit the builder says is left

It is narrower in one way and wider in another. OBSERVED:

| Planted | Result |
|---|---|
| "Leave has been given for these" on the tab alone, among the tides | **caught**, as the tab and the notice must agree there |
| A new paragraph there on the tab alone, "used by kind permission" or "in the public domain" | caught |
| "Trinity House has agreed", in the clause | caught |
| "Leave has been given for these", on the tab and in the notice | NOT CAUGHT |
| "Météo-France has agreed to this use", under the weather, on the tab alone | NOT CAUGHT |
| "seven" streams made nine, in both places | NOT CAUGHT |
| St Helier's level called Dover's, in both places | NOT CAUGHT |

So it is not the only one of its kind: any untrue sentence written in both places passes, and so does one under the weather on the tab alone.

**The smallest test that would hold a claim of leave,** tried: take the credits' words; take out the three phrases that rightly speak of leave ("no leave has been asked for these figures"; "forbids passing its figures on in any form without Météo-France's leave"; "without the leave of the FreeSail authors"); then ask that none of these words is left: leave, permission, permit, consent, agree, authorise, allow, granted, cleared, courtesy, public domain. The tab as it is passes, and each of three planted claims was caught. A claim in none of those words ("is content with this") would still pass. Run it on the notice too. The only complete test is to hold the credits' whole text, word for word, in the test.

## Tests run

In my copy, one at a time, `-p no:cacheprovider -o addopts=""`:
- `test_credits.py` 25 passed;
- `test_page_credits.py` 7 passed;
- truth 7-801 in `test_downloads.py`, 2 passed;
- the two network tests in `test_server.py`, 2 passed.

## Not checked

- The rest of `test_server.py` and `test_downloads.py`, your 1,037, the builder's 1,594, the whole suite, Windows and the cloud's checks: kept small, as you asked.
- The browser with pages under Python 3.12 and 3.13: there I ran the test's checker alone.
- Other browsers; eOceanic's Falmouth page; the trunk's headland search and demonstrations.

## Left and removed

Beside this file: `ev5.py`, `fix5.py`, `fuzz5.py`, `sel.py`, `small5.py`, `leave.py`, `plants6.py`, with `ev5.txt`, `fuzz5.txt`, `plants6.txt`, `tests7.txt`, and `pages5/`. In `ev5.txt` the browser's line for "select, option words" is a late request of the plant before it; `sel.py` shows that a `select` asks for nothing. Removed: my worktree `revCL/c5`. The stage is as I found it.
