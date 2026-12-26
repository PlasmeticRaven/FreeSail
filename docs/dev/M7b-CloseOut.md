# Milestone 7b close-out: the director

A record for the owner and the lead of what the director's milestone built, its gate that was never
run, and what it left and where that stands. In the form of `M4-CloseOut.md`. Not a gate: the owner
closed it on 24 November 2026, with milestone 7. Written 26 December 2026 from the records, read at
the trunk's b61bb6d5; nothing was run for it.

The rows marked **PROPOSED** are the lead's, from
`docs/dev/Milestones-6-7-8-Proposal-2026-12-25.md`, section 2(b), or from
`docs/dev/CarriedForward-M7.md`, section 9. The owner has not ruled on them. The names of models,
and which model built or played what, are left out of this page.

## Where milestone 7b ended

Its core was the director: a station above the game that shapes the world through world orders, with
a brief, a budget and a hidden log (`docs/TechnicalSpec-M7b.md`). It grew to ten parts
(`docs/DesignProposal.md`, section 11): the director's voice, people in places, needs, things and
transactions, fishing, the harbour page. It was brought forward to the close of milestone 6 (decision
50) and ran from 17 to 23 October 2026.

The whole suite on the merged tree of its last four builds (68, 58a, 67 and 58b): 3,914 passed, 12
expected failures, 2 skipped, one failed; the one, truth 90, was mended at the merge
(`docs/dev/M7b-WorkPackages.md`, "Package 58b as merged").

## What landed

Each package's record is in `docs/dev/M7b-WorkPackages.md`. The hash is its merge on the trunk.

| Package | What | Merged |
|---|---|---|
| 50 | The director proper: the station above the game; world orders doubted, not refused; the brief and its limits, the budget, the hidden log | 17 October, b37e6033 |
| 52 | The director's voice: people made from words, `say as`, the unseated answered | 17 October, b700aeec |
| 54 | Needs: provisions and water, hunger, thirst and fatigue, sleep below | 17 October, 5ac2bead |
| 53 | People in places: a person's place tied to what can be done there; the player ashore; books drafted | 17 October, 541c3e85 |
| 57 | The frigate's staysails from Steel; the lugger's rig put right; the viewer's draw order | 17 October, a903f9f7 |
| 56 | Fishing; the glass on a near ship; a sighting that says her heading | 18 October, c05855e6 |
| 59 | The harbour: `py -m freesail`, the scenario maker, the settings, the doors started from the page | 18 October, 4ae36b41 |
| 62 | The director's hand: an order given to a ship's captain as the captain's own | 18 October, 4f58fd28 |
| 53b | Things, free lines and transactions | 19 October, 871e819b |
| 66 | The station's line and the stand-by | 19 October, 07538f68 |
| 68 | The mending from the cold review of 22 October | 23 October, 5f66225c |
| 58a | A sample carries only what changed; the stand-by's instruments | 23 October, c81e01ac |
| 67 | The director's seat made real; a channel between the player and the director | 23 October, 9430b71c |
| 58b | The captain's sea sense, third pass | 23 October, eeb56cda |

Fourteen builds, thirteen packages by number (58 came in two).

