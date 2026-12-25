# Report: a ship makes no first hail to one of her own company

The builder's account, on `claude/pkg-90-own-company`, from the trunk. Built to the lead's rulings of nudges
565, 571 and 573. "Observed" is what was run on this machine, under Python 3.11.18.

**THE HASH IS NAMED: c310afa5** (25 December 2026, 09:05 UTC). **One count is still running as it is named:** 36
files on the owner's PC (section 7). Its code is two commits, f66ae91f (no first hail to one of her own
company) and ddbaaf54 (whose company a ship is of); above them tests alone (2d1290d8), the trunk at
cb663cd6 merged in, and papers. Sections 1 to 5 were written on the first commit; section 6 is the second.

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

## 2. What moves (first written at 07:01 UTC, 25 December)

**No figure has been written. One pinned line is turned round, by the lead's leave (nudge 573): 2.1.**

**2.1 Moved: one pinned line.**
`tests/test_brains.py::test_a_cruiser_chases_a_merchant_she_can_fight_and_speaks_her_within_hail`, its last
assertion, that our log has a `sail.spoke` line. The trunk passes it; f66ae91f and after fail it. A French
sloop takes a British schooner at 2,100 s and speaks her at 2,400 s, when she is his prize and under his orders:

| | On our log at 2,400 s |
|---|---|
| Old | "The sail on the starboard bow and the sail on the starboard bow are within hail of one another. The sail on the starboard bow hails her, and the words carry across the water: 'What ship is that?' 'The Betsey, prize to the Renard, from St Malo for Falmouth.' 'What ship is that?' 'The French national sloop Renard. And what ship is that?'" |
| New | no line |

He asks his own prize what ship she is, five minutes after he took her: the thing that was ruled
against. Everything before it in that test, the chase, the fight, the possession and their ticks, is
unmoved.

**The lead's question: is there a case where a cruiser speaks a merchant she does not fight? Yes.** Sailed
(07:12 UTC), in the same water, the merchant slowed as in that test, each up to three hours:

| The cruiser, and the merchant under nobody's orders | What came |
|---|---|
| British, and a British merchant | **spoken within hail; the hail and the answers on our log at 2,280 s** |
| French, and a French merchant | **the same, at 2,280 s** |
| British, and an American or a Danish merchant | she closes her, gives her up at 4,440 s, and never speaks her |
| French, and an American merchant | she hauls off at 2,880 s, and never speaks her |
| British, and a French merchant | fought and taken; spoken only afterwards, his prize. No case was found of an enemy spoken before |

The first two are now fixed in the same file, by
`test_a_cruiser_comes_up_with_a_merchant_of_no_company_of_hers_and_is_heard_to_speak_her`, and the old
assertion is its opposite:

| | The old test, turned round | The new scene, two nations |
|---|---|---|
| This hash, 2d1290d8 | passes | passes |
| The trunk's code | fails, on the captor's hail to his prize | passes: what it guards was there already |
| This hash with a cruiser's speaking taken out | passes | **fails, both** |

So no catch is given up. **Found by the way, on the trunk too, and left alone:** a cruiser does not speak a
neutral merchant in three hours, though she closes her for more than one (observed for an American, on
both trees). I have not looked for the cause.

**2.2 Not moved, or not yet counted.**

| What | Found |
|---|---|
| The six shipped scenes with a company (`tender`, `squadron`, `convoy`, `convoy-six`, `blockade`, `prize-home`), three hours each, every hull's whole log and every ship's last place | **the same as the trunk to the last line, on f66ae91f and again on ddbaaf54** (4,757 lines) |
| Why, by reading | only a cruiser's book and a revenue cutter's have words for a first hail: a convoy's merchants never made one. And in `squadron` and `blockade` the player is not of the company |
| Fifteen files near it, here, `test_friend_and_foe_136` (the private signal), `test_lookout` and `test_ships_in_sight` (`_making_ready`) among them | on ddbaaf54: **1,560 passed and one failed, which is 2.1's.** Nothing else is moved |
| The whole suite, in the cloud (51743820741, on ddbaaf54) | **stopped by me** (nudge 585) before any slow shard was read. The whole run is the stage's |
| The list below, on the owner's PC, on ddbaaf54 | running, by the ships session: 280 done, none failed but the pace floor of truth 51, which that machine fails under load |

