# Package 128, step 3: the game's own data read by the YAML library's C parser (the first hash)

The lead's ruling of 22 December on the measure of where the tests' time goes: build the
first hash now, on its own branch from the trunk (7b2480a1), to be merged first after the
cut of milestone 8a. It touches how every world is made, so its gate is the builder's tests
and lint, a green push check, two readers, and the cloud's whole run on the lead's stage.

## In short

- **Two loaders of the game now read their files through one function,** which uses the YAML
  library's parser written in C for the game's own data and the Python parser for
  everything else. Nothing is kept between two readings.
- **The measure that asked for it** (22 December, on the tool's branch, game code as the
  trunk's at dd9d102b, this machine): with the C parser put in from outside for every file
  under `data/`, a sixth of the fast tier took 45% fewer test seconds (4,788 to 2,613) and a
  sixteenth of the whole suite 18.5% fewer (5,232 to 4,262), the same tests passing. The two
  loaders of this hash carried four fifths of the parser's seconds saved (1,098 of 1,357 in
  the fast sample; 530 of 669 in the whole).
- **Not proven on a runner:** the smoke test's new line, which runs only where the downloads
  are built. Its push to the trunk starts that workflow by itself.

## What changed

| File | Change |
|---|---|
| `freesail/datafile.py` (new) | `read_yaml`, `is_the_games_own`, `c_parser`; its head says what it does and will not |
| `freesail/ship/loader.py` | `load_spec` parses through `read_yaml`; its words for a missing or malformed file are as they were |
| `freesail/world/ports.py` | `load_port` reads through `read_yaml`; it no longer imports the library |
| `tools/bundle_smoke.py` | asks the download's own Python, started as its launcher starts it, whether the game's reader has the C parser and reads a ship's file to the same document; any other answer fails the smoke test |
| `tests/test_datafile.py` (new) | the tests below |

Nothing else of the game is changed: no other loader, no cache, no data file, no physics, no
generated file, no workflow.

## The one function

- **A file of the game's own** (its final path, resolved, inside `data/` or `client/` of the
  game's folder): the C parser, where the library has it.
- **Where the C module is absent:** the Python parser. The game is slower and no different.
- **A file the C parser refuses:** parsed again by the Python parser, so a person is told to
  the letter what they were told before, and a file only the Python parser takes is taken.
- **Any other path:** the Python parser alone, called as `yaml.safe_load` by its name on the
  module, so `tests/test_harbour.py`, which puts its own reader there, stands unchanged.

## What a player or a model writes, and where it is read

None of these is changed by this hash, and none reads through the new function. Each call
below was read, with what reaches it (line numbers as on the trunk at 7b2480a1).

| Call | What reaches it |
|---|---|
| `freesail/world/scenarios.py` 449 (`load_scenario`) | any scenario's file: the game's, or the player's own from his scenarios place, or a path typed at the console or the command line |
| `freesail/world/scenarios.py` 1130 | a scenario's text as the scenario maker holds it |
| `freesail/world/scenarios.py` 1217, 1332, 1361, 1371 | the maker's own readings back of text a player has edited, and of the original beside it |
| `freesail/settings.py` 459 | the player's settings file |
| `freesail/ui/harbour.py` 2319 | the words of a box of the scenario maker, as typed |
| `freesail/ui/harbour.py` 912 | each scenario listed in the harbour: the game's and the player's own |
| `freesail/agents/director.py` 286 (`DirectorBrief.load`) | a director's brief: a starter of the game's, or a file the player names in the reading folders (`freesail/ui/places.py`, `brief`) |
| `freesail/ui/harbour.py` 859, 942, 1091 | the game's own: the starters' briefs, the harbour's shelves (`client/`), the people's files |

**Corrected from the measure's report:** `agents/local.py`, `agents/repl.py`,
`agents/consent.py` and `core/replay.py` have no call of the YAML library; my first count
took their JSON calls for it. The game has 56 calls of the library's loaders in 28 files (two
of them now the new function's own), the tools 22 in 11, the tests 167 in 57 besides the new
file. The other calls in the game read the game's own data and are the sweep's.

**Where the player's own files live.** His saves in the saves place and his scenarios and
books in his scenarios place (the settings' `places`; by default `saves/` and `scenarios/`
beside the settings file, in his own folder and not the game's); a save alone may also lie
in the game's folder or its `saves/`. The harbour writes a scenario and a book into the
player's scenarios place and nowhere under `data/` (`freesail/ui/harbour.py`, three writes
read). The settings refuse a scenarios place inside the game's folder (the builder's reader tried the
game's `data/scenarios` and the game's folder itself: a `SettingsError` each time).

