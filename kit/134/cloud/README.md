# Two runs for a cloud session (package 134, 26 December)

Both only read a tree and write beside it. Nothing here is pushed, and no test is changed. Use Python 3.11, and one worktree for each hash.

```sh
git fetch origin claude/pkg-134-kit claude/pkg-134-road374 claude/pkg-134-company395
git worktree add --detach ../kit134 origin/claude/pkg-134-kit
git worktree add --detach ../g374 beb32bf4a
git worktree add --detach ../c404 b99d9011
python3.11 -m venv ../venv134 && (cd ../g374 && ../venv134/bin/python -m pip install -e ".[dev,server]")
```

## A. The 49 shipped days, 36 hours each: the guard (carried fault 374)

**The guard is not in this week's copy** (the lead, 26 December, 13:32). It goes back for a mend, so what is said below of c4dd333e4 holds for the runs already made and for no naming.

**Which tree.** The guard was named as **c4dd333e4**, its code (beb32bf4a) joined with the chart session's a5a8b6ee and with four tests more. `dl_404/` was sailed on 404 as named, which has neither the depth sweep nor the trunk's code of 26 December that came with it. So:

- **beb32bf4a beside `dl_404/`** tells what the guard does, and nothing else. This is the one to sail if only one is.
- **c4dd333e4 beside `dl_404/`** tells what the guard, the sweep's 26 roads and that code do together; a day that moves there is not the guard's till the first run says so. Lay it beside the first run (`daycmp.py ../dl_374 ../dl_join`) and what is left is the sweep and the trunk.

```sh
cd ../g374 && mkdir -p ../dl_374
tr -s ' \n' '\n' < ../kit134/kit/134/cloud/days49.lst | xargs -P 4 -I{} sh -c '../venv134/bin/python ../kit134/kit/134/cloud/daylog.py ../dl_374 {} 36' 2>&1 | tee ../dl_374.txt
../venv134/bin/python ../kit134/kit/134/cloud/daycmp.py ../kit134/kit/134/cloud/dl_404 ../dl_374 | tee ../dl_374.cmp.txt
```

- **How long:** the same 49 days on the hash below this one came to 18,081 seconds of one processor, the longest day 992. On four processors that is an hour and a quarter.
- **It must be run from the root of `../g374`:** the script sails the tree it is started in.
- **For the joined tip:** the same three lines in a worktree of c4dd333e4, with `dl_join` for `dl_374`.
- **A good end:** `dl_374.txt` has 49 lines, each with the name of a day, its count of lines, its digest and `aground N anchored N`, and no traceback. `daycmp.py` ends with a line `49 days: S the same to the bit, M moved; aground (hulls) old O new N`, with N no greater than O.
- **What is asked of the days that move:** no line `aground NAME: [] -> [...]`. A ship aground on the new side and not on the old is the one bad end, and is to be sent at once.
- **To send:** both text files whole.
- `dl_404/` is the old side: the 49 days sailed on 404 as named (its code; the guard stands on it), one file a day.

## B. 404 as named (b99d9011): the known truths whole, and nine files beside it

```sh
cd ../c404 && export PYTHONPATH=.
../venv134/bin/python -c "import freesail; print(freesail.__file__)"      # must print a path in ../c404
../venv134/bin/python -m pytest -q --slow -n 4 -p no:cacheprovider -rfEx --durations=20 tests/test_known_truths.py 2>&1 | tee ../kt_404.txt
../venv134/bin/python -m pytest -q --slow -m slow -n 4 -p no:cacheprovider -rfE tests/test_bellerophon.py tests/test_clock_fault.py tests/test_door_follows.py tests/test_laid_afloat.py tests/test_ship_not_there.py tests/test_ship_lost_in_the_replay.py tests/test_replies_placed.py tests/test_sail_keys_orders.py tests/test_sail_keys_pairs.py 2>&1 | tee ../sl_404.txt
```

- **How many:** 924 tests in the first file, 242 in the nine.
- **A good end:** no failure but the pace floors.
- **The pace floors measure the machine,** and fail on one that is slow or busy, as they did here with four at once: `test_truth_51_the_frigate_under_the_starter_routines_ticks_at_the_build_machines_floor`, `test_truth_7_159_the_pace_with_the_convoy_of_six_at_far_detail_holds_truth_51s_floor`, `test_the_pace_on_the_gates_day_with_the_region_loaded_holds_truth_51s_floor` and `test_the_pace_on_the_day_under_systems_holds_truth_51s_floor`. If one of them is red, run it again by itself with nothing else running (`-n 0`, by its name) and send both results.
- **Any other red:** send its name and its whole failure, and run nothing twice to make it green.
- **To send:** both text files whole.
