# Package 128, step 2: the baseline ("before")

Taken on commit 2e06c38f035a0500056a2746105103807715cf4d, the branch's start, before any
change; Linux x86_64, 4 cores, Python 3.11.18, pytest 9.2.0, pytest-xdist 3.8.0.

- `inventory.csv`, `counts-by-file.csv`, `counts-by-shard.csv`: `python tools/test_census.py
  inventory` on that commit (the step-1 tool, unchanged then).
- `junit-*.xml`: each run's junit file, as pytest wrote it. `walls.txt`: each run's wall,
  exit code and commit.

Each run was, from the checkout's root:

    FREESAIL_SHARD=<i/n> python -m pytest -n 4 -q -p no:cacheprovider -rfEs \
        --durations=0 --durations-min=0 --junitxml=<label>.xml [args]

- the fast tier in two halves, `fast-0of2` and `fast-1of2` (`FREESAIL_SHARD=0/2`, `1/2`, no
  other argument): one whole run here is longer than the tool that runs it allows (2 hours);
  the halves' ids together are the whole fast tier;
- the slow tier in the cloud's six shards, `slow-<i>of6` (`FREESAIL_SHARD=i/6 --slow -m "not
  pace"`): it holds the fast tier's tests of that shard too, as the cloud's shard does.

`slow-2of6` was run twice: the container restarted under the first, whose log was set aside.
- slow-5of6 (2026-12-04): shared the machine for its last ~10 minutes with a short check of the harness (a few files at -n 4), so its wall is a little long.
