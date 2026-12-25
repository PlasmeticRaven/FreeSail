**The prize's delta, 590287e1 (stage 703a3d5d): NOT to land as it stands. One must, the stale marks already ruled, and it is wider than the ruling's least mend. Three shoulds, three mays. The rest holds.**

## Must
**M1. A sleeping captain's marks are trusted by any later far plan** (`brains.py` 589 to 607). TRIED. Known in the case of a new voyage (I found it by myself too: a trader let go off Falmouth, asleep, sold there, sold at Brest, bound home: her plan was `Falmouth outer road` alone, crossing Brittany; set on that same leg by hand she was over dry land for an hour and three quarters, up to 93 metres above the sea; in the play-through I moved her from Falmouth to Brest to save the time). **"Those marks only while the voyage is still his" does not close it.** Two ways with the voyage never changed:

| Way | What stays stale | Shown |
|---|---|---|
| F. Let go, marks laid; asleep; joined to the set again asleep; carried by it; detached asleep | his state is still `on passage`, so `leave_company` (captains.py 3003) returns at once and strikes nothing | from Mounts Bay her plan is the old marks: "crosses the land on the leg to 50 00 N 4 57 W" |
| A. Awake: marks laid, joined again (company keeps them), an order over his head, detached; then asleep | `leave_company` with state None marks him let go and leaves the legs (3028 strikes them only under a state) | the same line, the same words |

In both I set her in Mounts Bay by hand for the set's carrying of her; the plan and its test for land are the game's own. Least that covers all: the marks used only at the falling asleep itself (`fold_back`), every later far plan laid fresh; and `leave_company` dropping the legs whatever his state.

With the marks dropped, a consort (not a prize) let go plans exactly as the trunk from Brest, from Plymouth and from the open sea; only close off the road does she join the track where she is (TRIED).

## What else stays stale on a sleeping captain
| What | Place | Verdict |
|---|---|---|
| His marks | brains.py 603 | M1 |
| His state, read by `leave_company` | captains.py 3021 | M1, way F |
| `from_company`, the kind of ship he was | captains.py 2993, 3033; kept by `set_intent` for the same port | **S1** |
| `let_go_for` compares the port's name alone | captains.py 3000 | harmless once the marks are not trusted, but for S1's cut at the road |
| His destination | set anew by an order, a goal and a retaking (orders.py 1238, squadrons.py 1054, prizes.py 628); not by `business.transact` or `captive.py` 440 | READ: `let_go_for` answers no while the two differ, and yes again when the brain comes back to the old port |
| His marks when he WAKES bound elsewhere | brains.py 1085 `fold_in` gives him the new intent and leaves his legs; he lays none while he has some (captains.py 4362) | **carried, on the trunk the same** (TRIED on both): woken `bound for Brest` he has Falmouth's marks and makes for them. A fault for its own number |
| `over_head_until` | captains.py 3022; `fold_back` reads it and does not clear it | READ: a hold run out asleep makes `leave_company` take the way A road |

## Should
**S1. A ship retaken is still "a prize let go".** TRIED. Taken when bound for Falmouth, let go for Falmouth, then retaken: `is_prize` is False, her role merchant, and `from_company` is still `prize-master`. Her far plan ends at an anchor in the outer road; the trunk's goes to Carrick Road. The word should go with the prize (ask `is_prize`, or strike it in `prizes._give_intent`).

**S2. A salvage come in asleep is still lost: 372's hole for a recapture.** TRIED. Retaken by the player's ship and asleep, she anchors, the court's job is queued for the seventh day, and she is done and struck off within the same five minutes, her job with her. `lies_for_the_court` (brains.py 989) asks `is_prize`, and a salvage is not one; `prizes._court_minute` counts both. The recaptor is never paid.

**S3. The reserved fourth is never paid for a ship of war struck off asleep.** TRIED, her record altered to a King's prize of war. Sentenced: £2,300 paid, £766 reserved "with a later sentence". Awake it is paid on its day (purse £3,066). Asleep she is struck off within five minutes of the sentence, and nobody is left to pay it (`prizes.py` 1518). Before this tip she had no sentence at all, so nothing is made worse; but the log now promises it. Least: she lies while `reserved_due` stands.

## May
- **Y1.** A port shut to the captors has no court: asleep she would lie there for good and count among the far ships for good. Awake it is so on the trunk. READ.
- **Y2.** An intent given and the detaching in the next minutes, before his next judgement: his state is None, `leave_company` says and marks nothing, and she lays the port's whole track, back to sea (TRIED with a trade intent; at anchor at 6.0 hours in against 1.7). Known kin of my old S2.
- **Y3.** `captive`: the prize account says "the head money £0 (a merchantman)" of the Amazon, 36 guns and 264 men: her `role_was` is empty, the player's own ship having no role. So no head money (£1,320 by the rule) and no reserved fourth. The trunk's words also.

## The questions
1. **Far ships on shipped days, trunk beside stage**, every ship's place, heading, state and set each five minutes, and the digest of every hull's log: the same byte for byte in the-channel-observed (24 h), dispatches-falmouth (24 h), convoy (20 h), convoy-six (5 h), spithead (8 h); in merchant-schooner-plymouth the same to 19.4 h, where my time ran out. No shipped day I ran has a consort let go; M1 needs an order.
2. **My four shoulds: built as ruled.** S1 joined again she is a prize of the set (TRIED). S2 told under the player's hand and under an order over the head (TRIED), but for M1's way A. S3 the words (test passed). S4 the land by the lookout (test passed; READ).
3. **372's line planted out:** exactly the two tests fail, `KeyError: 'court'`; seven others pass. The changed end in `test_prize_court.py` only adds: every old claim is still there. It gives up nothing.
4. **Saves.** Made on 76922d3c, prize let go and asleep at 1.0 mile range, 3,121 s in:
   - by checkpoint on the stage: opens; both logs as saved; sailed on 20 hours it is the same as on 76922d3c to the last digit. She keeps the old plan and still stands 16 miles out, as a game saved so would.
   - by replay on the stage: opens; the player's log as saved, the prize's own two lines longer, her plan the new one; anchored in the road within 55 minutes; sailed on to the same 20 hours with no fault.
5. **The tests.** `test_prize_home` and `test_prize_court`: 32 of the fast tier passed; the six slow ones of the new eleven passed. Of truth 7-1105's six seeds only one was finished by me.

**`captive`** (both ships carried by the probe into Brest road, the court's day brought forward; stage and trunk): the same on both but for one line, "Amazon parts company, to make her own way into Brest". **The trunk's court sat on her already**, she being the game's first hull; 372 changes nothing there. The Didon's log, where the player is, gives the prize account and £14,355 into the Didon's purse; the Amazon's log says she is condemned. The player's own purse is not touched, the Amazon is not struck off, and the game goes on aboard the Didon (an hour watched).

## Not checked
The sailing of ways A and F to their end (the plan and the land test only; the sailing over land was watched in the trader's case). The director's hand in a long convoy. Truth 7-1105's other five seeds. A real model. The builder's 1,586 tests.
