# Report: carried fault 353, `where am i` refused to an officer without the deck

The builder's account, on `claude/pkg-90-where-am-i`, from the trunk at 31d792ae. "Observed" is what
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