**What can come to the new function.** A ship's file, by the path a scenario or a command
line names, and a port's file from `data/ports/` alone. A ship's file reaches the C parser
only if it lies, resolved, in the game's own `data/` or `client/`: one a player has put
there with his own hands is then the game's own by where it is. If it is malformed in one of
the ways the C parser takes and the Python parser refuses (below), it is taken where it was
refused before. Nothing the game writes puts a file there.

## Known differences between the two parsers

- **On the repository's own files, none.** All 518 YAML files of the repository (486 under
  `data/`, one under `client/`) gave the same document under both, with the same types and
  the same order of keys (measured on the tool's branch); the test here holds every file
  under `data/` and `client/` to it at each push.
- **On malformed text, they part.** Of 48,506 real scenario, evolution and people files with
  one to three characters spoiled at random:
  - both took 40,135, one of them to two different documents (`seed:` read as nothing by one
    and as an empty text by the other);
  - both refused 7,890 (7,780 with the same kind of error, 7,826 at the same line);
  - the Python parser refused 446 that the C parser took (320 a tab where no token can
    start, 125 a `?` inside braces or brackets);
  - the C parser refused 35 that the Python parser took (a colon straight before a comma or
    a bracket). The second parse covers these.
- **Their words differ.** For a tab, a missing colon, a bad indent, an unclosed quote, an
  unclosed bracket and a file that is not YAML, both refuse with the same kind of error at
  the same line; the Python parser quotes the line and marks the place, the C parser does
  not. A person is told in the Python parser's words.

## The tests (`tests/test_datafile.py`, fast tier, 34 cases)

- Every YAML file under `data/` and `client/` gives the same document under both parsers and
  through `read_yaml`, dealt by folder (18 folders; the dearest, the ships', about 3 s).
- The comparison itself tells a type, an order of keys and a value apart.
- The two loaders read the game's own files through the one function, once each, by the C
  parser; neither names the library's loaders.
- A file outside the game's own folders never reaches the C parser: another folder, the same
  words from another folder, a path that climbs out, a link that leads out (the link's case
  not on Windows).
- With the C module absent the same ship and the same port are made, equal and equal when
  pickled.
- A malformed file of the game's own is told in the Python parser's words, to the letter
  (six mistakes).
- Where the two parsers part is kept to the game's own folders (one text of each kind).
- Nothing is kept between two readings.
- A text nested deeper than any data file goes to the Python parser (below).
- The text a caller has read is the text parsed; an error of the C parser's of any kind
  falls back; a link that leads to itself is not the game's own.
- The files dealt to the folders' cases are every YAML file there is, found a second way.
- The smoke test's question, run here, gives its one right answer, and "NO" with the C
  parser taken away.

**Changed copies, in a copy of the tree, every one killed (14; one only after a pin was
added):**

| Changed copy | Verdict |
|---|---|
| the C parser for any path | killed (8 failed) |
| a refusal told in the C parser's words | killed (7) |
| the C parser taken for granted | killed (1) |
| the ship's loader calling the library itself | killed (8) |
| the port's loader calling the library itself | killed (1) |
| a path judged by its words, not resolved | killed (1) |
| a path judged without following a link | killed (1) |
| documents kept by path | killed (4) |
| the tests' folder among the game's own | killed (2) |
| the Python parser not called by its name on the module | killed (8) |
| the smoke test takes any answer | killed (1) |
| the smoke test asks the machine's Python | killed (1) |
| the question asks nothing of the reader | SURVIVED; killed (1) once the test pinned the question and ran it with the C parser taken away |
| a data file on which the parsers part (a tab put in `data/evolutions/tack.yaml`) | killed (1) |

## What is not in it

- **No cache,** in this hash or the sweep (the lead's ruling). After the C parser the repeats
  left were 13% of the fast sample's processor time and 5% of the whole's.
- **The sweep of the other loaders** (nations, the tide's epitome, the weather, the ships'
  descriptions, the captains' tracks, the papers, the evolutions): a second hash. With it
  goes the test that no file under `freesail/` calls the library but the one.
- **The seven test files that parse every ship at collection:** Stage 2 of the tests.

## The builder's independent reader (22 December, on 1b18a03b), and what it changed

A reader on the stronger model, told to be hard on it; it changed nothing in the repository
and worked in a copy, on Linux. **Its verdict: pass with findings, no must. It found no file
of the repository whose document changes.**

**What it showed, by its own runs:**
- About 120 probes of valid YAML under PyYAML 6.0.3 and 6.0.4 (anchors, merges, tags, dates,
  numbers, booleans, block scalars, other alphabets, Windows line ends, duplicate keys,
  document marks, empty files): where both parsers took a text they gave the same document.
  Ten data files use anchors; none has a merge key, a tag, a tab, a byte-order mark or a
  document mark. Every ship and port file with Windows line ends gave the same document.
- The path test: `..`, a NUL, a neighbour named `data-x`, and links leading out are judged
  not the game's own. On Windows and the Mac, by reading: a spelling in another case or an
  odd prefix can only cost speed, never bring a foreign file in.
- Six threads over all ships and ports: no mismatch. `tests/test_harbour.py`: 62 passed.
- The cost of the path test over the 127 ports: 6 to 9 ms, beside 107 to 190 ms for the
  reading by the C parser and 943 to 1,298 ms by the Python parser.
- **The smoke test's line, the one thing that must not turn a downloads run red:** the
  download's Python asked with `-I -c` finds the game exactly as the launcher's `-I -m` does,
  through `python311._pth` on Windows and `freesail-game.pth` on the Mac, which `-I` does
  not turn off. A Linux imitation of the Mac's layout, with the launcher's poisoned
  environment and folder, gave the right answer and left the folder's digest unchanged. The
  call comes after the one count of interpreters and ends before the test goes on. **Still
  not run on Windows or a Mac:** the first downloads run on the trunk shows it.

**Its findings, all shoulds, and what was done:**

| The finding | Done |
|---|---|
| **The downloads carry an older C library than the tests ran, and it can end the whole process.** The locks pin PyYAML 6.0.3 (libyaml 0.2.5); this machine has 6.0.4 (0.2.6) and the cloud 6.0.5. 0.2.6 refuses a text nested too deep; 0.2.5 has no limit and the process dies (first seen at 2,000 brackets deep on a thread's half-megabyte stack, 5,000 on one megabyte; 1,000 held everywhere). The Python parser raised an error the game catches. Only a pathological file put into `data/ships` or `data/ports` by hand reaches it | **A depth check before the C parser:** a text nested past 100 by brackets and braces, or indented past 200 spaces, is the Python parser's, as before. No file of the game nests deeper than 10 by the same plain count. It costs 10 ms over the 127 ports and 16 ms over the 24 ships, beside 102 and 274 ms for the C parser itself. Not done: the tests run in the cloud under the locks' own version |
| The test of every YAML file could lose a folder unseen (with `data/people` left out, all passed) | The files dealt are compared with every YAML file found a second way |
| The report said 464 files under `data/`; there are 486 | Corrected above |
| "Not read: whether the settings take a scenarios place inside `data/`" could be closed: they refuse it | Said above |
| A link that leads to itself made the path test raise where it promises an answer | Answered: not the game's own |
| An error of the C parser's that is not a refusal of YAML (a character it cannot encode) skipped the second parse | Any error of the C parser's is now followed by the Python parser, whose answer is the old one |
| With the text a caller had read ignored and the file read again, every test passed | A test gives a text that differs from the file |

**Changed copies after the reader, each killed (8):** the depth never looked at; the limit at
ten thousand; braces not counted; the indent not looked at; the text given ignored; only a
refusal of YAML falling back; a link to itself not answered; one folder left out of the
dealing. With the first 14, 22 in all.

**Known and left:** inside the game's own folders a text the C parser takes and the Python
parser refuses (a tab before a comment or after a value, which is valid YAML by the
standard, and `?` in brackets) is taken. Between about 100 and the older library's limit
nothing changes; past 100 the Python parser answers as it always did. A file named with
capitals (`X.YAML`) would be read by the loaders and is not in the test of every file; there
is none, and the test fails if one is added.

**Not looked at by the reader, by its own word:** real Windows or Mac behaviour; a built
download; permission errors; the figures of the 48,506 spoiled files; the tiers' timings; the
slow tests and the whole suite.

## Measured on this hash's own tree (22 December, this machine, four workers, Python 3.11)

The environment is this builder's older one (pytest-xdist 3.8.0; the pins are another hash).

- **Lint** clean (`ruff check`, `ruff format --check`).
- **`tests/test_datafile.py`:** 34 passed.
- **The neighbours with `--slow`** (`tests/test_ship_loader.py`, `test_ports.py`,
  `test_harbour.py`, `test_downloads.py`, `test_scenarios.py` and the new file, on four
  workers): all passed, 5 min 40 s. On the first run, before the new file was added to git,
  two tests of `test_downloads.py` failed (truth 7-800: "opened by the game and not in the
  downloads: freesail/datafile.py"), which is that test doing its work; they pass with the
  file tracked.
- **A sixth of the fast tier, the trunk's tree beside this hash's, one after the other:**

| | The trunk at 7b2480a1 | This hash |
|---|---|---|
| Tests dealt to the shard | 1,671 | 1,691 |
| Passed | 1,671 | 1,690, and the one expected failure the shard holds |
| Wall | 24 min 2 s | 13 min 2 s |
| Processor seconds | 4,318 | 3,061 |
| Junit test seconds | 5,443 | 3,049 |

  **The two shards are not the same tests.** The new file's 34 tests change how the shards
  are dealt, so 1,184 tests are in one and not the other; no test in both changed its
  outcome. The figures are the same sixth by size, not by name, and say only that the hash
  does what the measure foretold (which was 45% fewer test seconds for the C parser on every
  data file, and four fifths of that for these two loaders).
- **Not run:** the whole suite and the slow tier beyond the files named; Windows and the Mac.

## The check on both systems (22 December, on 5fae45e6)

Run 51074747024, six jobs, all green, each under pytest-xdist 3.9.0 and Python 3.11:

| The job | Passed | Skipped | Expected failures | Time |
|---|---|---|---|---|
| Linux, shard 0 of 3 | 3,316 | 17 | 1 | 49 min 46 s |
| Linux, shard 1 of 3 | 3,632 | 15 | 0 | 51 min 21 s |
| Linux, shard 2 of 3 | 4,191 | 6 | 0 | 46 min 33 s |
| Windows, shard 0 of 3 | 3,314 | 19 | 1 | 30 min 54 s |
| Windows, shard 1 of 3 | 3,631 | 16 | 0 | 38 min 18 s |
| Windows, shard 2 of 3 | 4,191 | 6 | 0 | 32 min 24 s |

Linux in all 11,139 passed, 38 skipped, 1 expected failure; Windows 11,136, 41 and 1. No group
split. The branch is from the trunk, so it has no closing job. The times say nothing of the
change by themselves: the runners were queued an hour and more that afternoon.

## A job under the locks' own YAML library: what it would cost, what it would have caught

The lead ruled it out for now and asked for this account.

- **What it would be:** one more job on each system that installs the project and then
  PyYAML at the version the downloads' locks pin (6.0.3 today, read from the lock, not written
  a second time), and runs `tests/test_datafile.py` and the loaders' own tests.
- **What it would cost:** the install the other jobs already pay (two to three minutes on a
  runner) and the tests: `tests/test_datafile.py` alone is 16 seconds here; with
  `tests/test_ship_loader.py` and `tests/test_ports.py`, a few minutes. Two runners for about
  five minutes each on every check, and one more place where a version is read from the locks.
- **What it would have caught:** the one finding the reader made by hand, that the older C
  library (libyaml 0.2.5) has no limit on nesting and ends the process on a text thousands
  deep, where the newer one refuses it. Before the depth check, the test of too-deep text
  would have ended that job's Python outright under 6.0.3 and passed under 6.0.4 and 6.0.5.
  Nothing else: the reader's 120 probes found no other text on which the two versions part.
- **What stands in its place today:** the depth check, which keeps such a text from the C
  parser under any version, and its tests. Run once by hand on this hash, on this machine
  (Linux), with PyYAML 6.0.3 and its libyaml 0.2.5 put before the environment's own:
  `tests/test_datafile.py` 34 passed in 17 seconds. Not run so: Windows, a Mac, the cloud.
- **What it would catch later:** a change of the locks' version, or of the depth check, that
  opens the same hole again. The by-hand run above is repeated when the locks' PyYAML moves.

## A condition of naming this hash for merging: the smoke test's line on Windows and the Macs

The smoke test's new line has run on no Windows machine and no Mac. The lead's ruling: after
the release's cut, and only when the lead says the cut is made, the downloads run this
branch's push started and the builder cancelled at once (run 51074660329; started by hand it
publishes nothing) is run again, all four of its jobs are read, and the line's answer on
Windows and on both Macs is written here. Until then this hash is checked, not named for
merging.
