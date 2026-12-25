# Report: carried fault 353, `where am i` refused to an officer without the deck

The builder's account, on `claude/pkg-90-where-am-i`, from the trunk at 31d792ae. **The hash is e887b72c: section 2.**
Section 1 is the account of 1c6ebf49, which it replaces. "Observed" is what
was run on this machine under Python 3.11.18.

**What it was (observed).** A model at the officer of the watch's station, without the deck, was
refused `where am i` in his own ship: "The officer of the watch has not the deck: the captain gives it
with 'you have the deck', and until then no order is given." It was wider than the fault as carried:
**every question put as an order was refused him,** `my keeping`, `the wind` and `what is in sight` among
them. The player at the same seat without the deck, and a model at the master's station, were
answered each of them. `how am i` and `go to the quarterdeck` were answered him, by a list of their own.

**The mend, 1c6ebf49.** A question moves nothing: it is answered to a station with the deck or without.
One function (`tools.question`: the grammar's own readings, and what the prompt answers without its
article) and one condition where `tools.call` refuses for want of the deck.

| What he asks, without the deck | Old | New |
|---|---|---|
| `where am i` | the refusal above | "Where am i: aboard the Amazon, on the quarterdeck." |
| `my keeping` | the refusal | "My keeping: You keep nothing, and nothing lies here." |
| `the wind` | the refusal | "The wind: 14 knots, from W, ..." |
| `the true wind`, from the gunroom | the refusal | where it is to be had: on deck |
| `set the royals`, `heave to` | the refusal | the refusal, word for word |

**What does not change.** He has no deck by asking. What he may know where he stands is as it was. The
captain's station is left alone: a question from a captain whose deck is lent to his book takes it
back, as today. No brief and no tool's description is touched.

**Tests:** seven in `tests/test_officer.py`: six questions, each answered in the same words as with the
deck, with three orders refused beside each; and the question asked below. Each fails on the trunk.

**Runs:** on 1c6ebf49, with the slow tests.

| What was run | Passed | Failed |
|---|---|---|
| the seven tests, with the mend | 7 | 0 |
| the same seven, with the trunk's `tools.py` put back | 0 | 7, as they should |
| the nine nearest files: `test_officer`, `test_captain`, `test_knowledge`, `test_agents`, `test_stand_by_words_and_action_flow`, `test_people`, `test_mcp_server`, `test_reckoning`, `test_wardroom_doors` | 512, and one expected to fail as before | 0 |

A whole suite has not been run on it. The trunk has moved since, to 40a59275, with papers only: no line
of the game or its tests is changed there, and the two join without a conflict (tried, not pushed).

**Its place:** after the first hash of the hails, as ruled. It touches `tools.py`, which others hold open:
one new function and one condition in `call`, and nothing moved.

## 2. The reader's must, and the naming again (25 December 2026, 07:28 UTC): **e887b72c IS NAMED** (at 07:59 UTC), in the place of 1c6ebf49

**What was wrong in 1c6ebf49,** as the journals' reader found: it asked what the prompt answers of itself,
and that names a sail and never asks where the asker stands. So an officer in the gunroom without the
deck, or asleep there, was told every sail's state, a yard's and a mast's strain.

**The mend is the reader's own, taken whole:** `tools.question` is gone, and `tools.call` asks
`tools.reading_order`, which is what the player's seat asks. Against the trunk the code is now one condition.
**I looked for a better one and found none:** with it the two seats are the same by one function.

**Every question a model officer without the deck is now answered or refused as the player's seat is.**
Tried with **536 ways of asking**: every reading the game's words have, with and without its article; each sail,
some yards and masts, and the groups of sails; the four rooms; and four orders. Each was put to a model and to
the player at the officer's seat, neither with the deck:

| Where he stands | Refused for want of the deck, of 536: the trunk | 1c6ebf49 | e887b72c | the player | Answered to one and refused to the other |
|---|---|---|---|---|---|
| on the quarterdeck | 536 | 22 | 42 | 42 | **none** |
| in the gunroom | 536 | 22 | 42 | 42 | **none** |
| asleep in the gunroom | 536 | 22 | 42 | 42 | **none** |

Awake, the words are the same too, but where they name him (13: who is at the station, and by what door).
Asleep, a model is told "you are asleep", and the player's own question wakes him, as before.

**1c6ebf49's seven tests, each against the player:**

| Asked | The trunk | 1c6ebf49 and e887b72c, word for word the same | The player |
|---|---|---|---|
| `where am i` | refused | "Where am i: aboard the Amazon, on the quarterdeck." | the same |
| `Where am I?` | refused | the same as that | the same |
| `my keeping` | refused | "My keeping: You keep nothing, and nothing lies here." | the same |
| `the wind` | refused | "The wind: 14 knots, from W, at the mean." | the same |
| `what is in sight` | refused | "What is in sight: Godolphin Hill bearing N by E, ..." | the same |
| `reckoning` | refused | "The reckoning: 49° 30' N, 5° 30' W by account; ..." | the same |
| `the true wind`, from the gunroom | refused | "... to be had on deck, aloft or ashore; you are in the gunroom." | the same |

**What changes from 1c6ebf49:**

| | 1c6ebf49 | e887b72c | The player |
|---|---|---|---|
| a sail, a group of sails, a yard, a mast, by its name (`the fore topsail`, `the topsails`, `the sails`, `the main yard`) | told: "The fore topsail: loosed.", from the gunroom | refused for want of the deck, as on the trunk | refused |
| `the booms`, `the sail room`, `the boatswain's store`, `the ground tackle` | refused | "The booms hold 12 spare spars: ...", and so for each | the same |
| words that are half a question (`time`, `hold`, `course made good`, `distance to`) | some answered "not carried out", some refused | each as the player | the same |

**Tests:** six more in `tests/test_officer.py`: the sails, a yard and a mast asked for on deck, in the gunroom
and asleep there, while the captain has them handled; the four rooms; and 26 ways of asking put to a
model and to the player, on deck and below, one answer for both. All six fail on 1c6ebf49. The first
seven pass on both.

**Where it meets the others:** it joins the trunk without a conflict, and package 138's tip, and the
first hash of the hails (each tried by git, not pushed).

**Which checks ran, and which did not,** all on e887b72c:

| Check | Result |
|---|---|
| The nine nearest files whole, with the slow tests, here (the same nine as in section 1) | **518 passed**, none failed, one expected failure older than this work |
| The lint and the format | clean |
| The cloud's push check (51747390406) | **has not run:** it waits in the queue. That of 1c6ebf49 was cancelled by this push. None has ended red |
| A whole suite | **has not been run** on it |

**What it touches:** `freesail/agents/tools.py`, one condition and its comment, three lines. **Its own tests:** the
thirteen in `tests/test_officer.py` under carried fault 353. No older test, no figure and no brief is changed.

It comes after the first hash of the hails (9760484f), as ruled.
