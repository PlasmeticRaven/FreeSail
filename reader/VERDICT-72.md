# Verdict 72: two small hashes for stage 16

**eb1faedcfe7140c4eeb9d1085809056c653441f0 (package 148, faults 577 and 595): PASS. The line in
`movement._unbind_visit` STAYS.**

**3ed16410d69476d3d6e3e3b69fe5e05b5d8f5f41 (package 154, fault 616): PASS.**

Python 3.11. Every model is a stand-in.

## eb1faedcf, the two commits above bc00a4fb8

- **`_tell_his_own_ship`** is mended. My play of Verdict 70 and the longer one (out, home, out again, his station let go,
  another seated after): both logs as played, by the transcript and by the acts, in every case.
- **`_unbind_visit`, by reading.**
  - *Where nothing is made ahead the new line is the old one.* `World.agents` holds harnesses alone: no place in the
    program sets a name there to None. In play `awaited` is False for each. So `there(agents.get(name)) is not None` is
    true exactly where `name in agents` is.
  - *Where one is made ahead it is right.* The line asks whether a model HOLDS the voice by a seat of its own. In play at
    that moment nobody did, so the voice was unbound; the old line found the later seat's station and left it bound. And
    the unbinding stands nobody down, since `Stations.unbind` asks the same question, and that is now held by a test. The
    later `seat:` binds the voice again, as it did in play.
  - Not played by me either.

## 3ed16410d: what the new loop does at every checkpoint's opening

I ran the old binding and then the new one on each game that the tests of saves, boats, prizes, visitors, hulls and the
observer opened or copied: **1,412 openings**. Before and after the new loop I compared what each hull holds, and the
bytes of the whole game's checkpoint.

- **In 1,400 the new loop binds nothing, and the bytes are the same.** The player's own hull is bound already, by her
  vessel's name, and is not bound twice. So for frigates, consorts, boats away, prizes and model captains' ships the
  opening is as it was.
- **In 12 it binds one hull more, the game's own first hull,** and none other: seven of an observer's eye, and five of
  saves from before the hulls were kept (a bilander, a cutter, and the one in `test_hulls.py`). All that changes is that
  she keeps the list of builds the game was played under, as every other ship's hull does already. The list written in
  the save is still the World's.
- No ship sunk or taken, nor any boat, was bound that was not before.

**The observer, nine plays,** each against the game played on with no save: nobody followed; then a ship, then nobody;
followed and goes on; followed and let go; followed, another, let go; let go before the save; the followed ship's voyage
marked as over before the save, and a minute on; saved and opened twice. The same log in each, and the eye has its
chart. On 2acc26a0a the same script stops with the fault's own error.

## What ran

`test_stations_made_ahead.py` and `test_seats_made_ahead.py` on eb1faedcf, slow in: 24 passed, none failed. The files behind the 1,412
openings ran under my watch and a time limit, and some were cut by it: they are evidence of the openings, not a count of
tests.

## Edges

- In one of the observer's plays the ship marked as gone was still followed at the opening, so a followed ship that is
  truly out of the world then was not seen.
