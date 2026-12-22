FAIL: an order by a sail's key can still go to another sail (`chase` and `make out` at every door, and two orders from the boat), and a drafted book carries a stranger's true name or id past the door.

Read: the stage 8cbe89c3 (68424753 on ac12b47f), Python 3.11.18, 22 December 2026.

## In plain words

- The second of the three old faults is still here. With two cutters astern, S by E and S, at 8 and 16 cables, the player orders the farther one chased by her key; the ship chases the nearer one and the answer reads as success. It is so at the page, the console and a model's tool.
- The cause is small. The game has set phrases such as "chase the brig" and "make out the cutter"; the door's own check loses the word "brig" when it meets one and then skips the check. A change of two lines in a scratch copy stopped every case I could find.
- A player can write a guessed ship's name, or the game's own id, into a drafted book of standing orders, post it, and the ship later chases that stranger by it. The same words given straight as a standing order are refused.
- The first old fault is gone for every order the last reader listed. The third is gone: I found no id of the game's own served by any page route, tool or message I scanned.
- A game in which no key is used runs the same as before, line for line, except for the one announced line and the wording of some refusals. Older saves load and replay to the same end.
- The moved test line is right, and nothing it protected is lost.

## MUST

**1. A key's order goes to another sail (the old M2, not gone).** OBSERVED.
- Where: `freesail/orders/sails.py` `_whole` (used for `give chase` and `make her out`), `_alongside_words` and the hail's words; `freesail/api/sail_keys.py` `_with_the_keys_sails` and `_book_order`.
- What I did and saw, each order by the far sail's key, the game's own record read for the ship it went to:
  - Cutters at 172 and 180 degrees, 8 and 16 cables: `chase KEY` and `make out KEY` went to the near one, at `POST /api/order`. `chase KEY` did so too at the console and through `submit_order`.
  - Two merchant brigs at 2.0 and 2.6 miles (made out only as "a brig"), and pairs of schooners, brig-sloops and frigates: the same. Two luggers: refused rightly, as "chase the lugger" is no set phrase.
  - `the glass on`, `take a bearing of` and `keep station` refused the same pairs rightly.
  - A random sea of six sail, six times: 8 of 36 `chase` orders by key went to a wrong sail, and 8 of 36 `make out`. The other fourteen forms from the deck, and `engage` at quarters: none wrong.
  - From the boat, `come alongside KEY` of a ship two miles off pulled for a nearer frigate. `hail KEY` of a ship of the line hailed **our own ship**, with "of the line right ahead bearing NNE: what ship is that?" as the words called.
- Why: the vocabulary has `chase the brig|cutter|schooner|ship|frigate`, the same for `make out`, and `come alongside the ship`. The rig is taken into the verb, so `words_of` gives "on the larboard quarter bearing s". The key is then judged not to stand where the order takes a sail, and the refusal is never reached.
- **The same cause in the book:** `standing order "a": every glass then chase KEY` of a brig never spoken is accepted, as "chase the brig right astern bearing SE by S". The door's own rule refuses that, and does for `the glass on`. That it then goes to another brig is INFERRED; in my run the quarter had changed and it found none.
- Least mend: refuse whenever the game's search finds a ship and she is not the key's own, whether or not the key was seen in its place. Tried in a scratch copy, two lines in `_with_the_keys_sails` (`if k in named or found`; `lost = [k for k in said if found and ...]`): no wrong sail in the deck and boat seas above nor in a further one of seven, and the fast tests of `test_sail_keys_orders.py` pass. The book needs `words_of` to give the rig back for these phrases, as `navigation._sail_and_rest` does for the order.
- Tests: the like sail in `_two_like` are near enough to be "a merchant brig", which is no set phrase, so no test meets this. Add pairs made out as brig, cutter, schooner, ship and frigate, for every verb, and in the book.

**2. A drafted book takes a guess past the door.** OBSERVED.
- Where: `sail_keys.door_order` with `standing.grammar.actions_said`, which knows only a line that begins `standing order`; the road is `freesail/world/books.py` `_draft` and `_post`.
- What I did: a merchant brig Quorra in sight, her name not had. `standing order "a": at two bells then chase the Quorra` was refused. `draft a book "n": standing order "a": every glass then chase the Quorra; standing order "b": every glass then make out ship-1` was taken, and `post the book "n"` entered both.
- What I saw: at the glass, "By standing order 'a': chasing the quorra. Gave chase to a merchant brig". With the nonsense name Quixxa: "Nothing in sight answers to 'quixxa'". So a true name is told from a false one, and is obeyed. The order by `ship-1` was entered; I did not see it carried out.
- A stranger's key in a drafted sheet is turned into today's words and accepted (OBSERVED), where the standing order's rule refuses it, so it may be another sail's when it fires (INFERRED).
- The trunk takes any name anywhere, so this is not worse than the trunk; but the door is made to shut this, and the report says a standing order by a name not had is refused.
- Least mend: judge each line of a drafted sheet as the standing order it is, in the short form (`"x": ...`) too.

