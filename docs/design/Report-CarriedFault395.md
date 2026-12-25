# Carried fault 395: a far ship out of her set is not lost from the sea

Package 134, 25 December. In gate 8b by the lead's ruling of 08:48 UTC, as grave. One commit, above the prize sent home (221, 372), 313 and "gone in". The code is one new function in `freesail/world/squadrons.py` and the two places that call it.

## 1. The fault

A ship that sails far off, unseen, is moved by a short plan: the marks she has to pass, and what she does at the last. In company she has only one line of plan, to keep her station. When she left her set that line was struck out, and nothing was put in its place. **A far ship with no plan is taken to have finished her voyage, and is struck off the sea.** She was gone at her body's next move: a second after near the player's ship, within the minute far off. Her people went with her, and nobody was told anything.

It is the trunk's. It was found on package 134's own branch, where the prize let go asleep fell into the same hole.

## 2. The roads out of a set, each tried on the trunk (6bc47193)

A convoy of five merchantmen in company of a brig-sloop, all bound for the Start, and all at far detail. M0 has a captain's judgement of her own. M1 has none, only the goal that she was given.

| Road | M0 on the trunk | M1 on the trunk | Now, both |
|---|---|---|---|
| Detached by order | sails on | gone | sail on for the Start |
| The set dissolved by order | gone | gone | the same |
| **The commodore's own signal, "The convoy to disperse"** | gone | gone | the same |
| Lost to the set as a straggler, where the set has no port of its own to send her to | gone | gone | the same |
| Ordered out of one set into another | gone before she had joined it | in the other set | in the other set, at her new station |
| Given the command of the set | gone, and the set under a ship that was nowhere | the same | leads it to the Start; the others keep station on her |

And a trader with a whole company, near the player's ship, who falls asleep at her station: detached, dissolved or released, she was gone in a second by all three (on 590287e1, whose rule for this is the trunk's). The lead asked for the signal to be tried, having only been read: it is the third line of the table, and it is as bad as it read. **A commodore who dispersed his convoy by signal sent every ship of it that was at far detail off the sea.**

A straggler lost to a set that has a port to go to was never lost from the sea: the rule for her lays her a plan of her own (`Squadron._lost`), and does so still.

## 3. What she does now

In the moment her station is struck, and only where nothing is under it:

1. **She has a captain's judgement: her own intent, laid from where she is.** A trader makes for her port by its marks; a cruiser goes back to her cruise. She is judged afresh at her next minute, as a ship detached by order always was.
2. **She has none, but was given a goal: that goal, from where she is.**
3. **She has neither: she lies to where she is until she is ordered.** Nothing tells the game where she is bound, and a ship is not made to vanish for it. An order moves her: tried.

A ship awake is not touched. She has her captain on deck, and he lays her passage (carried fault 221). Nor is a ship whose captain's station is held by a model or a player, who lies to by a rule of her own until her holder orders her.

It is built once, `squadrons._lay_her_own_way`, and called where a ship leaves a set (`Squadron.leave`) and where her body finds a station leg that is hers no longer (`keep_station`): the new commander, and any older save with such a leg in it. The prize's own mend of the same hole in `Squadron.minute` is taken out again, since this one does its work; its test stands and passes.

## 4. The tests

| Test | Cases | On the code before |
|---|---|---|
| `tests/test_company_left_asleep.py`: out of her set she sails on for where she is bound | 4 roads, M0 and M1 by each | all 4 fail |
| out of one set into another she is not lost between them | 1 | fails |
| given the command asleep she leads by her own plan | 2: M0, M1 | both fail |
| with no captain and no goal she lies to till she is ordered | 1 | fails |
| only a ship asleep with no way of her own is given one | 4 she must let be: one with a plan already, one done with the sea, one whose captain's station is held, one awake | cannot be asked: the rule is new |
| `tests/test_prize_home.py`: a trader asleep in company parts and her captain takes her in | 3 roads | all 3 fail |

**Each part taken out in turn:** ten breakages of the mend, and each is caught by at least one of these tests.

## 5. What moves

**No shipped day is seen to move, of those sailed so far.** Of the 49, twelve have a set in the first minute:

- **Three by their own files:** `blockade`, `convoy-six` and `squadron`.
- **Nine in which the trade draws a convoy or a blockade at the start:** `dispatches-falmouth`, `lugger-roscoff`, `merchant-brig`, `merchant-cutter`, `merchant-schooner-plymouth`, `merchant-ship`, `prize-home`, `smack-falmouth` and `the-channel-observed`.

`convoy` and `portugal` have none, whatever their names say. (This section first said "five", and counted those two; the view reader found it, VERDICT-25.)

`convoy-six` and `squadron` were sailed for 24 hours by the package, and `blockade`, `convoy` and `portugal` by the reader, on trees that hold this mend, with a mark made each time that the mend lays a way for a ship. It laid none in any of the five, and in the reader's three no ship left a set. The rest of the 49 are being sailed the same way, and any day that moves goes to the lead, old beside new.

Nothing new is written in a save. An older save opens as it was; if a ship in it has a station leg that is hers no longer, she sails on where she would have been gone.

## 6. Seen beside it, the trunk's, and not mended here

- **A convoy whose commodore comes in and is done with the sea sails on for ever on the course she last had** (carried fault 404). Tried on the trunk: the Harpy came in to the Start at 3½ hours. Her five merchantmen stood on past her, still "in company", and were 9 to 17 miles off in less than three hours more, over whatever lay there. No one succeeds to a commander who is gone, and no member looks for the port. (`keep_station`: "the guide is gone: hold her course".) **Mended by the commit above this one:** Report-CarriedFault404.md.
- **Two ships released in one minute: only the first is let go** (carried fault 405, by the lead's number). `ship "M0": under the orders of nobody`, and the same for M1: M0 leaves, and in leaving, the set writes its orders on every member again, M1 among them (`Squadron._released`, `_rewrite_orders`). The hoist does not do this, for each ship obeys it in her own time.

- **A division detached under a far ship that has a goal alone stands on away from the convoy,** its ships keeping their station on nobody (carried fault 407, by the lead's number; the view reader's find on this tip, and the trunk's). For later.

## 7. Checked

On this tip, as it is named:

- Lint and format, the whole tree.
- With the slow tests in: `test_company_left_asleep.py`, `test_squadrons.py`, `test_company_moved.py`, `test_prize_home.py` and `test_prize_court.py`, 185 tests, all pass. Truth 7-1105's six seeds are among them.
- The fast tests of eleven files that read a set, a sleeping ship or a captain (brains, crews, prizes, signals, far action, a changed ship, captains, the director, the anchor first, the trials of 144, the mends of 75), 298 tests, all pass.
- The guards that read the whole tree, by name: all pass.

Not run: the known truths as a whole, the gate days, Windows.
