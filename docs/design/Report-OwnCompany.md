# Report: a ship makes no first hail to one of her own company

The builder's account, on `claude/pkg-90-own-company`, from the trunk at 7105a7b1 (nudge 566). Built to
the lead's ruling of nudge 565. The code is **f66ae91f. NOT YET NAMED: the count of what moves is not
whole.** "Observed" is what was run on this machine, under Python 3.11.18.

## 1. What is served, old beside new (written 25 December 2026, 06:47 UTC)

| | Old, the trunk | New |
|---|---|---|
| Our log, a consort coming within four cables | "A brig-sloop of war ... is within hail, ...; British colours, the red ensign. She hails: 'What ship is that?'." | the same line, without "She hails: 'What ship is that?'" |
| Our stations, and `say to her` | the hail is `heard`, and waits for an answer | nothing is heard, and nothing waits |
| Her answer, when we hail her "what ship is that?" | "His Majesty's sloop Active. And what ship is that?" | "His Majesty's sloop Active." |
| Two consorts under the game's own captains, in our lookout's sight, meeting | "... hails her, and the words carry across the water: ..." | no line |
| Any ship that is not of our company | | word for word as before |

The primer's page 23 and `Design-Signals.md` say so, in a paragraph each.

**Two roads, not one.** The hail between two of the game's own captains was not in the question. A cruiser
takes a ship under her own orders for a stranger, closes her and speaks her (observed, by orders alone).
What each then knows of the other's nation is kept as it was, so no captain's judgement is changed.

**How I read "left alone".** A captain's own order to hail is given, carried and heard as before, the
player's or a model's. What is changed is only that a consort who answers it asks nothing back.

**The mend:** `hail.of_one_company`, which reads `signalling.one_company`; one condition in
`ships._promote_and_hail`, one in `brains.speak`, and one word handed to `hail.answer_by_table`. It goes by
orders and by squadron, and reads no name.

## 2. What moves

**No figure has been written and no pin changed.** The list so far:

| What | Found |
|---|---|
| The shipped scenes with a company, each sailed three hours on the trunk and here, every hull's whole log and every ship's last place compared | `tender`, `squadron`, `convoy`, `convoy-six`, `blockade`, `prize-home`, all six: **the same to the last line.** On the trunk no such hail is in any of them |
| Why, by reading | only a cruiser's book and a revenue cutter's have words for a first hail: a convoy's merchants never made one. And in `squadron` and `blockade` the player is not of the company |
| Pinned words in the tests, by search | ten places have "And what ship is that?", in three files; none of those hailers is seen to be of the hailed ship's company. To be shown by the runs |
| Thirteen files near it, here | running |
| The whole suite, in the cloud (51742080038) | waiting in the queue: **this is the count that settles it,** pinned days with the rest |

**If the owner's PC is free before the cloud is, these are the files,** each `tests/test_<name>.py`, with
the slow tests, on f66ae91f. They are all that make a squadron, a convoy, a prize or a ship under
another's orders, or pin whole days, and are not among the thirteen running here:

`known_truths`, `friend_and_foe_136`, `bellerophon`, `between_hulls`, `bilander`, `business`,
`concepcion`, `crews`, `director`, `director_limits`, `far_action`, `far_last_list`, `fight`,
`flags`, `handling_133`, `harbour`, `mcp_server`, `mends_75`, `nations`, `neufchatel`, `ports`,
`practice`, `prize_court`, `prizes`, `probes_90`, `range_audit`, `replies_placed`, `ship_changed`,
`the_ship_herself`, `trials_144`, `captive`, `captain_trials`, `lookout`, `regatta`, `observer`,
`replay`, `checkpoint`, `consort_leaving_saved`.

`known_truths` first: the pinned days are there. A failure counts as moved by this hash only if the trunk
passes the same test on the same machine.

A game saved on an older build, in which a consort hailed her flagship so, is replayed without that line.

## 3. What `one_company` holds, tried

**Of a convoy's merchants: everything, in both shipped convoys.** Escort and merchant, each way, and
merchant and merchant, whether they are of a set (`convoy-six`) or only under the ship's orders (`convoy`).
It holds the tender too, and a prize in company with her captor, each way. So the other builder's
trial, where a convoy's merchants were of no set with their escort, is no shortfall of this function: it
asks the orders as well as the set.

**It falls short by one step, where orders pass through another ship.** Tried with a merchant under the
Nimble, the Nimble under the Medusa, and the Medusa under us:

| | `one_company` |
|---|---|
| the Nimble and her merchant; the Medusa and the Nimble; we and the Medusa | yes |
| the Medusa and the Nimble's merchant | **no** |
| the Sparrow, a consort of the Nimble's, and the merchant | **no** |
| we and the Nimble, whose commodore is under our orders | **no** |

**What is wanted:** two ships are of one company where the orders of each, followed up from ship to ship,
come to the same ship; or where they are of one set, as now. This hash uses the function as it stands. If
it is widened, this hash follows with nothing to change here. It is read also by the private signal
(no challenge to a consort) and by the lookout, so whoever widens it moves those with it. That is for
the lead to settle.

## 4. Tests

`tests/test_own_company.py`, nine scenes, with a King's ship of no company beside the consort: the four ways of
being of one company; nothing waiting for an answer; the answer to our hail, from a far ship and a crewed;
a captain's own hail left alone; and two of the game's captains meeting. **On the trunk eight fail, and
the ninth passes, as it should:** it is the one that is left alone. Here all nine pass.

## 5. Found, older, and left alone

When two of the game's captains speak, each is meant to read the other's nation in the answer. The words
are cut apart at every apostrophe (`brains.speak`), and "His Majesty's" has one: so the ship that is
hailed by a King's ship learns nothing of her nation (observed: what the hailed captain knows is
empty). It is not given to me.