## SHOULD

1. **`where is Falmouth` answers of a ship.** OBSERVED, the trunk's too. With an unnamed brig called Falmouth in sight: "Falmouth: in sight, bearing SE, five cables." It is wrong of the town and tells her true name. `orders/navigation.where_is` is not in the table. None of the shipped name lists' names that I compared with the chart is exactly a mark's, so a scenario or the director must name her so. Mend: a mark's bearing asks for marks alone.
2. **A few good lines are still refused for a ship's name, and the refusal tells of her.** OBSERVED. `say to Pearce: well done` (Mr Pearce is the officer of the watch) with a ship called Pearce 40 miles off; `the bearing of Falmouth`; `send the boat to Falmouth`. The trunk is no better at the two I tried there. The report gives these verbs to carried fault 175, but as a difference of words only: here an order that names no ship is lost. Mend: where the deck's own reading finds no ship and the game would act on it, let it act on that.
3. **The answer tells that another ship has the name.** OBSERVED. A stranger has called herself the Nancy. `send the boat to the Nancy with the master` is answered in those words when there is no other Nancy; with a true Nancy 40 miles off it is answered "send the boat to the the merchant brig on the starboard quarter...". So a player can learn of a ship out of sight, and that this name may be false. Where: `_renamed`. Mend: keep the words typed in the log and the answer.
4. **A stranger's name told through a person's.** OBSERVED. A brig called Pearce, not named: `send the boat to the brig with Mr Pearce` gives "The launch away for the Pearce". `port.execute` hands `boats.called` the whole order; hand it `sail_words` alone.
5. **A key gone stale is taken into the book.** OBSERVED. `standing order "z": at sunset then chase KEY`, she being lost to sight: accepted with the key in it, and it can never find her. Refuse it in words.
6. **Two guards held by no test I ran** (plants 7 and 8 below): a test for each.

## MAY

- `chase the KEY` becomes "chase the the brig ..."; harmless to the finding, ugly in the log.
- A key in capitals is refused as an unknown name.
- "Two sail in sight answer to ..." would be untrue of the boat's hail in MUST 1 once it is refused by the mend above (it is our own ship that answers); a word for that case.
- The captain's challenge could say which sail he means in the lookout's words; the log no longer says.
- `take possession of the sail`, refused on the trunk as no ship's name, now finds the nearest sail. The report's list of orders newly obeyed leaves it out. An older save in which she had struck could replay to a prize taken (INFERRED).
- The trunk's own, for the lead: `send the boat to <a sail> with the master`, where she has no captain of her own (the convoy's ships), raises `WorldOrderError` out of the order, not a refusal. OBSERVED on both trees.

## The three old musts

- **M1: gone for every order listed.** All six, a brig named Falmouth among them, are answered letter for letter as in a twin sea with other names, the ships 40 miles off and half a mile off. What is left is SHOULD 1 and 2.
- **M2: not gone.** MUST 1.
- **M3: gone.** The encounter (3,000 s) and the convoy (1,500 s), a captain seated: every page route but the director's and the save itself, the completer, `/api/driver`, the socket's messages, every reading tool that needs no argument (not the pictures), and eighteen orders' answers. The stage serves no vessel's id. The trunk, on the encounter, serves them in the log, the state, the socket and the orders' answers.

## The nine points

