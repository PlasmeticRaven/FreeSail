# The tests' list, for the owner (22 December 2026)

Two readings of the test suite, joined by the lead. **Nothing has been changed, removed or marked. The owner says what goes.** The two parts are beside this page, each with every test named, what it claims, the evidence, and what would hold its claim afterwards:

- [`ships-part.md`](ships-part.md): the ship herself, her orders, sails, rig and hull (82 files), drawn by the ships session.
- [`rest-part.md`](rest-part.md): everything else (136 files), drawn by a reader of the lead's.
- The view's twelve files are in neither: they are being changed by work in hand and are read after the gate.

## The owner's aim

"We really gotta get rid of some of these tests which were made early on and are completely irrelevant now."

"I get the sense that we can retain basically everything tested for, or what is actually important to test for, by consolidating or improving tests by ensuring they both correctly and efficiently test for their actual claim."

So the list keeps what is tested for. For each test on it, it says whether the test checks its own claim correctly (against the game, not a stand-in that accepts what the game refuses) and cheaply, and how to fold it into another test or mend it where it does not. Only a test that holds nothing is struck.

## What the two readings found

| | Ships' part | The rest | What is proposed |
|---|---:|---:|---|
| The test holds nothing true (it cannot fail, or it passes on a stand-in that accepts what the game refuses) | 16 | 22 | Strike; or mend, where nothing else holds the claim (two of the 22) |
| Another test holds the same thing as well or better | 28 | 7 | Fold together, or strike where the other holds all of it |
| A known truth whose whole body is a call of another test | | 93 | Fold: the same sailing is run twice today, about an hour of machine time a run |
| The claim is worth holding and the test is too weak | 23 | 29 lines | Mend, so that it holds the real thing |
| The owner's choice | 11 | 5 doubts | See below |
| To go once the xebec is in | 3 | | Later |

**Almost nothing tested for is given up.** In the ships' part, of 44 tests that would go, eight hold nothing anyone would miss (two counts of a table's rows, two lists of files, two figures nothing uses, three cases no game can reach), seven give up a part, and the other 29 are held whole by a test that is named. In the rest, each strike is either a test that cannot fail or one whose claim a named later test holds, shown by planting a fault and seeing the later test catch it.

**Not everything was read.** The reader of the rest read eight files whole and sampled about fifty; some eighty were searched by script only, December's new files among them. So the list is a first cut, sure where it speaks and silent on much.

## The owner's choices

- **Four early tests of forces** that stand beside a known truth of the same thing. Two fail together with their truth (a quick alarm, kept at no cost); two pass a fault their truth catches. The lead would keep the first two and strike the second two.
- **"She pickles as before"** (about eight tests): they hold the shape of a saved ship, against saved games no longer opening. The lead would keep them: three faults of saved games were found this very day.
- **"Her notes carry no figure a rule computes"** (nine tests): they hold how the comments in the ships' files are written, not play. Cheap. The lead would keep them.
- **Guards written for one package's day** (three): looked at again when package 90 closes, and struck then if nothing rests on them.
- **Two helpers of the primer's test**: they follow the mend of the primer's own test (carried fault 227).
- **Tests of documents** (that a sentence stands in five documents; no game is run): the lead would keep them, gathered into one table.

## What the reading turned up besides

The best yield was not the list. Tests that passed on stand-ins were hiding real faults of the game:

- **Hands at work aloft tire at the deck's rate** (carried fault 219): nothing in the game ever marks a hand as aloft.
- **A manned boat is never swamped**, whatever the sea (carried fault 222).
- **A saved game from before the ships carried guns loads, and its page is dead** (carried fault 226).
- **The primer prints orders the ship refuses**, seventeen to nineteen of its example lines (carried fault 227).
- **`heave to` on the tack she is not on** is refused by the game in good words, and two rows of the orders' table say it is taken.
- **Faults that no test catches**, each planted and seen to pass: the pilot's news never entered in the ship's papers; `--seat`, `--station` and `--cadence` doing nothing at the doors; a shot through the hull hurting nobody; a ship in fog never starting her signals; no carpenter sent to a shot hole by a rules-based captain; the watcher not told what ship it is in; the first lieutenant passed over when the captain is killed. These are tests to add.

## What it would save

The strikes and folds save little time by themselves: about seven minutes of some twenty-five hours in the ships' part, and about an hour for the ninety-three truths run twice. The time is elsewhere: every new world reads all 127 port files again, which is most of what many short tests do. That is being measured now as a change of its own.

## How it would be done, if the owner agrees

After the gate, as the second stage of the work on the tests, in small pieces by area. Each piece is passed by a reader who shows, by a planted fault, that every claim is still held after it. A test that would give up a real catch comes back to the owner by name before it goes. The mends in the list (the weak tests made to hold the real thing, and the tests to add) are done first, since they are what makes the game less brittle; the strikes last.
