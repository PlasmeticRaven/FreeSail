# Package 128, step 3: the test tools pinned

The lead's ruling of 22 December: a small hash of its own from the trunk (a178ae4c), apart
from the tool. `pytest`, `pytest-xdist` and `pytest-timeout` were asked for with `>=`, so a
new release reached every cloud job the day it was published. pytest-xdist 3.9.0 did so
between two runs of one hash and changed how groups of tests are dealt to workers; the only
thing that noticed was a test written the same day (the tool's report, "The split's test
under pytest-xdist 3.9.0").

## In short

- **Five tools are pinned with `==`, beside ruff, to the versions the cloud's green jobs
  installed today.** The pin changes nothing in what the cloud installs today.
- **Every builder and reader runs one command once,** in their clone:
  `python -m pip install -e ".[dev,server,agents]"` (`py` on Windows). An environment made
  before today has pytest-xdist 3.8.0 (this builder's had, from 10 December, and the lead's
  has), and a new test fails there until the command is run, saying so in words.
- **Its push to the trunk starts the downloads workflow** (it changes `pyproject.toml`),
  which builds both downloads, smoke-tests them on Windows and both Macs, and publishes
  nothing. The downloads' own dependencies are untouched: the `dev` extra is never in a
  download, and the three lock files are as they were.

## The versions, and where they were read

Run 51037537037 (the tool's branch at b26a85c6, 22 December), the install step of four green
jobs, two on each system: job 157577107595 (Linux, shard 0 of 3), 157577107317 (Linux, shard
2), 157577107310 (Windows, shard 0), 157577107540 (Windows, shard 2). All four installed the
same versions.

| Package | Installed today, both systems | Before | Now | Why |
|---|---|---|---|---|
| pytest | 9.2.0 | `>=8.0` | `==9.2.0` | finds, runs and judges the tests |
| pytest-xdist | 3.9.0 | `>=3.8` | `==3.9.0` | deals the tests to workers |
| pytest-timeout | 2.4.0 | `>=2.3` | `==2.4.0` | ends a test at its limit |
| execnet | 2.1.2 | not named (pytest-xdist's own dependency) | `==2.1.2` | the road pytest-xdist deals tests to its workers by, and hears them end by |
| pluggy | 1.7.0 | not named (pytest's own dependency) | `==1.7.0` | calls every hook, pytest's and the conftest's, in its order |
| ruff | 0.15.8 | `==0.15.8` | as it was | |

**Left unpinned, with their versions today, and why:**

- **playwright 1.66.1** (the browser's driver, from the `agents` extra, `>=1.49`): it is the
  game's own dependency and not the tests' alone, and it fixes which build of the browser
  it drives, which the cloud's jobs fetch to match at each run. Pinning it is a decision on
  the game's dependencies and on the downloads' locks; the lead takes it up after
  the cut (ruled 22 December).
- **pillow 13.0.0** (`>=10`): decodes the pictures' PNGs in one test file; it does not find,
  deal, run or judge tests.
- **iniconfig 2.3.1, packaging 26.4** (pytest's own): read a settings file and compare
  versions.
- **anyio 4.16.0** (the game's own dependency, by the server's and the agents' extras): it
  brings a plugin that pytest loads, the only other third-party one in the cloud's list; no
  test of the suite uses its marks, so it finds, deals, runs and judges nothing here.
- **The game's own** (pyyaml 6.0.5, numpy 2.4.6, fastapi 0.168.4, starlette 1.11.2, uvicorn
  0.58.0, httpx 0.29.0, anthropic 1.17.0, and the rest): not this hash's. Noted for the
  parser's hash: the cloud's pyyaml is 6.0.5, the downloads' locks have 6.0.3.

## What changed

- `pyproject.toml`: the `dev` extra, with the reason above it.
- `tests/test_pins.py` (new, fast tier, three tests): each of the six is pinned by `==` to
  one whole version and named nowhere else in the project's askings; the environment
  running the tests has each at its pin, and says the one command where it has not; the
  builders' guide gives that command. No test held ruff's pin before.
- `docs/dev/LocalSessions.md`: a paragraph after "Getting ready, once".

## Checked

On this commit's tree, this machine, Python 3.11, in an environment at the pins (pytest
9.2.0, pytest-xdist 3.9.0, pytest-timeout 2.4.0, execnet 2.1.2, pluggy 1.7.0, ruff 0.15.8):

- lint clean (`ruff check`, `ruff format --check`);
- `tests/test_pins.py`, `tests/test_downloads.py` and `tests/test_workflows.py`: passed;
- `pip install --dry-run -e ".[dev,server]"` resolves with the pins and would change nothing
  in that environment;
- in this builder's older environment (pytest-xdist 3.8.0) the new test fails with: "this
  environment is not at the project's pins: pytest-xdist is 3.8.0 here and pinned at 3.9.0.
  Run once in the clone: python -m pip install -e ".[dev,server,agents]"";
- twelve changed copies of `pyproject.toml`, each killed (eight of them the reader's, after its
  finding was mended); the first four: pytest-xdist asked with `>=` (2
  failed), pluggy's pin taken out (2), pytest pinned with a star (2), execnet pinned at
  another version than the one installed (1).

**Not done here:** the whole suite under the pins on this tree (the cloud's green shards of
today ran these same versions; the lead rides this hash on the next whole run); taking the
conftest's own mend of the groups out, which the lead has put with Stage 2 of the tests.

## Who meets the new test, and what they see (the lead's two conditions, 22 December)

- **No cloud job is turned red by it at the merge.** By job, every workflow, read by the
  builder's reader: every job that runs pytest or ruff installs `.[dev,server]`
  (`fast-tier.yml`, which `ci.yml` calls for every shard on both systems; `whole-suite.yml`,
  its lint, its shards, the browser plans and the pace job; `release.yml`, its lint and its
  checks), so each has all six at the pins. `downloads.yml` installs no extra and runs no
  pytest. Nothing in the repository installs pytest by itself; there is no requirements file
  and no other lock of the test tools.
- **No player meets it.** A download ships the game's folders (`freesail`, `client`, `data`,
  the primer, the licences) and three files; it ships no `tests/` and no `pyproject.toml`
  (`tools/bundle.py`, `GAME_DIRS` and `GAME_FILES`), and its locks are made from the base and
  the `server` and `agents` extras, never `dev`. `py -m freesail` runs no test and needs
  nothing of the `dev` extra.
- **A builder with a NEWER version than a pin sees the same words as one with an older:**
  "this environment is not at the project's pins: NAME is X here and pinned at Y. Run once in
  the clone: python -m pip install -e \".[dev,server,agents]\"". The command brings a newer
  one down as it brings an older one up.

## The builder's independent reader (22 December, on 973c1970)

A reader on the stronger model, told to find what was wrong; it changed nothing in the
repository. **Its verdict: pass with findings, no must;** nothing found that would turn the
trunk red at the merge. By its own runs: the pins resolve together on Python 3.11, 3.12 and
3.13 (pytest wants pluggy 1.6 or later and under 2; pytest-xdist wants execnet 2.1 or later);
the four jobs' logs show the table's versions; the locks are untouched; the new tests pass
beside the conftest's own guards, under workers too, and fail as meant in an environment at
3.8.0. Its five shoulds:

| The finding | Done |
|---|---|
| "Named nowhere else" did not hold: a looser asking under another spelling (`pytest_xdist>=3.8`, `Pytest>=8`), before the pin in the same extra, by an address, in a dependency group or in the build's needs passed | Each tool is now held to ONE asking in the whole file, by its name as installers compare names; and any other plugin of pytest's asked for must be pinned. The reader's eight uncaught plants, each tried again: killed |
| The commit was unproven in the cloud, and a builder's push check runs Linux alone | The check is started by hand with Windows on for the hash that is named |
| The report understated what a push starts: the trunk's copy of `downloads.yml` has no branch filter, so any branch's push that changes `pyproject.toml` starts it | So it did here, twice, and each run was cancelled by the builder within a minute (carried fault 195; the mend is in the tool's hash). On the trunk the push starts the downloads workflow and the checks on both systems |
| A comment in `pyproject.toml` said an older pytest-xdist "runs every test still", above a pin whose test fails on an older one | Trimmed |
| anyio's plugin was not in the list of what is left unpinned | Added above |

**Not looked at by the reader, by its own word:** the whole suite; a real install on Windows,
the Mac, Python 3.12 or 3.13.
