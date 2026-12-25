# The reader's twenty-fifth verdict: the officer told that the hands are too few (carried fault 368, c8a82e03)

Read and played on the stage cb961caf (tree f961be66), beside be8fab3c, on Python 3.11.18. OBSERVED unless I say READ or INFERRED. The officers were stand-ins; no model was called and no agent program started.

**PASS WITH FINDINGS: one must, small, two shoulds, one may.** What the officer is told with the answer was true every time. The wake comes once, at the right second, by every road.

## MUST

**M1. An officer who gave no order is told that "your order" is in hand.** An officer gives two orders that must wait for hands, and is stood down. Another model takes the station and stands by for eight bells. When the hands come the new officer is woken, twice (tick 481 and 771):

> "[officer of the watch] **Your order** that waited for hands is in hand: There are the hands now to set the topgallant, and they are at it …"

It is the last officer's order. The new one was never told of it, and may go looking for an order never given, or take it for a fault. The mark is the station's name, not who holds it (`runner.py`, `TOLD_FEW`; `harness.py`, `WAITED_FOR_HANDS`). The wake may well be worth having; the words are false.

*Least mend:* "An order of this station's that waited for hands is in hand". Or end the mark when the station is left, as the captain's leave now ends.

## SHOULD

**S1. The fault is still there where the work first waits behind other work.** In the cutter, one after another: "set the mainsail", "brace the yards square", "brace the yards sharp up".

- *The answer to the last:* "bracing the yards sharp up." and nothing more.
- *The log a second after:* "some of it waits its turn, behind the same work, which waits for hands."
- *At tick 512, its turn come:* "Not hands enough on deck to brace the square sail yard; the watch is bracing the topsail yard and the topgallant yard."
- *The officer, standing by for eight bells:* never told, and never woken for it.

It is common. I gave random orders in six ships, by day and by night, and 184 made work for the hands: **89 of those stood behind other work, and their answer said nothing of it.** 43 stood for want of hands, and all 43 were told. The builder says that the log's own line tells the first kind; but a line in the log a second later is what the officer had before, too. *Least mend:* one sentence in the answer, "It waits its turn, behind …", and the same mark, so that the officer is told when it is taken up. The lead may rule that it is another piece of work.

**S2. Four things the change promises have no test.** Each was planted, and `test_officer` stayed green:

| planted | what it does |
|---|---|
| every piece of an order wakes the officer | a third wake in the test's own scene, at tick 802 (seen by hand) |
| any station's waiting order wakes any station | READ |
| hands that come while the officer's call is on its way are passed over | READ |
| "taken in turn" said as "for it yet" | READ |

## MAY

1. A person at the officer's seat is told nothing with the answer ("Order: set the topgallants."), as a player at the prompt is told nothing. Harness.md says "an order that a station gives". The log gives it to the person a second later.

## What was asked

**1. The scene, and is it true?** Four ships (frigate, merchant brig, cutter, topsail schooner), four sets of orders, given in the same instant, one second and five seconds apart; then the random orders of S1.

- *Told "not hands enough" and the work begun at once:* once in 44 of the random orders. In the frigate the mainsail was begun within two seconds, as hands came free. The log had said "not hands enough" too.
- *Told nothing, and short of hands:* never, but for S1's second road.
- Orders given in the same reply are judged rightly, each with the hands the others have taken.
- On the trunk the answers say nothing of the hands.

**2. The wake.** The cutter's officer, two orders waiting:

| standing by until | |
|---|---|
| eight bells, a glass, ten minutes, an urgent event, "the topgallant is set" | woken at 481, as the work begins; and again at 771 for the second order |
| a notable event | woken a second after the order, by the log's own line, as before |
| asleep below (a captain) | not woken |
| the first order belayed | woken for the second alone |
| the captain takes the deck back | woken all the same: true, and still the officer's order |
| the officer relieved | M1 |

Never twice for one order. A captain of another ship is woken in the same way, and nothing of it is in the player's log.

**3. What the player sees.** Nothing new at the prompt. The new line is in the player's log only when a station's order waited: "There are the hands now to set the topgallant, and they are at it." It is the ship's business, and tells nothing of how a station works. The save's data beside the line names the station, as other lines' do.

**4. The three roads.** Saved before the hands came, at the very second, and after the first wake: by checkpoint, transcript and acts the same lines at the same ticks, and the same first wake, up to where the stand-in's script ends. (A loaded game has no stand-in to reply after it, so what follows differs, by every road alike.)

**5. A save from the trunk with an order waiting.**
- *By checkpoint:* it goes on as it was: no new line, no wake.
- *By replay, saved while the work waited:* the new line and the wake come. The loader says that another build wrote it, and does not say that it parted: rightly, since nothing had yet differed.
- *By replay, saved ten minutes later:* "Its replay parted from the game as it was played between Morning watch (04:05), tick 302, and … tick 600. From there the Sherbourne's log is another game's from the same beginning." That is plain and true. It does not say how little is different, and could not know.

**6. The shared core.** `World._submit_awake` counts the work before a *station's* order, and marks after it what waits. With no station it does neither. Two shipped scenarios, trunk beside stage: `merchant-passage` for twelve hours, 746 lines, and `encounter` for an hour and a half, three ships: every digest the same.

## Planted faults, in copies

Eight planted, against the tests the change names. Two caught: the mark never set, and the answer kept silent. The four of S2 were not caught. The other two do no harm that I could find: the hands asked for and never let go (none was held after), and the sleeper's guard taken out (the line does not reach a sleeper).

## Tests run on the stage

`test_officer`, `test_captain`, `test_knowledge`, `test_evolutions`, `test_hands`, `test_checkpoint`, `test_replay`, `test_standing`, `test_words_and_waits`, `test_stand_by_words_and_action_flow`, whole, the slow ones too: **635 passed**, none failed.

## The probe of the truth of the answer

```python
r = w.ship.extra["evolutions"]; before = r._counter; n = len(w.log)
answer = tools.call(w, OFFICER, "submit_order", {"text": order})
mine = {i.order for i in r.instances if i.order > before}
w.run(2)
stands = mine & {i.order for i in r.instances if i.waiting}
short = [e for e in list(w.log)[n:] if e.kind == "evolution.waiting" and "ands enough" in e.text]
behind = [e for e in list(w.log)[n:] if e.kind == "evolution.waiting" and "ands enough" not in e.text]
told = "ands enough" in answer        # told == bool(short); stands and not told == S1
```

## Not checked

- Two model stations at once, each with an order waiting.
- The browser's page; the real API service and command-line program.
- The rest of the suite, and the pinned days but for the two above.