1. **7bfc54be and 8af9734e, read whole.** The first does what it says. In the second: the name had, the ship lost to sight, "the strange ship", the colours struck and the pickle are as said. That the company is not mustered I read in the code and did not try. A fault it does not reach is SHOULD 3.
2. **The moved pin: passed.** At tick 9,720 the line was "By the captain, chasing: showing the private signal to palinure (...)" and is "... showing the private signal (...)", the order in its data the same; I have this from the notes, and saw the same change on the encounter at tick 300. It is what the game should say: nobody aboard had her name. The digest still covers all 819 lines. What it held beside was which ship was challenged; `test_a_captains_own_challenge_names_no_stranger_and_goes_to_the_one_he_means` holds that now. The file passes with `--slow`.
3. **An older save.** The encounter, 9,000 s, saved by the trunk's code and replayed on the stage: 251 lines, one differs (tick 300: "to renard" gone, in the text and in the data). Nothing refused; every ship ends at the same place to the last figure. From its checkpoint it loads and goes on, keeps the old line, and the player is told that another build wrote it and the game goes on under this build's rules.
4. **The limit left.** The refusal, where it is given, is true and useful. An order by key does reach another sail: MUST 1. Tried and found right otherwise: the book for verbs with no set phrase, the private signal (by its tests), the boat's `pull for`, the prize's orders, the hail from the deck.
5. **Fault 186: mended.** The name she gave is hailed and chased, and a boat is sent to her by it. Her true name is refused after it as before. The refusal of a hail still tells a real name from a nonsense word ("Nothing in sight answers to" beside "A hail is the lookout's"), near or 40 miles off: carried fault 175, as the report says.
6. **Every door.** Page, console and tool give the same answer. Lost to sight, a key is refused everywhere; seen again, the old key is refused and the new one taken; after a save and its replay the same keys find the same ships; a wrong digit is refused as an unknown name. Two true Nancys and a liar of that name: each key goes to its own.
7. **The files outside the keys' own.** No orders given: the encounter 9,000 s (the one line), the naval cruise 9,000 s, the merchant brig 9,000 s and the blockade 7,200 s are the same on both trees, every line with its data and every ship's place. With twelve or so orders in the lookout's words, the encounter and the naval cruise differ only in the challenge and in refusals' wording. The trunk's saves of the cruise with orders and of the blockade replay on the stage to their own ends.
8. **`tests/conftest.py`:** nine lines, three new names in the slow list, all of this package's own tests. No other test is found, dealt or run differently; `test_conftest_lists.py` passes.
9. **Faults planted,** one at a time, against the keys' four files other than the doors' and `test_sail_by_name.py`, fast tier:

| | Planted | Caught by |
|---|---|---|
| 1 | leeward and windward changed about | `test_a_hail_to_the_brig_to_leeward_...`, `test_from_the_launch_she_is_named_...` |
| 2 | a ship in sight called by her last name kept | `test_a_ship_whose_station_is_kept_...` |
| 3 | the guns take a hidden id | `test_every_search_by_name_passes_over_...` |
| 4 | `hull_named` takes a hidden id | the same |
| 5 | the hail takes a hidden name | `test_a_sail_that_has_given_a_false_name_...[a true one of the name]` |
| 6 | the stations table's `line` not keyed | `test_a_station_of_another_hull_is_keyed_...` |
| 7 | `movement._aboard_name` gives the true name | **nothing** in those files (94 passed), nor in `test_visitor_name.py`, `test_between_hulls.py`, `test_door_follows.py` |
| 8 | `boats._mark_position` gives the hull's id | **nothing** in those files (94 passed), nor in `test_boat_hull.py`, `test_boat_names.py`, `test_boat_towed.py` |

These two are guards new in this hash. No earlier test gave up a catch that I found.

**Tests run on the stage,** all passing: the keys' files, `test_sail_by_name.py` and `test_follow_out_of_play.py` with `--slow` (110); `test_captain_trials.py`, `test_conftest_lists.py`, `test_facade_readers.py`, `test_found_on_the_way_85.py` and `test_signals.py` with `--slow` (52); `test_agents.py`, `test_crews.py` and `test_knowledge.py` with `--slow` (180, and one expected failure).

## Not checked

- The changed browser plan: read, not run.
- The station trial's pinned day laid beside the trunk's line by line: taken from the notes; its test was run.
- The private signal with a table aboard, a real prize in hand, pictures, and a second ship's station: by reading and the builder's tests alone.
- The scan for ids in a game with a model seated on another ship, and past the hours given.
- `transfer` and `take command of` by a key: not tried.
- The builder's own fifty-seven faults, and the six-hour runs: not repeated.

---

# Second reading: 227b7fa3 (stage f322b37c)

PASS WITH FINDINGS: both musts are mended; no order by a key reached another ship in any of my seas; one new fault should be mended soon, a false name given in sight now takes orders meant for our own prize or consort.

Read: `git diff 68424753 227b7fa3`, whole. Python 3.11.18, 22 December 2026.

## In plain words

- The seas that sent 8 of 36 chases to the wrong ship before send none now. Neither did any other sea I made, from the deck, the boat, at quarters, beside struck ships, or from a second ship.
- A drafted book is judged as the standing orders in it. I found no way left to slip a guessed name or an id through a book.
- The refusals are right: 34 looked at one by one, and in each the lookout's words do fit a nearer ship.
- New: if a stranger in sight says she is the Nancy, orders for "the Nancy" go to her even when the Nancy is our own prize or a ship of our squadron that the deck knows. Before this hash most of those orders went to the true one.
- An old save in which `take possession of the sail` was refused can indeed replay to a prize taken. The load says that the game parted.

