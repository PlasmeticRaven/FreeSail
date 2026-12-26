# Milestone 6 close-out: officers and captains

A record for the owner and the lead of what milestone 6 built, each of its gates with the owner's
words, what was never played, and what it handed on and where that stands. In the form of
`M4-CloseOut.md`. Not a gate: the owner closed the milestone on 24 November 2026, with milestone
7. Written 26 December 2026 from the records, read at the trunk's b61bb6d5; nothing was run for it.

The rows marked **PROPOSED** are the lead's, from
`docs/dev/Milestones-6-7-8-Proposal-2026-12-25.md`, section 2(b). The owner has not ruled on them.
The names of models, and which model built or played what, are left out of this page.

## Where milestone 6 ended

What it set out to prove: "parity; the game can be played by a model, at any station and on any
ship" (`docs/TechnicalSpec-M6.md`, line 21). Three parts: 6a, people and the captain's station;
6b, the wardroom; 6c, other ships with captains, and the regatta. Beside them ran the chart's line
from the Channel to the Strait, Madeira and the Azores. Its last package merged on 17 October 2026.

At that last merge the fast tier stood at 3,293 passed (`docs/dev/M6-WorkPackages.md`, "Package
43b, as merged"). Two releases were tagged: `gate-m6a` and `gate-m6c`.

## What landed

Each package's record is in `docs/dev/M6-WorkPackages.md`. The hash is its merge on the trunk.

| Package | What | Merged |
|---|---|---|
| 38 | The chart stitched: many regions over the corridor, and what is asked of it answered across their edges | 9 October, aef5222a |
| 39a | The chart: `channel-mid`, Lyme Bay to the Needles, the Channel Islands and St Malo | 9 October, 3ef4a0a6 |
| 39b | The chart: `biscay-north`, the Raz de Sein to the Pertuis and the Basque Roads | 10 October (the merge is stamped the 9th), 9384cbeb |
| 39c | The chart: `biscay-south`, the Gironde to the Minho | 10 October, ee8139a4 |
| 39d | The chart: `portugal`, the Douro to the bay of Cadiz | 10 October, f256a4b0 |
| 39e | The chart: `madeira` and `azores`, the corridor widened to reach them | 10 October, 0041e883 |
| 39f | The chart: `strait`, Trafalgar to Gibraltar and Ceuta | 10 October, e073154f |
| 40 | The ship's company as people; the rules-based captain in three layers; the captain's station; the player's seat | 9 October, 49d09b72 |
| 40b | The lessons in the primer; the officer's own reckoning | 9 October, 5cee8752 |
| 40c | The captain's trials: five pinned scenarios; the captain stands aside at the player's order | 10 October, a1033d2f |
| 37p | The yards and the helm by the wind; the ship in a gale | 10 October, e9be5322 |
| 41 | The wardroom: several stations through several doors, the pace rule, the deck's conversation | 10 October, 72dc7a9f |
| 42a | The consent brief revised once for the milestone | 10 October, 97264303 |
| 42 | The API door; the replay by acts; the chart and the ship's view as pictures | 10 October, 2735d3dc |
| 45 | The fixes from the owner's first runs: the pictures, the whole chart in play, `via` marks, the pilot, the merchant's entry, sail after a gale | in part 11 October, 3609fd7f; whole 15 October, 1d96b43d |
| 45c | Package 45's tail: the naval cruise restored, the chase, the pilot's conn; a picture put back by hand; world orders not shown as sent | 16 October, 9482626a |
| 43 | Other ships with captains: the captain on the far ship, the crewed promotion, a model as captain of another ship, the seat hook, the live world order | 16 October, 391a54fc |
| 44 | The regatta and the parity tests; the trims for a point of sail | 16 October, 6a0bd4d2 |
| 43b | The lugger and the smack; the world's business and the quay's rumours; the ports' faults | 17 October, 6e1259d0 |
| 42b | The consent brief revised for 6c | 17 October, 2917e6ce |

Twenty packages. The table in `M6-WorkPackages.md` still says "launched" of package 38; the
history has its merge.

## The gates, with the owner's words

**Gate 6a, with 6b in it** (`docs/gates/gate-m6a.md`). Cut 10 October as the build `m6a`; one gate
for both parts by decision 44 (`docs/DesignProposal.md`). The owner ran it on 11 October. Its
verdict was held for the gate after it, and stood open until 24 November.

**Gate 6a-2** (`docs/gates/gate-m6a-2.md`). Not cut. On 15 October it was folded into 6c, the
owner's runs of 13 to 15 October standing as its runs.

**Gate 6c** (`docs/gates/gate-m6c.md`). Cut 17 October as the build `m6c`. Run in part by the owner
the same day: items 1 to 3, 5 and 8. The rest was deferred to the director's gate (decision 50),
and that gate was never run (`docs/dev/M7b-CloseOut.md`).

**The verdict on all of them is one sentence** of the owner's, 24 November, quoted at the head of
`gate-m6a.md` and `gate-m6c.md` and in decision 79:

> "Closing milestone 7 may also close the older gates."

No other verdict of the owner's on 6a, 6b or 6c was found in those pages or in the playtests.

From the owner's notes of the runs, word for word:

- On the trade in fog, 11 October (`docs/playtests/2026-10-11-gate-m6a-owner-runs/README.md`, note
  11): "This one "looked" and "felt" smoother, because it was simpler overall, and I thought the
  anchor choice was basically at the right time give or take the human judgement factor."
- On the whole chart, 13 to 15 October (`docs/playtests/2026-10-13-gate-m6a-2-owner-runs/README.md`,
  note 1): "Full chart is working, sailed from Falmouth to Torbay then Guernsey" (the rest of the
  sentence is about the tides, and names a model).
- On Brest under the pilot, 17 October (`docs/playtests/2026-10-17-gate-m6c-owner-runs/README.md`,
  note 6): "With the pilot given the conn right as he came onboard, the passage was made smoothly
  (even on the ebb) and the business was completed".

## What was never played

The gates' boxes were never ticked, so this is read from the notes and the saves' names. "No record
found" means none in the folders under `docs/playtests/`.

**Of gate 6a's twelve items:**

| Item | What the records show |
|---|---|
| 1 to 3, the captain's trials | Played 11 October |
| 4, the director's hand by a scenario file | Not played: a world order through the file was "too unwieldy for live testing", as the lead reports the owner's answer (`M6-WorkPackages.md`, "The owner's runs of m6a-2, read") |
| 5, an order given on an intent, and the ship given back | No record found. A save of the merchant intent run whole exists |
| 6, the player at the officer's station under the rules' captain | No record found |
| 7, the scripted captain, and a model officer reading the lessons | No record found |
| 8, a model captain on the cutter's passage | No record found as written. A model captain sat in the wardroom test of 11 October |
| 9, the wardroom | Begun 11 October (the wardroom notes 1 to 3) |
| 10, the pace rule at 60x and 1x | No note found |
| 11, the pictures | Played; they failed on 11 October and were mended by package 45 |
| 12, the replay by acts | No record found |

**Of gate 6c's thirteen items.** The proposal counts eight never played: 4, 6, 7 and 9 to 13. The
gate's own page says that for items 1 to 7 the October runs "stand for those he has run". Read
so, and with later play beside it, the count is smaller:

| Item | At gate 6c | Elsewhere in the records |
|---|---|---|
| 4, the pictures | Not run | Used by models in the runs of 13 to 15 October (notes 2, 4 and 16) |
| 6, the chart whole, and a passage of one's own | Not run | Played 13 to 15 October: Falmouth to Guernsey and across Biscay to Corunna, and more (that README's list of saves) |
| 7, Funchal to Angra | Not run | Not found. The Azores were sailed to, Falmouth to Ponta Delgada and Horta, 19 to 22 October (`docs/playtests/2026-10-18-to-22-owner-playtests-and-review/`) |
| 9, a model captain of another ship | Not run | Not found on the naval cruise as written. Models held four other captains' stations on 5 November (`docs/playtests/2026-11-05-small-convoy-all-models/case-study.md`), and a squadron's in December (`docs/dev/CarriedForward-M7.md`, its head, 23 December) |
| 10, the world's business | Not run | Seen in play 19 to 22 October (that review, section 6.2) |
| 11, the lugger and the smack | Not run | The lugger was sailed on 22 October. The smack sailed by the owner: not found |
| 12, the regatta | Not run | By rules and by scripted captains only (`docs/playtests/regatta/`). With a model: not found; package 144's record says none was seated |
| 13, the seat hook | Not run | Not found. Package 67 built the director's seat further, 23 October |