**Its other packages went on into milestone 7** (`CarriedForward-M7.md`, section 9): 60 (a ship
bought) in part, 63 (the boat) and 65 (the place's knowledge) were built there; the heart of 51 (the
observed world) was built as package 82; 64 (the harbour's second pass) was struck by the owner on 6
November, its points passing to package 96. Four were left: the rest of 51, and 55, 61 and 69.

## The gate, with the owner's words

**There is no page for gate 7b, and it was never run.** Its outline is `TechnicalSpec-M7b.md`,
section 23. On 23 October the owner ruled the milestone frozen open and not closed, with no gate then
(decision 51, recorded in the lead's words in `docs/DesignProposal.md` and `M7b-WorkPackages.md`; the
owner's own words of that ruling are not quoted in either).

It was closed on 24 November by the sentence that closed the older gates (decision 79):

> "Closing milestone 7 may also close the older gates."

Decision 79 reads it so: "gates 6a (with 6b), 6c and 7b are closed with milestone 7".

## What was never played

The cold review of 22 October set the gate's outline beside what had been played by then
(`docs/playtests/2026-10-18-to-22-owner-playtests-and-review/FreeSail-M7b-Playtest-and-Hotfix-Review.md`,
section 6.2). Its findings, with what later records add:

| Step of the outline | Played by 22 October? | Since |
|---|---|---|
| A directed quiet passage on a local model | No | Not found |
| The same on a hosted model | Yes | |
| The director's log read afterwards | Partly | The lead read it at the director's seat, 18 November (`docs/playtests/2026-11-18-lead-at-the-director-seat/notes.md`). By the owner: not found |
| An observed world for a day | Yes, by the review's reading, with the player's ship in it | A world with no player's ship was built later (package 82). The owner's play of it: not found |
| The player ashore, and in the cabin | Yes | |
| A day's fishing in the smack, the catch sold | The fishing, in the lugger. The sale was not seen | Not found |
| The glass on a near ship | Yes | |
| A game from the harbour with a scenario from the maker | Yes | |
| A drafted manifest's trade | Yes | |
| A week's needs | Yes, three weeks | |
| The regatta's course with a director above it | No | Not found. The lead proposed dropping it, 23 October (`M7b-WorkPackages.md`, "The close-out of M7b"); no answer of the owner's on it was found |

The eight untried items of gate 6c, sent here by decision 50, were not run here either:
`docs/dev/M6-CloseOut.md` has them one by one.

## What was handed on, and where it stands

| Handed on | Where it went | State |
|---|---|---|
| 60, a ship bought | Milestone 7 | Part built: steps 1 and 2 merged 15 November, 4cc57053. Steps 3 to 5 held at the owner's word; the plan has them in gate 8d |
| 63, the boat as a vessel; the heart of 51 | M7's package 82 | Built, whole at 452810e1, 31 October |
| 65, the place's knowledge | Milestone 7 | Built, closed 7 November at c597a7d1. Its follow-up, 65b, is open: `docs/dev/M7-CloseOut.md` |
| 64, the harbour's second pass | Package 96 | Struck, 6 November; the harbour rebuilt by 96, merged 15 November |
| The gale trials left as expected failures, and the offing's tack among the Molène islands | M7's package 88 | 88 merged 31 October, 291683db. Open since in kind: carried fault 56, a frigate ashore in the station's gale |
| The consent brief's revision (55's) | M7's package 117 | Done, 18 November, 7ac35e13 |
| The tide at Horta | M7's packages 89 and 94 | Mended, 30 October. That 89 cures this case is inferred from its rule: a block's gauge serves its own block |
| 69, the passages that differ on Windows | M7b's books, then milestone 8's structural work | The next table |

## What milestone 7b left that is in no list today

The proposal's rows for 7b. The four leftovers do stand in a list (`CarriedForward-M7.md`, section
9); what is missing is the owner's word on it. That section says of itself: "The placing below is the
lead's proposal and the owner's to change". No later confirming word was found, but for the strikes
of 24 December in the note under the table.

| Left behind | Is it so? | Where it stands | Placing |
|---|---|---|---|
| The rest of 51: the director's chart, the focus, the logs by kind and by a range of ticks | So: not confirmed | Not begun (`docs/dev/BacklogSweep-2026-12-21.md`, section 2) | **PROPOSED:** the world that moves and the career |
| 61: a course laid clear of the land | So: not confirmed | Not begun as a package. Pieces are built: the headland search is merged (`docs/dev/M7-WorkPackages.md`, "Package 134: the headland search"). Carried faults 135, 149 to 152, 168 and 170 are named with it by the sweep | **PROPOSED:** the world that moves and the career, with the design package on how far the land goes |
| 69: the passages that differ on Windows | So: not confirmed as placed | Done but not marked, by the sweep: the pins are kept by system. Carried fault 88 is left. The harbour's banner test: not checked by the sweep | **PROPOSED:** milestone 8's structural work, the test suite's package |
| 55: the solo director | So: not confirmed | The revision is done and the gate closed. A world with no player's ship exists (`data/scenarios/the-channel-observed.yaml`); the sweep infers that this meets it | **PROPOSED:** with the rest of 51 |
| The regatta with a director above it (from 6c and 7b) | So: in no later list | Never played | **PROPOSED:** with the regatta, in the walk of milestone 8's middle gate |

**A later word that bears on 69 and 55.** The sweep of 21 December proposed striking both. On 24
December the owner wrote (`docs/gates/gate-m8a.md`, the verdict): "Agreed for most of the ruled
consolidations and strikes, except the ship collision package, which can be kept in the backlog
archive for consideration." The page names no other exception. Whether "most" takes in 69 and 55 is
the owner's to say; the strikes were not seen applied in the packages' tables.

## Not found, and inferred

- **Not found:** a page or a run of gate 7b; the owner's own words for the freeze of 23 October; an
  answer on dropping the regatta with a director; a directed passage on a local model; the catch
  sold; the owner's play of a world with no player's ship; the owner's word on the four placings.
  Looked in: `docs/gates/`, `docs/playtests/`, `docs/DesignProposal.md`, the M7b and M7 package
  pages, the carried list.
- **Inferred:** that package 89 cures Horta's tide, from its rule. The sweep's own inference on 55 is
  marked as the sweep's.
