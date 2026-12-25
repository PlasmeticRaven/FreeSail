# The mending commit 566d7311

PASS (no must, no should, two mays), for the scripts as they now stand

Read against bdf6ba5ca, with the docs commit 39cdaf050, on the stage 2a51d5cbc. The stage was only read and run from; my copy for planting is removed.

## 1. The must: closed

I ran `astray.py` with `--lines` and counted, by a reader of my own, every order quoted by a refused order or by one taken and given up. The print matches order for order and number for number.

| Run | Quoted and not tried, my count and the script's |
|---|---|
| `astray.py cutter --knots 40 --times 2` | `take in the mainsail` 14, `fill away` 14, `reef the mainsail` 10 |
| `astray.py brig --knots 35 --times 3` | `fill away` 4, `set the foresail` 1 |

Six faults planted one at a time, all caught:

| Planted | The tests |
|---|---|
| `astray.py`'s printing taken out (missed last time) | caught, 2 fail |
| its copies silent again | caught, 2 fail |
| a refused order to lie to silent | caught |
| an order taken and given up silent | caught |
| the orders named not followed | caught |
| `midserve.py`'s printing taken out | caught |

## 2. The two more silent places

- **What they were:** in `astray.py`'s copies, a refused order to lie to; and an order taken, then given up when its turn came (`evolution.failed`, "Could not heave to: ...").
- **Held:** yes, each by its own plant above. The test counts quotes from the lines said and wants the print to equal the count.

## 3. The should: done

One line to an order, the order first, then how often, then the first clause that quoted it. An order that was tried no longer stands under "not tried".

## 4. Figures changed

Old scripts and new, run in the same game:

| Road | Change |
|---|---|
| `scud_warning.py xebec --seed 2 --gusts 0.3 --knots 45` | none; the first line now gives the wind asked for beside the wind at that second |
| `midserve.py merchant-xebec --knots 45 --waits 3` | none |
| `astray.py`, cutter | "to lie to" 18 to 15, "refused" 41 to 35, and the digest; on record 12 and told 24 as before |
| `astray.py`, brig | "to lie to" 18 to 15, and the digest; on record 12, refused 4 and told 4 as before |

- The cause is one order dropped from `astray.py`'s list, "lie a-try on the starboard tack". The game refused it to all seven ships I asked, as the builder says. With it given back by `--orders`, the cutter's digest and tallies are the old ones: c9714953db60d740, refused 41 (run).
- An `astray.py` digest or tally written down before this commit cannot be laid beside one made after it.

## 5. Only read and print; the tests

- No new write, subprocess or network call in the code; the one write is still `two_trees.py --out`. By reading and search this time, not by the audit hook. The home folder stayed empty and the stage clean.
- 27 passed in 59 s on one worker, with my other runs and two readers on the machine (load about 6). The builder says 23 s on a quieter one; the last commit's 25 took 28 s here at a load of 3.5. All in the fast tier.
- `ruff check` is clean at this machine's version.
- Four of the five mays are in: `freesail.py` beside a script, a folder that holds a checkout, one tree given twice, and the wind asked for. The first three have tests that I read and did not plant against. The fifth asked for nothing.

## 6. The nine roads

Two of the nine run as written, after `python tools/measuring/midserve.py`:

| Road | Printed | The page |
|---|---|---|
| merchant xebec, 20 knots, seed 7, 60 s in | 65 off, -1.3 kn, DOES NOT SERVE; the other road serves; 7 s | the same |
| xebec, 35 knots, seed 2, gusts, 20 s in | 56 off, -1.5 kn, DOES NOT SERVE; the other two serve; 14 s | the same |

A third, the xebec at 45 knots, seed 7, I sailed at the last reading with a script of my own: 68 off, -0.9, as the page has it.

## MAYS

1. The report names the change to "to lie to" and not that "refused" and the digest change with it. A line would do.
2. The page says "whatever a refusal quotes". The game also quotes orders in lines that are no refusal (`evolution.waiting`, `evolution.started`, `helm.box_off`), and those are not printed. That is right by the words; a reader may like to know it.

## NOT CHECKED

- The other six of the nine roads, the brig's whole road (28 and 8), and the builder's own forty faults.
- My earlier eighteen plants on this commit: only one of them was planted again.
- The pinned ruff 0.15.8 here; Windows, a Mac, the cloud's run; the rest of the suite.
