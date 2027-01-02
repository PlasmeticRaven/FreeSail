NOT YET for package 153's 80faff97cec2e5ca4ba11a6292aaba7dffc50d33 (carried fault 518, the delta above 0730e82d8): one must. The model is given the owner's sentence letter for letter, and other words with it that were not approved.

The officer's reader, by play, 2 January 2027. Linux, Python 3.11. Scripted stand-ins at the API door and at the chat door's bridge; no client and no model was started.

## THE MUST: WHAT ELSE THE MODEL READS

`ship "X": intent bound for Plymouth`, her captain's station held by a model standing by.

**The API door, the whole of its turn:** reason "**your orders, changed**"; notice "You stood by until eight bells at Forenoon watch (10:03); it is now Forenoon watch (10:04): **your orders, changed**."; word "Your orders are changed: bound for Plymouth."

**The chat door, as text:**

> Your turn is open: sample at Forenoon watch (10:04) (**your orders, changed**).
> == Sample at Forenoon watch (10:04) (data from the game; reason: **your orders, changed**) ==
> Notice from the harness: You stood by until eight bells at Forenoon watch (10:03); it is now Forenoon watch (10:04): **your orders, changed**.
> **The captain tells you:** Your orders are changed: bound for Plymouth.

- **The second argument is no hidden label.** It is the reason of the turn, and every model reads it: twice at the API door, three times at the chat door. It is in her log too: "[captain] Your orders, changed; the captain is sampled again." By your own rule that is a must.
- **"The captain tells you" is untrue here:** the one told IS the captain, and the director changed the orders. Those words are the trunk's, put before every word at that door (`freesail/agents/repl.py`, line 184), but this is the first time they stand before this sentence.
- **Least mend:** the reason in the approved words themselves, "your orders are changed"; and at the chat door no speaker before it. An empty reason would be worse: the game then says "a word from the captain". Either way the words are the owner's to settle.
- **To put to the owner with it:** the answer to the director ends "it is put to whoever holds her captain's station, as orders changed". It is new, and a seated director is a model.

## THE REST IS RIGHT

- **Told once, waked once,** in the second after the order; the same for our own ship by `captain: intent ...`.
- **The same words again:** nothing told, nobody waked. "Bound" for "bound" counts as a change.
- **Another station of that ship, and our own officer:** told nothing. A captain paused or let go: told nothing, and the director's answer does not say that it was put to anyone.
- **Saves** before the turn, after it, with two changes waiting, and later: logs and stations as played, by checkpoint, transcript and acts.

**The older save opened by its acts:** her log is the play's. In our own log the answer to the director parts, and the loader says so. The state is not as played: the old change waits as a word, and the model has it at the opening. What it then reads is true of the orders that stand. A should, and I would leave it. By its checkpoint nothing waits.

**THE CHANGED TEST:** `test_of_an_intent_changed_with_her_captain_seated_it_is_not_said_that_nobody_follows_it` held that nothing tells him; `test_an_intent_changed_is_put_to_the_captain_who_is_seated_and_wakes_him` holds that he is told and waked. **I PASS IT:** the old lines were the fault, and what its name protects is asserted still.

## WHAT RAN

`told.py` in `reader/orders-90/`; `names-83/old_intent.py`, saved at 0730e82d8 and opened here. `test_small_things_153.py`, run on 6cfc515b7, which stands above this hash: passed.

## NOT CHECKED

A command-line client's own screen; orders changed by other roads than these two; the suite, plants, Windows.
