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

- **What the manifest records today (corrected; the first form of these lines was wrong).**
  `data/charts/manifest.yaml` lists every height tile: under
  `regions.<region>.heights.tiles.<layer>`, each with its name, its place, the cells held, its
  byte count and its SHA-256; 81 tiles listed. (The regions' depth tiles, `data/charts/tiles/`, left out
  of the fingerprint, are listed with a byte count and a least depth and no digest; the
  corridors' 66 tiles, under `corridors.<corridor>.tiles`, do carry a SHA-256 each: the
  lead's reader, 2026-12-18.) The
  manifest itself is in the fingerprint.
- **So the heights could stand in through the manifest now.** A height tile changed in any
  byte changes its digest in the manifest, if the manifest is rebuilt with it, and the stamp
  moves; truth 7-954 holds the list to the files (the lead's word and the chart session's:
  81 listed, 81 matching; I have read the list and not that truth). Leaving them out of the fingerprint is then
  safe against a changed tile, and is the owner's and the lead's to rule; the lead has placed it
  with the chart session as a change of its own.
- **What these lines first said, and how the reading went wrong.** They said the manifest held
  for the heights "no line for a tile: no name, no byte count, no digest", and concluded that
  the heights could not be left out. That was false, and the lead judged on it before the chart
  session pointed it out. I had read the first lines under one region's `heights:` key (its
  pieces and their sums), which run for two hundred lines before `tiles:` begins, and took what
  I had seen for the whole block. I had also counted 242 digests in the file and did not look
  where they were. The file is data: it should have been loaded and its keys listed (a
  one-line question: which keys does a height tile's entry hold, and how many are there), not
  read by its opening lines. A claim that something is absent from a file wants the whole
  file asked, not a window of it.
- **And whether they should.** My view, given to the lead on 17 December: leave
  them in. The stamp says "the same build" for a save and errs safely only while everything
  under `data/` that a rule might read is in it. The heights move no ship today; the day a rule
  reads them, nobody will remember to put them back. What leaving them out would save is a
  tenth of a second once a process. (The depth tiles are left out for their four hundred
  megabytes, and stand in by their manifest's lines.) That view rested partly on the false reading
  above. With a digest for every height tile in the manifest the safety argument is met either
  way, and what remains of mine is only that a rule may one day read them unannounced; the test
  the lead asks of the chart session's change covers that.