## MUST

None.

## SHOULD

1. **A liar takes the orders of a ship the deck truly knows.** OBSERVED, and new since 68424753.
   - Our own prize X, taken by `take possession of her`, and a brig at two cables given X as her false name: `scuttle the X`, `burn the prize the X` and `take the prisoners aboard from the X` find the liar. The player is told "The merchant brig is no prize of ours." On 68424753 all three find the prize.
   - A consort Lark at twelve cables and a cutter at five giving that name: `keep station`, `send the boat to` and `hail` find the liar; on 68424753 the consort. `chase` found the liar on both. With the consort out of sight they go to the liar too. (I set the consort and the false names by hand, not by a squadron and a hail in play.)
   - It can happen in play: the lies' list and the ships' names share Nancy, Union, Hope, Active and others.
   - Where: `lookout.sail_known_as` and `Lookout.known_as`, which put a name claimed and a name truly had on one footing and take the nearest. Least mend: a ship whose name is had for certain (consort, own prize, given to the player) comes before one that has only claimed it; for the prize's orders, our own prize first.
   - By her key the consort is still reached rightly.
2. **Three plants no test in the new file catches** (table below, 3, 10, 11). The eleventh matters most: the door finds the known ship and `come alongside` itself could go to another, and no test reads what that order does. A test by the order's effect, not by the door's finding.
3. **The report was not brought up to this hash.** Its first part still says "the code is 8a07c27d". The 8,994 orders, the 35 plants and the change in whose name it is are not in it; `TuningNotes.md` has the measurements in part.

## MAY

- `hail the sail KEY`, her words plain and no other near: refused with "Two sail in sight answer to ...", which is not true there ("the sail" was read as the nearest). It is refused and not misdirected.
- The refusal is wider than "too close to tell apart". The lookout's words cannot part a brig at 12.6 cables from one at 4.5 nine degrees off, nor two frigates 19 degrees apart. True to the game's rule, and useful to say in the primer.
- `chase KEY's`, `chase KEY and take in the royals`, `chase it, KEY`: refused by the game in words. No harm.
- `standing order "a": every glass then chase KEY: heave to` of a stranger is entered in today's words. The words after the colon make it an order that finds nobody (INFERRED from the finder), so it reaches no one; the refusal would be kinder.

## The lead's eight

**1. MUST 1: MENDED.**

| Where | Orders by a key | To another ship |
|---|---|---|
| The deck, the first reading's seed (36 keys, 16 forms) | 576: 432 to her, 144 refused | 0 |
| The boat, the same (36 keys, 5 forms) | 180: 105 to her, 75 refused | 0 |
| A second ship's deck, two seeds, 13 forms | 546 read by the finder; 144 given and read by the order's own record | 0 |
| Every phrase of every verb that takes a sail, and 28 more forms, seven ways of writing the key; pairs alike and lone ships; deck, boat, struck ships near | about 4,300, refusals among them; those obeyed read by their effect | 0 |
| The same phrases, twelve ways, by the farther of a pair only | deck and boat, and half the phrases at quarters, about 6,200 | 0 |

The ways: bare, with the article, a colon and words after, a possessive, "the sail KEY", "the brig KEY", "with the master", two keys in a list, "bearing S", "her, KEY", "and take in the royals". Nothing went to our own ship; `hail` of a ship of the line from the boat finds her. The phrases that take no sail were not run to an end (see Not checked).

**2. MUST 2: MENDED.** About sixty forms, each with a true name in sight, a true name 40 miles off, an id, and a nonsense word: curly and single quotes, no quotes round the title, `write a book`, `draft a sheet`, capitals, the short form, an officer named, a second line, a second order after a semicolon, `then` inside the name, conditions. No true name passed but in words to a person (`tell the master: ...`), in a note, or in words that find no ship at all (`chase after the Quorra`), and there it is treated as the nonsense word is. `chase the ship-1` is entered, exactly as `chase the ship-77` is, and found nobody when it fired: the phrase takes "the ship" and leaves "1". A condition takes no ship's name. A book drafted before this hash and posted after it is not judged: INFERRED.

**3. The refusals: right.** 34 refused chases in two random seeds, each checked: the fullest words the lookout has for her find a nearer sail as well, and none of five other ways of saying her found her. No key of a ship plainly alone was refused, but for `hail the sail KEY` above and a hail of two keys at once.

