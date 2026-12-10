# Package 128, step 2: the "after"

The hash reported's tiers, run here as the baseline was (`../before/README.md`): Linux x86_64, 4 cores, Python 3.11.18, pytest 9.2.0, pytest-xdist 3.8.0, `python -m pytest -n 4 -q -p no:cacheprovider -rfEs --durations=0 --durations-min=0 --junitxml=…`, from a separate checkout of the commit run, so that no file changed under a run.

- `inventory.csv`, `counts-by-file.csv`, `counts-by-shard.csv`: `python tools/test_census.py inventory --verify-shards` on 36e56e9f (0 misplaced, 0 in no shard, 0 in two, 0 not in the unsharded collection).
- `junit-*.xml`: each run's junit file, masked where a test id holds a key's shape (`tools/test_census.py mask`). `walls.txt`: each run's wall, exit code and commit.
- The fast tier in two halves (`fast-0of2`, `fast-1of2`), run on ed22f55f. The one change after it (36e56e9f, a group's name) touches four slow tests; `../fast-halves-ed22f55-36e56e9.csv` shows the two halves are the same tests in the same order on both.
- The slow tier in the cloud's six shards (`slow-<i>of6`, `--slow -m "not pace"`), on 36e56e9f.

`walls.txt` holds two lines for `slow-0of6`. The first (ed22f55f) was run before the group-name mend and set aside: its summary line found the group split that the mend put right, and its junit file is not kept. The second (36e56e9f) is the one whose junit file is here.
