# The chart session's measuring scripts, as they stood on 25 December 2026

Kept so that a machine going loses nothing. They are working scripts and not tools: no tests, no care for style, and paths of the machine
they were written on. The best of them are to become proper tools under `tools/`, each with a test, in a small change of its own. Nothing here is run by the
game, by a test or by the cloud, and this branch is not for merging.

**To use one:** link this folder as `/scratch/p147` (`ln -s "$PWD/kit" /scratch/p147`). Most take the tree to measure as their first argument, ROOT; some name a side tree
under `/home/user/wt-...`, to be changed by hand. They write their results beside themselves.

## A day sailed on two charts, set side by side

| script | what it does |
|---|---|
| `sweep/sail.py ROOT TAG SCENARIO` | a shipped scenario, twelve hours at seed 7: log, digest, every vessel's place each ten minutes. `sailseed.py` takes a seed besides |
| `dart/cmpship.py OLD:NEW` | the lines out and in between two such sails, and the ends |
| `dart/words3.py TREE OUT WHICH`, `cred/words.py TREE OUT` | the pinned days with every line kept: gate 5b's passage, the merchant's, the fake captain's; the schooner on an intent alone |
| `fal/cmpw.py A B` | those four days of two trees, line by line |
| `fal/prizeend.py`, `fal/fine.py ROOT TAG SEED` | what the prize of "The prize home" does; her track by the Black Rock each ten seconds. *Ten minutes between places is too coarse to say how near a ship passed a rock:* by the first she passed at 246 m, by the second at 129 |

## Ships sent in and out of a port

| script | what it does |
|---|---|
| `fal/bank2.py ROOT SHIP COURSE STATE WIND` | out of Carrick Road by helm orders at a state of the tide |
| `fal/leave2.py`, `fal/way.py` | a merchant captain out of a port, or in for it, by the port's file |
| `fal/seeds.py ROOT TAG SCENARIO HOURS SEED` | a scenario at a seed: who takes the ground, where, and how far from a rock |
| `dart/ride74.py`, `dart/f305.py` | a ship at anchor over a low water; what berth the game's rule would choose |
| `carta/sailtry.py ROOT SHIP in/out WIND` | in and out of Cartagena |

## The sea's ships, and old saves

| script | what it does |
|---|---|
| `carta/people.py ROOT` | what a region is peopled with under eight seeds, and who is bound where |
| `carta/save5.py ROOT` | a save made on one chart loaded on another, with the game's own ship factory (without it a ship loads bare) |

## Marks, tracks and rocks

| script | what it does |
|---|---|
| `f330/sweep.py ROOT [PORT]` | every port's ways, leg by leg, and its berths, against the reach the keel is struck within (carried fault 330) |
| `f330/berths.py` | the pilots' own words for berths given to rocks, counted |
| `f340/list.py`, `f340/place.py` | dangers moved to float on the grid's water, and their places by their sources' bearings (carried fault 340) |
| `f352/count.py ROOT` | the water about an anchorage's mark, and the nearest clear circle (carried fault 352) |
| `dart/places.py`, `least.py`, `rocks.py`, `dtrace.py`, `lead.py`, `line.py`, `fit.py` | Dartmouth's: marks from a register's figures, the least water of a way, rocks from bearings, a sheet fitted |

| `f359/short.py ROOT [PORT...]` | where a captain's own order 'the anchorage' could first let go on a port's way in (carried fault 359); its table for 96 ports, 25 December 2026, is `f359/ports-short.txt` |
| `f359/malo.py ROOT TAG SHIP HOUR WIND` | a captain bound for St Malo: where she was ordered, anchored, grounded; sixteen sails in `f359/malo.txt`, the mark by the strand ("old") and on the anchorage ("new"); `malolog.py` prints one sail's log |

## The dangers' sizes and heads (the pass)

`f330/lw.py` works out each danger's low and high waters (`levels.json`); `decide.py` and `wordsof.py` hold the sizes as read from the sources, with the words; `apply.py` writes
them in; `headset.py` and `headset2.py` write the heads (`at`, `at_m`); `hd.py` and `list.py` print; `words.py` counts what the game says to keep off each; `try.py` strikes a keel on one.

## An old sheet fitted, read and laid (Cartagena, by Tofiño's plan)

