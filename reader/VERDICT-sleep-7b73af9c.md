**FAIL** on 7b73af9c (stage `claude/trial-4` at ce323430, beside d99a00f7): my must is closed from every bed and by every call, but an older save of a player who slept from the cabin replays into another game. That is one must, small, and the same on 87dfbf87. One more is for your ruling.

Python 3.11.18, orders typed through the page's driver, scripted stand-ins only. No save of the owner's was opened; the older saves are mine, made on the trunk be8fab3c. No file of the game was changed.

## In plain words

- Wherever you went to bed, a call or a danger now has you on the quarterdeck, and your next order is taken.
- Nobody called? You wake where you slept, and come up when you say so.
- An older game in which you slept in the cabin, and gave an order that was refused, opens rightly by its checkpoint. If it has to be replayed, that order is carried out, and the ship is no longer as you left her.
- A captain lying wounded with the surgeon, and asleep, is also carried up by a call, with the wound not yet dressed.

## MUST

**M1. An older save is not replayed as it was played** (tried, schooner and frigate; the same on 87dfbf87).

On the trunk: `go below`, `sleep`, three minutes, `set the jib`, save.

| | the jib |
|---|---|
| as played | furled: "You are in the cabin; go on deck to make or take in sail." |
| the trunk's own replay, by the transcript and the acts | furled |
| the stage, by the checkpoint | furled |
| the stage, by the transcript and by the acts | **set**: "Order: set the jib." |

- This is the save of question 3 too. In the frigate a model officer called the captain, who slept on, as the trunk had it; then the order. The same parting, at the same line.
- **Cause (read):** `NeedsKeeper.heard_order` says that the order was given from the cot whenever the sleeper wakes below, and `movement.check` then obeys it. It does not ask `_before_314`, as the waking itself does. An older game's sleeper from the quarterdeck woke on deck, so the builder's test of an older save does not meet it.
- **Least mend:** no order is given from the cot in the ticks played under the older rule. And ask the builder's older-save test of the second bed.

## FOR YOUR RULING

**R1. A wounded captain asleep with the surgeon is carried up by a call** (tried, frigate; new on this tip).
- Badly hurt, `go below to the surgeon`, `sleep`, then "Breakers right ahead!": "You wake, on the quarterdeck."
- With nothing more said of the wound, 28 minutes later: "You have collapsed (a fall from the gangway) and are carried below to the surgeon".
- On d99a00f7 the same captain woke in the cockpit and the wound was dressed there.
- Lightly hurt, no harm: "Your wound is dressed where you stand".
- Your words were "wherever turned in from", with one ashore and a prisoner left where they are. If the surgeon's patient is a third, leave there one whose wound is not dressed. If not, the waking should say that the wound is still to be dressed.

## SHOULD

None.

## MAY

1. "You wake, on the quarterdeck." does not say that you were called or by what; the line that did it stands just before it on the page.
2. `how am i` or `where am i` wakes the sleeper, who then has no order from the cot: the next order of the deck is refused. The player is told where they woke, and how to come up. It is your ruling as I read it.
3. An older fault: after the surgeon says "the deck is not yours until he has judged it, in a day", `come on deck` and `put her about` are taken at once.

## What you asked

**1. My must: closed.** Tried in both ships from four beds: the quarterdeck, the cabin, the gunroom and the hold.

| Called by | Wakes | The next order |
|---|---|---|
| an urgent line | on the quarterdeck | `put her about`: taken |
| the officer's book sending for the captain | on the quarterdeck | `wear ship`: taken |
| a model officer, in the frigate: `call the captain`, the same with a reason, `tell the captain ...`, `send for the captain`, `ask the captain ...` | on the quarterdeck | `wear ship`: taken |

Called, back to bed by `go below` and `sleep`, and called again: the same each time.

**2. Not called: nobody is carried.**
- Rested: wakes in the bed slept in, from all four, and is told so.
- By own order: the order is obeyed, and the player is below still.
- Awake in the cabin when the danger comes, or at the writing there: stays below until `come on deck`.

**3. An older save.** Made on the trunk with a sleeper called, who slept on.

| Slept from | saved asleep | saved after an order |
|---|---|---|
| the quarterdeck | every road as played | every road as played |
| the cabin | every road as played | the checkpoint as played; **the replays not (M1)** |

**4. What the tests do not meet:** M1, R1 and the MAYs, all tried.

**From 87dfbf87,** in its own verdict and not sailed again here: a landfall the sea made, a night's sleep by every road of a load, a night of the naval cruise, and truth 7-897, which I passed.

## Tests

`test_stays_below` and truth 7-897 in every case and seed, with `--slow`, on the new stage: 58 passed.

## Not checked

- One asleep ashore, a prisoner, and a visitor asleep in another ship, when called. The builder says that the first two are left where they are; read, not tried.
- A real model. The rest of the suite. Saves made by 87dfbf87 itself, a build nobody has played.