**4. Shoulds 2 and 3 as built: right for a stranger, not for a ship we know.** Yes, a ship in sight that has given a name draws an order meant for the true one. Where nobody aboard knows the true one, that is right: the only Nancy the deck knows is the one that said so, and before, the order told that there was another. The player is told no name in the answer: "Gave chase to a merchant brig ...". Where the deck does know the true one it is wrong: SHOULD 1.

**5. For your ruling.**
- (a) **Confirmed.** On the trunk ac12b47f a brig was ordered by the world's order to strike her colours, and `take possession of the sail` was refused; run on an hour and saved. From its checkpoint, on the stage: no prize, the log as it was, and "written by another build ... goes on under this build's rules". From its journal: "Possession taken of the X: Mr Blake and 8 hands put aboard her", and the load says "Its replay parted from the game as it was played between ... tick 152, and ... tick 301. From there the Amazon's log is another game's from the same beginning." Nothing is silent. I would keep it: the words are honest, and the checkpoint, which is used first, is not touched.
- (b) **Confirmed, no worse than said.** `chase the Quixxa` is entered; `chase the Quorra` in sight and `chase the Zuleka` 40 miles off are refused alike, so the refusal tells there is such a ship, not whether she is near. Fault 175's kind.

**6. Plants,** twelve, one at a time, against `tests/test_sail_keys_pairs.py` with `--slow`:

| | Planted | Caught by |
|---|---|---|
| 1 | the check on a ship not the key's own taken out | `test_a_ship_not_the_keys_own_is_refused_...` |
| 2 | a boat does not know what her ship's deck does | `test_a_name_a_sail_in_sight_has_given_...` |
| 3 | a name truly had is not one the deck knows her by | **NOT CAUGHT**; nor by the keys' `named`, `orders`, `guards` and `test_sail_by_name.py`, fast tier |
| 4 | `keep station` asks the whole sea first | `test_a_name_a_sail_in_sight_has_given_...` |
| 5 | the private signal asks the whole sea first | the same |
| 6 | "of the line" not given back to the phrase | `test_a_key_in_the_book_is_judged_...[sixty-four]` |
| 7 | `where is` takes a sail | `test_a_ship_known_by_a_towns_name_...` |
| 8 | the prize's orders ask the whole sea first | `test_a_name_a_sail_in_sight_has_given_...` |
| 9 | `pull for` takes another hull of the name first | the same |
| 10 | of two known by the name, the farther | **NOT CAUGHT**; nor by the same four |
| 11 | `come alongside`, the order itself, asks the whole sea first | **NOT CAUGHT** |
| 12 | a stale key goes into the book | `test_a_drafted_sheet_is_judged_...` and more |

**7. Assertions changed by this diff.** The moved pin is not touched here; its test passes on this stage. `test_sail_keys_guards.py::test_the_door_musters_no_company_and_a_replay_without_it_sails_the_same_day`: three more lines are read at the door, and three assertions are new; the old ones stand as they were. PASSED: it asks more, not less. `tests/conftest.py`: three names more in the slow list, all of the new file. No other assertion is changed.

**8. Tests on the stage,** `-p no:cacheprovider -o addopts=""`, all with `--slow`:

| File | |
|---|---|
| `test_sail_keys_pairs.py` | 44 passed |
| `test_sail_keys_guards.py` | 9 passed |
| `test_sail_keys_named.py` | 16 passed |
| `test_sail_keys_doors.py` | 6 passed |
| `test_sail_keys_orders.py` | 54 passed |
| `test_sail_keys.py` | 6 passed |
| `test_sail_by_name.py` | 14 passed |
| `test_orders.py` | 726 passed |
| `test_in_world.py` | 98 passed |
| `test_captain_trials.py` (the moved pin's) with `test_conftest_lists.py` | 11 passed |

**Beside these:** the trunk's saves of the first reading, replayed on this stage: the encounter (the one announced line differs), the blockade (none), the naval cruise with orders (three refusals' wording). Each ends at the same place to the last figure.

**The first reading's shoulds:** 1, 2, 3, 4 and 5 by the code and the new tests, and by my book forms and names for part of them; 6 has its test. Fault 212 by its test.

## Not checked

- The vocabulary's phrases that take no sail, with a key after them: runs begun and stopped for time, no wrong ship seen in what ran.
- The private signal with a table aboard and a real squadron at sea: the builder's tests alone.
- The builder's own 8,994 orders and 35 plants: not repeated.
- The browser's plans, and the cloud's whole suite.