So five have some later play behind them (4, 6, 9, 10, and 11 in half), and three have none that was
found: 7, 12 with a model, and 13.

## What was handed on, and where it stands

| Handed on | Where it went | State |
|---|---|---|
| The untried items of gate 6c | Gate 7b (decision 50) | Never run there; the table above |
| The captain's sea sense, from the owner's notes on 6c | M7b's package 58 | Mended in part: merged 23 October, 58b at eeb56cda. The station gale's grounding was left to package 88, merged 31 October |
| The frigate's missing staysails | M7b's package 57 | Mended, 17 October, a903f9f7 |
| The Goulet on a flood | Package 43b | Mended: 43b at 6e1259d0, then 58b at eeb56cda; its cases are no longer expected failures (`docs/dev/M7b-WorkPackages.md`, "Package 58b as merged") |
| Torbay's stream | Package 43b | Mended, 6e1259d0. M7b's specification, section 26, still lists it |
| The held tide gauges | M7's packages 89 and 94 | Mended, 30 October, 069eef81 and df9d4dc2 |
| A course laid clear of the land | M7b's package 61 | Open (`docs/dev/M7b-CloseOut.md`) |
| The chart's drawn coast at the harbours | M7b's specification, section 26 | Open in part. St Malo, Dartmouth and Berry Head are merged (`docs/dev/MilestonePlan.md`, gate 8b). Carried faults 97 and 99 stand. That they are the same matter is inferred from their words |
| The test battery's cost | M8's package 128 | Open: part merged. That 128 is its heir is inferred from its subject |
| The gybe, and fine control of the sails | M7's package 78, now 78b | Open: booked, not begun |
| Needs; people in places; the director's voice | M7b's packages 54, 53 and 52 | Built, 17 October |
| Signals, the hail, combat, prizes, health | Milestone 7 | Built (`docs/dev/M7-CloseOut.md`) |
| A model at the gunner's, carpenter's or surgeon's station | Package 87 | Open: not begun. Gate 8c |
| The platform difference in recorded passages (from M5) | M7b's package 69 | See `docs/dev/M7b-CloseOut.md` |
| The datum offsets at three ports (from M5) | None named | Not found by that name. Carried fault 41 (Oporto and Lisbon, for milestone 7c) is near it |
| The round cut in the foot of the square sails, the roach (the owner, 10 October) | "the vessel library (M8) or the viewer's next pass" (`TechnicalSpec-M6.md`, section 30) | Not found since, by that word, in the carried list or in M7's packages |

