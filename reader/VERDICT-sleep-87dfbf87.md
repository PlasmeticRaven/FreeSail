*Read on with VERDICT-sleep-7b73af9c.md: the must below is closed there. My point 5 here missed a fault: I made no older save of one who slept from the cabin and was woken by an order, and that save replays into another game. It is the must of that verdict.*

**PASS WITH FINDINGS** on 87dfbf87 (stage `claude/trial` at d99a00f7): one MUST, half of my first must on 1aa389dc. A player who sleeps from the quarterdeck is now called, carried up and obeyed; one who goes below first and then sleeps wakes in the cabin and the order given in the danger is refused. My second must is closed, and I pass truth 7-897.

Sailed on Python 3.11.18, orders typed through the page's driver, models scripted stand-ins, in the topsail schooner and the frigate, beside my records of 1aa389dc and saves made on the trunk be8fab3c. No save of the owner's was opened. No file of the game was changed.

## In plain words

- Writing in the cabin leaves you in the cabin, and the game now says so when you finish. Where you are said to be and where you are held to be never parted in any scene.
- Asleep, you are woken by the danger, by the officer's call and by a word to you.
- If you typed `sleep` on deck, you wake on deck. If you typed `go below` and then `sleep`, you wake in the cabin and must say `come on deck` before the ship will turn.
- A night's sleep is the same night however the save is opened, and you are told of the waking once.
- An older save opens as it was. From then on the new rule holds.

## MUST

**M1. One who went to bed from the cabin is called and not carried up.** (Sent as the early word.)

| | asleep from the quarterdeck | asleep from the cabin |
|---|---|---|
| "Breakers right ahead!" | on the quarterdeck; `put her about` taken | in the cabin |
| the officer's `tell the captain the land is close`, `call the captain` | on the quarterdeck (the builder's test) | in the cabin; `put her about` **refused** |
| a landfall the sea made: "Mr Ray sends for the captain: the land sighted" | on the quarterdeck; `wear ship` taken | in the cabin; `wear ship` **refused**: "You are in the cabin; go on deck to give the helm an order." |

- This is the scene that found the must, and `go below`, `sleep` is how one goes to bed.
- What is told is true: "You wake, in the cabin. Say 'come on deck' when you will come up."
- An order that itself wakes the sleeper is obeyed from the cabin. An order given after the call is not, so it is worse to be called than not.
- It is no worse than the trunk, which refuses that order too. It is against your ruling: "one who is called is carried up by the call".
- **Cause (read):** `NeedsKeeper.wake(called=True)` goes back to `turned_in_from`, and for this sleeper that is the cabin. The builder's tests all sleep from the quarterdeck.
- **Least mend:** a call takes one asleep below to the quarterdeck, wherever they turned in from. If you mean the older words, "back to where they turned in", obey the first order after the call.

## SHOULD

None.

## MAY

1. "You wake, on the quarterdeck." does not say what woke you. The line that did stands just before it on the page. "You are called" would serve.
2. The load of an older save says that it goes on "under this build's rules". It does not say that one now wakes below. The reply to the next `sleep` does: "You stay below until you come on deck."

## The points

**1. My two musts.** The first: M1, closed for one who sleeps from the deck. The second is **closed**: at eleven at night `sleep`, `set the jib`, save. By the checkpoint, the transcript and the acts: the same place, the same jib, the same log; so too after `come on deck`. The jib is set now, since the order that wakes is obeyed.

**2. The owner's case.**
- **Writing, schooner and frigate:** a book and a letter leave the captain in the cabin. The end says "Mr Travers is done with the writing, in the cabin." `where am i`, `the master` and the deck's own check agreed at every minute, through the noon as well.
- **Asleep and an urgent thing:** the table above. Once woken on deck the player was not taken below again.
- **A night of the naval cruise,** put back to bed at each waking: woken once by the ship, for the light on Ushant, and otherwise rested, in the cabin. Nothing trivial woke the sleeper.

**3. Truth 7-897, by play, seed 7. I PASS THE CHANGE.**

| Time | The trunk | The stage |
|---|---|---|
| 10:02 | the private signal is made to us (urgent); the captain sleeps on | the same line; "You wake, on the quarterdeck." |
| 10:02:01 | "Mr Pearce sends for the captain", who sleeps on | not sent for: on deck |
| 10:25 | the hail; the officer answers; the captain is sent for, and sleeps on | the hail; the officer answers; the captain is there |

- It is the true course by the rule: the signal is the first urgent line.
- **What the old truth guarded:** that a captain not on deck at the hail is sent for. That still holds. A player asleep from the cabin was sent for at the signal and again at the hail. One who went back to sleep after the signal was woken by the hail and carried up.
- With a station at the officer's, the same. Nobody fired and nothing was struck in any of them.
- No truth now has a sleeper still asleep when she hails. The builder could add mine: sleep again after the signal.

**4. A night by every road.** Woken by a landfall the sea made: saved asleep two minutes in, and saved five minutes after the waking; opened by the checkpoint, the transcript and the acts, from the deck and from the cabin. The same waking at the same minute, the same log, told once, and not told again by the load. Rested wakings the same.

**5. An older save.** Made on the trunk in the schooner in five states; opened on the stage.

| Saved | by the checkpoint | by the transcript or the acts |
|---|---|---|
| asleep | asleep; the next urgent line wakes, on the quarterdeck | awake on the quarterdeck, the sleep refused as "rested" |
| slept through an alarm | asleep; the next urgent line wakes | the same |
| woken by an order | on the quarterdeck, the jib set as played | the same |
| below | in the cabin | the same |
| woke rested | on the quarterdeck | the same |

- The sleep refused in the replay is the older fault: the older save does not hold what the new one now writes. It is lost only where the checkpoint is not used.
- The next `sleep` in each goes by the new rule. The change is told in the reply to `sleep`: MAY 2.

## Tests

`test_stays_below` (35), `test_letters` (18) and 19 of `test_friend_and_foe_136`, with truth 7-897 in every case and seed, all with `--slow`, on the stage: 72 passed.

## Not checked

- The door's reader's musts, beyond passing their tests. A real model. A player seated below the captain's place. A sleeper aboard another ship: that is the joined tip's.
- Older saves in the frigate, and one made by 1aa389dc itself. The rest of the known truths.
