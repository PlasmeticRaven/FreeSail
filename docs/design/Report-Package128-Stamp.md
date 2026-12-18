# Package 128, the fingerprint's timed test: the report

On the owner's word of 2026-12-18, by the lead's ruling of that day: the half-second line of
`tests/test_replay.py::test_the_fingerprint_is_of_the_code_and_the_data_and_not_of_the_line_endings`
is not to gate. It failed one Linux shard of the trunk's own check (run 2112: 0.758 s against
0.5), alone, after channel-west's height tiles reached the trunk: the rules' fingerprint reads
`data/charts/heights/`, 6.4 MB where it read 156 KB. The fingerprint is worked once a process
and kept; nothing in the game depends on its taking under half a second.

## What changed: one test, in one file

- **Out:** `assert time.perf_counter() - t0 < 0.5`, and the clock with it.
- **Kept, and gating as before:** the same fingerprint for CR LF and LF; the tiles and the
  caches left out; another fingerprint for a changed rule, a changed data file and a moved file.
- **In its place, the work counted:** worked afresh on this tree, the fingerprint reads every
  rule (`freesail/**/*.py`) and every data file outside the depth tiles exactly once and no
  other file, under 64 MB in all; asked for again it reads nothing. The reads are counted by
  the test at `Path.read_bytes`; no clock is read.

**Which of the lead's two roads, and why.** The count, lifted from package 128's third step as
it stands there (its first pass; read by the lead's reader then). It lifts out cleanly: one
test's two hunks. It holds what the half second was there to hold, that the fingerprint is
worked once and reads no tile of the chart, and it cannot fail by a runner's load. A timing in
the pace tier would have reported a figure nobody acts on.

The 64 MB is a bound on size and is meant to be met one day: the rules and the data were some
twenty megabytes and are some twenty-seven with the heights. When a new layer takes it past, the
test fails by a count, not by a runner's load, and whoever adds the layer either raises the
figure with the reason or leaves the layer out of the fingerprint as the depth tiles are.

## What was run

On this branch (the trunk at 18db4198 with this change): lint and format clean on the file; the
figures of the test's forty runs under load and of its file whole are in the reporting message.

## Should the height tiles be left out of the fingerprint? (no change made)

Asked by the lead; the fingerprint's cover is not touched here, since moving it moves every
save's stamp and is the owner's to rule.

- **What the manifest records today.** For the depth tiles (`data/charts/tiles/`, left out of
  the fingerprint), `data/charts/manifest.yaml` lists every tile by name with its byte count and
  least depth, and the manifest itself is in the fingerprint: a tile added, dropped or of
  another size moves the stamp. For the heights it records each piece's box, its layers and its
  figures in sum (cells, cells held, intertidal, at the floor, the highest), and no line for a
  tile: no name, no byte count, no digest.
- **So, as recorded today, no.** With the height tiles left out, a tile changed in a way that
  keeps the piece's sums (a hill moved, two cells exchanged) would not move a save's stamp. They
  could stand in through the manifest only once the heights' build writes a digest for each
  tile, or one for each piece's layer, into it. That is a change to `tools/build_heights.py`
  and to the manifest, the chart builder's.
- **And whether they should.** My view, given to the lead on 17 December and unchanged: leave
  them in. The stamp says "the same build" for a save and errs safely only while everything
  under `data/` that a rule might read is in it. The heights move no ship today; the day a rule
  reads them, nobody will remember to put them back. What leaving them out would save is a
  tenth of a second once a process. (The depth tiles are left out for their four hundred
  megabytes, and stand in by their manifest's lines.)
