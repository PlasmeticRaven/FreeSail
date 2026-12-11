# Package 128, step 2: the "after" on 04fd343 (the trunk merged at 6e5039c)

The second "after": my work with the trunk merged twice, at 42ed850f and at 6e5039c3 (the Purisima Concepcion, the twentieth ship), and the one slow mark that merge brought moved into `SLOW_TESTS`. Both tiers run whole here, as `../before/README.md` says, from a separate checkout of 04fd343c. These are the local runs the hash reported stands on; the hash reported adds the trunk's next merge (e3fa84f1) on the lead's ruling of 4 December (option C), tried there as `../../../design/Report-Package128-Step2.md` says.

- `inventory.csv`, `counts-by-file.csv`, `counts-by-shard.csv`: `python tools/test_census.py inventory --verify-shards` on 04fd343c: 10,897 tests, 0 misplaced, 0 in no shard, 0 in two, 0 not in the unsharded collection.
- `junit-*.xml`, masked (`tools/test_census.py mask`), and `walls.txt`.
- `compare-fast.csv`, `compare-slow.csv`: against `../before/`, test by test.
- `ids-by-merge.csv`: each id new since the baseline or gone from it, and the trunk's merge that brought or renamed it.