In order: `sheetgrid.py` and `crop.py` cut the picture; `cartafit.py` fits it by known points, with what is left over; `cartashore.py` and `cartasound.py` hold the shore and the soundings as read by
eye, in the picture's pixels; `cartafile.py` and `cartawrite.py` turn them into a `sounded` override; `cartadraw.py` draws the result over the chart; `carta/bay.py`, `berth.py`, `depths.py`, `track.py` and `sky.py` check
the water, the berths, the way in and the heights against the view. `carta/fetch.py` fills the build's cache by the build's own functions. `geo.py`, `overlay_aff.py` and `resid.py` are the same work for Bellin's Brest. **No picture is
kept here:** each is named, with its address and its terms, in `docs/references/licences/shown-and-carried.md` and the patch's own file.

## The ground

`demread.py` is a bounded reader for a tile of the land model; `land_census.py`, `drowned_all.py`, `drowned_table.py`, `thin.py`, `summits.py`, `pits.py`, `viewshed.py`, `islets.py`, `works_find.py`, `seams.py`, `coast_worker.py` and `all_coast.py` are
the measures behind the steps of package 147; in `2bii/`, waters cut from the sea and their sills, false land, peaks, and a river's way by the tide.

## Faults planted on purpose

`carta/plant.py`, `fal/plantc.py`, `dart/plant290.py`, `2bii/plants.py`, `harb/plv2.py`: each copies a tree, breaks one thing, runs the tests that should find it, and prints which did.

## The fingerprint

`hashof.py REPO REF|WORK` works out the manifest's `build_hash` for a tree without building it; proved on four commits.

## The cloud

`ci/watch.sh RUN...` waits for runs to end and prints each job.

## The index, the guards and the half-done work

- `f359/index.py ROOT check|write`: every region's features index and the manifest's two counts, beside the features files, by the build tool's own `build_index`. A features file changed without a build wants this and then `hashof.py`.
- `guards.txt`: the tests that read the whole tree, by name, run before any naming: `python3 -m pytest -p no:cacheprovider $(cat kit/guards.txt)`. Not with `-q`: the repository's own settings are quiet already, and a second `-q` leaves out the line that says how many passed. Read that count, 15.
- `patches/`: work of the chart's that stands on no branch. `mylor-over-8429d1c6.patch` and `pass-over-reach-and-mylor.patch` go on with `git am`, each proved to give its own tree again; `cartagena-without-tiles.diff` with `git apply`, over 2d32b1c8, and its tiles are then built. What each waits for is in `docs/dev/briefs/Handover-Charts.md`.

**`/KIT` in a script** stands for the directory that holds these folders (`f352/`, `f359/`, `sweep2/`, `sweep3/`); set it, and the names of the work trees, before use.

- **`std/`** plays the standard cases of ports: its own `README.md` says what is known of cases 7 and 9, and what was tried and dropped.
- **`pace/`** says what a tick costs, by a count that does not vary with the machine. `ir1.sh TREE SCENE TICKS PATCH` (`-` for none) settles one of the four scenes whose pace a truth holds (`scene.py`: `t51`, `sys`, `region`, `convoy`) and counts the processor's instructions over so many ticks, under valgrind; the shared library is made once, `gcc -shared -fPIC -O1 -o cg.so cg.c`. Two counts of one tree agree to 0.02 in the hundred, where two timings differ by five and more. `wall.py SCENE` times the same ticks. `patches.py` takes a cost out in memory, to size it, and never in a tree. The log's digest is printed: trees whose digests differ play different games and are not to be compared.
- **`sweep3/`** built the depth sweep. `mover.py` moves a road's mark and every spot of the port that stands on it, with its figure, notes and sentences; `batch1.py` to `batch3.py` are what it was given. `newlegs.py` reads each way in from the old place and the new; `hulls.py` counts the hulls that float on their whole circle at a mark; `ratio.py` sets each mark's water beside its figure; `named.py` lists the tests whose text names a place. `putback.py ROOT OLD.json` puts each old mark back by itself under the new figure and says which truth sees it; `reach.py OUT` lists the known truths that can load a changed port, through helpers and scenarios (set its three names first).
- **`patches/sweep-1.patch`** to `sweep-4.patch`: the depth sweep's four commits, `git am` in order over e4c975a3; each gives its own tree again. They stand on `claude/charts-harbours` too, merged with the trunk as a5a8b6eee.

- `sight/`: the measures behind `docs/design/Page-SightAcrossLand.md` (the walk down the levels, the levels against the 3-second ground, the cost by ships).

## 1 January 2027

- `f566/`: every port's track by the chart, its least water and how far to either side before it halves (carried fault 566, part 3).
- `strait/`: the Strait's sheets, its builds and its heights.
- `std/`: case 7 is mended; the tools that sailed it.
