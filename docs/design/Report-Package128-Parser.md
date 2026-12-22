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
read). **Not read:** whether the settings would take a scenarios place that lies inside the
game's `data/`. If they would, a player's scenario there is still read by `load_scenario`,
which this hash does not touch.

**What can come to the new function.** A ship's file, by the path a scenario or a command
line names, and a port's file from `data/ports/` alone. A ship's file reaches the C parser
only if it lies, resolved, in the game's own `data/` or `client/`: one a player has put
there with his own hands is then the game's own by where it is. If it is malformed in one of
the ways the C parser takes and the Python parser refuses (below), it is taken where it was
refused before. Nothing the game writes puts a file there.

## Known differences between the two parsers

- **On the repository's own files, none.** All 518 YAML files of the repository (464 under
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

## The tests (`tests/test_datafile.py`, fast tier, 32 cases)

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