## What milestone 6 left that is in no list today

The proposal's rows for milestone 6, each checked.

| Left behind | Is it so? | Where it stands | Placing |
|---|---|---|---|
| The cold review of the orders system, deferred by the owner on 16 October | It was so. It is in no carried fault. Since 25 December it is in `MilestonePlan.md` under gate 8d, a page itself proposed | Not begun | **PROPOSED:** with milestone 8's end gate, beside fine sail control |
| The rule for the deep-sea tiles | So. Two passing mentions only: `TechnicalSpec-M7b.md`, lines 2022 and 2314 | What the rule was to be: not found | **PROPOSED:** give it to the chart session's depth sweep |
| A player seated as captain of another ship: the save replays only the parent ship's stations (`TechnicalSpec-M6.md`, line 1528) | **Not so today, by the records.** Package 84 made a save hold every hull's stations and a replay give them to her; package 82 built the player's own seat there and its replay (`TechnicalSpec-M7b.md`, section 12) | Mended: 84 whole at 1a2dbbb8, 82 whole at 452810e1. Read, not tried | **PROPOSED:** number it as a carried fault; package 138's builder says whether it still holds. The drafter's note: it looks fit to strike |
| "Not built", the first: the Goulet by the pilot's conn (`TechnicalSpec-M6.md`, line 367) | **Not so today** | Mended by 43b and 58b, as above | **PROPOSED:** read and number, or strike if overtaken. The drafter's note: overtaken |
| "Not built", the second (line 395): the station's circle through the land is met by a line of the book and not by a mark round it; after a gale the frigate is aback by turns for an hour | So, for the circle: `M6-WorkPackages.md` says it again at package 45's merge, and nothing later was found. For the hour aback, whether 45c and 58b ended it was not found | Open | **PROPOSED:** read and number, or strike if overtaken |
| Eight steps of the gate's walk never played | In part: see the table above | Three with no later play found | **PROPOSED:** do not play an old gate again. Fold three into the walk of milestone 8's middle gate (a model captain of another ship; the regatta; one long passage); strike the rest as overtaken by later play |

**Found while drafting, and in no list that was found:** the roach of the square sails, above; and
two open points of package 43b's record (`M6-WorkPackages.md`): the lugger that beats sixty-one
times and never passes her sea-route mark, and Brest's reach measured from Bertheaume. Package 58
was briefed for the first; its record does not name it. No placing is proposed for these.

## Not found, and inferred

- **Not found:** a separate verdict on 6a, 6b or 6c; a record of play for 6a's items 5, 6, 7, 8, 10
  and 12; for 6c, items 7, 12 with a model, 13, and the smack; what the deep-sea tiles' rule was;
  the roach's later history; the datum offsets by that name. Looked in: `docs/gates/`,
  `docs/playtests/`, the specifications of M6, M7b and M7, the three package pages, the carried list.
- **Inferred:** that package 128 inherits the battery's cost, from its subject; that faults 97 and 99
  are the drawn coast's, from their words.
