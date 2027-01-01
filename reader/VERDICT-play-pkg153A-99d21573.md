# Package 153, group A, the second successor: 99d215732. The play's side

**PASS on the must it answers: the captain who turns in gives the deck, and the line says to whom.** I read only that, and not the officer's lines, where the officer's reader has a must of its own.

Read: 99d215732181f2cdca18a2bb558672886733fdee, beside the trunk 24bb47386 and the last hash 91e6a641. Python 3.11.18, Linux. The officer's station was held by a scripted stand-in; no model was run. Scripts and outputs: `reader/scripts/leave153/turnin/`.

## 1. Every road

| With an officer seated who has not the deck | Who has it after | The line |
|---|---|---|
| `sleep`, `turn in`, from the quarterdeck or from aloft | the officer | "You turn in below, in the cabin; the deck is given to Mr Pearce. ..." |
| `go below`, `go to the gunroom` | the officer | "...; the deck is given to Mr Pearce." |
| `sleep` in the cabin, the deck given on going below | the officer still | as the trunk |
| `sleep` in the cabin, the deck taken back there | the captain | as the trunk |
| `sleep`, the officer having it already | the officer | as the trunk |
| into the boat; wounded and carried below | the officer, with the command | "The command devolves on Mr Pearce, ..." |
| the officer sick or asleep | nobody | "...; Mr Pearce cannot take the deck, and nobody has it." |

- **A model captain's "asleep below until called"** I did not play; its test holds it.
- **The officer is told once:** one notice, "The captain on going below gives you the deck at ...", and one line in the log.
- **On deck again the deck is the officer's still,** however the captain came there, until `I have the deck`; that is answered "The captain has the deck." You asked that it be the captain's when called up. The report says plainly that waking gives nothing back, and it is one rule with `come on deck`. I take it for the ruling.

## 2. A night of it

At the first watch: a course given, a French brig-sloop in sight, a leave given, the log to be hove every hour. The captain sleeps; the officer makes sail and sends, "Mr Pearce sends for the captain: a sail on the starboard bow"; the captain is carried up, takes the deck, and later turns in again.

- **Nothing lost:** the course, the leave and the sail's doings are as on the trunk, tick for tick. The log differs only by the lines of the deck, and they are true.
- **Saved while the captain slept:** by the checkpoint and by the replay the game opens the same and plays on to the same log's digest. Saves of the trunk and of 91e6a641 open too; there the officer has not the deck until the captain next goes below.

## 3. Nobody seated

The same as the trunk, to the letter: eleven roads, the whole night, and `sleep in the cabin`, `go to sleep`, `turn in below` from aloft, `sleep` in the hold and after a book drafted.

## 4. The plants

`test_captains_leave_153.py`, slow cases in, is green unplanted.

| Planted | red |
|---|---|
| turning in gives nothing | 4 |
| the model's sleeping below gives nothing | 1 |
| the line said though nobody is seated | 1 |
| given, and the line silent | 3 |
| turning in from below gives it too | 1 |
| the model captain's line without the deck | 1 |
| **any man's turning in gives the deck, and not the captain's alone** | **0** |
| **an officer who has the deck is given it again** | **0** |

Each of the three tests is red with its own mend taken out. The last two rows are held by nothing.

## Should

- **The captain called up is told only "You wake, on the quarterdeck."** The deck is Mr Pearce's still, and nothing says so at the one moment it matters. The same few words would do.

## Edges, one line each

- The officer sick or asleep as the captain turns in, and well again ten minutes later: nobody has the deck until the captain comes up and goes below again.

## Not played

- A player seated as the officer; the officer's other lines; a browser.
