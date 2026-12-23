# Carried fault 300, 0a3b8c56: the guard's reader

**PASS WITH FINDINGS.** No must and no should; three mays. The gate's build lays the new entries on the right ship: tried, not only read.

Run in copies of my own of 0a3b8c56 and of a945f8c2 (Python 3.11, Linux). OBSERVED is run by me; BY READING is not.

## MAY

- **The claim "a two-ship game saved between acts is the same bytes" has an exception (OBSERVED).** With the player's own seat aboard the X and no station having acted there, each plain save has one entry more: the seat's state, 1,259 bytes. It is right in kind, since our own ship's seat has always been written so, and both builds load it rightly. The message and the report could say it.
- **That seat's entry is added again at each save and load by the acts in turn (OBSERVED: 1, 2, 3, 4 acts over three loads).** It sets the same state again and does no harm. It is older than this commit, for a seat aboard our own ship (the same 1, 2, 3, 4); the commit brings it to another ship's.
- **All 16 cases are slow (OBSERVED: none collected without `--slow`).** The quick tier has nothing to hold the mend. One case, the X's model leaving between two seconds, would do.

## What was asked

**a. The ship key: right in both builds (OBSERVED).** I made saves with this build, and loaded each by the acts in this build and in the gate's. The gate's loader took that road of its own choice for every save with a model's station.

| Save made at | New entry's ship | Gate's build, by the acts |
|---|---|---|
| the X's model leaves for good, then ours; and the other way about | the X | each at each step held or gone as in play, and barred |
| one of two models aboard the X leaves, the X followed | the X | that one gone and barred, the other two held |
| the officer in our launch leaves | the launch | gone and barred |
| our officer, visiting the X, leaves | the X, by his station's name there | gone and barred |
| the X's captain, visiting us, leaves | none: he is aboard us | gone and barred, as before the mend |
| the X's captain leaves, the player's seat aboard her | the X | gone and barred |

- BY READING: `acts.py`'s reading half, `replay.py`, `world.py`, `fault.py` and `harness.py` are the same in the gate's build as here. Only `saved` differs. The key is the one `_entry` has always written for another ship.
- The fault itself is there without the mend: the same leaving in the older form of the save has the X's model held and unbarred, in both builds (OBSERVED).

**b. What `world` is, and whether a ship is written twice or not at all.**

- `saved` has one caller, `World._save`, and is given the World itself, with the game's first ship current (BY READING). A harness that saves through its ship's handle comes to the same place.
- Every ship is in the World's one `hulls`, once. Her stations and the player's seat are fields of her own, so nothing is read through one ship from another. No entry was written twice in any save I made (OBSERVED).
- `or [world]` serves only a world with no `hulls`, as before.
- The tick and the count of inputs are the game's, one of each for all ships, and `_entry` writes the same two (BY READING). The leavings I checked came at their places by both roads (OBSERVED).
- **Not written:** a station whose ship is already out of the game when its model leaves. It was not before either; package 138 has that.

**c. Nothing is written twice (OBSERVED).**

- Two saves with nothing between are equal.
- The acts in the save made at a leaving are exactly the head of the game's own acts once the act is over.
- Save, load by the acts, 40 seconds, save, three times: no act of a consort's station is added. In one scene our own station gained one act in each of two rounds, and the old way gains the same. The seat is the exception (second may).

**d. The order (OBSERVED and BY READING).** I found no single act by which two models leave. I had them leave one after the other in the same second, both ways about: the first is in the acts by then, in its place, and only the second is in the added entries. Entries added together are in the order of the ships, all at one tick and count, each a state of its own station, so their order decides nothing.

**e. The slow marks: right (OBSERVED).** 16 listed, 16 collected, 16 marked, the same names; `test_conftest_lists` passes.

**f. A model that leaves in a second that then faults (BY READING ONLY).** The builder is right.

- The guard strikes the second's acts and the transcript's entry, and then takes the station's state, already released, as journaled. So no later save finds anything changed, and the leaving is in none by either road. Loaded, the model is at its watch again, and one that left for good is barred from nothing. In the game still in hand it is barred.
- **This commit leaves that the same** for every later save. It is the same for our own ship and for a consort.
- The save written inside the second, before it broke, is better than it was: a consort's leaving is now in it.
- A leaving by a door between two seconds is of the last whole second, and is not struck.

