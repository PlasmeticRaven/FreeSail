# Verdict: b740c0ee (the suite runs under no key or token of the machine's own), second reader

**PASS WITH FINDINGS. No must, no should; three mays.**

Read on stage `wt148u`, head f1a53eea, tree b7cab5e6. The commit's parent is 2026882f. This verdict is on b740c0ee
alone: the stage also brings the rest of package 148's branch onto the trunk (21 files, about 4,170 lines
in, against 8fca6047), which I did not read here. All plants and runs were in a copy, `scratchpad/rd7`.

## a. Is anything given up? No (search by reading, runs observed)

- `tests/`, `tools/`, `.github/`: no test, fixture or skip condition reads one of the five names as the
  machine set it. Each test that uses one passes its own `environ` or sets it with `monkeypatch`. No skip depends
  on a key: they depend on installed packages, the browser and the like.
- Workflows: none names any of the five, and no step uses `secrets.`. The one token, `GH_TOKEN` in
  `downloads.yml`, is another name, in a step that publishes and runs no tests.
- Observed: with all five names held, none of the runs below that finished skipped a test.

## b. Does the pop reach every process? Yes (observed)

A probe test, with all five names held by the machine, reading `/proc/self/environ` for what the process was started with:

| Process | Started with | At import of the test file | In the test | In a child it starts |
|---|---|---|---|---|
| one process, no xdist | 5 | 0 | 0 | 0 |
| worker, `-n 2` | 0 (already clean) | 0 | 0 | 0 |

`pytest_configure` does run in each worker: with the pop planted to run only in workers, a worker started with 5 held 0.

The inner run is what the builder says: started with a made-up value under each name, it asks for none at
collection and none in the test. It cannot pass by the values being absent (another test holds that they are given),
nor by collecting nothing (the report must say 1 test, no skip).

No subprocess lacks what it needs. The harbour's API door is a real subprocess that inherits the key; its tests
set the key after the pop, and pass.

## c. Timing (by reading, a syntax-tree search)

No module-level read of the environment exists in `freesail/` or `tools/`, function defaults and decorators
included. In `tests/` there are four, all in `test_settings.py` (612, 613, 616, 626): the deliberate readings at
collection, after the pop. The API door reads the environment when called, not at import. The pop comes after
`conftest.py` and the plugins load, and nothing there reads a key.

## d. The two lists (observed; run on a machine holding no key)

| Plant | Caught by |
|---|---|
| none | 6 pass |
| sixth name on the door's list alone | the lists' test; also truth 7-981 in `test_outside_door.py` |
| sixth name in the door's own first tuple | the lists' test |
| each of the five struck from the shared list, one at a time | 3 failures each: the lists' test and both inner runs |
| the pop taken out | both inner runs |
| the pop moved to a session fixture (after collection) | both inner runs |
| the pop in workers only | the inner run without workers |
| the pop in the controller only | not caught, and harmless: workers inherit a clean environment |
| **the token's name struck from both lists** | **NOT caught** (May 1) |

## e. The runs with "not-a-key" under each of the five names

| Run | Result |
|---|---|
| `test_settings.py`, `test_api_door.py` (asked for; no `-q`) | **101 passed, 0 skipped, exit 0** |
| those two with `test_token_doors.py`, `test_mends_109.py`, `test_pictures.py`, `-n 2` | 215 passed, 0 skipped, exit 0; 1 slow test left out by the tier |
| `test_harbour.py`, `test_claude_door.py`, `test_outside_door.py`, `test_sail_keys_doors.py`, `-n 2`, those on keys, environment, doors and seats, no browser | 199 passed, 0 skipped, exit 0 |
| five API-door truths in `test_known_truths.py`, with `test_regatta.py` | 16 of 17 passed; the 17th (regatta) was cut by my own limit of 420 s, exit 124: not a failure, not a pass |

Options: `-p no:cacheprovider -o addopts=`. Emptying `addopts` drops `-q`; I gave `--dist loadgroup` by hand under `-n 2`.

## f. Findings

- MUST: none. SHOULD: none.
- MAY 1. `ANTHROPIC_AUTH_TOKEN` is not on the door's list, so only the two hand-written copies (`conftest.py`,
  `test_settings.py`) hold it. Struck from both, everything passes. One line asserting it by name would hold it.
- MAY 2. The client library also reads `ANTHROPIC_CUSTOM_HEADERS`, and applies it even when the door gives a key
  (observed: a made-up header was in the built client's headers). A machine that keeps a credential there would still
  have it sent, by the tests that let the door build its client, to the test's own local server. It was so before
  this commit. It could join the list or be said in the comment.
- MAY 3. The comment says the suite is run under "none of them", which is true of the five. The library reads an
  identity token under other names. These are shielded, but by the folder variable set just above and not by this list
  (observed: a library client built bare, with those names set, stops at the missing folder). A few words would
  keep someone from removing that variable as spare.

## Not checked

Windows and the Mac; the whole suite; the slow tier beyond the five truths; the browser tests; the rest of the
branch in the stage; the machine's credential store, which the door reads before the environment and this commit
does not touch.

No real key or anything of a key's shape was used by me (the tests hold their own made-up ones). No agent program was
started by me and no real model called. The stage is unchanged. The copy `rd7`, outputs included, was removed at the end.
