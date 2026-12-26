# Two small reads for the candidate: 151's join, and 148's tip

Python 3.11, Linux.

## 1. Package 151's join of stage 5: PASS by 94064437 (1fae7717 and the test above it)

**Nothing of either side is lost.** Four files were touched by both. In `core/replay.py`, `world/ships.py` and `tests/test_hails.py` the change of each side stands in the join line for line (the two diffs compared). In `core/acts.py` only the replayed order differs from either, as told: the actor by `named_now`, the order given inside `passing_over`. No other file is neither side's.
**An order under an older doubled name still passes over.** Tried: an act kept as "captain, of the nancy, aboard the the nancy's jolly boat" is given under the name of today; without the mark nothing is passed over, with it the marked name is, and nothing stands after the order. The two do not touch: the mark is kept by names and not by the actor.
**The mended test protects what it did, and the name is earned.** The Raven is the Amazon's tender: her own captain's first line says so ("the Amazon's tender: lie in Brixham road in her company"). A strange brig opened beside us names us "the frigate" still. The two cases still ask that the other deck lists the visitor, by his post and his ship, and her own man as aboard another.
RAN on 94064437: `test_standard_cases_people`, `test_people_places`, `test_boat_command`, `test_hails`, slow tests with them: 170 passed.

## 2. Package 148's tip: PASS by 6a4789cfd (the delta above 49300e2c, but for the trunk)

Played at the page, in a browser:
- **No game yet:** the begin panel begins one unasked.
- **Played eighteen minutes, another begun from the begin panel:** "This game has not been saved; what has passed in it, to Morning watch (04:18), 1 June 1805, is lost if it is ended. Begin the other all the same, or save this one first.", with "begin it, losing what is not saved". The game in play was untouched. The second button began the other.
- **The same from the start form on the games' page**, with "start it, losing what is not saved". After it the button is gone.
- **Nothing unsaved:** begun again unasked.
- **Asked, and the FIRST button pressed again:** asked again, and nothing lost.
- **`help` at the order line:** "On this page the help is the library: press the library button above, or type 'library' at this line ..."; the button is there by that name, and `library` typed opens it. No error in the page.
- The page has two roads to the start, and both ask.

A game SAVED and then played past its save I did not play at the page; the builder's test has it, run.
RAN on 6a4789cfd: `test_begin_over_a_game`, `test_director_door`, `test_harbour`, slow tests with them: 140 passed.

## Not checked

Windows; the whole tier; the trunk's own pieces under either join; the desktop's window.
