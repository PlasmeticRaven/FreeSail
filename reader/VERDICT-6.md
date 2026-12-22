PASS WITH FINDINGS

# Package 138's commit 133150a7: the checkpoint's reader, sixth verdict

Read on the stage d603dfe1, 22 December 2026. Python 3.11.18, Linux, four processors. OBSERVED: I ran it and saw it. INFERRED: read from the code. Everything was tried in copies.

**My must M1 and my may Y1 are mended. No musts and no shoulds.** Two small things I tripped over, neither from this commit.

## 1. Another ship followed: MENDED

OBSERVED, in all three saves of milestone 5c, a brig crewed near her:

| | Harpy | the officer's | the cutter's |
|---|---|---|---|
| followed by the world's order, "follow the X" | 3,700 s | 4,000 s | 4,000 s |
| back to her own ship | by the console, 600 s (by Y5's accident) | by the page's driver, 300 s | by the console and by the page's driver |
| followed again by the console | not reached | not run | 600 s |
| followed again by the page's driver | not run | 600 s, and the page answers 200 to both its questions | 600 s, the same |
| saved by this build, loaded, sailed on 300 s | alike | alike | alike |

Nothing stopped. By "the page's driver" I mean the server's own `Driver.follow`, which the page's control calls; I opened no browser.

**An action, with the enemy followed.** In the officer's game a French frigate was held forty metres off, hailed her, and opened fire at pistol shot. The mizzen topmast and what stood on it were shot away. I followed the frigate through it. Nothing stopped. I did not reach a boarding.

## 2. "He gives no judgements": TRUE, with company by

OBSERVED, each game played twice, with the given captain and with the giving taken out:

| Company | Her log | Place and heading |
|---|---|---|
| the cutter's: a French privateer cruising for prizes and a King's frigate, both crewed close, signals made; an hour and a half | the same to the digest | the same |
| the officer's: the same | the same to the digest | the same |
| the officer's: the French frigate at forty metres, two hails, a signal to heave to, and an action | the same to the digest | not compared |

- He gave no order in any. In the action the only ones who acted aboard her were the officer of the watch and a standing order, as without him.
- The hails were "not yet answered" with him and without. She struck in neither.
- *Why:* his `tick` returns before anything while he has no intent, and the signals, the private signal and the colours all come after that line. INFERRED.
- **One thing he makes possible.** "captain: bound for Falmouth", given while she is the ship followed, is now done: he takes the intent, lays a leg and commands her. Before, it was refused. A game begun today does the same with a ship whose scenario says nothing: I tried it beside, and he commanded there too. So it is what you ask: today's behaviour, and only on a word given.

## 3. Over a captain the save holds: NOTHING

OBSERVED. The five other older checkpoints whose own ship has a captain, and the one with a book of his own ("by the scenario's book"), kept the very same object. Of the nine only the three of milestone 5c are given one; the Harpy's I saw by her own load.

Saved by this build and loaded again: nothing given, no line said, every field of his the same, and his world is his own hull. OBSERVED, all three.

## 4. Nothing told the player: RIGHT

He does nothing until he is given an intent, and what he then does is what the player asked for. There is nothing true and useful to say. The lines for the guns and the nations tell of a thing that differs from what the player may expect; this does not.

## 5. Y1: MENDED

OBSERVED, my crafted case again: two ships, neither's scenario with `director` or `things`. Both now have both. I took the captains out of both hulls too: each was given one of the hull's own.

## 6. The pin: STANDS AT 3

OBSERVED: `tests/test_checkpoint.py` asks for three lines, and passes. The captain adds none.

## MAYS, neither from this commit

- **Y5. To follow the ship already followed goes back to the player's own.** OBSERVED, in a game begun today as well: "follow X" three times over went to the X, then home to the Amazon, then to the X again, and said so each time. `freesail/core/world.py:752`: the name of the ship followed is answered with the World itself, and that is read as "the player's ship". *Least mend:* there, take the hull followed where the words name her. Not tried.
- **Y6. In the Harpy's game there are two Harpys on the sea:** the player's, and a far vessel of that name put there by the game. With the brig followed, "follow Harpy" finds the far one and is refused ("Harpy has no captain of her own to be seated for"). "the ship" is the word that always goes home. OBSERVED. It is that game's own circumstance, and I would do nothing.

## What ran

`-p no:cacheprovider --slow`, on the stage:

| | |
|---|---|
| tests/test_older_checkpoints.py | 17 passed |
| tests/test_checkpoint.py | 21 passed |

**Not checked:** either tier whole; a browser; a boarding, a capture or a prize; the company case in the Harpy's game; commit 940e8848, which I did not read and did not trip over. No command-line agent program was started, and none was on the path of any run.
