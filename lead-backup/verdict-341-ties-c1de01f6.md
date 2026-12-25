PASS

# Carried fault 341's added test, and 341 on today's trunk

Read at ac56a863 (tree da798ad8): the trunk be8fab3c and c1de01f6. No must, no should, one may. The stage was not changed.

## 1. The new test (ebe44b0d)

**What it protects:** when two voyages would pay a trader exactly the same, she takes the one whose port stands first in the world's list. So a later
change to the sorting cannot send traders elsewhere unseen. It answers my should on 5d083577.

TRIED, `freesail/world/business.py` planted from a changed copy of that one file, loaded in its place (the tree was not copied):

| planted | the new test |
|---|---|
| nothing, under two different hash seeds | 2 passed, each time |
| the last of two equals taken | **2 failed**: she is for the other port, in both cases |
| sorted upward, then turned round | 2 failed |
| equals settled by the port's id | 1 failed, 1 passed |

- **For the right reason:** each failure is the destination, Falmouth for Plymouth or the reverse.
- **Nothing of the machine:** READ. The test writes the order of the ports itself, a dictionary in the order it was filled, which Python
  keeps. No set, clock or draw is asked. Both cases together need the first in the list, not a name.

**MAY. Two goods of one port that pay alike are not held.** TRIED: with a port's goods gone through backwards, the 40 quick tests of
`tests/test_business.py` pass. The port she is for stays the same, and only her cargo would change. In the 2,442 ties I
counted before, the first three equals of each never held two goods of one port, so it is rare today if it happens at all.

The other case of the two in `tests/test_prizes.py` (carried fault 315): the account is true. TRIED: with that mend taken out, 1 failed (the captor with no port
open to him) and 1 passed (Brest open to him). The second holds what stands, not the mend.

## 2. The join

**Nothing lost, nothing doubled.** TRIED: git's own merge of the two parents gives the stage's tree exactly. Two files changed on both sides.

- `tests/conftest.py`: the trunk's 45 lines (no settings file or key of the machine's in a run) and the branch's 2 (one slow test of `test_crews.py`) are all
  there, far apart. 30 names, none twice; no test's id twice in a list.
- `tests/test_ports.py`: the trunk's Roscoff lines (nine patches for eight) and the branch's 47 (every port by its name and id) are all there. 80 names, none twice.
- No file under `freesail/world/` differs from 5d083577.

## 3. The run

**All pass, but not in one run.** The command as given was cut off by its own 900 seconds: 113 passed, none failed, no count line, exit 124.
The machine was shared. I ran the same four files again in two halves, with the same limits on memory and workers:

- `tests/test_crews.py tests/test_prizes.py`: **33 passed** in 293 s, 8 slow left out, exit 0;
- `tests/test_business.py tests/test_ports.py`: **94 passed** in 654 s, 18 slow left out, exit 0.

127 in all, none failed.

## A correction to my verdict on 5d083577

I wrote there that no shipped scenario but `agincourt-sound` and `spithead` holds any of the five ports whose names changed. **That was wrong.**
I searched for the names, and three scenarios name no list and so hold all 127: `gate-5b-passage`, `gate-5b-passage-schooner` and `gate-5b-passage-thick`. The
builder's report has them, and says it did not sail them. I have not either. That verdict's own result stands.

## Not checked

The slow tests; the lint; the whole suite and the known truths; the three scenarios above, sailed; the figures in the two new reports.
The logs are beside this file: `run.txt`, `run2.txt`, `run3.txt`, `plants.txt`.
