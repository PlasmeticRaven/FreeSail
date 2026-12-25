**PASS** on 896f9194 (stage `claude/trial-4` at 33a2b383, beside its parent ce323430): my must is closed by my own saves on every road, the surgeon's patient is woken and left, and nothing I passed at 7b73af9c is undone.

Python 3.11.18, scripted stand-ins only, older saves of my own made on the trunk. No file of the game was changed. All tried unless marked read.

## In plain words

- An older game replays as it was played: the order refused from the cabin is refused again, and the jib stays furled.
- A wounded captain asleep with the surgeon hears the call, stays in the cockpit, and is dressed there.

## MUST, SHOULD

None.

## MAY

1. **The patient is told of the call and not why they are left.** By an officer: "Mr Pearce sends for the captain: the land is close." and "You wake, in the cockpit. Say 'come on deck' when you will come up." With the wound undressed that points the wrong way: "Your wound is not dressed yet; you are left with the surgeon" would be truer.
2. **Dangerously hurt and dressed,** the captain is told "you stay below under the surgeon's hands, and the deck is not yours until he has judged it, in a day". Asleep again and called, that captain is carried to the quarterdeck, as you ruled for one who is dressed. The two do not agree. The older fault, that `come on deck` is taken there at once, is the same matter.

## What you asked

| | Result |
|---|---|
| My save, schooner: `go below`, `sleep`, `set the jib` refused | furled by the checkpoint, the transcript and the acts |
| The frigate, a model officer calling; slept from the deck and from the cabin; saved asleep, and after the order | all twelve loads as played, line for line |
| Badly hurt, asleep in the cockpit; called by an urgent line, `call the captain` and `tell the captain` | woken, left, dressed there; no collapse in the hour |
| Lightly hurt | the same |
| Badly hurt, dressed, asleep, called | on the quarterdeck |
| Four beds, the urgent line, the officer's book, own order, own question, rested, in the schooner | the same as on ce323430, line for line |
| Called, abed again, called again; called awake below; called at the writing | the same |

## Tests

`test_stays_below --slow`: 48 passed.

## Not checked

- One sick in the sick berth: I found no order that makes the captain sick. One ashore and a prisoner. These are in the builder's tests; read.
- The four beds in the frigate on this commit. Truth 7-897 again.
