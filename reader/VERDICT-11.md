FAIL, on one must, with two faces and one cause. The tenth verdict's must is closed on the quay and in the boat. It opens again when the player's **own** ship brings them off: once aboard her, the prompt is the other ship's captain's.

The eleventh reading, 24 December 2026: carried fault 303's fifth commit, a2ecafd43, the delta on 67f16a904. Read on the stage `claude/trial-3` at 9dc47e8a (tree ae3506c6), whose four files are the commit's own. RUN means I ran it and saw it. READ means I had it from the code.

## FINDINGS

**M1, a must. Brought off by their own ship's boat, a visitor comes home without their voice.** RUN.

`freesail/world/dealings.py:3681`, `_aboard_again`. For one of this ship's own company it sets "aboard" and the place, and no more. An ordinary homecoming goes through `movement.put_aboard`, which also moves the prompt (`_drivers_follow`) and a model's station. This commit is the first to send a visitor home by the shore's boat (`movement.py:915`), and that road does neither.

*The player,* by typed orders:
- Captain Bowen visits the Swift and goes ashore from her. She weighs and leaves the port. "Come aboard" brings the Amazon's boat, and Bowen is aboard the Amazon, his own ship.
- **"Where am i": "aboard the Swift, on the quarterdeck."** `followed` is still the Swift, and the prompt is Captain Pope's.
- **"Go to the cabin", typed aboard the Amazon, sent Pope below in the Swift.** Her log: "Captain Pope stands aside at your order". The player has no word left for their own ship.
- *It needs no sailing in an older save.* `left_hull` is empty there, so the player's own ship is always the one that comes. Five such saves, from the stage of the seventh reading, the gate's build and the stage of the tenth, all ended with Pope's prompt, both ships in port.

*A model,* the suite's scripted stand-in: an officer of the Lynx, ashore from the Amazon, is brought off by the Lynx.
- It is aboard its own ship, and still holds "officer of the watch, of the lynx, aboard the amazon", in the Amazon.
- "Go below": "Nobody is named at the station". Its own station in the Lynx is empty.

*A mend, tried in a throwaway copy:* in `_aboard_again`, one of her own who left another hull (`left_hull`), or whose prompt follows another, goes by `put_aboard` like the rest. Both faces came right, the old save too. The five files on visitors, boats and captives passed, 66.

*Why the new test did not see it:* `test_the_ship_he_visited_gone_his_own_ships_boat_brings_him_off` checks where he is, and types nothing after.

**S1, a should. `come aboard` asks one ship only, though the other lies there too.** RUN. The Swift's boat was lost while the player was ashore from her. "Come aboard" is refused, "The launch is lost", with the Amazon at anchor in the same port with her boats. The player is held ashore while the Swift stays. `movement.py:915`: where the first cannot send, try the next.

**S2, a should, older damage. A player already left "in the boat" by the old fault has no way out.** RUN on a save of the gate's build, taken after the old fault had struck.
- The prompt is theirs now, as the builder says. But "come aboard", "hire a waterman" and "send the boat" are each refused, because they are "in the boat", and no boat has them.
- Such a save cannot be played on. *Mend, not tried:* "come aboard" from one who is in no boat's list. If you rule it out of 303, it wants a line of its own.

**m1, a may.** `dealings.py:3066`: "the one man adrift" counts men ashore or in a boat anywhere in the world. With two adrift it takes the host's own man, as the old builds did. The boat's own errand and port would tell them apart. In a new game I found no road that reaches this branch wrongly: a list with no ships is still made for "send the boat ashore with" an officer, and there the officer himself is always the one adrift. RUN and READ.

## 1. IS THE TENTH'S MUST CLOSED?

| the road | who has the prompt | |
|---|---|---|
| ashore from the ship visited | the player; "weigh" refused | closed, RUN |
| in her boat, coming off; and aboard her again | the player, a visitor | closed, RUN |
| ashore, the visited ship sailed | the player | closed, RUN |
| then brought off by their own ship | **her captain** | **M1**, RUN |
| ashore, the visited ship gone from the world | the player; brought off, and right after, because her hull is gone | closed, RUN |
| ashore, neither ship in the port | the player; told to write a letter or take a passage | closed, RUN |
| landed by a waterman, from an older save | the player, until M1 | RUN |

Their own ship lost: I did not try it. The first ship of a game is never taken out of the world. READ.

## 2. `left_hull` AND THE SAVES

- **An older checkpoint, a visitor landing or in a waterman's pull: mended,** the first should of my tenth. The right one is landed, from the gate's build and from both stages. RUN. Then M1.
- **Saved while being fetched, after the old fault had struck:** nothing to mend from. S2.
- **A game saved on this build,** by checkpoint and by replay, at three moments: landing, on the quay, and coming off. The same people in the same places at load; then "come aboard" and five minutes more: the same log digest in both ships. RUN.
- **Pointing at a hull that is gone:** `hull_of` finds none, and `come aboard` goes on to the player's own ship. RUN. `find_landed` is asked only of a hull that is there. READ. A hull *taken* I did not try.
- It is kept after the person is aboard again, and does no harm: every reader asks first whether they are aboard. READ.

## 3. WHICHEVER LIES AT THAT PORT

- Both: the ship the player came ashore from. One: that one. Neither: refused in words. RUN.
- The choice is by the two names in a fixed order, so it is the same at every load of a save made here. RUN. An older save chooses otherwise, having no `left_hull`.

## 4. THE SECOND SHOULD OF THE TENTH

Done as I meant. The half of the fall-back is out, a list that names a ship gives that ship's man or nobody, and the other two pieces have a test each. READ, and the tests RUN.

## 5. WHAT ELSE

- **No pin moved.** On this stage, with the chart's step 0 in it: the merchant passage df9e0d2e3f011897, the intent 22afe7363d153f4c, truth 78 9ab5c2beb3aca2a3. They are the step's own figures from my sixth verdict. RUN.
- **A boat manned by the player,** as a hull of her own, is not touched by this road that I found. RUN once, to the quay and no farther.
- Nothing else that the builder has not said.

## RUN

Linux, Python 3.13, `--slow`, on the stage:
- `test_visitor_ashore.py`, `test_boat_names.py`, `test_between_hulls.py`, `test_aboard_another.py`, `test_company_moved.py`, `test_ship_changed.py`, `test_determinism.py`, `test_boat_hull.py`, `test_captive.py`: **195 passed**.
- `test_known_truths.py` with `-k "7_401 or boat or visitor or aboard_another or captive"`: **27 passed**.

No file of the stage or of the builder's branch was changed.

## NOT CHECKED

The served page itself: I typed by the page's own driver, in the tests' way. The rest of the truths and the slow tier. The other pinned days. A visited ship taken by an enemy. The player in command of a second ship. Windows.