**If the owner's PC is free before the cloud is, these are the files,** each `tests/test_<name>.py`, with
the slow tests, on **ddbaaf54**. They are all that make a squadron, a convoy, a prize or a ship under
another's orders, or pin whole days, and are not among the fifteen running here:

`known_truths`, `bellerophon`, `between_hulls`, `bilander`, `business`,
`concepcion`, `crews`, `director`, `director_limits`, `far_action`, `far_last_list`, `fight`,
`flags`, `handling_133`, `harbour`, `mcp_server`, `mends_75`, `nations`, `neufchatel`, `ports`,
`practice`, `prize_court`, `prizes`, `probes_90`, `range_audit`, `replies_placed`, `ship_changed`,
`the_ship_herself`, `trials_144`, `captive`, `captain_trials`, `regatta`, `observer`,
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

## 5. Found, older, and left alone: carried fault 375, and I had it wrong

I wrote that the ship hailed by a King's ship learns nothing of her nation. **That is not the rule of it.**
Played since over 49 pairs of ships: it goes by the hailed ship's **own answer**. If that holds an apostrophe
("His Majesty's sloop", or "On the King's service", which a cruiser of any nation says), she learns nothing
of the ship that hailed her; else she learns it rightly. A mend would change no spoken line, only what
is learned of it. It is held for a later gate (nudge 580).

## 6. Whose company a ship is of: the second commit, ddbaaf54 (nudge 571)

**The rule as built,** in the lead's words: two ships are of one company where the orders of each, followed
up from ship to ship, come to the same ship, or where the following of one comes to the other; or where
they are of one set, as before. By orders and by the set only. One function, `signalling._orders_up`, read by
`one_company` and nothing else.

- **A ring of orders ends where it began,** and twelve ships are the most that are followed.
- **A captured escort.** I asked whether her merchants would now be of her captor's company, their orders
  going through her. They are not: the game already frees every ship under a ship's orders as she is
  taken. A scene holds it.

**What it serves anew,** only for ships joined through another ship:

| Who reads it | Before | Now |
|---|---|---|
| The first hail, and the answer | as strangers | as section 1 |
| The private signal | a man of war challenges a consort's consort, and waits for the reply | no challenge |
| The lookout | he reports a sail standing towards us with her guns run out | he does not, of our own |

**Tests,** seven more in `tests/test_own_company.py`, sixteen in all. The two cases the lead names fail without
the piece, each by play:

| Scene | With `one_company` as it was |
|---|---|
| We, and a ship whose commodore is under our orders: no first hail | she hails us |
| Two cruisers joined through a third: they speak, no hail is heard, no private signal is made | the signal is made |
| The Medusa and a merchant under the Active, who is under her; then the Medusa put under us | strangers |
| A ring of two, a ring of three, and a ship under herself; a stranger beside them | passes: it followed nothing. It is there for the piece itself |
| A captured escort's merchant and the captor | passes, as it must |

## 7. The naming: which checks ran, and which did not

| Check | On | Result |
|---|---|---|
| Fifteen files near it whole, with the slow tests, here | ddbaaf54, the whole of its code | 1,560 passed; one failed, the assertion of 2.1, since turned round by the lead's leave |
| Its own and its changed tests (`test_own_company`, `test_brains`), and the slow lists', whole, here | **c310afa5** | **31 passed**, none failed |
| The six shipped scenes with a company, three hours each, against the trunk | ddbaaf54 | the same to the last line |
| Joined with the hails' first hash (718f36cb), here and not pushed: six files of the two | the join | 195 passed, none failed |
| The lint and the format | **c310afa5** | clean |
| 36 files on the owner's PC, `test_known_truths` and so the pinned days among them | ddbaaf54 | **STILL RUNNING:** 280 tests done, none failed but a pace floor |
| The cloud's whole suite | | **not run:** stopped. The stage's whole run stands for it |
| The cloud's push check (51755233254) | **c310afa5** | **has not run:** it waits in the queue. None has ended red |

**What moves, as far as it is counted: one pinned line** (2.1), passed by the lead (nudge 574). No figure is
written, and no pinned day is known to be moved; the 36 files and the stage's whole run have the last
word on the days.

**It touches** `world/hail.py`, `world/ships.py`, `world/brains.py` and `world/signalling.py`; the primer's page 23 and
`Design-Signals.md`. **Its own tests:** `tests/test_own_company.py`, sixteen, new; and in `tests/test_brains.py` one
assertion turned round and one scene, for two nations, added. It joins the hails' first hash without a conflict.
