PASS WITH FINDINGS (one must, small, in `astray.py` and the page; both earlier musts are closed for `midserve.py` and for all 18 plants)

Read: bdf6ba5ca, one commit above 2245032e1, on the stage 1706ee51f. The stage was only read and run from. Faults were planted in a copy of my own, since removed.

# 1. THE EARLIER MUSTS

**M1, closed.** `midserve.py` now follows "'wear ship' brings her round". On four ships' roads (section 2) nothing a refusal quoted went both untried and unprinted.

**M2, closed for the 18: 18 of 18 caught, none missed** (13 were missed before). Planted one at a time as they were. Two sat in lines the mend had moved, and were planted at their new places: the strain, and `--out` writing in the parent folder. No run failed for want of disk.

**Six new plants of my own on the mend: 5 caught, 1 missed.**

| Planted | The tests |
|---|---|
| `midserve.py` prints nothing of what it did not try | caught |
| `astray.py` prints nothing of what it did not try | **missed**, 25 passed |
| the guard never refuses another checkout's game | caught |
| `berths.py` does not call the guard | caught |
| `two_trees.py` lets a script beside a game through | caught |
| the wind printed a fifth too strong | caught |

# MUST

**`astray.py` does not keep the page's new promise, and no test would tell.** (run, planted)
- The page says of `midserve.py` and `astray.py`: "Whatever a refusal quotes that was not tried is printed at the end ... read those lines before the tally." `astray.py` collects only from `reduce sail` on its main road. The refusals met in the copies laid to are most of what it hears, and what they quote is neither tried nor printed.
- `astray.py cutter --knots 40 --times 2` met 47 refusals. They quoted `reef the mainsail` (16 times), `take in the mainsail` and `fill away` (14 times each), and more. It printed no "named" line and no "quoted and not tried" line.
- `astray.py brig --knots 35 --times 3`, the page's control ship, was the same with `fill away` and `set the foresail`.
- Its figures (on record, told how she lies) are true. What is wrong is that silence there now reads as "nothing was left out", which is how M1 misled.
- Least mend: gather `roads.not_read(...)` in the copies too, and print also the orders that were read there and not followed. Or narrow the page's sentence to `midserve.py`, and say that `astray.py` follows only what the gale's road names. Either way, one test case for `astray.py`'s printed line.
- I call it a must by the first commission's own definition (a test that passes while its script is broken; a page that says what is not so). It is a small one.

# SHOULD

**"Quoted and not tried" can stand before orders that were tried.** (run in the builder's own test case, and read)
- The whole clause is printed. For "'set the jib' and then 'fill away' serves her best, and 'set the staysail', once the jib is set, helps to keep her going", the first two are tried and only the third is not; the line does not say which.
- Least mend: name the order first: `quoted and not tried: 'set the staysail', in "..."`.

# MAYS

1. `two_trees.py` looks for a folder `freesail` beside the script, not a file `freesail.py`. With such a file there it said "the same" of two trees (run; contrived).
2. A folder that holds the installed checkout passes as a tree, since the check asks only that the game lies somewhere under it. This folder's scripts then refuse, NOT WHOLE; a script of one's own is run with the game of the checkout inside it (run). Mend: ask that the game's folder is the tree's own.
3. The same tree given twice is "the same", without a word (run).
4. `scud_warning.py`'s first line says "in 53 knots" on the 45-knot gusty road, and "in 47" on the 40. It is the wind at that last second, gust and all; "a gust of", or the wind asked for beside it, would not puzzle.
5. On this machine, whose install points at another checkout, the bare `pytest` command from a second checkout fails these tests with the guard's words; `python -m pytest` passes. That is the guard doing right. The workflows I looked at all install their own checkout and use `python -m pytest`.

# 2. WHAT `midserve.py` PRINTS OF A REFUSAL

- An order it did not try is printed word for word in its clause, with how often it was said (the test's made-up verb, and the case above).
- I compared every refusal it met with its output: polacre, merchant xebec, brig and cutter at 45 knots. Nothing was passed over in silence.
- Nothing is printed as tried that was not. An order refused on the copy is printed as refused, and does not serve.
- `--beside` no longer lowers the count (its test, and by reading).

# 3. ANOTHER CHECKOUT'S GAME

| Case | Outcome |
|---|---|
| A script run from the second checkout without PYTHONPATH | refused in words, code 1 (`berths.py`, `midserve.py`) |
| A script run from `/` | refused |
| `two_trees.py`, a tree with no game | refused (its test) |
| `two_trees.py`, a script beside a `freesail` folder | refused (its test, and my plant) |

- **How it knows:** two checks. `two_trees.py` asks Python, in each tree with that tree on PYTHONPATH, where `freesail` lies, and wants it under the tree. Then each of this folder's scripts itself wants the game's parent folder to be exactly the folder it runs in; a script of one's own has no such check.
- **Can it be fooled?** Not with this folder's scripts, by anything I tried. With a script of one's own, by mays 1 and 2.
- **What it writes:** only `--out`, inside that folder; files are now numbered, so two roads no longer share one.

# 4. ONLY READ AND PRINT

Kept. An audit hook on file writes, removals, subprocesses and sockets logged nothing for seven direct runs across the five scripts. For `two_trees.py` it logged four Python processes, the `--out` folder and its two files. No network, no path of anyone's machine, nothing put in an empty home folder, `git status` of the stage clean.

# 5. THE TESTS

- 25 passed in 27.9 s on one worker, 25 passed in 33.4 s on two, with other readers on the machine (load about 3.5). The longest is 6.7 s. None is marked slow and none was left out.
- The one test on a real clock gives a sleeping script a 1 s limit; the script sleeps 30 s, so a slow machine cannot turn it.
- `ruff check` and `ruff format --check` are clean on the nine files, at this machine's version.

# 6. `wear ship` AS `tack ship`'S REFUSAL NAMES IT: THE PRINTING IS TRUE

The road: the King's xebec, 45 knots, seed 7, mainsail in, brought head to wind, 3 s into `take in the foresail`.
- `midserve.py`: `tack ship` | `'wear ship'` | 68 off, -0.9 kn | DOES NOT SERVE.
- The same road sailed by a script of mine that uses none of theirs: refused with "1.6 kn through the water; 'wear ship' brings her round"; `wear ship` taken; "Wore ship; full and by on the starboard tack" at 242 s; then the foresail came in, and she lay under her mizen alone. After 25 minutes: 68 off, -0.10 kn at that second, -0.94 the mean of the last five minutes, which is what the script prints.
- The builder's figures for 5, 15 and 25 minutes on (68 off, +6.7; 79, 0.0; 68, -0.1) are the same as mine.
- "Does not serve" is the script's own measure, half a knot of headway at the end. She did come round first.

# FAULT 233 AGAIN

1,067 and 630 warnings, and none for seed 7: unchanged. The worst strain now stands beside its own words (2.27, "bending like whips").

# NOT CHECKED

- The builder's twelve roads (942 named, 932 served), "9 of 15" as a count, and its own 27 faults.
- The merchant xebec's 73 of 74 at seed 2; anything against the old build 21d38e8c.
- The pinned ruff 0.15.8 on this commit; Windows, a Mac, the cloud's run; the rest of the suite.