## The builder's claims

1. 8 of 16 fail without the mend, all of the model aboard the X: OBSERVED.
2. Only the save at a consort's leaving changes, by one act: OBSERVED over 160 plain saves of a two-ship game of two hours, with orders and stand-bys, none changed; but see the first may. In all my saves the two ways differ in `station_acts` alone. That a one-ship game is unchanged is BY READING.
3. An older build's save loads as it did: OBSERVED for one, made in the older form, held wrongly in both builds alike; and BY READING, since nothing that reads was changed.
4. The transcripts' road passes in all 16: OBSERVED; and in my own saves, in both builds.

## What I ran

- `python3 -m pytest -p no:cacheprovider --slow -n 2 tests/test_consort_leaving_saved.py tests/test_conftest_lists.py`: 19 passed, exit 0.
- The new file with `acts.py` as at ca084ce7: 8 failed, 8 passed, exit 1. The failing lines are below; the whole output is in verdict-300-guard-unmended.txt, beside this file.
- 13 saves of my own, each loaded three ways in two builds, 78 loads: held and barred right in all. (By the transcripts the next save's acts are not the same as the save's; that is so of the plain ones too, which the mend does not touch.)

**Not checked:** a prize; Windows; a browser; the whole suite; anything on a true older build but the gate's.

I changed nothing on the stage, pushed nothing, started no agent program and opened no save of the owner's.

## The failing output, with the mend taken out

```
E   AssertionError: acts
tests/test_consort_leaving_saved.py:84: AssertionError: acts
E   AssertionError: acts
tests/test_consort_leaving_saved.py:84: AssertionError: acts
E   AssertionError: acts
tests/test_consort_leaving_saved.py:84: AssertionError: acts
E   AssertionError: acts
tests/test_consort_leaving_saved.py:84: AssertionError: acts
E   AssertionError: acts
tests/test_consort_leaving_saved.py:84: AssertionError: acts
E   AssertionError: acts
tests/test_consort_leaving_saved.py:84: AssertionError: acts
E   AssertionError: acts
tests/test_consort_leaving_saved.py:84: AssertionError: acts
E   AssertionError: acts
tests/test_consort_leaving_saved.py:84: AssertionError: acts
FAILED tests/test_consort_leaving_saved.py::test_truth_7_998_the_save_made_at_a_leaving_has_it_whichever_ship_was_left[a model aboard the X-opt_out-by its own reply, inside one-X]
FAILED tests/test_consort_leaving_saved.py::test_truth_7_998_the_save_made_at_a_leaving_has_it_whichever_ship_was_left[a model aboard the X-opt_out-by its own reply, inside one-the ship]
FAILED tests/test_consort_leaving_saved.py::test_truth_7_998_the_save_made_at_a_leaving_has_it_whichever_ship_was_left[a model aboard the X-stand_down-between two seconds-the ship]
FAILED tests/test_consort_leaving_saved.py::test_truth_7_998_the_save_made_at_a_leaving_has_it_whichever_ship_was_left[a model aboard the X-stand_down-between two seconds-X]
FAILED tests/test_consort_leaving_saved.py::test_truth_7_998_the_save_made_at_a_leaving_has_it_whichever_ship_was_left[a model aboard the X-stand_down-by its own reply, inside one-the ship]
FAILED tests/test_consort_leaving_saved.py::test_truth_7_998_the_save_made_at_a_leaving_has_it_whichever_ship_was_left[a model aboard the X-stand_down-by its own reply, inside one-X]
FAILED tests/test_consort_leaving_saved.py::test_truth_7_998_the_save_made_at_a_leaving_has_it_whichever_ship_was_left[a model aboard the X-opt_out-between two seconds-the ship]
FAILED tests/test_consort_leaving_saved.py::test_truth_7_998_the_save_made_at_a_leaving_has_it_whichever_ship_was_left[a model aboard the X-opt_out-between two seconds-X]
8 failed, 8 passed in 79.53s (0:01:19)
```
