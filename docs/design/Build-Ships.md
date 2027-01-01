# Build design: package 75, the ships (Phase 3's synthesis)

**Status (2026-10-28).** The one build document of package 75, as `Plan-ShipsWorkflow.md`'s
Phase 3 asks: stage 0, file ownership, the interface contracts, the tests and truths, the pins
expected to move. It binds three pieces of design into one road:
- **Ext**, `docs/design/Design-ShipsEngineExtensions.md`: the settee, the lateen class finished
  (with the mizen course cut at the mast) and the yards under the bowsprit, the one document
  for the lead's gate;
- **Indf**, `docs/design/Design-Ship-Indefatigable.md`: the first ship, the 64 of 1784 and the
  razee of 1795;
- **the shared work**: the hull profile in every file, the viewer drawing it, the lee ports, the
  sub-types as fits and roles, the small ships' fits and bills, the pivot arcs, Table No. 29,
  the frigate's quarterdeck and the scenarios' common ground. It was drafted in the session's
  scratch and has no document of its own, so it is folded in here whole, as Part B.

The *Prince de Neufchatel*, the bilander and the *Bellerophon* are designed later, each before
its build. This document lays what they need now and says what their designs must settle
(Part C). Nothing is built. Where the three designs disagreed, this document settles it (§1),
and where a settlement changed Ext or Indf, that document was edited to agree (§20).

**Where.** The clone `D:/Projects/FreeSail/FreeSail-pkg-75` on the package's branch at 6b94731, the
lead's 3421829 merged in (packages 73 and 86, and 84's steps 1 and 2). Every `file:line` is at
that head, but those added with the hull's design (§2.6, §3.5, §5.0-§5.7's additions, §19.2
items 13-21), which are at 0dbde00. Paths are from the repository root. A builder re-checks a line before editing it.

**What binds, in order:**
1. The brief, `docs/dev/M7-WorkPackages.md`: its head rules (l. 1-33) and "## Package 75"
   (l. 1540 to the end). No model or vendor identifier in any file. Nothing under
   `docs/agents/consent/` touched. The ship files never edited by hand, only through
   `tools/gen_ships.py`. Pins re-measured only where a change moves them, old beside new, with
   the reason, proven. Never a test skipped, disabled or quarantined. Realism, not pacing.
   Truths pin states, counts, ticks and bands, never digests (decision 26).
2. The lead's go-ahead of 2026-10-28. Phase 3, then the build one ship at a time, the
   *Indefatigable* first. The generator modules, the hull profiles and the ship files need no
   gate. The gate stands on the engine extensions only: Ext reaches the lead before their
   builders start, and the plain ships' builders do not wait for it. The physics' equations are
   not changed. The lee ports are wired for every ship with sourced sills, each moved combat
   pin shown old beside new with the reason and a bisection. The hull profile is drawn in the
   viewer for every ship, and package 81 starts from it. Anything written against `world.ship`
   or a `CrewedWorld` goes through the names the Hull keeps (`Design-OneWorld.md` §2.2).
3. The plan, `docs/design/Plan-ShipsWorkflow.md`: the per-ship modules under `tools/ships/`,
   imported by `tools/gen_ships.py`, the existing ships left where they are.
4. The owner's answers and the lead's rulings, `docs/design/Decisions-ShipsRound2-2026-10.md`
   l. 1-80. Every decision not named there is taken as recommended. **D18 and D25 are open:
   this document proposes, it does not settle them.**
5. The research notes: **Ind**, **Neuf**, **Bil**, **Eng**, **Bel**
   (`docs/design/Research-*-2026-10.md`).
6. The owner's private references (`D:/Projects/FreeSail/owner-notes/`): facts cited by book and
   page, never their text.

**Marks.** *read*: the code or the page cited. *measured*: arithmetic on the files or the notes,
or a scratch script run from the tree root with `py`, kept outside the repository (this
document's: `scratchpad/design/build/shut.py`). *observed*, *catalogue*, *secondary*, *memory*,
*judgement* as the notes use them. "Plainly:" marks a choice that departs from a decision, a
ruling or the brief, with the reason. No git was run and no test suite was run to write this
document. Nothing in the repository was written but this file and the edits of §20.

**The maps.** The code maps cited as *map-engine* and *map-generator*, and the shared-work
draft folded into `Build-Ships.md`, are filed beside this document in `ships-design/`. The
scratch scripts named are not.

---

## In brief

- **The order.** Stage 0, then the ships one at a time: the *Indefatigable* (B1), built whole
  with the hull's pilot and held for the owner's first test (§2.6), the *Prince de Neufchatel*
  (B2), the bilander (B4), the *Bellerophon* (B7). Beside them run three tracks,
  each one builder: the shared work (B8: Table No. 29, the profiles and sills of the eight
  files, the sub-types and small ships' fits, the lee ports in two steps), the viewer (B5) and,
  once the lead approves Ext, the engine (B3: the lateen, the bowsprit yards, the settee). The
  scenarios (B6) follow each ship.
- **The hull.** Each hull to be drawn as herself, by the owner's end goal and twelve principles
  (§5.0), hull by hull (§5.7), for the lead's approval. The form is built and drawn first on the
  *Indefatigable*'s two files, as a pilot (§2.6).
- **The gate.** Only B3 and what it carries wait for the lead: the 64's mizen course on its
  yard and her spritsail yards (behind two module constants; Indf §0), the same pieces of the
  74, and the bilander's handling. The razee, the 64's stand-in, the Neufchatel and the 74's
  plain parts do not wait. Ext and its driver's addendum are approved. The hull's design, and
  the order of §2.6, wait for the lead's approval (§19.2 item 13).
- **Stage 0 in four kinds.** Stage 0 now lays every un-gated hook, key, registry slot and stub
  (§3.1). Stage 0E lays Ext's own interfaces after the lead approves Ext (§3.2), and the driver's
  stage 0 its boom (Ext §17.8). Stage 0H lays the hull's shape keys (§3.5). Stages 0b, 0c and
  0d lay what each later ship's design names (§3.3). Each is checked by an agent that did
  not write it to change nothing.
- **The merge.** The lead's branch is in at 6b94731. Before each later stage the integrator
  takes the brief's fetch and merge of the lead's branch into the package's branch again
  (§2.1).
- **Ownership.** No file has two open owners. A file passes only at a merge into the
  package's branch. The ship builders never edit `tools/gen_ships.py` (stage 0 names their four
  modules), never edit an existing ship's file, and add only their own rows to
  `freesail/world/ships.py` in their own window (§4).
- **The truths.** 7-185 to 7-199, by content (§15): seven for the *Indefatigable* and the shared
  work (7-185 to 7-191), eight reserved for the three later ships and the settee (7-192 to
  7-199).
- **The pins.** None of the existing ships' sailing passages move. The moves are named: Table
  No. 29's two magazine rows and the charges of four files; the lee ports' combat pins, each
  bisected; the privateer's pivot if her arc moves; the 74's three "ship of the line"
  assertions (§16).
- **Settled here** (§1): the profile's one form; where the gun tables live; the caches; where a
  new ship's description row is written; where a description's fit lives; the roll's read
  path; four lookups moved into stage 0 for ownership; the 64's stage B against Ext's answers;
  the truths' allocation.

---

## Decisions taken

| # | Decision | Source |
|---|---|---|
| 1 | The ships one at a time: the *Indefatigable*, the *Neufchatel*, the bilander, the *Bellerophon* | The go-ahead (the first); the owner's ask for the bilander third, ruled by the lead at the gate (§19.2 item 8); judgement on the rest, by what each waits on (§2.3) |
| 2 | The razee, the 64's stage A, the *Neufchatel* and the 74's plain parts wait for nothing gated. The gate holds B3 and the pieces it carries | The go-ahead, item 2; Indf §0; Ext §9.4 |
| 3 | Ext goes to the lead with this document's three edits to it (§20). B3 starts on the lead's approval, after stage 0E | The go-ahead; Ext E18-E19 |
| 4 | Stage 0 lays every un-gated inert hook now. Stage 0E lays Ext §8's interfaces after the approval. Stages 0b-0d lay what each later design names | The plan's behaviour-free stage 0; the gate. **Plainly:** Ext §8 put its interfaces in stage 0. They are laid after the approval because the gate is on that design and nothing un-gated needs them |
| 5 | The lead's branch fetched and merged before every later stage | The go-ahead, item 3; the brief |
| 6 | The shared work is one builder's track (B8), five steps beside the ships | The shared draft §0; the plan (parallel builders in one file collide) |
| 7 | One viewer builder (B5) draws the profile and the three rig drawings | Ext §9.2; the shared draft §2 |
| 8 | The profile's one form (§5.1): Indf's keys and port triples, with the shared draft's `breadth_m` added; Indf's deck words | Indf §3.1; the shared draft §1.1; settled here |
| 9 | Every profile height above the file's waterline. Every port gun's `(x_m, height_m)` equal to one port triple of its deck, to the centimetre | Indf §3.1, decision 9; the shared draft S2-S3 |
| 10 | D18 proposed **(a)** for every file. Open: the owner chooses on screenshots | Indf §2.2; the shared draft §1.6 |
| 11 | The new ships' gun patterns, crews and anchors live in `tools/ships/period.py`; the shared tables of `gen_ships.py` stay as they are | Indf §5.3, against the shared draft §5.5 |
| 12 | `exercise_allowance(upper_deck_guns, decks=1)` in stage 0; the two-deck note in `period.py` | The shared draft §5.5; Indf §5.4 |
| 13 | The three caches of eight raised to 32 | Indf §8, against the shared draft's 16 |
| 14 | The ship builders never edit `tools/gen_ships.py`: `SHIP_MODULES` names the four modules from stage 0, each a stub writing nothing until built | Settled here; Indf §1.2 had the tuple grow |
| 15 | A new ship's `DESCRIPTIONS` row and lookout words land with her file, by her builder. Every registry row keyed by a description (rank, size words, man-of-war sets, roles) is laid in stage 0 | Settled here: a description row names a file, and the harbour offers every row to the scenario editor (`ui/harbour.py:390`) |
| 16 | A description's default fit and roles are written in the file's own `ship.descriptions` by the generator, and read through `description()` | The brief item 4 ("the generator the one place a fit is written"); settles the shared draft §4.1, which put them in the index |
| 17 | `armament.default: unarmed`; the topsail schooner, the lugger and the smack carry fits and bills and sail unarmed by default | The shared draft S9; the brief item 5 |
| 18 | `privateer-schooner.yaml` kept beside the *Neufchatel* | The shared draft S10; the owner's answer on file |
| 19 | Table No. 29 enters through `freesail/ship/charges.py`, an empty table laid in stage 0, so that `ship/parts.py` stays B3's | The shared draft S11; ownership |
| 20 | The lee port: the heel toward the gun's side plus the roll's amplitude; sill and half-breadth from the profile; ports only; reopened six inches clear; built as L1, L2, L3 | Bel §13.1 answer 7; the lead's ruling; the shared draft S6-S7 |
| 21 | The roll is read as `Firer.roll_deg`, built from `world.motion`, a name the Hull keeps | `world/hulls.py:52-127`; `combat/action.py:212-223`; settles Indf §10 |
| 22 | The four `curve_class` lookups outside B3's files are made in stage 0, where they are inert | Settled here, for ownership; edits Ext §8 and §9.1 |
| 23 | Each builder's tests go in its own new files. Truths are drafted there under their reserved numbers and moved into `tests/test_known_truths.py` in Phase 5. The tuning notes are folded in Phase 5 | The plan, Phase 5; `Build-PracticeAndResupply.md` §7.2 (the shared files the lead's after the merge) |
| 24 | The byte test made two-way in stage 0 | Indf §12.1 item 6 |
| 25 | At each merge the integrator regenerates every file, and a file moved by a shared change is committed regenerated in that merge, with the reason | Settled here (a ship module reads shared notes) |
| 26 | The truths allocated as §15 | The brief item 6; the three designs |
| 27 | Each new scenario's round trip and first hour are B6's tests, not a truth | Settled here; the shared draft's 7-188 not taken (§15) |
| 28 | The 64's mizen course at stage B takes Ext's lateral offset (0.8√A); the move from the stand-in is shown old beside new | Ext §3.2; settles Indf §12.2 item 3 |
| 29 | Steel's occasional driver on the 64's mizen yard is left out (*reopened*: the owner asked for the driver, §19.1 item 13, and chose Steel's driver boomsail for both, Ext §17); brails and the truss are not lines | Ext §3.4, §14 item 10, §17; settles Indf §4.4 |
| 30 | The frigate-36's quarterdeck is not corrected | The owner, 2026-10-25; the shared draft S12 |
| 31 | The fillers as posts are left to 77 | The shared draft S14; the lead's call (§19.2) |
| 32 | The merchant brig's description moved to `merchant-brig.yaml`, and a packet description: for the lead before they are built | The shared draft §4.4 |
| 33 | A scenario's `nations:` block: for the lead; laid in stage 0b if ruled in | The shared draft S13. **Plainly:** `world/scenarios.py` and `core/world.py` are outside the brief's file list |
| 34 | D10(a)'s key for the *Neufchatel*'s main topgallant: her design reports it to the lead; B3 builds it as a fourth step if the lead agrees. *Since (2026-10-31): the owner proposes a rule in the key's place, for the lead (her §12.2a)* | D10; Ext §14 item 12 |
| 35 | One test suite at a time on the owner's machine | The plan §4; the brief's suites rule |
| 36 | The hull's shape. The owner's end goal and twelve principles (§5.0). Eight optional shape keys in stage 0H (§3.5, §5.1); the stations computed by `freesail/ship/form.py` and served. B8's helpers in SW-2b.1 right after 0H, before B1's stage B, the eight files' shape in SW-2b.2, each new ship's from her first commit, B1's at stage B. The drawing in B5.1 (strips, the head rule) and B5.6 (§6). The owner's sheets (§6) and the pair check (§5.6). No port triple is written from the drawing. One class in two roles draws as one hull (the brig and the merchant brig; the two schooners) | The owner, 2026-10-28 (the scope as proposed; §19.1 items 14, 15, 17, 20); for the lead's approval (§19.2 item 13) |
| 37 | The *Indefatigable* whole before any other ship: stage A; B3.1, B3.2, B3.5 and their drawings; stage B, with the hull's form built and drawn first on her two files (the pilot). A testing report to the owner in place of their own test (2026-10-29). Then SW-2 and SW-2b.2 as one step, and the other ships | The owner, 2026-10-28 and 2026-10-29 (§2.6); for the lead (§19.2 items 13, 20) |

---

# Part A: the road

## 1. Where the designs disagreed, and how it is settled

| Question | Indf | Ext | The shared draft | Settled | Edit |
|---|---|---|---|---|---|
| The profile's form | `keel_m`, `stem_m`, `stern_m`, `rail_m`, `wales_m`, `decks_m` and `ports_m` by deck word, `port_size_m`, `section_m`; ports as `[x, sill, half-breadth]` triples | — | `rail_m`, `breadth_m` (half-breadths at water and rail by station), `decks`, `stem_m`, `stern_m`, `wales_m`, and `tiers` with sill and half-breadth lines | Indf's keys and triples, plus the draft's `breadth_m`, required with `rail_m`: the viewer needs half-breadths along the length to draw a true side, and Indf's `section_m` gives them at midships only (§5.1) | Indf §3.1, §3.5 |
| The deck words | `lower`, `middle`, `upper`, `quarterdeck`, `forecastle`, `roundhouse` | — | "upper deck", "quarterdeck" as tier names | Indf's, one tuple shared by the profile, the gun `deck` key and the 74's bill | none |
| The new guns' weights | `tools/ships/period.py`; the shared tables untouched (Adye's 18-pdr carronade 9 cwt and 9-pdr 24½ differ from the shared 10 and 26) | — | new keys in `LONG_GUN_CWT` and `CARRONADE_CWT` | `period.py`: one sourced table for the new ships, none of the eight files' figures moved | none |
| The exercise allowance of a two-decker | 26 // 3 computed in the module | — | `exercise_allowance(upper_deck_guns, decks=1)` | The function in stage 0, so the 64 and the 74 share it | Indf §5.4 |
| The caches | 32 | — | 16 | 32: thirteen files after the package, room to grow | none |
| `SHIP_MODULES` | empty at stage 0, grown by each builder | — | — | All four named in stage 0, each a stub, so no ship builder edits `gen_ships.py` | Indf §1.2, §12.1 |
| A new ship's index rows | stage 0 | — | stage 0 (with "ship of the line" moving three assertions) | Keyed rows in stage 0; the `DESCRIPTIONS` row and its words with her file; the 74's "ship of the line" words with hers (they move three assertions) | Indf §8, §12.1 |
| A description's fit and roles | — | — | keys on the index row | In the file's own `ship.descriptions`, written by the generator | none |
| The roll the lee port reads | `ship.extra["motion"]` | — | `Firer.roll_deg` from `world.motion` | `Firer.roll_deg`. Both are the ship's own `Motion` (`core/world.py:655` sets one from the other); the firer is already built per ship at `combat/action.py:212-223` | Indf §10 |
| The four `curve_class` lookups in `world/ships.py:391`, `api/queries.py:334`, `api/readings.py:873`, `tools/gen_ships.py:869` | — | stage 0 (the generator's) and B3.1 (the other three) | — | All four in stage 0: `curve_class` is `cls` until a key widens it, so they are inert, and their files have other owners | Ext §8, §9.1 |
| Ext's interfaces | — | stage 0 | — | Stage 0E, after the lead's approval | Ext §8 |
| The mizen course's lateral offset at stage B | from the yard's after part, as a gaff's from its gaff (§12.2 item 3) | 0.8√A, 3-8% short of Steel's foot, kept (§3.2) | — | Ext's: no physics change, and 0.8√A (8.16 m) is nearer Steel's foot (8.86 m) than the stand-in's 11.1-m head. The stand-in overstates the offset, and the move at stage B is shown old beside new | Indf §12.2 |
| The mizen yard's lines | lifts, truss and brails as lines | jeers, lifts, vangs, bowlines as guys, one sheet, one tack; no brace, no brails (§3.4) | — | Ext's: the schema has no `brail` or `truss` line (`schema.py:119-141`), and `take_in_lateen` brails without one | Indf §4.4 |
| Steel's occasional driver on the 64's mizen yard | added at stage B | no engine path hangs a sail from another sail's yard (§14 item 10) | — | Left out, noted in her file; the lead may ask for the path. *Reopened by the owner (§19.1 item 13):* Ext §17 proposes Steel's driver boomsail behind its own flip; the owner chose it, and the lead approved it (the lead's notes of 2026-10-29, at ea5ad59 on the lead's branch, brought in at the next merge) | Indf §4.4, §12.2 |
| Where a ship's tests and truths go | `tests/test_ship_particulars.py`, `tests/test_ships.py`, `tests/test_known_truths.py` | B3's own test files | `tests/test_ship_particulars.py` | Each builder's own new files; truths moved into `tests/test_known_truths.py` in Phase 5 | Indf §6.3, §13 |
| The truths | five | three for the settee, one offered for the 64 | four shared (7-185 to 7-188) | §15 | Indf §14, Ext §10.3 |

## 2. The build order

### 2.1 The lead's branch

- **Done.** The package's branch merged the lead's head 3421829 at 6b94731, carrying 73, 86 and
  84's steps 1 and 2.
- **Before stage 0** the stage-0 agent checks that the head the go-ahead names, 8db8b9a, is an
  ancestor of the package's branch (`git merge-base --is-ancestor`). If it is not, the fresh
  merge below is taken first.
- **Before each later stage** (stage 0E; the driver's stage 0; 0H; each of 0b, 0c, 0d; the fork of each builder's worktree;
  each B3 step; each B8 step) the integrator runs the fetch and merge the brief gives
  (`docs/dev/M7-WorkPackages.md`, Package 75: `git fetch origin`, then a merge of the lead's
  branch from the origin into the package's branch). It is a merge into the package's own
  branch, never a rebase. Then it runs the byte test and the stage-0 guards (§14.2), and the
  fast tier when the merge brought code. 84's later steps reshape the World under the package;
  the merge shows a conflict early, and every builder's code reads only the names the Hull
  keeps (§4.4).

### 2.2 The tracks

| Step | Builder | What | After | Before | Moves pins |
|---|---|---|---|---|---|
| S0 | stage-0 agent | §3.1 | the ancestor check | everything | none (proven) |
| **B1** | the *Indefatigable* | stage A: the razee final but for her shape keys (stage B), the 64 with a stand-in mizen course and no sprit yards (Indf §0, §13 steps 1-6) | S0 | 0H, B5.1 (§2.6) | none |
| SW-1 | B8 | Table No. 29's charges (§10) | S0 | B7's magazine (the long 32) | §16 |
| 0E | stage-0 agent | Ext's interfaces (§3.2) | the lead's approval of Ext | B3 | none (proven) |
| the driver's stage 0 | stage-0 agent | the schema's `boom` for a lateen cut at the mast, its refusal, `frigate_with_driver()` (Ext §17.8) | 0E; the lead's approval of Ext §17 (given); the lead's approval of §2.6 | B3.5 | none (proven) |
| 0H | stage-0 agent | the hull's shape: the eight keys, `freesail/ship/form.py`, the served stations (§3.5) | B1's stage A; the lead's approval of the hull's design (§19.2 item 13) | SW-2b.1, B5.6, every ship's shape keys | none (proven) |
| SW-2b.1 | B8 | `g.hull_form`, `g.midship_section`, `g.from_steel_table`, the dump's shape work; no file written (§5.3) | 0H, merged at the same boundary | B1's stage-B shape keys; B2's, B4's and B7's | none (the byte test) |
| B5.1 | B5 | the profile drawn (§6): the strips, the head rule, the masts' feet, the bowsprit's heel, the lifts on every yard; first on the *Indefatigable*'s two files; the owner's first sheet, with D18 (a) and (c) | B1's stage A on the package's branch; the lead's approval of §2.6 | B1's stage B (D18 as chosen); B5.6 | pictures measured |
| B3.1, B3.2, B3.3 | B3 | the lateen, the bowsprit yards, the settee (Ext §9.1), each merged before the next | 0E | B1's stage B (3.1, 3.2); the bilander's handling truths (3.3) | none expected |
| B3.5 | B3 | the driver (Ext §17.4) | B3.1; the driver's stage 0 | B1's `DRIVER`; the 74's driver | none expected |
| B5.2-B5.5 | B5 | each of B3's drawings (Ext §6) after its step; B5.5 the driver's (Ext §17.6) after B3.5 | each B3 step | B1's stage B (B5.2, B5.3, B5.5) | none |
| B1 stage B | B1 | `MIZEN_COURSE = "gated"`, `BOWSPRIT_YARDS = True`, `DRIVER = True`, her shape keys (Indf §3.5 item 8), both files regenerated (Indf §13 step 7) | B3.1, B3.2, B3.5 and their drawings; 0H; SW-2b.1; in her own window (§2.6) | B5.6's pilot; the owner's first test | the 64's own figures, old beside new |
| B5.6 | B5 | the form drawn (§6): the served stations, the sterns, heads, galleries and lights as plain shapes, the channel wales, the drawn depth, the hull below the water as the owner chooses; the owner's sheets | 0H; B1's shape keys (the pilot); SW-2b.2 for the eight | the owner's first test; the owner's check of the hulls | pictures measured |
| SW-4 | B8 | the sub-types, the roles, the small ships' fits and bills, the privateer's arc (§8, §9) | S0; its `world/ships.py` rows at the boundary after B1's merge, when her window closes | B2, B6 | §16 |
| SW-2 = L1, SW-2b.2 | B8 | one step: the eight files' profiles and sourced sills (§5.3, §5.4), their shape and marks (§5.7); the pair check; the triple gaps reported; B5 then measures the pictures, old beside new | the owner's test of the pilot (§2.6); SW-2b.1 | SW-5; B5's drawing of the eight | bytes only |
| **B2** | the *Neufchatel* | her design, stage 0b, her file; reported done on a testing report of her own (the owner's direction of 2026-10-29), and the lead merges her | B1 whole and merged on her testing report (§2.6); B3.4 (her §12.2, §12.2a); SW-4's rows, or if they are not in when she is otherwise done, hers go first in her window and SW-4's follow (the lead, her §17 item 3) | B4 | none existing |
| SW-5 L2, L3 | B8 | the lee port on heel, then with the roll (§7) | SW-2 | B7's port truth | combat pins, bisected |
| **B4** | the bilander | her design, stage 0d, her file | B2, B3.3 (for her handling truths) | B7 | none existing |
| **B7** | the *Bellerophon* | her design, stage 0c, her file | B4, SW-1, SW-5 (for her port truth) | — | three assertions (§16) |
| B6 | scenarios | one per ship (§12) | each ship's file, SW-4; the owner's test (§2.6) | Phase 5 | none existing |
| Phase 5 | integrator | truths moved in, notes, spec §27 as built, the primer's chapter, the whole-change review | every merge | the lead | — |

### 2.3 Why this order

- **The *Indefatigable* first**, the lead's word. Her razee is the package's main goal (plan §0)
  and needs nothing gated.
- **The *Neufchatel* second.** She waits on nothing gated if her design takes D10(c) or the lead
  puts D10(a)'s key with B3 (§13.1). She needs SW-4's pivot rule if she carries a pivot.
- **The bilander third**, as the owner asked (the lead's ruling at the gate on §19.2 item 8,
  in `docs/dev/M7-WorkPackages.md`). Her handling truths wait for B3.3, the last engine step,
  and she uses B1's `spritsail_yards.py`.
- **The *Bellerophon* last.** Her long 32s need Table No. 29 (SW-1: 10 lb 10 oz, not the share's
  10 lb 11 oz), her port truth needs the lee port wired (SW-5), and her mizen course and
  spritsail yards come from B1's stage-B helpers when B3.1 and B3.2 are in. Under §2.6 her
  window opens after B1's stage B.

**One ship at a time** holds for the ship builders: each ship's window opens with the fresh
merge and her stage 0, and closes with her merge. B1's window stays open through her stage B
and the hull's pilot, and closes with the owner's first test (§2.6).
B8, B5 and B3 run beside the ship of the window, on files disjoint from hers (§4).

### 2.4 What waits on the gate, and what does not

| Piece | Waits on the lead's approval of Ext? |
|---|---|
| The razee, final | no |
| The 64 at stage A: hull, profile, rig, guns, people, the stand-in mizen course, no sprit yards | no |
| The 64 at stage B: the mizen course on its lateen yard, the spritsail and sprit-topsail yards, truth 7-189 | yes (B3.1, B3.2) |
| The *Neufchatel* | no (D10(a)'s key, if built, is the lead's call: §13.1) |
| The 74's file at stage A | no |
| The 74's mizen course and spritsail yards | yes (B3.1, B3.2) |
| The driver of the 64 and the 74 (Ext §17, the addendum) | yes: approved (the lead's notes of 2026-10-29, at ea5ad59 on the lead's branch, brought in at the next merge); then its stage-0 commit, B3.5 and B5.5's drawing. The 64 takes it by its own flip (`DRIVER`) at her stage B, which waits for B3.5 and the drawing so that the owner's first test has it (§2.6) |
| The bilander's file | generates after stage 0E; her handling truths wait for B3.3 |
| The hull's shape (§5.0: stage 0H, SW-2b, B5.6, the ships' shape keys) | not Ext's gate: the lead's approval of the hull's design (§19.2 item 13) |
| Stage 0E, B3, B5.2-B5.5 | yes |
| The shared work (B8), B5.1, B6 | no |

If the gate slips past the package's merge, the 64 and the 74 ship on their stand-ins with no
spritsail yards. **Plainly:** that departs from D8(b) and D9(c). Their files, the tuning notes
and spec §27 as built say so, and their rig clauses are re-measured, old beside new, when stage
B lands (Indf §0).

### 2.5 Suites

The brief's rule: each builder runs the fast tier once on its final tree and the slow tier of
the files it touched; after a mend, only the mended test's file, and the pace tests when the
mend touches a per-tick path. The whole suite is the lead's, on the build machine. **One suite
at a time on the owner's machine** (plan §4): builders running beside each other queue their
suites. The pace tests are run on the owner's machine only to record a figure; the floor is the
build machine's.

### 2.6 The whole *Indefatigable* first, and the hull's pilot (the owner, 2026-10-28)

The owner's direction, after the hull's plan (§5.0): "I would like to see the ship as made by
your workflow, plus with the hull principles first embodied, before we jump into converting
every ship and the other new ships." And then: "present the hull principles to the lead, and
anything else that you need to now, and wait for their approval. If they approve, you can
continue with B1 until it's fully implemented and ready for a test, as 84 is still working,
and there's no rush to test it before it's ready. Once the lead has approved, you can fold in
the hull principles to the Indefatigable implementation so that my first test is of the full
version as intended."

So B1's window stays open past stage A until the *Indefatigable* is whole, and the hull's form
is built and drawn first on her two files. Nothing past stage A starts before the lead approves
the hull's design and this order. In order, each step at its own boundary and checked as
before:
1. **B1 stage A** (Indf §13 steps 1-6), committed on the package's branch; then the fresh merge
   of the lead's branch, with 84's merged steps (§2.1). **Plainly:** stage A was under way when
   the owner gave this direction. It is finished, reviewed and committed, and goes no further
   until the lead approves.
2. **The lead's approval** (given 2026-10-29, the lead's notes) of the hull's principles (§5.0), its plan hull by hull (§5.7), its
   design (§3.5, §5.1-§5.3, §6) and this order (§19.2 items 13-21). Ext was approved on
   2026-10-28 and its addendum on 2026-10-29 (the lead's notes at ea5ad59, on the lead's branch,
   brought in at the next merge), and stage 0E is in.
3. **Stage 0H** (§3.5: the shape keys in the ship-file format, and the module that turns them
   into the drawn hull) and **the driver's stage 0** (Ext §17.8: the driver's boom in the
   file format); then B8's **SW-2b.1** (§5.3: the generator's helpers for writing the shape;
   no ship file changes).
4. **B3.1** (the lateen), **B3.2** (the bowsprit yards), then **B3.5** (the driver), each merged
   before the next. B3.3 (the settee) and B3.4 (D10(a)'s key) follow, before the ships that
   need them.
5. **B5.1** (§6), drawn first on the 64 and the razee. The eight keep today's hull, since they
   have no profile yet; only the lifts on every yard change their pictures. The owner's first
   sheet: her two files old beside new, under D18 (a) and (c) (§19.1 item 1). Then **B5.2**,
   **B5.3** and **B5.5** (the driver's drawing, Ext §17.6), each after its B3 step.
6. **B1 stage B** (Indf §13 step 7): `MIZEN_COURSE = "gated"`, `BOWSPRIT_YARDS = True`,
   `DRIVER = True`, her shape keys (Indf §3.5 item 8) through SW-2b.1's helper, and D18 as the
   owner chose it on the first sheet.
7. **B5.6** (§6), built for every file and drawn first on her two: her sections, stern,
   galleries, head and wales. The owner's sheets of her two files, old beside new, in five
   views, with the three ways of drawing the hull below the water and the page's panel at
   800 × 600 (§19.1 items 16 and 19, open until then). The owner's choices are applied before
   the test.
8. **The owner's testing report** of the whole *Indefatigable* (her figures beside the frigate-36's,
   her handling, her truths, and pictures of both files old beside new in the five views), in
   place of the owner's own test before the work goes on (the owner, 2026-10-29: "I am
   comfortable for you to continue with the implementation without my full testing, just
   sending a "testing report" for me with the basics and images showing the important views").

**After her (the owner's direction of 2026-10-29, replacing the hold for the owner's test):**
SW-2 and SW-2b.2, taken together as one step (the eight existing ships' hulls: §5.6), and B2,
B4, B7 and B6 in their order, each ship reported done with a testing report of her own. SW-1 and SW-4 change no hull; they run beside the pilot
or wait, at the lead's word (§19.2 item 20). The session reports B1 done when she is whole
(step 7), and the lead merges her as each ship is merged; her window closes with that merge.
**Plainly:** her window is longer than the lead's order of the ships foresaw; the next ship's
window opens at her merge.

**The order as the lead confirmed it (the lead's notes, 2026-10-29, item 3), recorded at the
*Neufchatel*'s window's opening:** B1 merged on her testing report; SW-2 with SW-2b.2 as one step
after her merge; SW-5 L2 and L3 behind them; then B2, B4 and B7 in that order, each on a testing
report of her own and merged as each ship is. The owner, 2026-10-30: "once we're through the boom
workflow, I'd like to look to parallelizing the hull work for bringing the existing ships up to
date, then moving on to Neufchatel, the bilander, and the 74." The first three are done (B1, d9477c6
for the hulls, 65c56b8 for L2). The engine's last steps sit inside the rest: B3.4 before her first
commit, so that her file takes it from that commit (the lead: right after B3.5 and before B3.3);
B3.3 before the bilander's file reaches the branch; SW-1 before the 74. Bring the lead's head in at
each boundary.

**Why.** The form and its drawing are proved on the two hulls with the best sources (her own
draughts, measured) before thirteen files depend on them, and a change the owner asks for on
the pilot moves two files, not thirteen.

## 3. Stage 0

### 3.1 Stage 0 now (one commit, behaviour-free)

Each item is inert: no file, scenario or path uses it until a builder does. The lines are at
6b94731.

**The generator (`tools/gen_ships.py`) and `tools/ships/`**

1. **The hook.** `import importlib` among the imports (:110-118). A module constant
   `SHIP_MODULES = ("indefatigable", "neufchatel", "bellerophon", "bilander")`. In the
   `__main__` block (:8479-8490), after `smack(out)`:
   `sys.modules.setdefault("gen_ships", sys.modules[__name__])`, then
   `importlib.import_module(f"ships.{name}").build(out)` for each name. A ship module begins
   `import gen_ships as g` and is imported only there, after the alias. Measured (Indf §1.2):
   with the alias the module's `gen_ships` is the running script and its spars are rated;
   mixing a `Builder` of one copy with a `DesignLoad` of another fails at `dump` with yaml's
   `RepresenterError`.
2. **The packages.** `tools/ships/__init__.py` (a docstring: what the package is, how it is
   imported). Stubs `tools/ships/indefatigable.py`, `neufchatel.py`, `bellerophon.py`,
   `bilander.py`, each `def build(out_dir: str) -> None` that writes nothing, its docstring
   naming its design. The file names they will write are proposed in §3.3.
3. **`tools/ships/period.py`**, constants with their sources, importing nothing (Indf §12.1
   item 4): Adye 1804's long guns by pounder and length and carronades by pounder;
   `FALCONER_CREW` {42: 15, 32: 13, 24: 11, 18: 9, 12: 7, 9: 6, 6: 5, 4: 4, 3: 3} and
   `DOUGLAS_CARRONADE_CREW` 4; the 74's patterns (Bel §13.1 answer 12: the long 32 of 9 ft 6 in
   and 55 cwt, the long 18 of 9 ft 0 in and 40 cwt, the 9 of 7 ft 6 in and 24½ cwt); Steel's
   ground tackle for the 64 (Indf §7); `REGULATIONS_COLUMNS` (491, 343, 294);
   `TWO_DECKS_EXERCISE_NOTE` (the Regulations, the Gunner, Art. XXI, a third in ships of two or
   three decks). After stage 0 the ship builder of the window may append to it.
4. **`PEAK_COEFF["lateen"] = 1.25`** (:135): the hypotenuse of the lateen row's 1.15 and 0.48 at
   its 35° peak is 1.246, by the rule the comment at :133-134 states (Ext §3.1). Without it the
   rating pass raises a `KeyError` on any lateen sail (:434-441).
5. **The rating pass's entry** (:869) reads `sail.curve_class` for `sail.cls`.
6. **`exercise_allowance(upper_deck_guns, decks=1)`** (:3656-3662): a third for two or three
   decks, a fourth for one, as its own docstring cites. Every existing caller passes one deck.
7. **The gun helpers** gain `deck=None` and `round_to=0.1`: `broadside_pair` (:3709-3727),
   `chasers` (:3730-3746), `pivot_gun` (:3749-3765), `swivels` (:3768-3790). `deck` is written
   last in the gun's mapping and omitted when None; `round_to` rounds `x_m` and `height_m`
   (today's 0.1 by default, :3722-3723), as `round(v, 1)` or `round(v, 2)`, never
   `round(v / step) * step`, whose floats would move the eight files' bytes.
8. **`hull_profile(rail, breadth, **parts)`**, a new helper beside `Builder`: the profile
   mapping in §5.1's key order, metres rounded to the centimetre, raising `ValueError` with a
   sentence on anything §5.2 would refuse, so that a module fails at generation, not at load.
9. **`dump`** (:933-1078): a pass that sets each list of number lists inside `  profile:` on one
   flow line, as the `corners_m` pass does (:938-950), and notes from `hull_notes` keyed
   `"profile.<key>"` and `"profile.<key>.<deck>"`. `dump` notes only two-space hull keys today
   (:1072-1074), so the new branch fires only on those dotted keys.

**The ship (`freesail/ship/`)**

10. **The profile in the schema** (`schema.py`): `DECK_WORDS = ("lower", "middle", "upper",
    "quarterdeck", "forecastle", "roundhouse")`; `PROFILE_KEYS`; a frozen dataclass
    `HullProfile` of tuples; `HullSpec.profile: HullProfile | None = None` (:345-356, after
    `rudder`); `_parse_profile`, called from `_parse_hull` (:1245-1267), **strict**: an unknown
    key inside `profile` is refused, as a gun's is (today an unknown hull key vanishes:
    map-generator §0 item 4). The refusals are §5.2's.
11. **The gun's deck.** `GUN_KEYS` gains `"deck"` (:202-214); `GunSpec.deck: str | None = None`
    (:538-560), parsed beside the arc (:1017-1029); in `validate` (:1648-1670) a gun's deck is a
    `DECK_WORDS` word, and where the hull's profile has `ports_m`, a gun placed broadside, bow or
    stern that names a deck names one of its keys. `parts.py`: `Gun.deck: str | None = None`
    (:462-494), copied in `from_spec` (:496-511).
12. **Unarmed.** `UNARMED = "unarmed"`, allowed as `armament.default` (:825-); `ArmamentSpec.fit`
    (:590-596) returns `FitSpec | None`: None for "unarmed", named or by default. Its callers:
    `ship/graph.py:40` builds no guns from None already; `combat/far.py:103` skips None already;
    `combat/action.py:466` is taught to. The checker reads every `.fit(` caller.
13. **The pivot's own arc.** A pivot gun without `arc_deg` is refused (checked after the side,
    so that `tests/test_pivot_gun.py:160-175` still meets "no side"). `ARC_PIVOT_FROM_DEG` and
    `ARC_PIVOT_TO_DEG` (`combat/guns.py:140-141`) remain only for a gun pickled before 86
    (`pivot_arc`, :146-152). The brief item 5: "86's global constant retired". The one pivot on
    file carries its arc.
14. **`Sail.curve_class`** (`parts.py`, `Sail` :257-): a property returning `self.cls`. Stage 0E
    widens it (§3.2). The lookups that read it in stage 0 are items 5, 20, 21 and 22.
15. **The charges hook.** `freesail/ship/charges.py` (new): `CHARGE_TABLE_LB: dict[tuple[str,
    float], float] = {}`, its docstring naming Table No. 29 and SW-1. `charge_lb`
    (`parts.py:596-599`) returns the table's figure where it has one, else today's share, and
    the comment at `parts.py:575-582` says so, pointing to `charges.py` (B8 does not own
    `parts.py`). Empty, it changes nothing.
16. **`freesail/ship/profile.py`** (new, pure): `interp(points, x)` (linear, held at the ends),
    `rail_at`, `deck_at` (the uppermost deck at x), `ports_of(profile, deck)`,
    `sill_at(profile, deck, x)` and `half_breadth_at_sill(profile, deck, x)` (interpolated
    between the deck's port triples). The generator's helpers, the lee port and the tests read
    the profile only through these.

**The gun deck (`freesail/combat/`, `freesail/api/`)**

17. **`freesail/combat/ports.py`** (new): `PORT_PLACES = ("broadside", "bow", "stern")`,
    `PORT_REOPEN_M = 0.15`, and `update(battery, firer) -> tuple[frozenset[str], frozenset[str]]`
    returning two empty sets (shut, opened).
18. **`combat/guns.py`**: `Battery._shut: frozenset[str] = frozenset()` as a class attribute
    (`Battery`, :269-); `ports.update` called at the head of `Battery.tick` (:446-); `wants_work`
    (:331-340), `_fire`'s single guns (:788-793) and its ready list (:803-810) leave out a gun in
    `_shut`. The set is empty.
19. **The events** (`api/practice_readings.py:309-325`): `ev("the lee ports shut",
    "guns.ports_shut")` and `ev("the lee ports opened", "guns.ports_opened")`. Never emitted
    yet.
20. **`api/queries.py`**: `ship_graph` (:380-406) adds `hull["profile"]` as plain lists when the
    spec has one; `_sail_entry` (:333-336) reads `SAIL_CLASSES.get(s.curve_class)`.
21. **`api/readings.py:873`** reads `sails_mod.SAIL_CLASSES.get(sail.curve_class)`.

**The world (`freesail/world/`)**

22. **`world/ships.py`**: the caches at :266, :297 and :423 from `maxsize=8` to 32; `_trim_for`
    (:391) reads `wanted_sheet_angle(sail.curve_class, awa)`; `file_descriptions` (:266-279) and
    `description` (:286-295) carry a file's own `fit` and `roles` for a description (`roles`
    kept a list, where :278 makes every value a string today);
    `Vessel.role: str = ""`; `vessel_from_spec` (:1126-1190) reads a far ship's `role:` (one of
    her description's `roles` and of `ROLES`, else refused in words) and takes her description's
    `fit` when the scenario names none and it is not her file's default (:1184; §8.1). No file gives a description a fit or roles, and
    no scenario names a role.
23. **The roles.** `brains.role_of_vessel` (`world/brains.py:152-178`) returns the vessel's own
    `role` first, and gives `"sixty-four"`, `"razee"` and `"seventy-four"` the King's ship's
    doctrine as `"frigate"` has it (:170-171). `captains.role_for` (:914-926) takes the vessel's
    role first where a crewed World is made from her.
24. **The size registries** (`world/captains.py:286-305`). `SIZE_RANK` gains `"razee": 3`,
    `"sixty-four": 4`, `"seventy-four": 4`, `"hermaphrodite brig": 2` and `"bilander": 1`.
    `_SIZE_WORDS` gains, first and in this order, `("razee", 3)`, `("sixty-four", 4)`,
    `("seventy-four", 4)`, `("ship of the line", 4)`, `("two-decker", 4)`, `("bilander", 1)`.
    "Razee" must come first: the razee's words hold "frigate" and "sixty-four", and
    `size_rank_of` matches the whole words in order (Indf §8). Inert: no text the game gives a
    sail holds these words (grep over `freesail/`, `data/`, `tests/`: "ship of the line" only in
    `MAN_OF_WAR_WORDS`, three test lines that go through `description_key`, and pilotage
    sources).
25. **The man-of-war sets.** `_MAN_OF_WAR_DESCRIPTIONS` (`world/regimes.py:158`;
    `world/squadrons.py:1520`) and the tuple at `squadrons.py:467` gain `"sixty-four"`, `"razee"`
    and `"seventy-four"`.

**The tests**

26. **The byte test made two-way** (`tests/test_ship_particulars.py:555-581`, its list at
    :563-572): every file the generator writes equals its committed file, and every
    `data/ships/*.yaml` is one the generator writes. The same eight are compared; no builder
    edits a list again. `test_period_names_resolve` (:475-552) keeps its list, since each
    file's phrases are written by hand: each ship's builder runs the same check on that ship's
    phrases in its own test file.
27. **`tests/test_rig_classing.py`** (new): Ext §10.1's golden classing table of the eight files,
    measured at this head (masts with yards, head and after yards, the mast backed,
    square-rigged, the stagger, the driver, the boom sails, the lugger's dipping lugs).
28. **`tests/test_profile.py`** (new): `profile.py` on a hand-built profile; §5.2's refusals; the
    gun deck rule; `unarmed`; the pivot without an arc refused and "no side" still first; the hook
    writing the same eight files with the four stubs in place.

### 3.2 Stage 0E (after the lead approves Ext, before B3 starts)

Ext §8, items 1-8, as written there, with the golden table already in place (item 27 above):
- **Schema** (`schema.py`): `SailSpec.settee`, `SailSpec.cut_at_mast`, with their refusals
  (Ext §3.1, §5.2), parsed in `_parse_sail` (:1364-1424); `SparSpec.heave_to_aback`, parsed in
  `_parse_spar` (:1270-1301), refused off a lower mast and on a second mast.
- **Runtime** (`parts.py`): `Sail.settee`, `Sail.cut_at_mast`, `Sail.yard_lowered`,
  `Spar.heave_to_aback`, plain class defaults; `Sail.curve_class` widened to `"gaff"` for a sail
  cut at the mast.
- **`Ship.under_bowsprit(part)`** (`ship/graph.py`, beside `mast_of` :174-182), defined, not
  called.
- **Runner** (`evolutions/runner.py`): `class: settee` in `_check_applies` (:566-); a
  `wanted_sheet(sail)` function in `_env`'s expressions (:605-686).
- **Served** (`api/queries.py`): `settee` and `cut_at_mast` in `_sail_entry`, `yard_lowered` in
  the snapshot's sail (:179-), each only when true.
- **Fixtures** `tests/rig_fixtures.py`: `frigate_with_mizen_yard()`, `brig_with_settee()`.
- **Guards** in `tests/test_rig_classing.py`: no file carries `settee`, `cut_at_mast`,
  `heave_to_aback`, a `lateen_yard` or a yard rooted at a bowsprit; the three keys' refusals; each
  fixture loads.

Stage 0E touches `schema.py`, `parts.py`, `graph.py`, `runner.py` and `queries.py`, none of which
has an open owner before B3 starts (§4.2).

### 3.3 Stages 0b, 0c, 0d (the ships designed later)

At the opening of each later ship's window, after the fresh merge, the stage-0 agent lays what
her design names as inert keys and hooks, checked as §3.4. What stage 0 already holds for each:

| Ship | Module (stub in stage 0) | File proposed | Description key (rank, in stage 0) | Vessel type (`ship.rig`; the far rig word) | What her stage 0 may add |
|---|---|---|---|---|---|
| *Prince de Neufchatel* | `tools/ships/neufchatel.py` | `data/ships/hermaphrodite-brig.yaml` | `hermaphrodite brig` (2; "brig" inside it: D15(a)) | "hermaphrodite brig"; "a brig" (D15(a)) | D10(a)'s spar key (schema and `Spar`, inert), if the lead agrees (§13.1); the `nations:` block (§12.1), if ruled in |
| *Bellerophon* | `tools/ships/bellerophon.py` | `data/ships/seventy-four.yaml` | `seventy-four` (4) | "ship"; "a ship" | the bill-by-deck keys (Bel §13.1 answer 9) and any `DECK_WORDS` word; the flag's place (answer 10) |
| The bilander | `tools/ships/bilander.py` | `data/ships/bilander.yaml` | `bilander` (1; D16(a)) | "bilander"; her design's | anything beyond stage 0E her design names |

A later design may rename a file or a key. Her stage 0 then renames the rows in the same
commit. The module keeps the name stage 0 gave it in `SHIP_MODULES`, since
`tools/gen_ships.py` is B8's after stage 0 (§4.1).

### 3.4 The checks (each stage-0 commit)

By an agent that did not write it:
- the eight files byte-identical (`tests/test_ship_particulars.py:555-581`, two-way);
- the golden classing table (and in 0E the key probe, the refusals, the fixtures);
- the fast tier green; `tests/test_pivot_gun.py`, `tests/test_magazine.py`,
  `tests/test_ships.py`, `tests/test_captains.py`, `tests/test_brains.py` and
  `tests/test_view_geometry.py` (Node) green;
- every caller of `.fit(` read against item 12;
- a diff read for any reach beyond its list: no behaviour, no pin, no `world.ship` or
  `CrewedWorld` read that the Hull does not keep, no model or vendor name.

### 3.5 Stage 0H: the hull's shape (after B1's stage A and the lead's approval, before her stage B: §2.6)

One behaviour-free commit by the stage-0 agent, checked as §3.4. It waits on the lead's approval of the hull's design (§19.2 item 13), and is taken at the first boundary after it (§2.6). Lines below are at 0dbde00.
1. **`schema.py`:**
   - `head_m`, `breadth_line_m`, `sections_m`, `channel_wales_m`, `floor_m`, `rabbet_m`, `form` and `marks` appended to `PROFILE_KEYS`;
   - `_PROFILE_LINES` rows for the six point keys, and `_NUMBER_WORDS` taking four (a gallery tier, a band of lights);
   - a frozen `HullForm` (`fullness`, `stern`, `head`);
   - `HullProfile`'s eight fields, plain class defaults;
   - a `HullProfile.__getstate__` that leaves them out while empty (it has none at 0dbde00; `HullSpec`'s is at :431-437 there);
   - §5.2's new refusals.
2. **`freesail/ship/form.py`** (new, pure): `stations(spec)`, `half_breadth_at(spec, x, z)`, `outline(spec, view)`, `drawn_displacement_kg(spec)` and `check(spec)`, by §5.3's rule, its constants named at its head.
3. **`api/queries.py`** (no owner after 0E): `_profile_entry`'s branches for `form` and `marks`; `ship_graph` serves `hull["stations"]` where the file has a profile.
4. **`tests/test_hull_form.py`** (§14.1).

**Inert.**
- No file carries a new key (the two-way byte test).
- The served graph gains `hull.stations`, which B5.1 does not read, so no picture moves.
- Nothing under `physics/`, `combat/`, `crew/` or `world/` reads a shape key (the guard).

**Then,** at the same boundary, B8 merges SW-2b.1 (§5.3). **After 0H,** `form.py` and `profile.py` pass to B8 (§4.1).

## 4. File ownership and contracts

### 4.1 The owners

| Owner | Owns (edits only these) |
|---|---|
| **Stage-0 agent** | every file of §3.1, §3.2, §3.3 and §3.5, at its commit; `freesail/ship/schema.py` for the whole package (a later need goes back to a stage-0 commit) |
| **B1, the *Indefatigable*** | `tools/ships/indefatigable.py`; `tools/ships/mizen_yard.py` and `tools/ships/spritsail_yards.py` (at stage B; Ext §9.3); `data/ships/sixty-four.yaml` and `razee-44.yaml` (generated); `data/people/sixty-four.yaml` and `razee-44.yaml`; `tests/test_indefatigable.py` (new); in her window, `freesail/world/ships.py`'s rows `sixty-four` and `razee` with their words (Indf §8) and appends to `tools/ships/period.py` |
| **B2, the *Neufchatel*** | `tools/ships/neufchatel.py`; her file and her people file; `tests/test_neufchatel.py`; in her window, her `world/ships.py` rows and `period.py` appends |
| **B7, the *Bellerophon*** | `tools/ships/bellerophon.py`; `data/ships/seventy-four.yaml`; her people file; `tests/test_bellerophon.py`; `tools/pace.py` (her mode); in her window, her `world/ships.py` rows with the words "a ship of the line", and the three assertions they move (`tests/test_ships.py:99`, `:188`; `tests/test_world_orders.py:98`); `period.py` appends; the files her bill by deck needs (`crew/quarters.py` and the orders her design names), taken after B3's merge where they are B3's; `world/captains.py` if her design takes a rank-4 rule for the frigates (Bel §7) |
| **B4, the bilander** | `tools/ships/bilander.py`, `tools/ships/settee.py`; `data/ships/bilander.yaml`; her people file; `tests/test_bilander.py`; in her window, her `world/ships.py` rows |
| **B3, the engine** | `freesail/ship/parts.py` and `ship/graph.py` (after 0E); `physics/sails.py`; `evolutions/scripts.py`, `trim.py`, `runner.py`; `orders/verbs.py`, `storm.py`, `orders/__init__.py`, `navigation.py`; `combat/hits.py`; `data/evolutions/` (the ten new files); `data/vocabulary.yaml`; `tests/test_lateen.py`, `test_bowsprit_yards.py`, `test_settee.py`; `tests/test_driver.py` (step B3.5, the driver, if Ext §17 is taken); `data/sail_classes.yaml` and `tests/test_sails.py:65-74` only under D44(c), the lead's (Ext §5.10) |
| **B5, the viewer** | `client/projection.js`, `client/shipview.js`, `client/style.css`; `tests/test_view_geometry.py`; `tests/test_pictures.py` only for a threshold that moves; the screenshots |
| **B6, the scenarios** | `data/scenarios/` (the four new files); `tests/test_scenarios_75.py` (new); `world/scenarios.py` only if the lead rules in D48's third way (Indf §11.1) |
| **B8, the gun deck and the sub-types** | `tools/gen_ships.py` after stage 0; the eight existing files (generated); `freesail/ship/charges.py`; `freesail/combat/ports.py`; `freesail/combat/guns.py` after stage 0 (§7.2: the gun run in, the named gun dropped with a line); `api/action_readings.py` (the guns' reading's "ports shut", :548-); `world/captains.py` (`ROLES` only) and `world/service.py` (`ROLE_SERVICE`, :54-) until SW-4 merges; `data/captains/indiaman.yaml`, `revenue.yaml` (new); `world/ships.py` at the boundary after B1 only (§4.2); `tests/test_magazine.py` (:59, :61); `tests/test_pivot_gun.py` (only if the arc moves); `tests/test_ships.py:103` (only if §8.4 is ruled in); `tests/test_profiles.py`, `test_lee_ports.py`, `test_subtypes.py` (new); `freesail/ship/profile.py`, `freesail/ship/form.py` and `tests/test_hull_form.py` after stage 0H (§3.5) |
| **The integrator** | the merges into the package's branch; the fresh fetch and merge; the regenerated files of §4.4's last row; Phase 5: `tests/test_known_truths.py` (the truths moved in by number), `tests/conftest.py` (`SLOW_TESTS`), `docs/dev/TuningNotes.md`, `docs/TechnicalSpec-M7.md` §27 as built, the primer's ships chapter, `docs/agents/Harness.md` (the two events) |

**Plainly:** the brief's heading names `world/ships.py`, `captains.py`'s `SIZE_RANK`,
`schema.py`, the generator, the files, the scenarios, the tests and the docs. The lead's
rulings bring in the rest: the viewer (`client/`), the lee ports (`combat/`, `api/`), the
engine extensions (`evolutions/`, `orders/`, `physics/sails.py`'s lookups), and the roles of
the brief's item 4 (`world/brains.py`, `regimes.py`, `squadrons.py`, `service.py`, and
`captains.py` beyond `SIZE_RANK`). Each is named in this table for the lead.

### 4.2 Files that pass, and when

A file passes only at a merge into the package's branch, never while two owners are open.
- `freesail/world/ships.py`: stage 0; then B1 in her window, which stays open through her stage B
  (§2.6); then **B8 at the boundary after B1's merge** (SW-4's sub-type rows, and §8.4's move if the lead rules it in); then B2, B7 and
  B4, each in her window.
- `freesail/world/captains.py`: stage 0; B8 (`ROLES`) until SW-4 merges; B7 in her window if her
  design takes the rank-4 rule.
- `tests/test_ships.py`: B8 at the boundary after B1 (only `:103`, only if §8.4 is ruled in);
  B7 in her window.
- `tools/ships/period.py`: stage 0; then the ship builder of each window, appending.
- `tools/ships/mizen_yard.py`, `spritsail_yards.py`: B1 at stage B; then B7 or B4 in her window
  if she needs an extension.
- `freesail/ship/parts.py`, `graph.py`, `evolutions/runner.py`, `api/queries.py`: stage 0, then
  stage 0E, then B3 (`queries.py` has no owner after 0E but stage 0H's commit).
- Anything B7's bill by deck needs from B3's files: after B3's merge.
- `freesail/world/scenarios.py`: B6, only if D48's third way is ruled in, merged before stage
  0b; then stage 0b, only if the `nations:` block is ruled in (§12.1).
- `freesail/ship/profile.py`: stage 0, then B8 from 0H's boundary. `freesail/ship/form.py` and
  `tests/test_hull_form.py`: 0H, then B8. `api/queries.py`: stage 0, 0E and 0H, with no owner
  between.

**Nobody touches** after stage 0: `core/world.py` (unless §12.1 is ruled in, at 0b),
`core/replay.py`, `crew/` (but B7's `quarters.py`), `world/hulls.py`, the books, the consent
files, `BUILD_NAME`, any existing file under `data/ships/` but through the generator.

### 4.3 What each builder runs at the end of a step

Every builder: `py tools/gen_ships.py <scratch>` from the tree root, `cmp` of every committed
file not meant to change against the scratch, and `load_ship` on its new files (Indf §13). The
fast tier once on its final tree, and the slow tier of the files it touched (§2.5).

### 4.4 Interface contracts

| Provider | Contract the others may assume |
|---|---|
| Stage 0 | `build(out_dir: str) -> None` called after `smack(out)` and the alias; `import gen_ships as g` gives the running script; `g.hull_profile`, `g.broadside_pair(..., deck=, round_to=)` and its kin, `g.exercise_allowance(n, decks=)`; `period.py`'s constants; §5.1's form; `profile.py`'s readings; `DECK_WORDS`; `"unarmed"`; the keyed registries of §3.1 items 23-25; `CHARGE_TABLE_LB`; `ports.update`; `Sail.curve_class` |
| Stage 0E | Ext §7's table: the keys, fields, predicate, runner hooks and served fields, each inert until B3 |
| Stage 0H → B5, B8, every ship builder | §5.1's shape keys and §5.2's refusals; `freesail/ship/form.py`'s `stations`, `half_breadth_at`, `outline`, `drawn_displacement_kg` and `check`; `hull.stations` served on `/api/ship` |
| B8 (SW-2b.1) → every ship builder | `g.hull_form`, `g.midship_section` and `g.from_steel_table` (§5.3) |
| Every ship builder → B5, B8 | a `profile` in §5.1's form in each file; every port gun's `(x_m, height_m)` equal to one triple of its deck's `ports_m` to the centimetre, its `deck` named; every height above the file's waterline; the mast ids `fore.`, `main.`, `mizzen.` (two z's: the mizzen top's men, `crew/hands.py:104-108`) |
| Every ship builder → B6 | her description key and file, her fits and default, her date range, her wardroom file |
| B1 → B7, B4 | `mizen_yard.py` and `spritsail_yards.py` as Ext §9.3 gives them: pure, importing nothing from `gen_ships`, each asserting its geometry at generation |
| B3 → B1, B7, B4, B5 | Ext's file contracts (§3.4, §4.1, §5.1) and the behaviour on the keys; no existing file's behaviour moved (the golden table) |
| B8 → all | SW-1: `charge_lb` gives Table No. 29's figure for every calibre of the game; SW-4: a description's `fit` and `roles` read from its file, `pivot_arc_from_rig(b, x_m, margin_deg=5.0)` for any pivot (§9.2), the roles `indiaman` and `revenue`; SW-5: `ports.update` by §7's rule, `Battery._shut` the shut port guns' ids |
| B5 → the owner | screenshots: every ship before and after the profile; the razee and the 64 under D18 (a) and (c) (`datum_z` changed in a scratch regeneration, never committed); each rig drawing in each state |
| Every builder → the integrator | its truths drafted and measured in its own test file under its reserved numbers (`test_truth_7_NNN_<the claim>`), using only the names the Hull keeps (`world.ship`, `world.motion`, `world.sea`, `world.clock`), never `isinstance(..., CrewedWorld)`; its tuning notes as text in its branch's report |
| The integrator → all | at each merge, the generator run and every file it writes compared; a file moved by another builder's merged change (a shared helper or note) committed regenerated in that merge, with the reason. Ship files are never edited by hand |

---

# Part B: the shared work

## 5. The hull profile, in every file (SW-2 for the eight; each ship's builder for hers)

The brief asks for "a dozen sourced points for the sheer, the stem, the stern, the wales and
the port sills, beside the guns' `x_m` and `height_m`", so that package 81 draws real ports
from data. The lead's ruling adds the drawing (§6) and the lee port (§7) reads the same points.

### 5.0 The aim and the principles (the owner's end goal, 2026-10-28)

**The aim, in the owner's words:** "I think my end goal and idea of 'drawn properly' at this point is fairly simple and achievable, currently, each hull is essentially the same as drawn and only differ in gross proportion. In real life, the profile and stern view, for example, of all the different ships we have are quite different, with different lines and proportions between things like the keel shape, deadrise, tumblehome, gunwales, different deck levels, stern shapes, bow shapes, and general lines. A 'properly drawn' hull, in my view, will move from the simple and shared hull shape to, where sourceable, proper lines, or, where not sourceable precisely, lines that capture the intended differences in shape between hulls. They need not be perfect or incredibly detailed in this pass, but we should establish principles to move each ship towards a distinguishable and accurate-as-possible representation of their hulls." And: "You're right that the keel is probably unnecessary, as it won't be seen, but if we move towards more detailed viewers, careening, etc., then it may be necessary, so we should not rule it out. Overall, moving towards a better visible representation where possible, and not in every aspect, is also acceptable."

**What this package draws.** What the viewer shows, at and above the water, and what heel lifts out of it:
- the sheer (the gunwale, the rail along the top of the side) and its steps;
- the stem, the head and the stern;
- the wales, the breadth, the tumblehome or flare;
- the bottom near the water.

Each hull is to be distinguishable from the others and as near the sources as they allow. The keel and the body under the water are kept as data where sourced, and not drawn.

**The principles** (for this package and later ones):
1. **The aim.** Every hull is drawn as herself. Her lines come from the first of these that exists: her own lines; the lines of her type; period rules and the stated differences of her type. No two hulls draw alike unless they are one class in two roles (principle 10).
2. **Visible first.** A line earns its place if it moves the owner's 960 × 720 picture by more than about 2 px.
   - That picture is 9-35 px a metre across the ten files that exist, from the razee to the smack (measured in the session's scratch).
   - In the page's panel, at the built-in 800 × 600 window, it is 3-9 px a metre. There a foot of tumblehome is about 1 px, so the finer lines are judged on the owner's sheets and in a large window (§19.1 item 19).
3. **The ladder of evidence**, used from the top:
   - **S:** her own lines, her class's or a sister's.
   - **S†:** a period plan or table of her type, scaled (principle 7).
   - **R:** a named period rule applied to her own particulars: for example Steel's rule for the heights of breadth (Steel 1805, OCR l. 15190-15194), or Chapman's for a merchant ship's greatest breadth (Chapman 1781, OCR l. 10096-10123).
   - **T:** a judgement. Either a type judgement, naming the difference it carries and the hull it must differ from, or the design's default rule (§5.3), which is the design's own and is named as such.

   A source on file but unread is no rung: the line is R or T, and its note says "to read: <source>".
4. **Marked in the file.** Each line of the shape says where it came from, in one word: `sourced` (S), `stand-in` (S†), `rule` (R) or `judged` (T) (the `marks` key). A line takes the word of its weakest point, and its note names the source by page and where along the hull the weak points are.
5. **Sourced points win.** A body plan, a bodies table's diagonals or waterlines by station are drawn as read, scaled by principle 7. The default rule fills only between and beyond them.
6. **One reference.** Every point is measured as §5.1 has it, forward of midships and above her waterline, the keel and the underwater body too, so a later careening or close view needs nothing new.
7. **Scaling a stand-in:**
   - lengths by the ratio of the waterline lengths;
   - the sections by one factor, the ratio of the beams, so that the stand-in's floor, tumblehome and flare keep their angles;
   - the height of her side above the water from her own source for the port sills (§5.1), and the sheer's rise above it by the length ratio.

   The depth so drawn is recorded beside her file's draught, never moved. Every factor goes in the note. The drawn hull is her file's length and beam, so her masts sit true on it.
8. **The drawing never changes how a ship sails or fights.** Only the viewer, the module that computes the drawn hull (`freesail/ship/form.py`), the server that sends it to the viewer, the generator's checks and the tests read the shape (§5.6; the guard of §14.1).
   - Nothing the physics, the guns or the lee ports read is taken from the drawing. Each gun port's position and height keep their own source; where the drawn side misses a port by more than 5 cm, that is checked or reported, and the port's figures are never changed to match the drawing.
   - A difference between the drawing and the file is recorded, never moved: a stand-in's size or depth, or a drawn displacement more than 15% off the filed one.
9. **Nothing invented.** Galleries, stern windows and figureheads are drawn:
   - where a source shows them, at its positions; or
   - where her type certainly carried them, placed by Steel's sheer-draught method (1805 pp. 250-251), marked `judged` and tagged on the owner's sheets.

   They are plain shapes with no openings (ports are 81's). Carving and paint are recorded in words where sourced.
10. **One class in two roles; no silent sharing.** Where one class of hull serves in two roles today, she is drawn as one hull, alike in the two files except where they specifically differ in details (the owner, 2026-10-28):
    - the brig and the merchant brig: "Keep her like the brig, for the purposes of hulls that currently are shared between navy and merchant roles, we shall consider them one class in two purposes, so the hull may stay the same between the roles for current examples."
    - the topsail schooner and the privateer schooner: "Alike for now, same reasoning as the brig, they are one class in two roles, so they would look alike except for where they specifically differ in details. In the future, for ships purpose-made to certain roles that we do not expect to be repurposed, they shall gain the hull that they are built to represent."

    In the future, a ship purpose-made for a role she is not expected to leave takes the hull she was built to represent; the files of today are alike for now. Any two files that draw alike must stand in §5.6's list as one class in two roles, with the owner's reason; a measured check fails any other pair. The owner's eye has the last word.
11. **Keep what is found.** The keel, the rising line and the body under the water are written wherever a source gives them, drawn or not.
12. **A better source changes the drawing, never the game's behaviour.** When a source is read, its higher rung replaces the lower one in the file and the pictures, with the old figure recorded beside the new; no tested behaviour moves.

### 5.1 The form

Under `hull`, after `rudder`, so that the existing keys keep their order and bytes. Written by
`g.hull_profile` alone, each list of points on one line.

```yaml
hull:
  ...
  rudder: {...}
  # The hull's profile: x forward of midships, z above the file's waterline (the sources' lines)
  profile:
    rail_m:      [[x, z], ...]                # required: the top of the side, taffrail to stem head
    breadth_m:   [[x, hb_water, hb_rail], ...]  # required: the half-breadths at the water and the rail
    keel_m:      [[x, z], ...]                # K, the post's heel to the forefoot
    stem_m:      [[x, z], ...]                # the stem's fore edge, low to high
    stern_m:     [[x, z], ...]                # the post, the counter, the taffrail, low to high
    wales_m:     [[x, z_lower, z_upper], ...] # the main wale
    section_m:   [[z, half_breadth], ...]     # the midship section, plank on
    decks_m:     {upper: [[x, z], ...], quarterdeck: [...], ...}   # each deck at side, over its extent
    ports_m:     {upper: [[x, sill_z, half_breadth], ...], ...}   # one side's ports, by deck
    port_size_m: {upper: [width, depth], ...}
```

- **Every z above the file's waterline**, taken as the load line its sill source states, so the
  profile does not depend on D18, and the viewer, which draws the water at z = 0, takes it as it
  stands. A source's freeboard at load is taken at the file's line whatever the file's draught;
  the notes record a difference (Indf §3.1; the shared draft S2).
- **Ports as triples** (Indf §3.1). Each is a port's x, its sill, and the side's half-breadth at
  the sill, so that the lee port reads a lookup with no geometry of its own (Bel §13.1 answer 7),
  and 81 draws the ports from the triples and `port_size_m`. A chaser's port is a triple of its
  deck at the chaser's x. A pivot and a rail gun have no port.
- **`breadth_m`** (the shared draft) is the plan's half-breadths by station. The viewer cannot
  draw a true side without them; `section_m` gives the midship section only.
- **The deck words** are `DECK_WORDS`, shared with the gun's `deck` key and the 74's bill. The
  razee's gun deck is `upper` (ZAZ2374's title; Winfield 1793-1817 p. 99: Indf §3.1). A frigate's,
  a sloop's and a cutter's single gun deck is `upper`.
- **Plainly:** `breadth_m`, `decks_m` and the triples' half-breadth go beyond the brief's list.
  The drawing and the owner's lee-port rule need them; each is a few points.

**The shape keys (stage 0H, §3.5): drawn only.** They are appended after `port_size_m` in `PROFILE_KEYS`, every one optional. `g.hull_profile` writes the point keys and `g.hull_form` writes `form` and `marks`; a module that gives none moves no byte.

```yaml
    head_m:          [[x, z], ...]                # the knee of the head's fore edge, from where it leaves the stem to its top
    head_top_m:      [[x, z], ...]                # the head's upper edge, stem to tip, where it doesn't run level
    head_spar_m:     [[x, z], ...]                # a spar laid on the head (a boomkin): its middle line, heel to end
    breadth_line_m:  [[x, z, hb], ...]            # the main breadth by station: Steel's upper height of breadth, main half-breadth
    sections_m:      [[x, z, hb], ...]            # sourced section points: a body plan, a bodies table's diagonals, waterlines by station
    channel_wales_m: [[x, z_lower, z_upper], ...]
    floor_m:         [[x, z, hb], ...]            # reserved: the rising line, the floor's half-breadth (not drawn)
    rabbet_m:        [[x, z, half_siding], ...]   # reserved: the keel's rabbet (not drawn)
    form:
      fullness: [run, entry]                      # the ends under water: 1 the default rule; above 1 fuller, below 1 finer
      stern:
        type: square                              # square | raked | round
        knuckle_z_m: z                            # the transom's foot
        transom_hb_m: [at the taffrail, at the knuckle]
        round_up_m: r
        galleries_m: [[x_aft, x_fore, z_low, z_high], ...]   # one per tier, drawn on both quarters
        lights_m: [[z_low, z_high, n, hb], ...]              # n lights in a band across the stern's face, within ±hb
      head: figure                                # none | knee | scroll | billet | figure
    marks: {rail_m: stand-in, sections_m: stand-in, form.stern: stand-in, form.stern.galleries_m: judged, form.head: rule}
```

- **The stern.**
  - `square` is a flat transom above the knuckle. `raked` is a transom along `stern_m`'s rake, with no counter. `round` has no transom, and `transom_hb_m` is refused with it.
  - `knuckle_z_m` is the transom's foot. No fixed point of `stern_m` can stand for it: the working 64's runs fourteen points from the heel to the taffrail, so the shared draft's "second point from the top" (`ships-design/shared-design.md` §2) would miss it.
  - The transom's half-breadths live here because `breadth_m` cannot hold a rail's breadth beyond the water's ends (its half-breadths are more than nothing).
  - *The lead's ruling (11) of 2026-11-09 (package 75, built 2026-11-10):* `counter_hb_m: [[z, hb], ...]`, a round stern's half-breadths at its counter by height, low to high, above the counter's foot (`knuckle_z_m`, else the water) and no higher than the taffrail; refused on a square or raked stern. The bilander's is the one file to give it (her design's §3.2).
- **Galleries and lights** are given by position:
  - a tier's extent fore and aft and its heights;
  - a band's heights, its count, and the half-breadth the lights spread within across the stern's face, a transom's or a round stern's.

  A source's positions are drawn as read. Where a source gives only a count, the builder places them by Steel's sheer-draught method (1805 pp. 250-251) and marks them `judged` (§5.0 principle 9).
- **The head** is `head_m`, the knee of the head's fore edge from where it leaves the stem to its
  top; `form.head` says what stands on it.
  - *Package 135, the bows (the owner's V-g48):* `head_top_m`, the upper edge of a head that rises
    to its tip, from the stem's fore face out; without it the head's top runs level back to the
    stem. `head_spar_m`, the middle line of a spar laid on the head (a lateen ship's boomkin), from
    its heel to its end; without it the bowsprit is drawn from its own figures. Both optional and
    drawn only, as every shape key: the spar's `x_m`, `length_m` and `height_m` are what the
    physics reads, and stay.
  - `stem_m` stays the stem's fore edge, low to high, as the first form has it. Its top point is
    the stem head, where §6 roots the bowsprit's heel.
  - `rail_m` may end abaft the stem head, at a beakhead bulkhead, as a two-decker's forecastle
    does.
- **The midship section** is `section_m`. Where no source gives one, `g.midship_section` makes it (§5.3), marked `judged`.
- **Plainly:** these go beyond the brief's "dozen sourced points" and this section's first form. They are put to the lead as the five extensions were (§19.2 item 13).

### 5.2 The schema's refusals (in words, stage 0)

- A key not in `PROFILE_KEYS`, or a deck word not in `DECK_WORDS`.
- `profile` without `rail_m` and `breadth_m`.
- A point that is not two numbers (three in `breadth_m`, `wales_m` and a port triple).
- x not increasing in `rail_m`, `breadth_m`, `keel_m`, `wales_m`, a deck or a deck's ports; z
  not increasing in `stem_m` and `stern_m`.
- A deck at side above the rail at its x; a sill at or above the rail, or below its deck, at
  its x.
- A half-breadth not positive.
- A `ports_m` or `port_size_m` deck that is not in `decks_m`.

The equality of a port gun and its triple is a test (truth 7-185) and the generator's assertion,
not a refusal: a hand-written file may carry guns between ports.

**The shape keys' refusals (stage 0H), in words:**
- x not increasing in `head_top_m`, `head_spar_m`, `breadth_line_m`, `channel_wales_m`, `floor_m`
  or `rabbet_m`; z not increasing in `head_m`.
- In `sections_m`: x decreasing, z not rising within one station, or a station of one point.
- A half-breadth or half-siding not positive.
- In `form`:
  - a sub-key other than `fullness`, `stern` and `head`, or a stern key other than its six;
  - a stern type other than `square`, `raked` and `round`, or a head word other than `none`, `knee`, `scroll`, `billet` and `figure`;
  - `fullness` that is not two positive numbers;
  - `transom_hb_m` missing on a square or raked stern, or given on a round one;
  - a `stern` given without `stern_m`;
  - `knuckle_z_m` at or above the taffrail (`stern_m`'s top);
  - a gallery tier that is not four numbers with its aft x below its fore x and its low z below its high z;
  - a band of lights whose low z is not below its high z, whose count is not a whole number of one or more, or whose half-breadth is not positive.
- In `marks`: a key that is not a line the profile gives, a `form.<group>` it gives or a `form.stern.<key>` it gives, or a word other than `sourced`, `stand-in`, `rule` and `judged`.

That the drawn side passes within 0.05 m of a port triple is the generator's check and a test (§5.6), not a refusal. No triple is ever written from the drawing.

### 5.3 The generator

- `g.hull_profile(rail, breadth, **parts)` returns the mapping; each ship function or module adds
  it as the last key of its hull dict, with one note per key in `hull_notes`.
- **Gun heights.** SW-2 passes, for every port gun of every fit of the eight files,
  `deck=<its deck>`, `height_m=sill_at(profile, deck, x)` and `round_to=0.01`. **No gun's `x_m`
  moves**: an `x_m` is read by the quarters and the divisions (`crew/quarters.py:437-460`), a
  height nowhere in the engine today (grep: `parts.py:507` copies it, nothing reads it).
  Swivels and pivots take `rail_at(profile, x)`. A new ship's module reassigns or passes the
  port's own x and sill (Indf §5.2).
- **`PORT_SILL_M`** (:3615, judgement) then has no caller among the eight. It stays only if a
  new ship's builder uses it for a deck the sources leave open, and says so. None does, so the hull
  step's landing took it out of the generator (it was 0.6 m).

**The shape (B8: SW-2b.1 the helpers, SW-2b.2 the eight files; each ship's builder for hers, through the helpers).**
- **`g.hull_form(hull, notes, *, form, marks, measured=())`** takes the ship's hull mapping (her profile in it, her displacement and draught beside it) and her notes, and adds `form` and `marks` to the profile: metres to the centimetre, counts whole, words kept. It cannot go through `_centimetres`, which makes counts floats. `measured` names the port triples a new ship measured.
  - It runs the schema's check and `form.check`.
  - It writes into the notes the drawn displacement beside the filed one, and each port triple's gap to the drawn side at its sill.
  - A gap over 0.05 m raises for a triple in `measured` and is reported for every other. No triple is written from the drawing (§5.0 principle 8).
- **`g.midship_section(*, half_breadth, breadth_z, depth, deadrise_deg, bilge_m, tumblehome_m, rail_z)`** makes a section by Steel's sweeps, simplified (OCR l. 2862-2883, 11753-11785), for a hull with no measured one.
- **`g.from_steel_table(rows, *, length_ratio, beam_ratio)`** turns a bodies table's rows and diagonals (`ships-design/pages-steel-1805-bodies.md` §3: the 36, the cutter, and the coasting sloop for the smack) into `breadth_line_m` and `sections_m`, marked `stand-in`.
- **The dump** keeps `form`'s mappings as blocks and writes `sections_m` one station to a line.
- **SW-2b.1** brings these and writes no file. It merges right after 0H, before B1's stage B (§2.6), since the ship builders never edit this file (§4.1).

**The rule** (`freesail/ship/form.py`, stage 0H; pure; read by `/api/ship`, the generator and the tests, never by the physics or the lee port). `stations(spec)` works in seven steps:
1. The stations are `breadth_m`'s, `sections_m`'s and `breadth_line_m`'s x's, with gaps kept under L/16.
2. At each station, the rail point and the water point come from `breadth_m`. The main breadth comes from `breadth_line_m`. By default (`judged`) it follows Steel's rule for the heights of breadth (OCR l. 15190-15194): a few inches above the load line amidships, lifted toward the ends to about the hawse holes forward and a little above the wing transom aft.
   - The lift is Steel's 36's, as a share of the rail's height above the water: about a quarter at the greatest section, 0.70 at the foremost station and 0.45 at the aftmost (measured in the session's scratch on `ships-design/pages-steel-1805-bodies.md` §3.1, §5.2).
   - Its half-breadth is `section_m`'s greatest, its excess over the rail faded to nothing at the end stations.
3. Under the water (the design's default, `judged`): `section_m`'s shape, scaled to the station's depth and to its half-breadth at the water, blended toward a straight V from the keel's edge by f^p. f is 0 within a quarter of the half-length each side of the greatest section and rises linearly to 1 at the waterline's ends; p is `fullness`.
4. Above the water: `section_m`'s upper shape, fitted between the water, the breadth and the rail.
5. `sections_m`'s points are passed through. The rule fills only beyond them, scaled to meet them.
6. The ends close straight to `stem_m`'s fore edge. Aft, they close to the post below the knuckle and to `transom_hb_m` above it. A round stern closes to the centreline.
   *Since the lead's ruling (11) of 2026-11-09:* a round stern giving `counter_hb_m` still closes to the centreline on the stern's line, and above the counter's foot its side holds out to the counter's half-breadth at each height, rounding in over `form.ROUND_STERN_DEPTH_SHARE` of it (a quarter, judgement), drawn on stations over the counter; under the counter's foot the side abaft the aftmost station is read through the same stations' underwater parts, 5.4 mm at most from the side as it was on her file, her drawn displacement the same; every file giving none as before.
7. Without `section_m`, the station is §6's three points.

The module also gives:
- `half_breadth_at(spec, x, z)`: the drawn side, read by the tests and the gap check;
- `outline(spec, view)`;
- `drawn_displacement_kg(spec)`;
- `check(spec)`.

**Measured** in the session's scratch. In the band that 15° of heel can lift out of the water, the rule is off by:
- a mean of 0.12 m (max 0.37 m) on the 64 (Ind §2.3.2), and a mean of 0.12 m (max 0.34 m) on *Lynx* (`pages-chapelle-fig17.md` §5.2): waterlines it was not tuned on (`proposal/second_hull_check.py`);
- a mean of 0.18 m (max 0.51 m) on Steel's 36, the hull it was tuned on (the judge's re-run).

Over the whole body its mean error is 0.28-0.53 m, and its largest 0.81-1.68 m. That is enough for this pass, not for careening, so sourced points replace it wherever they exist.

### 5.4 The eight files' sources (SW-2; read by the shared draft unless marked)

| File | Rail and decks | Stem, stern, wale, half-breadths | Sill | Still to read |
|---|---|---|---|---|
| frigate-36 (*Amazon*) | the class's own lines, ZAZ2587 and ZAZ2559, with ZAZ2588, ZAZ2560, ZAZ2589 and ZAZ2561 (`pages-zaz2587.md`). First written: Steel 1805, the bodies of "the frigate of 36 guns and 877 tons" (OCR `docs/references/steel/steel-1805-naval-architecture-1822-printing-ocr.txt:27071-27170`, garbled); Steel's rules for the top-timber and load lines (`:15178-15187`) | the same. First written: Folio I's 36 (read); Winfield 1793-1817 p. 143's draughts; Steel: the wale's lower edge a few inches above the load line (`:15190-15193`) | **the class's draughts, ZAZ2587: the lowest 7.19 ft above WL1, ± 0.05 ft, 2.19 m** (`pages-zaz2587.md` §7.1). First written: Folio I, 7 ft 8 in above the water at midships, 2.34 m, at a load draught of 17 ft 4 in / 18 ft 4 in (read, page image) | read: the load line is WL1, by judgement (`pages-zaz2587.md` §4.2); Steel's 36 is now a check (§9.2 there). First written: Steel's bodies table for the 36 from its page image; *Amazon*'s own lines not reached |
| brig, merchant-brig (*Harpy*'s hull) | the class's own lines, ZAZ4491 and ZAZ4492 (`pages-zaz4491.md`). First written: the *Raven* brig's contract of 1804 (Steel 1805 pp. lix ff., OCR `:44331-44390`): waist, deck ends, height of breadth, moulded breadths; scaled from 100 ft to 95 ft (judgement) | the same. First written: the *Raven*'s; Winfield's draughts | **the sheet, ZAZ4491: the lowest 5 ft 2 in above WL1, ± 0.05 ft, 1.57 m, against the file's 2.1** (re-sourced by the lead, 2026-10-31; `pages-zaz4491.md` §5.7, §7). First written: the *Raven*'s sills 16 in above the deck; Steel p. 124, "sloops, cutters, &c." four to five feet above the water (`:8268-8271`), 1.22-1.52 m | read: the load line is WL1, the faint ruled line recorded (the lead, 2026-10-31; `pages-zaz4491.md` §4.2) |
| topsail-schooner, privateer-schooner (*Lynx*'s draught) | Chapelle 1930 fig. 17, the *Musquidobit* draught (held scan, p. 82) | the same | **the plate's own lowest sill, 3 ft 1 in above the water, ± 0.05 ft, 0.95 m** (the lead, 2026-10-31: her own sheet over a later ship's; `pages-chapelle-fig17.md` §5.4, §6.2). First written: Spider's 3 ft 5 in of 1835 above the water, 10 in above the deck (Chapelle pp. 166-167; the file's own, `gen_ships.py:4152-4155`) | read: the plate's sheer and stations, measured |
| cutter (*Sherbourne*) | her own draught, ZAZ6381, with ZAZ6382, CHN0224, CHN0102 and CHN0103 (`pages-zaz6381.md`). First written: Steel 1805, "a cutter, on a new construction, of 273 tons" (the page image; the OCR at `:27779-27841` misreads 278: `ships-design/pages-steel-1805-bodies.md`), scaled (judgement) | the same. First written: Fincham 1843 p. 67 (the file's own); Steel's rule | **her own draught: 1 ft 3 in over the deck, 3.32 ft above the line, ± 0.09 ft, 1.00 m** (`pages-zaz6381.md` §5.8). First written: Steel p. 124's four to five feet; the file's 1.5 m within it | CHN0105, the manuscript, not read (`pages-zaz6381.md` §8). First written: the bodies table's page image |
| lugger (*Éclair*) | RMG ZAZ6306, the gun lugger taken off afloat, 2 July 1795 (catalogue: `VesselReferences-2026-10.md:85`) | the same | none: no port on her sheet, her three guns over the rail (the lead's point 5, 2026-10-31; `pages-zaz6306.md` §6.4). First written: the same; Steel p. 124 failing it | read: the 1280-px image, measured (`ships-design/pages-zaz6306.md`; Crown copyright, never copied) |
| smack (*Culloden*) | Chapman 1768 Pl. LIX No. 3, scaled; Steel 1805's coasting sloop of 60 tons (OCR `:28504-`) kept as a check (the lead, 2026-10-31) | the same | no guns by default (§9.1) | none: both are read (`pages-chapman-pl59.md`). First written: Chapman's plate |

Where a point is not yet measured it is written as judgement in its note, never left out
silently. **Plainly, for the lead:** the frigate's file draws 15 ft mean (judgement) against her
class's sheet's 18 ft 6 in to K at the middle (`pages-zaz2587.md` §9.1; first written, against
Steel's 36's 17 ft 10 in mean, Folio I); the profile takes the sheet's heights above WL1 (first
written, Steel's freeboard at the file's line), and her draught is recorded, not moved, since it
moves every sailing pin she has. Every such figure, on every hull, stands in one table in
`docs/dev/TuningNotes.md`, "The eight hulls".

**Measured here** (`shut.py`, heel alone, half the beam, `PORT_SHUT_M` 0.3048 m,
`combat/shot.py:116-120`; each triple by §7.1's own rule, on its own half-breadth, in the same
section of the tuning notes):

| File | Sill before the hull step | Shut before it | Sourced sill | Shut then |
|---|---|---|---|---|
| frigate-36, upper deck | 2.4 m | 21.0° | 2.19 m (first written 2.34 m) | 18.8° (first written 20.4°) |
| frigate-36, quarterdeck and forecastle | 4.5 m | 45.8° | 3.97 m at her lowest triple (first written: the deck + the port's sill, to read) | 38.8° (first written —) |
| brig, merchant-brig | 2.1 m | 24.7° | 1.57 m (first written 1.22-1.52 m) | 17.1° (first written 12.3-16.4°) |
| cutter | 1.5 m | 24.3° | 1.00 m (first written 1.5 m) | 13.9° (first written 24.3°) |
| privateer-schooner | 1.0 m | 11.0° | 0.95 m (first written 1.04 m) | 10.2° (first written 11.6°) |
| the razee, lowest (Indf §3.4) | — | — | 1.98 m | 14.5° (on 6.67 m at the sill) |
| the 64, lowest (Indf §3.4) | — | — | 1.53 m | 10.6° (on 6.67 m) |

The side's half-breadth at the sill, narrower than half the beam, raises each figure a little.
The brig's sill is the largest move among the existing files, 0.53 m against the cutter's 0.50 m.
It lands on the sheet's 5 ft 2 in, 0.05 m above Steel's band, and the sheet decides (the lead,
2026-10-31). The cutter's shut heel moves most, 10.4° against the brig's 7.6°, and it is flagged for
the owner's test when L2 comes (the lead's point 7).

### 5.5 D18, proposed: (a) for every file; the razee (c), the owner's choice

*Answered (the owner, 2026-10-29), for the razee:* (c), "I say C, it looks slightly more right to me": her datum her old upper deck at midships, 3.67 m above her water, her working deck in the waist still her gun deck. **Plainly:** (c) departs from the frigate-36's rule, which the 64 and the eight keep; her file's notes say so. Her spars keep their heights above the water (written above the new datum); her bowsprit stands as the 64's; on a beam reach in 15 kn she makes 7.79 kn against 7.78 under (a).

The owner's measure: "whichever choice gives the best impression in the viewer and matches the
sources". The lead's reading: with the profile drawn, the deck height serves the physics and the
spar heights alone.
- `deck_height_m` stays the uppermost continuous deck at midships, the datum of every spar
  height and every `corners_m` (`physics/sails.py:1560-1566`; `client/projection.js:275`).
- **A new file** takes it from her profile's deck at x = 0: the 64's upper deck 3.22 m, the
  razee's gun deck 1.39 m (Indf §2.1), the *Neufchatel*'s deck at side about 1.16 m (Neuf §2.9);
  the 74's and the bilander's from their profiles.
- **An existing file** keeps its datum (the frigate's 1.8 m, the brig's 1.5 m). It is read by the
  deck's wind (`physics/sails.py:349`), the spars' windage (:1562), the hull's wind
  (`physics/hull.py:391`), the lookout's eye (`world/lookout.py:215`) and the readings
  (`api/readings.py:382`), so moving it moves pins for no gain in the sources.
- **The viewer** draws the side, sheer, decks and wales from the profile, each lower mast down
  to the drawn deck at its x (its head unmoved) and the bowsprit's heel from the stem head (its
  tip unmoved) (§6).

Why (a) over (c) for the razee: her arrangement, a continuous gun deck with quarterdeck and
forecastle joined by gangways, is the frigate-36's, so the same rule (Indf §2.2). What (c) buys
reduces to the deck wind's eye 2.3 m higher; its other two gains (the bowsprit where it stood,
the side drawn to her rail) come with the drawn profile under (a). Under (b) the 64's datum falls
to her lower deck and every height of hers changes meaning. **The owner chooses on B5's
screenshots** of the razee beside the 64 and the frigate-36, abeam to leeward, under (a) and
(c) (one figure, `datum_z`). Under (c), **plainly**, the razee would depart from the
frigate-36's convention, and both files and the tuning notes would say so.

### 5.6 Pins, tests, order

- **Pins:** none.
  - The heights are read only by the lee port (SW-5), and the profile only by the viewer (B5), the generator's checks and the tests.
  - The shape keys (stage 0H) are read only by the viewer, `freesail/ship/form.py`, `api/queries.py`, the generator and the tests. No port triple is written from the drawing (§5.0 principle 8).
  - `tests/test_server.py`'s `test_ship_graph_shape` checks the graph's hull as a superset, so the added keys and `hull.stations` stand.
- **Tests** (`tests/test_profiles.py`, B8):
  - every file carries a profile whose rail stands above its decks and sills;
  - every port gun stands on a triple of its deck within 0.01 m and names it;
  - each existing file's sill is in its source's band, the source in a comment (`tests/test_ship_particulars.py:93-104`'s form).

  From SW-2b.2:
  - a mark on every shape line;
  - each port triple's gap to the drawn side at its sill, reported for the eight and asserted within 0.05 m for a new ship's measured triple;
  - the drawn displacement and depth beside the filed ones, reported;
  - **the pair check:** every two files' outlines abeam, ahead and astern, normalised to one length, beam, freeboard and draught and drawn in a 100-px box, differ by 4 px or more (Hausdorff) in at least one view, or the pair stands in `SAME_HULL_BY_INTENT` as one class in two roles, with the owner's reason (§5.0 principle 10). It holds the brig with the merchant brig and the topsail schooner with the privateer schooner. Each hull is normalised on her own drawn figures, since an S hull is drawn at her sheet's and not her file's; `form.outline` divides by the filed ones, which counted a file's disagreement with its sheet as a difference of lines and passed one drawing under two files' figures. Before the hull step every pair was 0 px apart; at its landing the closest pair outside the list, the cutter and the smack, stands 6.0 px apart (8.4 on the filed figures, as first measured), and the next, the brig and the schooners, 6.5. The 4 px is judgement, re-set after the owner's first sheet, old beside new.
- **Order** (§2.6):
  - B1 writes her two profiles from her first commit, through the same helper (stage A).
  - After the lead's approval of the hull's design (§19.2 item 13): stage 0H (§3.5), then SW-2b.1's merge; then B1's shape keys with her stage B (Indf §3.5 item 8), drawn by B5.6. This is the pilot, held for the owner's first test.
  - After the owner's test: SW-2 and SW-2b.2 as one step, so that the eight move in bytes once, with `section_m` where the pages notes give it (`pages-zaz2587.md` §6.2 for the frigate and `pages-zaz6381.md` §5.7, §6 for the cutter, first written `pages-steel-1805-bodies.md` §5.4 for both; `pages-chapman-pl59.md` §4.10, first written §4.7; `pages-chapelle-fig17.md` §5.6), before SW-5 L2.
  - B2, B4 and B7 write their shape keys from their first commits.

### 5.7 The shape, hull by hull

Rungs as §5.0 gives them. "To read" means R or T until it is read. A stand-in keeps its angles; its drawn depth is recorded beside the file's draught (§5.0 principle 7). Since the hull step's landing (2026-10-31) a row's letter is the rung of her best source, the old beside it as "first written"; the file's `marks` take each line's weakest point (principle 4) and stand in the table under this one.

| Hull | Body and side | Stern and head | Next source |
|---|---|---|---|
| frigate-36 | S the class's own lines, ZAZ2587 and ZAZ2559 with frames and inboard profiles (`pages-zaz2587.md`), at the sheet's length, 43.74 m at WL1 and 5.64 m to K at the middle beside the file's 41.8 m and 4.6 m, recorded, not moved (the lead, 2026-10-31). First written S† Steel's 36 (bodies p. 9; the folios), scaled to *Amazon*, drawn about 5.4 m deep; now a check (`pages-zaz2587.md` §9.2) | square, two counters, 20 ft 5 in moulded at the taffrail S (first written 20 ft 9 in, Folio LI, S†); one gallery tier S (first written T); lights T, plain; figure T, the knee's reach S (first written R) | the deck sheets, unfetched (`pages-zaz2587.md` §10); Steel's 36 and 38 (bodies pp. 8-9) as checks |
| brig | S the class's own lines, ZAZ4491 and ZAZ4492 (`pages-zaz4491.md`), ZAZ4320 and ZAZ4262 as checks, the sheet's length and drag recorded, not moved (the lead, 2026-10-31). First written S† the *Raven*'s contract (Steel 1805 pp. lix-lxv) at midships, T along the length | square, tuck, counter, raked transom, plain S (first written 16 ft 9 in, p. lix, S†); scroll head S (first written p. lxv, S†); no galleries or lights | ZAZ4626 and the contracts, not reached (`pages-zaz4491.md` §8); Steel's sloop of 18 guns (bodies p. 15) as a check |
| merchant-brig | the brig's: one class in two roles (§5.0 principle 10; §19.1 item 14). Her `ports_m` alone differ, her own guns' two ports at x ±4.0 (`SAME_HULL_BY_INTENT`; the lead's point 5) | the brig's, except where they specifically differ in details | as the brig |
| cutter | S her own lines, ZAZ6381 with ZAZ6382, CHN0224, CHN0102 and CHN0103 (`pages-zaz6381.md`), the sheet's length and drag recorded, not moved (the lead, 2026-10-31). First written S† Steel's 273-ton cutter (bodies p. 18), scaled to 85 tons, drawn about 2.1 m deep | square tuck that rounds aft, flat counter, flat transom raked about 20° to the line S (first written square counter, 10 ft 9 in, Folio LI, S†); no head S, the stem head a box above the rail | CHN0105, the manuscript, not read (`pages-zaz6381.md` §8) |
| lugger | S above the water (ZAZ6306: stepped rail, plan); under the water S† (no body plan of her: *Le Coureur* on ZAZ6170, her type, at principle 7's one factor, drawn 2.53 m deep; Chapelle 1930's "great deadrise" of a French lugger, OCR l. 508, measured on her; first written T: the lead, 2026-10-31, `pages-zaz6306.md` §13). Her line at her sheet's length, a departure from principle 7's last sentence (0.793 by its words) | round at the rail S; no counter, no head S | read: Chapelle 1930 fig. 1 (p. 7), *Le Coureur*'s lines (the vessel of ZAZ6170 by name and date, inference); ZAZ4734-4736 (`pages-zaz6306.md` §11, §12) |
| smack | S† Chapman Pl. LIX No. 3: the water, the main breadth and the rail by station, the midship section, and its own nine frames under the water and above it (the lead, 2026-10-31: sourced points over the rule; `pages-chapman-pl59.md` §4.10, §5.2), drawn 38 t against her file's 46 t, −18%, reported past the line. First written under the water, now a check: Steel's coasting sloop of 60 tons (bodies p. 27, read: `pages-steel-1805-bodies.md` §3.3, §5.4) through `g.from_steel_table`, 53 t, +15% | raked, rounded, 0.78 m S†; no head | none named: both sources are read |
| topsail-schooner | S† *Lynx* (Chapelle 1930 fig. 17): sections from the LWL, WL2, WL3, sill line and rail by station | raked about 38° from the upright, the face from the transom's lower corner to the taffrail (first written about 45°, the chord from the taffrail to the post's head, which crosses the foot's band and is no drawn line: the lead, 2026-10-31; `pages-chapelle-fig17.md` §5.9), 2.25 m S†; small knee S† | Steel's schooner of 133 tons (p. 25) and *Flying Fish* (Chapelle pp. 48-49), as checks on the class |
| privateer-schooner | the topsail schooner's: one class in two roles (§5.0 principle 10; §19.1 item 15) | as above, except where they specifically differ in details | as above |
| the 64 | S: 17 stations; WL1-WL5 by station (Ind §2.3.2); the midship section; the channel wale; the main breadth S, read at her stage B (first written: to read) | square, two gallery tiers at measured positions, transom S, read at her stage B (first written: to read); the knee of the head in `head_m` S (1407F, at stage B); figure T | Steel's 64 Folio LI (cached) as a check |
| razee | S: the 64's, +0.44 m; her decks and open waist (ZAZ2375); main and channel wales (ZAZ2371) | one gallery tier and a short roundhouse, to read and tentative (ZAZ2371 viewed at low resolution); the year, §19.1 item 18 | ZAZ2371 measured |
| *Neufchatel* | S: three waterlines by station; the dead-flat section (Neuf §2.4) | square, about 17 ft S; knee to read, T meanwhile; counter, wale and transom face to read (B2) | ZAZ6177 |
| bilander | S† Chapman No. 5's proportions; a trader's body R/T; Gwyn's raised quarterdeck S (Bil §2.3) | round, three windows on its face (Gwyn) S; figure with rails S | Steel's brig collier (p. 26) or brigantine (p. 16) |
| the 74 | S: WL1-WL5 by station (Research-74 §3.2.3); the midship section (§3.2.4); main and channel wales | square; two gallery tiers, 8.5 ft abaft to 3.7 ft before AP at 14.5-17.7 and 21.7-24.6 ft above WL1 (§3.3) S; the stern face to read, T meanwhile; figure T | Steel's 74 Folio LI (cached); Lavery 1985 pp. 54-57 by page, if the owner photographs them (§19.1 item 17) |

**The marks as the files carry them** (the hull step's landing, read from the files; principle 4: a line takes the word of its weakest point, and its note names where that is). The 64 and the razee stand beside them. No line of the ten is marked `rule`.

| File | `sourced` | `stand-in` | `judged` |
|---|---|---|---|
| frigate-36 | stem, stern, section, head's line, main breadth; the stern and its knuckle, transom, round-up and gallery keys | | rail, breadth, keel, wales, decks, ports, port size, sections, floor, rabbet; the lights; the head's word |
| brig, merchant-brig | rail, breadth, stem, stern, wales, section, port size, head's line, main breadth, sections; the stern and its keys; the head's word | | keel, decks, ports, rabbet |
| cutter | rail, breadth, stem, stern, section, port size, main breadth, sections; the stern, its transom and round-up; the head's word | | keel, wales, decks, ports, channel wale, floor, rabbet; the knuckle |
| lugger | rail; the stern; the head's word | section, rabbet | breadth, keel, stem, stern, wales, decks, main breadth, sections |
| smack | | keel; the stern, its knuckle and round-up; the head's word | rail, breadth, stem, stern, wales, section, decks, main breadth, sections, channel wale, floor, rabbet; the transom |
| topsail-schooner, privateer-schooner | | keel, port size; the stern and its keys; the head's word | rail, breadth, stem, stern, section, decks, ports, head's line, main breadth, sections, rabbet |
| the 64 | rail, breadth, keel, stem, stern, section, head's line, main breadth, sections, channel wale; the stern and all its keys | | wales, decks, ports, port size; the head's word |
| razee | keel, stern, section, main breadth, sections, channel wale; the stern, its knuckle and round-up | | rail, breadth, stem, wales, decks, ports, port size, head's line; the transom, galleries and lights; the head's word |

### 5.8 Pictures for the eye

A contemporary picture of a ship or her class, a later reconstruction, or a photograph of a
replica is a check for the eye on the owner's sheets: the sheer and its steps, the head, the
galleries and lights, the wales, the transom, the ports (81's), and the paint in words. It is
never a source of points and holds no rung of §5.0's ladder; a line it agrees with keeps its
own. Public-domain pictures may be held in `docs/references/images/` with their provenance;
any other is cited by link and credit only, never copied.

- **frigate-36:** Thomas Luny, "His Majesty's frigate 'Amazon', 38 guns, arriving off Dover",
  signed and dated 1807 (public domain; Wikimedia Commons). Commons files it under the *Amazon*
  of 1799, the 38 of Rule's later design, not the 1795 *Amazon* the file stands for: a near
  relation of her type. An open waist between the bulwarks, one quarter gallery, a figurehead on
  its knee with head rails, a flat sheer rising to both ends, a black wale under a buff band of
  ports, the spanker on a boom over the taffrail.
- **the 64 (Ardent class):** Derek Gardner, "His Britannic Majesty's 64-Gun Ship 'Agamemnon'"
  (20th century, in copyright: cited only). An Ardent-class sister: two tiers of ports, a
  beakhead with the forecastle ending abaft the stem and the head rails sweeping up to the
  catheads (her bow as §5.1 has it), a quarter gallery, the stern higher than the bow.
- **the 74:** Thomas Luny, "H.M.S. Bellerophon lying at anchor off Berry Head, Torbay ...
  6 August 1815", painted 1827 (public domain; Commons): two tiers of stern lights, a quarter
  gallery, two tiers of ports with lids, as she was in 1815. Chalon's *Bellerophon* at
  Plymouth (BHC3227) and Pocock's sketch of 1794 are in the 74's research. Lavery 1985's
  decoration drawings (D1-D11) are her class's own drawings, a source, not a picture for the
  eye (Design-Ship-Bellerophon.md §17.0).
- **both schooners (*Lynx*):** two photographs of the replica built from her draught: Don Ramey
  Logan, 26 August 2017, and RoySmith, 18 October 2026 (both CC BY-SA 4.0, Wikimedia Commons;
  cited with credit, never copied). Long, low and flush, a nearly straight sheer, the stem raked
  hard and the post aft, a raked transom with two stern-chase ports beside a carved eagle (as the
  1816 draught has them), its foot clear of the water above a short counter. A sail-training
  replica: her fittings and rig may depart from 1812.
- **Held** (`docs/references/images/`): the lugger's Baugean "Chasse Marée au plus près"; the
  smack's and an English lugger's Cooke etchings of 1829; the cutter's "Nimble" aquatint; the
  bilander's PSF line drawing (Gwyn's of c. 1780, PAG3828, is cited there and not held: the owner, 2026-10-31); the tartane's
  Roux-school watercolour.
- **the razee:** Vanguard Models' kit of HMS *Indefatigable* 1794, photographs of the built
  model's stern and quarter (the owner, 2026-10-29; a modern model, in copyright: kept privately
  in owner-notes, never copied). One tier of five stern lights with an end light under a fan top
  at each side, a decorated taffrail above them, the name on the counter, a quarter gallery of
  three lights: her cabin under the short roundhouse that ZAZ2371's note gives her, now in her
  profile.
- **the razee, in the action:** "Capture of La Virginie by HMS Indefatigable by Moonlight, April
  21, 1796", oil, The Mariners' Museum 1980.0040.000001 (Commons, public domain; the owner,
  2026-10-30). Unsigned: the museum captions it Nicholas Pocock, 1797, after Sotheby's
  attribution of 1979, and its page records that Greenwich's Keeper of Paintings favoured an
  early Thomas Luny, so the hand and the date are not sure. *Indefatigable* is on the left, her
  stern and quarter gallery lit, dark and a little unclear: one band of lights, none above it.
  With it, C. Sheppard's print, published 1 June 1797 (Commons, public domain; small and crude):
  one band of lights under a carved taffrail. Together with the model these are why her
  roundhouse's after face is drawn plain (Indf §17 item 1).
- **the cutter:** Vanguard Models' kit of H.M. cutter *Sherbourne* 1763, a profile from its
  manual and two photographs of the built model (the owner, 2026-10-29; in copyright: kept
  privately in owner-notes, never copied). A square transom, flat and raked; a full, round bow;
  a black wale; four ports a side with small sweep ports between; the bowsprit beside the stem,
  not on it. The makers name no source in the pages reached; by eye the kit agrees with
  ZAZ6381 (§5.9).

Wanted from the owner where they turn up: bow-on and stern-on views, and hulls out of the water,
which show the sections and the body under the water that a broadside cannot.

### 5.9 The existing hulls' own draughts (found 2026-10-29)

The owner sent the first of each; the session's checks found the rest at Royal Museums
Greenwich (RMG). Under principle 3 none holds a rung until it is read: each stays "to read" in
§5.7 until SW-2 measures it into a pages note in the form of `pages-zaz6306.md`. They are
cached outside the repository under `D:/Projects/FreeSail/reference-cache/` (`emerald-j5297/`,
`diligence-j4420/`, `sherbourne-1763/`). RMG credits every sheet "© Crown copyright. National
Maritime Museum, Greenwich, London" and licenses its images only through RMG Images, so, as
ZAZ6306, each is read and cited, never copied into the repository, whatever Commons's tag.

**Now read, all three (the hull step's landing, 2026-10-31).** Each stands in §5.7 at rung S with
its pages note: `pages-zaz2587.md`, `pages-zaz4491.md`, `pages-zaz6381.md`. The rough reads below
are kept as first written, each with what it came to under "Now read". Nothing in any of them moved
a figure the physics or the gunnery reads; every disagreement is in one table in
`docs/dev/TuningNotes.md`, "The eight hulls".

**frigate-36: the *Amazon* class of 1795, Rule's design** (Winfield p. 143).
- **ZAZ2587** (RMG object 82378; Commons "EMERALD 1795 RMG J5297"): the lines, with body plan,
  sheer and half-breadth, 1:48 by its scale bar. It is the contract draught for two frigates to
  be built on the Thames, signed by Rule and approved on 29 May 1794, with a note of copies to
  Wells at Rotherhithe for *Amazon* and to Pitcher at Northfleet for *Emerald*. The curator's
  stamp files it under *Emerald*.
- **ZAZ2559** (object 82350): *Amazon*'s own copy for Wells, with the same dimension table and
  body plan. Each ship's set also holds her frames (ZAZ2560, ZAZ2588), inboard profile (ZAZ2561,
  ZAZ2589) and decks (ZAZ2562-2565, ZAZ2590-2593).
- **Resolution:** 1280 px only, about 5.4 px to the foot. The sheer, the half-breadths and the
  waterlines' heights read to about 0.2-0.4 ft, enough for her sections from the waterlines by
  station, as the 64's were built; the body plan itself is too crowded to read. The two copies
  check each other. A sharper scan would be licensed from RMG Images; the drawing does not
  need it (judgement).
- **Against her file**, recorded, not moved (principle 8): the class's 143 ft 0 in, 119 ft 6 in,
  38 ft 2 in, 13 ft 6 in and 925 87/94 tons are within 1% of the file's (*Amazon* as built).
  Read roughly, the top waterline is about 140-142 ft long against the file's 137 ft, and
  stands about 16-17 ft above the keel against her 15-ft mean draught; no line is marked as
  the load line.
- **Now read** (`pages-zaz2587.md` §4, §9.1): the load line is WL1, by judgement, none being marked:
  143.5 ft rabbet to rabbet against the rough 140-142, and 18 ft 6 in to K at the middle against the
  rough 16-17 (WL1's height stands against the top line's, ±0.15 ft). The body plan, called too
  crowded above, gave the midship section and the topsides after all (§6.2, §6.3). The same note has
  the masts, the ports and the frames' checks.

**brig and merchant brig: the *Diligence* class, Henslow's design, approved 22 April 1795**
(Winfield pp. 255-256).
- **ZAZ4491** (object 84282; Commons "... RMG J4419", 16,158 × 5,644 px): the class's sheer
  draught, April 1795, stamped *Harpy*. Body plan with the stern board, waterlines and
  diagonals; sheer with the scroll head; half-breadth; 95 ft 0 in, 75 ft 2½ in, 28 ft 0 in
  extreme (27 ft 6 in moulded), 12 ft 0 in, 313 59/94 tons. The S source for her body.
- **ZAZ4492** (object 84283; Commons "... RMG J4420", 11,684 × 8,626 px; the owner's): the
  inboard profile and the upper and lower decks, Navy Office 1 May 1795, stamped *Harpy*, with
  *Harpy*'s masts moved in green in January 1799 at her captain's request. No lines: it gives
  the rail and sheer, the decks, ten ports a side with sweep ports between, the masts and the
  breadths at both decks, at about 101 px to the foot.
- **Checks:** *Diligence*'s own sheer draught ZAZ4320 and *Hound*'s ZAZ4262 (both on Commons at
  full size), with their inboard and frame sheets; the sheer draught of the eight, ZAZ4626 (RMG
  only); the class's contract ADT0015 and *Diligence*'s ADT0029 (manuscript, not read).
- **Against her file**, to record, not move: ten ports a side, where her description says
  "sixteen ports a side" (a word for her generator at SW-2); the fore mast at about +9.6 m (+9.4
  after *Harpy*'s change) against +8.9 m; the deck and sill heights against the file's 1.5 m
  and 2.1 m, unsettled until the keel's datum and the load line are read. Her drag stays
  Winfield's draughts of water (7 ft 3 in / 10 ft 10 in), not a drawing, until ZAZ4491 is read.
- **Now read** (`pages-zaz4491.md` §4, §5.7, §5.9, §7): the load line is WL1, the faint ruled line
  recorded (the lead, 2026-10-31); the fore mast +9.62 m, +9.37 m in green after *Harpy*'s change,
  against the rough +9.6 and +9.4; the deck at side 1.16 m at the middle and the plank at the middle
  line 1.38 m against the file's 1.5 m; the lowest sill 5 ft 2 in, 1.57 m, against the file's 2.1 m;
  the drag 3.11 ft in the 95 ft against the file's 2 ft, Winfield's two draughts lying near WL2. The
  word "sixteen ports a side" is no longer SW-2's: the lead left it for SW-4, since digests and the
  primer carry it (point 8). So the file's 2 ft, its fore mast and its 413 t stand, recorded.

**cutter: *Sherbourne*, 1763, Slade's design**, built at Woolwich on the lines of the purchased
cutter *Pitt*.
- **ZAZ6381** (object 86172; RMG only, 1280 px, about 15.6 px to the foot): "Sherbourn Cutter",
  June 1763, 1:48. Body plan with sixteen sections, three waterlines and diagonals; sheer with
  the inboard works; half-breadth; 54 ft 6 in, 44 ft 7 in, 19 ft 0 in, 85 tons; the deck raised
  3 in by letter of 21 June 1763. Measurable to about 2-3 in. Her S source.
- **With it:** ZAZ6382 (86173), the hold and deck; CHN0102 and CHN0224 (387185, 387187), as
  built, launched 3 December 1763, with a table of masts and yards (1024-px previews only);
  CHN0103 (387188), the square-tuck stern and transom at 1:24, the stern's source; ZAZ6343
  (86134), *Pitt*'s lines, the kin.
- **Against her file**, rough reads to record, not move: the top waterline about 52-53 ft
  against 50 ft; drag about 2.5-3 ft against 2 ft; four ports a side against three guns a side;
  the mast about 7-8 ft before the middle against 4.9 ft; a square tuck with a flat transom
  raked about 45°, some 11-13 ft across, against the stand-in's 10 ft 9 in counter. No head, as
  §5.7 has it.
- **Now read** (`pages-zaz6381.md` §5, §7): the top waterline 54 ft 1½ in against the rough 52-53 ft;
  the drag 3 ft 0 in against 2.5-3 ft; the mast 8 ft 8 in before the middle against 7-8 ft; four
  ports a side as read; the transom 11 ft 1 in at the taffrail to 12 ft 10 in at the wing transom
  against 11-13 ft. The rake is the one rough read that did not hold: about 20° to the line, not 45°.

**Still without their own:** the bilander (Chapman's proportions and a trader's body) and the
lugger's body under the water, stood in for since the landing by *Le Coureur* on ZAZ6170, her type,
S† (§5.7; `pages-zaz6306.md` §11, §13).

## 6. The viewer draws the profile (B5)

**The drawing** (`client/projection.js`):
- `/api/ship` serves `hull["profile"]` (stage 0).
- `hullFigures(hull)` (:1416-1448) keeps today's lens for a graph with no profile, so a
  hand-written file and the tests' fixtures draw as now. With a profile it calls a new
  `profileHullFigures(hull)`:
  - **stations:** the union of `rail_m`'s and `breadth_m`'s x's, with a grid of sixteen between the taffrail and the stem head. At each:
    - the cut at −0.8 m at 0.92 of the water's half-breadth (today's cut, :1432-1433), the water and the rail;
    - or, where the file gives `section_m`, its points scaled by the water's half-breadth there against midships (judgement), cut at −0.8 m.

    From B5.6 the served `hull.stations` (§5.3's rule) take their place. This builder stays for a graph that serves none;
  - **sides** (`part: side`, both): one polygon per pair of neighbouring stations on each side, from the low edge to the rail, with the seams not stroked.
    - Aft, each closes to the stern.
    - Forward, each closes along `stem_m` to its top, the stem head, then straight to `rail_m`'s foremost point where the rail ends abaft it (a beakhead bulkhead), so the bow never rakes aft. The knee of the head (`head_m`, 0H) is drawn by B5.6.
    - One `part: outline` figure strokes the rail, the stem, the low edge and the stern (styled with a stroke and no fill).
    - Strips fill the bow and stern views, which one polygon a side leaves about 40% unfilled dead ahead (measured in the session's scratch).
  - **decks** (`part: deck`): one polygon per deck of `decks_m`, at its own heights and extent,
    at 0.95 of the rail's half-breadth (judgement: inside the bulwark). The razee's open waist
    shows her gun deck below the gangways;
  - **the transom** (`part: transom`): from the taffrail down to the counter's knuckle, at `form.stern.knuckle_z_m` where the file gives it. No fixed point of `stern_m` stands for the knuckle: the working 64's carries fourteen points. From B5.6 the transom is drawn by the stern's type (below);
  - **the wales** (`part: wale`): a band on each side, its y between the water's and the rail's
    half-breadths by height, sorted a hair nearer than its side (`DEPTH_TIE`, :1529);
  - **port bands** (`part: band`, optional): each deck's strake from the sill up the port's
    depth, kept only if the owner's screenshot check keeps it. **Plainly:** no port is drawn;
    the ports are 81's.
- **The lower masts** (:501-511): with a profile the foot is drawn at `deck_at(profile, x)` along
  the mast's rake line, the head unchanged.
- **The bowsprit** (:528-544): with a profile the heel is drawn at the stem head (or the rail at
  its x, if lower), the tip at `deck + height_m` as now. This removes D18 (a)'s one visible cost
  on the razee (Indf §12.3). *Since B5.3 (the lead's ruling of 2026-10-29):* the whole spar
  stands from the stem head at the file's length up to its end's height (Ext §6.2, as built).
*Since the viewer step for the rig's lines (the lead's ruling of 2026-10-31):* where the file's end is no higher than the stem head (the cutter's, the lugger's, the smack's) the spar lies level from the rail at the stem, at the foot of a stem head's box where the rail ends in one (`railAtStem`). Old, from the stem head's top: cutter 2.81 to 2.44 m against her draught's 2.42, smack 2.60 to 2.22 m against her plate's notch 2.37, lugger 2.83 m unmoved against 2.79. The draught's height exactly needs a file key, which nothing here adds.
- `fullRigFrame` (:1383-1414) already holds the hull's points; nothing else in the rig or the
  physics changes.
- **The lifts of every yard** (proposed after the owner's question, 2026-10-28; Decisions, "The
  design's questions"): each `lift` line the files already carry is drawn faint from its yard's
  arm to the masthead above, at the braces' opacity, in the same step as the profile. Under
  §2.6 they are the only change B5.1 makes to the eight's pictures. This replaces Ext §6.1's lifts on a lateen yard alone.
  The pictures' figures are measured with the lifts and without, old beside new.

**The rendering:** `client/shipview.js:58-60` draws each hull figure with the class
`"hull " + part`; `client/style.css` (:155-158) gains `.hull.outline` (a stroke, no fill), `.hull.wale` and
`.hull.band` (an SVG polygon with no rule fills black), and the side strips a rule with no stroke,
so that their seams do not show; `.hull.transom` is already there.

**Then** Ext §6, after each B3 step: the mizen yard and course; the yards under the bowsprit;
the settee; the settee's sheet to the profile's taffrail.

**The form's drawing (B5.6; §5.0's principles).** Built for every file after stage 0H, and drawn first on the *Indefatigable*'s two files once her shape keys are in (the pilot, §2.6); the eight's after SW-2b.2. `hullFigures` draws the served `hull.stations` where the graph has them:
- **the stern by `form.stern.type`:**
  - `square`: a transom from the knuckle to the taffrail at `transom_hb_m`, rounded up by `round_up_m`;
  - `raked`: the same along `stern_m`'s rake;
  - `round`: no transom; the strips close to the centreline;
- **`part: gallery`:** a plain box on each quarter for each tier of `galleries_m`, at its extent and heights;
- **`part: light`:** plain dark marks for each band of `lights_m`, spread within its half-breadth across the transom or across the drawn face of a round stern. There is no opening, port or lid (81's);
- **`part: head`:** the plate on the centreline between `head_m` and the stem, with a plain shape at its top for `figure`, `scroll` or `billet`;
- **`channel_wales_m`:** drawn as the main wale is;
- **the decks:** at 0.95 of the drawn side's half-breadth at their height;
- **the painter's order (the hull step's landing, the lead's point 10):** a closed body's faces cannot be ordered by the depth of each one's middle, so a face seen from inside goes before every other figure, by a margin at edge on, and it can cover nothing of hers and nothing in her, but for a rig figure beyond its plane, outside her, which stays behind it; the stern, seen from abaft about 120° off the bow, goes after the rest of the hull; a deck's end is seen only from its open side; what stands on the head sorts with its plate and paints straight after it. All else keeps the depth's order, rig against hull among it. First written: each sorted at its own middle, which hid the figure behind the plate abaft the beam, cut the deck's far edge in a saw-tooth near end on, laid the frigate's forecastle bulkhead across her forecastle deck, and nibbled the transom's corners (measured against a depth buffer; the margins are judgement);
- **the other mends of the hull step's landing (the lead's point 10), old beside new; none moved a served figure and each is measured in the tuning notes, "The eight hulls":** a `band` follows the drawn side between its two heights through every height its strip's stations have a point at (first written, a chord from sill to sill, which stood up to 0.61 m off her side); the `head` has a back strip across the block to the stem, its foot at the foot of the stem's closure, not at −0.8 m, and a plate that leaves the stem level at the knee's top (first written, straight to the stem head, a wedge no sheet has); the sheet led to the stern goes to the top of the stern's line (first written, the rail's after end: only the cutter's differ, 0.28 m);
- **the rig's lines on the drawn hull (the viewer step, the lead's ruling of 2026-10-31, the owner's yes of 2026-11-05), old beside new; no file and no served figure moved, and a graph with no profile draws as before:** a sheet or a brace that comes down to the side ends on her drawn rail, its height and half-breadth at that x read from the served stations, x held between the taffrail and the stem head (`sideEnd`; first written half the beam at the old datum, where the old hull's rail stood); a stay led to the stem lands on the stem head (first written half the file's length at the datum, inside her), and a head sail on it is tacked there, the least above the stay's foot that keeps its foot over the side, 2 cm clear, judgement (`stemTackFraction`; every other stay keeps JIB_TACK_FRACTION's 4%); a sheet that comes across her from the lee clew to the weather rail is painted at its far end's depth, not its middle's, which laid it over a sail its clew stands behind (`sortFar`). Measured in the tuning notes, "Where the existing rig no longer sits right on the new hull";
*Since the booms topped up (the owner's word of 2026-11-05):* every boom on a hull drawn from her profile is drawn 3° above the level from its jaws (`BOOM_STEEVE`, judgement), its sail's foot, its sheet and a ringtail boom along it, and a graph with no profile lays it level as before; no file moves and the physics reads none of it. It now clears her taffrail on every hull but the frigate-36, whose file hangs its jaws too low (F, a later package's). The razee's spanker's and the 64's driver's clews, at their files' foot along it, stand 0.94 and 0.87 m above their filed corners: the drawing departs from the files there, recorded in the tuning notes, "Where the existing rig no longer sits right on the new hull", "The booms topped up"; the boom's real trim by its lifts waits for the handling of the sails.
- **the drawn depth:** the strips go down to D(x) = max(0.8 m, the water's half-breadth × tan 20°), no deeper than the keel.
  - `UNDERWATER_HEEL_DEG = 20` (judgement) is named at the top of `projection.js`.
  - So no cut edge rises out of the water below 20° of heel. Today's flat cut does at 8.5° on the frigate (measured in the session's scratch);
- **the hull below the waterline** drawn in the way the owner chooses on the sheets (§19.1 item 16: hidden by the sea, proposed; faintly visible; or a solid band as today);
- **a close-up of the hull,** only if the owner asks for it on the first sheet (§19.1 item 19);
- **styles:** `.hull.gallery`, `.light`, `.head` and the channel wale in `client/style.css` (`.hull.outline` from B5.1; `.hull.transom` is already there).

Galleries and lights follow §5.0 principle 9.

**Tests** (`tests/test_view_geometry.py`, Node): the side's top through every `rail_m` point
within a millimetre; the transom's top at the taffrail; each deck at its points; a lower mast's
foot on the drawn deck and its head unmoved; the bowsprit's heel at the stem head and its tip
unmoved (since B5.3, its length up to its end's height, the old end beside the new); a graph with no profile drawing today's figures point for point; every file drawing a
closed side with no NaN. Standing: the fixed frame across states (:181-203, :620-658), the
cutter's hull ends (:445-478), a yard at its hoist (:630), the lowered lug (:778-781).

From B5.1:
- at facings 0° and 180°, every station's outline lies inside the hull's figures (no hollow), and the widest point is the greatest half-breadth within 1 cm;
- no side figure stands forward of the head rule's closure above the water.

From B5.6:
- the strips lie on the served stations within 1 mm;
- the transom's top is at the taffrail and at `transom_hb_m`, and a round stern has no transom;
- each gallery and band of lights lies at its `galleries_m` and `lights_m` within 1 cm;
- the head lies on `head_m`;
- nothing is drawn below the drawn depth;
- a lower mast's foot against the near bulwark is sorted in front of it;
- the head and the galleries stay inside the fixed frame across states.

**The pictures** (`tests/test_pictures.py:57-59`: `BLANK_STD` 8.0, `DARK_LEVEL` 110,
`DARK_FRACTION` 0.001): a taller hull adds dark pixels (the side #4a3d31, mean 61), so none is
expected to move. B5 measures the frigate's picture before and after with
`FREESAIL_KEEP_PICTURES` (:186-189) and records the standard deviation and the dark fraction old
beside new. A threshold is re-pinned only if one fails, old beside new.

**Screenshots** for the owner: all eight ships and the two new files, beside the same views at this head; the razee and the 64 under D18 (a) and (c).
- Views: abeam to leeward, on the quarter, ahead **and astern** (the owner names the stern view).
- Furled and under plain sail, at 800 × 600 in the built-in pane.

**The owner's sheets** (the pilot's two files first: a first sheet at B5.1 with D18, the rest at B5.6 (§2.6); every file when SW-2b.2 lands; and again as each ship lands):
- every file with a profile, the hull alone, at 960 × 720 (`FreeSailApp.picture` in `client/app.js`, or the same drawing rendered headless outside the repository);
- five views: abeam, ahead, astern, on the quarter at 135°, and heeled 10° seen from windward;
- each hull twice: at one common scale, and normalised to one length, beam and freeboard so that only the lines differ;
- the page's panel at 800 × 600 beside one view of each hull, so that the owner sees what shows in play;
- each hull's rung letters under it;
- today's shared shape beside the eight;
- D18 (a) and (c) on the first sheet; the three ways of drawing the hull below the water (§19.1 item 16) at B5.6.

*Since the viewer's action (package 81, 2026-11-07; `docs/design/Design-ViewerAction.md`):* the
viewer draws every gun of every hull drawn from her profile by one rule from what her file carries,
with her ports, their lids, the shot holes and the flags; the rule is `freesail/api/viewer_guns.py`'s
and the server serves the graph's `guns` and `ports` and the snapshot's `guns`, `damage` and `flags`.
A port gun stands at its deck's triple at its own x (within §5.3's 0.01 m), in a port where the
side stands the deck's `port_size_m` depth above the sill (within 0.05 m) and over the rail where it
does not (the lead's ruling of 2026-11-07, over the 64's `OVER_THE_RAIL_M`: the side's own test,
which holds every place the constant gives); a swivel on the rail, a pivot on the middle line; a
chaser at its own triple, trained toward its end. A hull whose file gives no profile draws as
before. `tools/check_viewer_guns.py` checks every file, and its test runs over `data/ships/`.

**The ship builder's checklist** (for her guns to be drawn; nothing is drawn by hand for any ship):
1. `hull.profile` with `rail_m`, `breadth_m` and `decks_m`, each deck a gun stands on;
2. `ports_m.<deck>`: a triple [x, sill, half-breadth] at every broadside gun's and chaser's own
   `x_m` (within 0.01 m), the sill her sheet's at that x and the half-breadth her side's at the
   sill; for a gun that fires over the rail, a triple whose sill stands less than a port's depth
   under the rail (2 in under it, `OVER_THE_RAIL_M`, as the 64's and the frigate's forecastles have
   it);
3. `port_size_m.<deck>`: [width, depth] for every deck with ports (one size a deck: where her sheet
   has two, as the frigate's quarterdeck has, the gun ports' and a note);
4. every gun's `kind`, `pounder`, `place`, `side` (but a pivot), `x_m`, `weight_cwt` (its drawn
   length is the pattern of nearest weight in Adye's tables, so a weight from memory is listed
   when more than a tenth off), and `deck` for a broadside gun and a chaser; a swivel and a pivot
   need no deck;
5. then `python tools/check_viewer_guns.py data/ships/<her>.yaml` clean, and the test.

## 7. The lee ports (B8: L1 = SW-2, then L2 and L3)

### 7.1 The rule

For a gun placed broadside, bow or stern (`PORT_PLACES`; a pivot and a rail gun fire over the
rail: `docs/design/Proposal-PivotGun.md` §4.4):
- **The dip:** the heel toward the gun's side plus the roll's amplitude, never below nought. The
  side she heels to follows `_is_lee` (`combat/guns.py:1032-1040`); the other side's dip is the
  roll less the heel.
- **The sill lowered:** the gun's `height_m` (its port's sill) less the side's half-breadth at
  the sill times the sine of the dip. The half-breadth is `half_breadth_at_sill(profile,
  gun.deck, gun.x_m)`, held once a gun; with no profile or no deck, `firer.half_beam_m`, the beam
  over two (`combat/action.py:221`).
- **Shut** when the sill lowered is `PORT_SHUT_M` (0.3048 m, `combat/shot.py:65`) or less:
  `shot.lee_port_shut(sill, dip, half_breadth)` exactly (:116-120), today called nowhere.
- **Opened again** when the sill lowered stands `PORT_REOPEN_M` (0.15 m, six inches; judgement)
  clear of that, so that a port does not flicker in a gust.
- **The roll is the ship's own:** `firer.roll_deg`, built from `world.motion` (`action.py:218`),
  a field the Hull keeps (`world/hulls.py:52`, `PER_SHIP_FIELDS`); `ship.extra["motion"]` is the
  same `Motion` (`core/world.py:655`). A World that keeps no sea gives a roll of nought (map-engine
  §10 item 4); a crewed ship's World keeps none (`world/crews.py:312-330`) until 84 gives each
  hull its sea. A truth on the roll uses the player's ship. **Plainly:** the owner's answer
  (Bel §13.1 answer 7) asks that each ship have her own roll. Each reads her own World's
  motion and never another ship's, but a crewed ship's roll stays nought until 84 gives her a
  sea; building her a sea here would reach into 84's World.
- **Plainly:** the owner's rule speaks of the lee port. The same arithmetic covers the weather
  side, whose dip is the roll less the heel. On today's files it needs a roll 20° beyond the
  heel, so it moves nothing; it is said for the lead.

*Since L2 (2026-10-31), as built and measured:* `shot.lee_port_shut` is called, by `ports.update`.
`_crew_scenario` now stands at `world/crews.py:263`, its `sea=False` unconditional, so a crewed ship
reads a roll of nought everywhere today: the cutter of `merchant-cutter.yaml` rolled 8.28° while the
crewed hulls round her had no sea and no motion. The player's ship reads her own roll only where her
World keeps a sea; the first action, the encounter and the convoy keep none. So L3 reaches the player's
ship in a World that keeps a sea, and nobody else until 84 mends it. The rule drops the cosine, as
above; a port truly turned about the waterline shuts a little sooner (the cutter 14.1° for 14.7°, the
frigate 18.5° for 19.7°): left as this section binds it, for the lead.

*Since L3 (2026-11-05), as built and measured:* `ports.roll_in_the_dip` returns `float(firer.roll_deg)`,
and nothing else of the rule moved. The roll is the amplitude this section asks: `Motion.roll_deg`, the
degrees she rolls to each side, relaxed toward what the sea gives on her heading with a time constant of
90 s (`physics/motion.py`, `MOTION_TIME_CONSTANT_S` and `Motion.tick`), never signed and never the angle
of the moment, given the battery by `action._firer` (`combat/action.py:214-227`). A crewed ship still reads
nought at this head (`_crew_scenario` at `world/crews.py:263`, `sea=False` at :284): in `merchant-cutter.yaml`
after ten minutes the player's cutter rolled 7.82° and her two crewed hulls had no sea, no motion and a
roll of 0.0. Of the 46 shipped scenarios 36 keep a sea and 24 of those arm the player's ship (the frigate
in 20, the cutter in 3, the merchant brig in 1); the first action, the encounter, the two convoys, the
squadron, the leak and the exercise keep none. **The weather side does move**, against "a roll 20° beyond
the heel" above: the small ships roll far more than they heel in a seaway, the cutter 17-23° on the beam
at 15-20 kn, so her weather ports shut in a band of wind: in the sea a scenario opens on, at 17.5 to 20 kn,
on the beam at about 17.5 alone (at 18 kn steady, heel 9.5° and roll 22.9°, they stand open) and with the
sea abaft her beam to 20, at 2-8° of heel; at 12.5 to 17.5 kn in a sea fully risen; none from 22.5 kn in
either, where her heel outweighs the roll. The privateer's shut with the sea on her quarter and not on the
beam, the long tom's at 20 to 27.5 kn (17.5 to 22.5 fully risen) and the letter of marque's at 20 to 30
(15 to 27.5 fully risen, and then on the beam as well at 17.5); the merchant brig's at 25 to 27.5 (22.5 to
25), on the beam at 27.5 alone; and in a sea fully risen the brig's at 22.5 kn with the sea on her quarter, and the 64's and
the razee's at 25 to 30 with the sea on her bow or quarter, never on the beam. Measured in the tuning
notes, "The lee ports with the roll".

*Since L3's reviews (2026-11-05):* **a port of no side** (a chaser on the centre line; no file carries one)
takes the roll alone, for no heel is toward it: under the one line it took the weather side's arithmetic,
the roll less the heel, so that a roll shut it upright and heeling her either way opened it. At L2, with no
roll, both give nought. At this head the lines cited above stand at: `_is_lee` `combat/guns.py:1151-1159`;
the roll `combat/action.py:220` and the half-beam :223 (`_firer` at :214-227); `ship.extra["motion"]`
`core/world.py:890`; `PER_SHIP_FIELDS` `world/hulls.py:62`; `_crew_scenario` `world/crews.py:263`,
`sea=False` at :284. `PORT_SHUT_M` and `lee_port_shut` stand where cited.

*Since the hold (2026-11-06, the lead's ruling, the owner leaning to it):* **opened again** when the sill
lowered stands `PORT_REOPEN_M` clear of the shut line, as above, **and** the sea has kept from the sill
`ports.PORT_HOLD_S` (60 s, judgement, for the gate's playtest, J1): the six inches are the physical
criterion and the minute the gun captain's. The hold counts from the last tick the sea was at the port's
sill (its sill lowered within the foot), kept a gun on the battery (`Battery._sea_at_sill`, a class
default), so a sea again within the minute starts it afresh, and a port opened and shut by a later sea has
a new minute; the shutting is at once, as before. `ports.update(battery, firer, tick)`, the tick passed
from `Battery.tick`. A port shut in a save made before the hold has no tick: its minute counts from the
first tick the rule reads it. The 3° margin in heel was put aside: it would make the reopening a different
physical thing from the shutting. Measured in the tuning notes, "The lee ports held a minute".

### 7.2 The wiring (B8 fills stage 0's hooks)

- `ports.update(battery, firer)` (since the hold, `ports.update(battery, firer, tick)`), once a tick at the head of `Battery.tick`: each port gun's
  state against the rule's two lines, kept in `Battery._shut`. The log, once a change of state a
  deck and side: `guns.ports_shut` ("The lee lower-deck ports are shut, the sea at their sills")
  and `guns.ports_opened`, the deck named by its word.
- `wants_work`: a shut gun is not wanted run out; a gun run out when its port shuts is run in
  (judgement: the lid lowered on a gun housed). Loading goes on; a loaded gun stays loaded.
- `_fire`: a shut gun does not fire; one asked for by name is dropped with a line ("The No. 3
  larboard gun's port is shut; the sea is at its sill.").
- The guns' reading (`api/action_readings.py:548-`) says "ports shut" while any are.
- **The far fight** (`combat/far.py:97-121`) is untouched: a far ship has no heel. The far fight
  is 74's.
- **Pace:** a sine and a compare a port gun a tick; truth 51 and the crewed floor are measured
  after L2.

*Since L2 (2026-10-31), as built:* three things this section does not say, for the lead to rule, each
measured in `docs/dev/TuningNotes.md`, "The lee ports on the heel alone":
- **The log's gate.** A line is said only while a gun of that deck's side is cast loose, at the shutting
  or at the casting loose with the port shut already; `_shut` and the reading go on with the guns
  secured. Said on passage as well, it moved the station's lee shore from 1,561 lines to 1,563 and her
  gale from 1,722 to 1,724, where §7.3 and §16.1 expect only actions to move. So `at the lee ports
  shut` does not fire on passage with the guns secured, and chapter 11 of the primer says so.
- **A shut port silences its own gun and no other.** A division all behind shut ports passes its turn
  (the turn held, 30 minutes by divisions gave the cutter 1 round for 34 as they bear); the word for a
  broadside all behind them is dropped with a line, as a gun named is; a gun that loads behind a port is
  not timed for the drill.
- **A deck's side counts as shut** from its first port shut until its last has opened, so the log says
  one line and the reading gives the count.

The pace, on this machine: 1.2 to 1.4% alone and 1.3% crewed, taken back by `ports._least_dip`, one
compare a tick while no port can shut, so that neither figure now stands above the noise. The floors are
the lead's on the build machine.

*Since L3 (2026-11-05), for the lead:* three things of the wiring the roll brings out, each reproduced and
measured in `docs/dev/TuningNotes.md`, "The lee ports with the roll": the first left (§7.1's own figure),
the second mended at L3's commit (package 75's own words), the third left (outside its files):
- **The ports work gun by gun in gusts.** `PORT_REOPEN_M`'s six inches is 1.6° of heel at the frigate's
  lowest port and 3.1° at the cutter's, less than a gust swings her, and the roll lowers her shut heel into the band
  the gusts sweep: an hour engaged in gusts with the sea on her beam gave the frigate at 21 kn 46 changes
  of port over 13 guns, the shortest 6 s (none at L2), the brig at 17 kn 24, the 64 at 17.5 kn 43 (12 at
  L2), while the log said two lines or none, a deck's side being one line from its first port shut to its
  last opened. A dwell (a port held shut a minute) or a margin in heel would steady them; either changes
  §7.1's figure. *Ruled 2026-11-06 by the lead, the owner leaning to it: the dwell, built (§7.1's note since
  the hold).*
- **The words `the lee ports shut` and `the lee ports opened`** (`api/practice_readings.py:329-330`) went by
  the line's kind alone, so they answered the weather side's line as well, which L2 never said, and a book
  written to them acted on the wrong side. Mended at the commit: a test on the line's `lee`
  (`d.get("lee") is not False`), so the weather's line answers neither. Two words for the weather's line
  are proposed, not added (new served words, the lead's).
- **The replies** of `engage` and `fire` behind a side all shut (L2's items) come now with little heel and
  with both sides shut at once: "the guns to fire as they bear" and nothing fired, and "no gun of it is
  loaded and run out yet" two seconds before the port's own line.

The pace since L3: the roll's read in the one compare, and §7.2's own cost wherever the roll keeps a port
shut, 1.8% of the frigate's tick in the station's gale; the reviews' test of a gun's side adds 0.1 to 0.3
microseconds a tick to the loop it guards.

### 7.3 The steps and the proof

| Step | Change | Pins expected |
|---|---|---|
| L1 (= SW-2) | the sourced sills and the profile in every file | none: no reader yet |
| L2 | `ports.update` on heel alone (the roll held at nought) | any action whose firing ship heels past her new shut heel with that side engaged |
| L3 | the roll's amplitude added | any action with a sea, on the player's ship |

- **The candidates**, run at the commit before L2, at L2 and at L3: truths 7-133 onward (the
  first action, the frigate's actions); 7-161 to 7-171 (86's); the privateer schooner's truths
  (`tests/test_known_truths.py:9176` on); `tests/test_pivot_gun.py`, `test_practice*.py`,
  `test_magazine.py`, `test_ordnance.py`.
- **What the measures say:** the most heel while firing in the first action was 2.7° (the
  cutter) and 6.2° (the *Renard*), and on the gate's whole day the frigate's 4.0° (Bel §6.1
  P6, observed): below every new
  shut heel, the lowest the privateer's 10.2° and the cutter's 13.9° (first written: but the
  privateer's 11.6° and perhaps the brig's 12-16°). The movers, if any, are
  expected in the privateer's and the cutter's actions (first written the privateer's and the
  brig's), and under L3 in a sea (judgement).
- **For each moved pin** the tuning notes give the old figure beside the new, the reason, and
  **the bisection**: the commit that moves it (L2 or L3); then, within L2, the same run with the
  gate on and the file's old heights (a scratch copy, never committed), which separates "the
  gate" from "the sourced sill".

*Since L2 (2026-10-31), as measured:* the lowest shut heels on the drawn hulls are the letter of marque's
10.5°, the 64's lower deck's 10.6°, the long tom's 13.5°, the razee's 14.5°, the cutter's 14.7°, the brig's
17.5°, the merchant brig's 18.2° and the frigate's 19.7°. No truth, action or trial moved at L2: no
candidate reaches the gate with her guns cast loose, the most heel cast loose among them being the *Renard*'s
6.32°. Two pins moved, stage 0's own hook tests, and both are the gate's and not the sourced sill's. The
quoin silences a lee gun before its port does: the cutter's carronades fall short at two cables from 8.5°,
about 18 kn under plain sail, against her first port at 14.7°, 24.5 kn (the tuning notes, "The quoin before
the port").

*Since L3 (2026-11-05), as measured:* no truth, action or trial moved. The candidates as L2 widened them
(truths 7-133 to 7-342 and 7b-114 less the pace truths, now 129 with package 82's three, and the pivot,
practice, magazine, ordnance, profile and lee-port files): 525 passed on a clean archive of 1238bedf, 545
on the tree at the build and 546 on the final tree after the reviews (their line of 7-190 that its rows
are every armed file), no test changing its outcome; the captain's trials 3 failed and 4 passed on both with the
same digests; the whole logs of the first action, the encounter and the station's lee shore and gale the
same line for line and digest for digest, the frigate's ports shut by the roll for most of both trials'
twenty hours with her guns secured, so that the gate says nothing. Two pins moved, L2's own
`test_the_roll_is_held_at_nought` and, with the reviews' mend of the word upright (a port shut with no heel
said by its side's name), the last line of L2's chaser test; the bisection is the commit itself, L2 against
L3. No scripted action keeps a sea, so the expected movers have no pin; but the blockade's evening (the
*Hortense*'s sortie at 22:00 into the gale's 5 m sea, the frigate rolling 22.5° with 11 of her 20 lee port
guns shut by the rule), the naval cruise (the *Palinure*) and the station-stranger trial put an enemy before
the player's frigate in a World that keeps one, where only she rolls, and no pin plays them. Measured
instead, the roll is the bigger half of the dip for the small ships: with her side to the sea a scenario
opens on, the cutter's lee ports shut at about 12.6 kn under plain sail (24.5 on the heel alone) and her
weather ports at 17.5 to 20 kn (on the beam at about 17.5 alone), the privateer's at 12
to 13 kn, the brig's, the merchant brig's and the 64's at 17 to 18, the razee's at 19.5 and the frigate's
at 21 (about 29). The quoin's figures do not move (it reads the heel), but in a seaway the port comes
before it: the cutter at 15 kn has her lee battery shut with her shot still carrying two cables, and fires
her weather battery as before (the tuning notes, "The lee ports with the roll").

## 8. The sub-types as fits and roles (B8, SW-4)

### 8.1 What a sub-type is

A sub-type is a description, which names a file (`world/ships.py:163-204`). It gains two
optional words, written **in the file's own `ship.descriptions`** by the generator: `fit`, the fit
a far ship of it carries when the scenario names none, and `roles`, the roles a scenario may give
her, the first the one the intent rules give. A scenario's far ship may say `role:`; it must be
one of her description's roles and of `ROLES` (`world/captains.py:133-141`), or the load refuses
it. "In their reasonable degrees" is that bound: the fit among her file's fits (and `unarmed`),
the role among her description's, the nation, colours and intent as now. A test proves every
description's fit is a fit of its file. A far vessel takes her description's `fit` only where
it is not her file's default: `Vessel.to_dict` writes a non-empty `fit`
(`world/ships.py:974-975`), so a default set on every far frigate, brig-sloop, cutter or
privateer would move their pinned forms with no change in their guns.

*As built (SW-4, the world side, 2026-11-06):* stage 0 laid the refusal where she is made
(`ships._role_of_spec`, from `vessel_from_spec`); the world side refuses it at the scenario's load as
well (`scenarios.load_scenario`, the same words with the file and the ship's place: "'kings-ship' is
no role a merchant brig takes; her file gives a merchant brig the roles merchant, packet, indiaman."),
so a role outside her description's or the captains' never reaches a World. "The first the one the
intent rules give" is built for the four new rows alone (`brains.SUB_TYPE_ROWS`): where the intent's
kind names no role (a letter the packet's, prizes the privateer's, a ground the fisherman's, a convoy
the commodore's) a revenue cutter sails the revenue's book, a hired armed cutter the cruiser's, a
coasting cutter the merchant's and a privateer lugger the privateer's; the rows before them keep the
rules they had (a cutter in trade the merchant's), so that no far ship's book moves (the lean of
this section's sentence, built; for the lead to strike if the rows are to take their roles only by
`role:`).

*As built (SW-4, the reviews' mends, 2026-11-06):* the same rule holds for her crewed captain: her
description's first role is carried in at the promotion (`Captain.sub_type_role`, from
`brains.sub_type_role`; a class default `""`, so that every other ship and every older checkpoint
reads as before) and `captains.role_for` takes it after the scenario's `role:` and where the intent's
kind names none, as her far brain does. Before it, a world order changing a crewed revenue cutter's,
hired armed cutter's or privateer lugger's intent left her far brain's role hers and dropped her
crewed captain's to the merchant's book. One role is refused in the singular ("her file gives a smack
the role fisherman."), where it read "the roles fisherman".

*The lead's ruling (2026-11-09, 22:56 UTC, on B2b's rows' roles; confirmed 2026-11-10, 02:25 UTC):*
`brains.INTENT_RULED_ROWS` is the rule and stands as built at B2b. The eight rows sailed before
package 75 (the frigate, the schooner, the privateer schooner, the cutter, the brig-sloop, the
merchant brig, the lugger and the smack) keep the intent's rules they had, so that no far ship's book
moves; every row that files roles and is none of them sails by its first role where the intent's kind
names none: the four sub-types above (`brains.SUB_TYPE_ROWS`) and every whole file added since, the
*Prince de Neufchatel*, the bilander and the 74. The lean of this section's sentence ("the first the
one the intent rules give"), reconciled at B2b with the intent's rules for the older rows, is so the
lead's ruling and no longer a builder's reading.

### 8.2 The table

| Description | File | Fit (default) | Roles | New |
|---|---|---|---|---|
| frigate | frigate-36 | amazon class 1795 | kings-ship, commodore | words in the file |
| brig-sloop | brig | diligence class 1796 | cruiser, kings-ship, commodore | words |
| merchant brig | brig (merchant-brig proposed, §8.4) | merchant, if §8.4 is ruled in; else none (`brig.yaml` has no merchant fit) | merchant, packet, indiaman | §8.4 |
| schooner | topsail-schooner | unarmed | merchant | words |
| privateer schooner | privateer-schooner | long tom | privateer | words |
| cutter | cutter | carronades | cruiser, kings-ship | words |
| revenue cutter | cutter | long guns | revenue | row, **role** |
| hired armed cutter | cutter | long guns | cruiser | row |
| coasting cutter | cutter | unarmed | merchant | row |
| lugger | lugger | unarmed | fisherman, merchant | words |
| privateer lugger | lugger | gun lugger 1795 (§9.1) | privateer | row |
| smack | smack | unarmed | fisherman | words |
| armed Indiaman | none in 75 | — | indiaman | **role** |

The new rows and their lookout words ("a revenue cutter", "a hired cutter", "a hired armed
cutter", "a coasting cutter", "a privateer lugger") go into `world/ships.py` at the boundary after
B1's merge. Rank 1 each in `SIZE_RANK`. "revenue" is already a man-of-war word
(`captains.py:190-198`), so a privateer keeps away from a revenue cutter made out. The new ships'
descriptions are their own designs' (D15, D16).

*As built (SW-4, the files' side, 2026-11-06):* `gen_ships.Builder.descriptions` takes an entry of
(key, rig, what, note, fit, roles), writing `fit` and `roles` only where given, so the files without
them move no byte. Every row of the table whose file exists carries its fit and roles in that file:
the frigate's, the schooner's and the cutter's descriptions land in their own files, where the index
alone had held their words (the index's words copied, so nothing served moves); every existing row's
fit is its file's default, so no far ship's pinned form moves (§8.1's last sentence, as wired at
stage 0). The four new rows (the revenue cutter, the hired armed cutter, the coasting cutter, the
privateer lugger) are written in their files with their rig, note, fit and roles and **no `what`**:
no design gives the glass words of a revenue cutter, a hired cutter or a coasting cutter made out,
so `description()` will take them from the index's row, which the second pass writes and the lead
words (for the lead). Their fits are not their files' defaults, so a far ship of each will carry it.
`brig.yaml` keeps its two descriptions, the merchant brig's with no fit or role (the shared design's
§4.4: the pair kept); `merchant-brig.yaml`'s carries `merchant` and the roles merchant, packet and
indiaman. The roles `indiaman` and `revenue` are written though `captains.ROLES` has them not yet:
until the second pass adds them with their books, a far ship's `role:` naming either is refused in
words, and `tests/test_subtypes.py` lets the two stand beside `ROLES`. The brig-sloop's `what` is
now "ten ports a side" (RMG ZAZ4491, read), in her file and in the index's copy (`world/ships.py`).

*As built (SW-4, the world side, 2026-11-06):* the four rows are in `DESCRIPTIONS`, each after the
plain row of her file (so that `size_of_file` and the player's shadow, which take a file's first
row, still find the cutter and the lugger), with their words in `_DESCRIPTION_WORDS` ("a revenue
cutter", "a hired cutter", "a hired armed cutter", "a coasting cutter", "a privateer lugger"; a
qualified "a French privateer lugger" takes the row by its tail, as before) and rank 1 each in
`SIZE_RANK`. The glass words (`what`): the revenue cutter's "a revenue cutter", the lean of this
section's own sentence (a privateer keeps away from a revenue cutter made out only if the words she
is made out by hold "revenue"; measured in `tests/test_subtypes.py`: the French privateer lugger runs
from her at nine minutes, and chases on after the hired armed cutter); the hired armed and the
coasting cutters' "a cutter" and the privateer lugger's "a chasse-marée, three-masted under lugs",
their files' plain rows' words, since no design words them otherwise (for the lead, with the first
pass's candidates). No shipped scenario, world order or business table names a trader cutter (the
cutters at sea are the Navy's Lark and Sparrow, the mail's Swift, the privateer Renard and the tender
Raven, and `data/business.yaml`'s `trader_kinds` draws none), so "a trader cutter takes coasting
cutter" moved no word of the data; no rule rewrites a scenario's "cutter" in trade into one.

*As built (SW-4, the reviews' mends, 2026-11-06):* **"A privateer keeps away"** held at far detail
only. "A revenue cutter" is the first class-1 description whose words hold a man-of-war word, so she
never overmatches a privateer of her class, and the privateer's way out of `evading`
(`{from: evading, on: enemy in range, to: engaging, unless: overmatched}`) took a crewed privateer
lugger within her engaging distance of an enemy's revenue cutter from evading to engaging and back
every minute, beating to quarters and securing the guns by turns (27 changes of state in thirty
minutes; the revenue cutter's copy of the row, 13 against a French revenue cutter). A row's `unless`
may now name several stimuli, any of which holds it back (`captains.Transition.unless_any`; one
stimulus stays the word it was, so every older row and every pickled one reads as before), and the
two books' row reads `unless: [overmatched, man of war near]`, the privateer's `engage_nm` in its own
words ("unless she is overmatched or a man of war is near"): she stays evading (three changes, the
last to evading at seven minutes). `data/captains/privateer.yaml` is not this step's file; its one
row is mended here, the fault being this step's to reach (for the lead). **"The revenue cutter"**,
which the `ship:` world order takes, took the cutter's row by its last word, with the cutter's guns
and the merchant's book: `description_key` now tries the whole of the words after the article first,
so each sub-type is found by "the" as by "a", and "the frigate" and "the brig-sloop", refused before,
load. **Left, for the lead** (none of it this step's files): a crewed coasting cutter is served as "an
armed cutter" that "carries no guns" (`readings.ship_class_words` reads cutter.yaml's era note, "H.M.
armed cutter"), with the King's cutter's company of thirty, which a fit cannot change (the fault
§8.4 cured for the merchant brig: her own file, or the departure recorded); a revenue cutter's words
say "a merchantman of Britain" (`readings.ship_words`' service map has no `revenue`), and hailed she
answers from the merchant's table with a home port, a voyage and "in ballast", and heaves to when
hailed (`data/captains/hail.yaml` has no `revenue:` answers).

### 8.3 The two new roles

- **`indiaman`** (`data/captains/indiaman.yaml`): the merchant's book with the figures of a ship
  that fights when brought to: `yields_when_caught` false, `engage_nm` 1.0,
  `engage_range_cables` 4, `morale_start` 0.65, `strike_below` 0.25, `engage_side` weather,
  `board_odds` 0 (all judgement against `merchant.yaml`). The accounts: Dance's China fleet
  against Linois, February 1804 (James vol. 3 pp. 249-251); the *Windham*, *Ceylon* and *Astell*,
  July 1810 (vol. 5). The brief: an Indiaman is not a merchantman who strikes at the first telling
  broadside. **Plainly:** no Indiaman hull is in this package. The role is built and proven on the
  merchant brig's hull (truth 7-191); Steel 1805's East India bodies (OCR `:27842-28075`) are a
  later ship's.
- **`revenue`** (`data/captains/revenue.yaml`): the cruiser's book, with every lugger, smack and
  coaster in reach investigated and spoken, a privateer of her size engaged, a man of war hauled
  off from, no blockade station. Thresholds judgement. **Plainly:** the smuggler and the search
  are not modelled, so the role differs from the cruiser's in whom she speaks.
- `ROLES` and `ROLE_SERVICE` (`world/service.py:54-`) gain both. `tests/test_captains.py:87` and
  `:134` run every book on the four ships, and `tests/test_service.py:73` asserts the two sets
  equal; both must pass.

*As built (SW-4, the world side, 2026-11-06):* **`indiaman.yaml`** is `merchant.yaml` line for line
but its head and the seven figures above (`board_odds` the merchant's nought already), each with
its source: Dance's China fleet read at James 1837 vol. 3 pp. 249-253 (the line lying to all night at
quarters, p. 251; borne down in line ahead and engaged forty-three minutes until Linois hauled off,
p. 252; 30 to 36 guns, no crew over 140, p. 253), so the account runs to p. 253 and not p. 251; and
the *Ceylon*, *Windham* and *Astell* at vol. 5 pp. 132-136 (800 tons and 26 guns, some 250 troops each,
five hours against two frigates and a corvette, the *Ceylon* striking with her guns disabled and the
water gaining, the *Windham* with nine guns dismounted, p. 135). Her books and transitions are the
merchant's: she hauls off from a hostile stranger as he does, and fights when brought to.
**`revenue.yaml`** is `cruiser.yaml` with four differences, each judgement: no `friend made out` row
from `investigating a stranger`, so that a friend she closes is spoken before she lets her go (every
lugger, smack and coaster within `investigate_nm` among them; the cruiser lets a neutral go by her
colours, measured: a Danish brig at two minutes, never spoken, where the revenue cutter speaks her at
thirty-two); `man_of_war_nm` 6 and the privateer's `man of war near` rows to `evading`, before each
state's `enemy in range`; no `stations:` table, so the world's business puts her on no blockade
station; her `investigate_nm` the cruiser's ten miles. **Plainly**, in the book's head: the smuggler
and the search are not modelled. **Service:** both are the merchant's in `ROLE_SERVICE` (an
Indiaman the Company's, a revenue cutter the Customs' or the Excise's, neither under the Admiralty's
Regulations), which is what the merchant brig's and the cutter's wardrooms give without a role, so
that the service of neither file moves (judgement, for the lead). `captains._doctrine`'s cache holds
sixteen books where it held eight, the roles being nine now. The role sets keyed by name elsewhere
(the hail's tables, `signals._ROLES_WITH_TABLE`, `regimes._MAN_OF_WAR_ROLES`, `squadrons._ARMED_ROLES`,
`orders.HAND_PEACEFUL_ROLES`, the readings' service words) are not widened: an Indiaman reads as a
merchantman there, and a revenue cutter answers a hail as a merchantman and keeps no private signals
(for the lead).

*As built (SW-4, the reviews' mends, 2026-11-06):* the revenue cutter's way out of `evading` takes the
privateer's guard, `unless: [overmatched, man of war near]` (§8.2's note), the one row of hers that
differs from the cruiser's beyond the four above; her book's head names her long guns as Sherbourne's
own in the Customs' service (`docs/design/VesselCandidates.md`; the kit's manual), where it had them
"the hired cutters'" and her description's note said no source for her guns was in hand. The
Indiaman's book is the merchant's line for line but its head, the seven figures and one comment
brought true to her own (an enemy "within a mile", her `engage_nm`, where the merchant's says three
cables).

### 8.4 Found on the way: the merchant brig sails the brig-sloop's guns (for the lead)

`DESCRIPTIONS["merchant brig"]` names `brig.yaml` (`world/ships.py:187-191`), whose one fit is
sixteen 32-pounder carronades and two 6s with 121 men. So every far merchant brig carries the
brig-sloop's broadside in the far fight (`combat/far.py:97-121`) and musters 121 crewed.
**Proposed, for the lead's ruling before it is built:** the description sails `merchant-brig.yaml`
(the same hull and rig byte for byte, so the same polar), with her 16 men and four 6s;
`SHADOW_FILES` (:283) becomes redundant; a trader cutter takes "coasting cutter". It moves every
pin with a far or crewed merchant brig (the convoys, the trade trials) and
`tests/test_ships.py:103`, each old beside new on its one commit. If ruled out, the table keeps
`brig.yaml` and the fault is recorded. **The packet:** a packet fit on the merchant brig (a few
long 6s, judgement) is cheap, but her company of 16 is short of a packet's (memory, about 28,
UNVERIFIED) and a fit cannot change a complement (`FIT_KEYS`, `schema.py:215-223`); the lead may
prefer to leave the packet's description for her own hull.

*As built (SW-4, the files' side):* §8.4 is ruled in (the lead, 2026-10-29: "ruled as §8.4 proposes,
built by its owner before the brig's phrases are next touched"). This pass writes the merchant
brig's fit and roles into `merchant-brig.yaml`; the index's file for the description, `SHADOW_FILES`
and the trader cutter's "coasting cutter" are the world side's, the second pass's, with the pins
they move. No packet fit is made: a fit cannot change a complement, so the packet stays one of the
merchant brig's roles and her own description waits for her own hull.

*As built (SW-4, the world side, 2026-11-06):* `DESCRIPTIONS["merchant brig"]` names
`merchant-brig.yaml`: her polar and her masthead are the brig's to the figure (`tests/test_ships.py`),
her far fight's side two 6-pounders of her four and her company 16, where the brig-sloop's file gave
eight 32-pounder carronades and the two bow 6s and 121. `SHADOW_FILES` is removed: the player's
shadow takes her words by her file's first row, which for `merchant-brig.yaml` is now the merchant
brig's (her words as before; her shadow's file her own, where it was the brig's, with the same polar
and masthead). An old checkpoint, save and replay with a far and a crewed merchant brig, written at
5dd7d67a (the base, before the step; the reviews' run, read again on the final tree), all load and
run on to the base's own continuation (the tuning notes, SW-4): the pickled ships keep the brig's
file they were made with, and the replay makes them anew from their own (§16.2).

## 9. Every file's armament, bill and marines (B8, SW-4)

### 9.1 The topsail schooner, the lugger and the smack

`armament.default: unarmed` (stage 0) lets each carry fits for the editor and sail unarmed:

| File | Default | Fits (the type's records) | Bill |
|---|---|---|---|
| topsail-schooner | unarmed | "letter of marque": *Lynx*'s six guns and forty men (Chapelle p. 82; the long 6s judgement); "musquidobit 1813": eight 18-pdr carronades and two 6s (Winfield 1793-1817 p. 335; her naval company of 50 against the file's 40, said in the note) | trimmers by station, helm 1, powder 1, filling reckoned, small arms and boarders as the privateer's |
| lugger | unarmed | "gun lugger 1795": *Éclair*'s three guns (ZAZ6306's caption; the calibre's second digit unread, judgement until the image is read) | her stations, judgement |
| smack | unarmed | "culloden 1746": two small long guns (Charnock vol. III p. 274; calibre judgement) | judgement for eight men |

No battery is made from an unarmed default, and a ship with no guns never engages (70).
`tests/test_ships.py:146-158` pops the armament and the bill from both schooner files, so its
claim stands. To measure: a scenario that beats to quarters in an unarmed schooner meets the
file's bill in place of the reckoned defaults (`crew/quarters.py:111-112`).

*As built (SW-4):* the three files sail unarmed by default with the fits above. **The schooner:**
"letter of marque" is the privateer's own fit, built once for both files (Chapelle p. 82, "the Lynx,
6 guns and 40 men", the day in April 1813 on p. 81 and her seven ports on p. 83; p. 98, she "only
carried six guns"; the long 6s judgement on p. 54's American preference for the long 6 and 9; its
four swivels the privateer's judgement); "musquidobit 1813" puts the two long 6s in the foremost
ports, the plate's 7th, and the eight 18-pounder carronades in the plate's ports 6, 5, 4 and 2,
numbered from aft as `pages-chapelle-fig17.md` §6.3 and `hull_schooner.PORTS` number them (x +8.4,
+4.81, 0.0 and −7.5; the 2nd, 3rd, 4th and 6th from forward), its 3rd beside the main mast and its
1st, aftmost, left empty; on the file's existing triples, so no triple is new: +8.4, 0.0 and −7.5
the other fits' places, +4.81 the plate's own port 5, where no other gun stands, and the 6s at
+10.5 the long Tom's carronades' place (the ports judgement); a King's fit, its exercise charges 2.
Chapelle p. 98 gives the Mosquidobit and the Lynx six guns each, as the privateers' list has them;
the fit is the Navy's arming of her (Winfield p. 335), said in its note. Her bill is the privateer's trimmers (four, three and four),
helm 1, powder 1, `filling` reckoned, small arms 8 and boarders 26. **The lugger:** the caption's
calibre is read 18, probable (`pages-zaz6306.md` §2.1, read after this table was written), so three
long 18-pounders; her sheet has no port, so the three are rail guns at the waist rail (the note's
§6.4 pick and §5.1), a pair forward of the main mast and the third abaft it to starboard (judgement:
three guns do not divide between two sides); ten men a gun by the gun's rule, thirty against her
company of thirty, said in the fit's note; her bill two forecastlemen and two of the afterguard,
helm 1, powder 1, small arms 6 and boarders 20 (the King's cutter's of thirty), `filling` reckoned.
**The smack:** two long 3-pounders (the table's smallest; calibre judgement), one a side over the
rail abaft the mast and the well; no trimmers, helm 1, powder 0, no small arms or boarders,
`filling` reckoned. A rail gun is named by the engine as a swivel (`Gun.name`, "the No. 1 starboard
swivel") whatever its kind, which the lugger's and the smack's long guns are not (for the lead).
Beating to quarters in the three unarmed ships now meets the file's bill (`tests/test_subtypes.py`;
the measure in the tuning notes).

*Found at the reviews (SW-4, 2026-11-06; for the lead, not this step's files):* the engine crews and
counts a rail gun as a swivel throughout, so the two fits cannot fight as their records say. Each
rail gun has its own crew on its own side (`Gun.pair_key`), where a broadside's pair shares one: the
gun lugger 1795 at quarters mans No. 1 larboard and No. 1 starboard with ten each and No. 2 starboard
with none ("Not hands enough for every gun: the swivels stand unmanned"), and the Culloden smack her
larboard gun with three and her starboard with one, which never loads. The broadside's ready count
(`orders/gunnery.py`, `g.place != "broadside"`) and the enemy's weight (`combat/action.py`) count
every rail gun of both sides: "2 guns ready to go together" for the lugger's one larboard gun, her
broadside reckoned 54 lb where her starboard side throws 36; "fire the swivels" fires her three long
18-pounders. Either the engine made kind-aware (a non-swivel rail gun's pair key `gun:rail.{n}`, its
name "No. n <side> gun", counted on its own side only, the quarters' "the swivels" for swivels alone),
or the two fits built as numbered pivots with arcs by §9.2's rule: the lead's choice, measured in the
tuning notes.

### 9.2 The pivot's arc from its own rig

`pivot_arc_from_rig(b, x_m, margin_deg=5.0)` (B8, in `gen_ships.py`) computes the open arc from
the file's spars, as `Proposal-PivotGun.md` §4.2 proposes: each lower mast's x, the shrouds'
channel abeam and aft of it, the topmast backstays further aft, the stays and bowsprit on the
centreline, and the rail's half-breadth at each from the profile. The channels' lengths and the
backstays' places come from Steel 1794 vol. I and Luce 1866, cited by page; the arc and its
working go in the gun's note. The privateer schooner's pivot takes it. **Plainly:** the brief's
"Dolphin's arc" belongs to HMS *Dolphin* of 1836, which has no file in 75; her arc can come only
from this rule when her file does.

*As built (SW-4):* `pivot_arc_from_rig(b, x_m, margin_deg=5.0)` in `tools/gen_ships.py`. The
channels' places are **her own plate's** and not a rule's: Lynx's sheer plan draws both channels
(`pages-chapelle-fig17.md` §5.10, measured: the fore +5.26 to +8.45 m with four deadeyes, the main
−5.18 to −2.54 with three, her masts' axes +8.26 and −2.60), taken with their masts at the file's
length (`hull_schooner.channels`). Neither Steel 1794 vol. I nor Luce 1866 gives a channel's length
for a vessel of her size (Luce 1866 pp. 97-98 takes the channels' length and the deadeyes' places from
the ship's own draft); Steel gives the backstays' place, in the after end of the channel or in a
stool abaft it (vol. I pp. 199-200, 206, the word on p. 206 garbled in the held OCR and read as
pp. 199-200 have it, a reading the generator's comment says so; p. 176, STOOLS). So the arc opens at the fore channel's
after end (the fore topmast backstays) and shuts at the main channel's fore end (the foremost main
shroud), each at the rail's half-breadth there, five degrees each way (judgement), whole degrees
(judgement). From the pivot at +2.6 m: 57.0° and 146.2°, so **62 to 141, where the owner's arc by
eye was 60 to 140**; `tests/test_pivot_gun.py`'s two pins and her standing comparison moved old
beside new. The rule and its sources are in the gun's note; the bearings it computes are in the
generator's report, by the lead's ruling on computed figures (2026-10-29, item 2). A file whose
module gives no channels has no arc by this rule: it refuses in words.

### 9.3 The fillers as posts: left to 77 (the lead's call)

**Plainly:** against the brief item 5's "the fillers as posts where 73 or 86 left them as a
judgement", by the brief's own "77's unless 75 takes them first": making the gunner's crew and
the quarter gunners posts moves every armed ship's muster draws and quarters (practice and
resupply's decision 5), muddies the lee port's bisection, and belongs with the 74's bill by deck
and 77's evolutions. Each new file's bill writes `filling` by Falconer's rule (`filling_party`,
`gen_ships.py:3665-3669`; for the razee and the 64 it gives the Regulations' quarter gunners, 11
and 16: Indf §5.4), and the new wardroom files name the gunner's crew in their outlines.

### 9.4 The marines

The kit is the nation's already (`data/nations.yaml`; `Nations.marines_kit_of`,
`world/nations.py:149-158`): the *Neufchatel* under American colours takes the basic kit, the
74 and the razee the British. The detachments are each file's `crew.stations.marines`; the
frigate's 40 and the brig's 20 stay (the existing files are the lead's), their notes gaining the
nearest print (the 44-gun *Doris*'s lieutenant and 50 marines, March 1803: *Naval Chronicle* vol.
IX p. 245; Bel §4.4). The new ships' detachments are their designs' (Indf §6).

*As built (SW-4):* the notes of the frigate's 40 and the brig's 20 gain the *Doris*'s print (*Naval
Chronicle* vol. IX p. 245, the Plymouth report of March 1803, as `Research-74-2026-10.md` §4.4 reads
it); both figures kept.

### 9.5 `privateer-schooner.yaml`: kept beside the *Neufchatel*

The owner's answer on file is against making her a fit of `topsail-schooner.yaml` (the trade
trial: the armed Speedwell made the merchant schooner engage). The *Neufchatel* is another hull,
of 328 tons and rank 2; replacing the privateer schooner would turn every "privateer schooner"
of the scenarios (`convoy-six.yaml`) into a brig of rank 2. What 75 gives her: her profile
(§5.4), her arc (§9.2), her fits from the type's records ("long tom" kept as the owner's loadout,
its note citing the type; "letter of marque" re-cited to *Lynx*'s six guns and forty men), and
her PROVISIONAL marks off where a figure is now sourced. Her wardroom file stays absent: one
would bind outlines where none bind today, and move her pins.

*As built (SW-4; its citation mended at the reviews, 2026-11-06):* "long tom" kept as the owner's
loadout and default, its source and note citing the type faithfully, and the type leans against
it at her size: Chapelle p. 54, "The pivot gun was used mainly on gun-boats and on a few 1-gun
privateer schooners. The larger vessels seldom used it", the long Tom more often on a broadside
carriage shifted where needed; p. 55, none of the privateers of the larger class with a way to
mount one above their high bulwarks (*Lynx* "has high bulwarks", p. 83); p. 67, the pilot-boat
privateers of fifty to seventy-five feet with one long gun, a pivot or a carriage gun; p. 83, her
draught's full rating twelve or thirteen guns "including a traversing piece". So the pivot stands
on the owner's ruling (2026-10-25), recorded as such, and not on the type's record (the first
pass had quoted p. 54 without its "1-gun" and cited the pages for the pivot). "Letter of marque"
re-cited to *Lynx*'s six guns and forty men (pp. 81-82; her seven ports p. 83). The PROVISIONAL
marks are off the file's head, its era note and description and the figures now sourced (the two
fits' counts, the pivot's arc) and off the long Tom as the owner's ruling; they stay on the
judgements 75 has not sourced (the four carronades, the swivels, the bill's trimmers, small arms and
boarders). No wardroom file.

## 10. Table No. 29 (B8, SW-1)

**The table** (the Regulations 1806, 1808 printing, Table No. 29, read on the page image; the OCR
has its title at `docs/references/admiralty/regulations-and-instructions-1808-ocr.txt:27498-27502`
and lost its figures). Service charges, cylinder powder, one shot:

| Guns (pdr) | 42 | 32 | 24 | 18 | 12 | 9 | 6 | 4 | 3 | 2 | 1 | ½ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| One shot | 14 lb | 10 lb 10 oz | 8 lb | 6 lb | 4 lb | 3 lb | 2 lb | 1 lb 5 oz | 1 lb | 10 oz | 5 oz | 2 oz |

| Carronades (pdr) | 68 | 42 | 32 | 24 | 18 | 12 |
|---|---|---|---|---|---|---|
| Service | 5 lb 10 oz | 3 lb 8 oz | 2 lb 10 oz | 2 lb | 1 lb 8 oz | 1 lb |

- **Confirmed:** a long gun a third, a carronade a twelfth (`CHARGE_SHARE`, `parts.py:583`).
- **Moved:** the table rounds down where `charge_lb` (:596-599) rounds to the nearest ounce. The
  32-pdr carronade 2 lb 11 oz → **2 lb 10 oz** (the frigate, the brig); the half-pounder swivel 4
  oz → **2 oz**, a quarter of its shot (the cutter's "long guns", both of the privateer's fits);
  the long 32, 10 lb 11 oz → 10 lb 10 oz (the 74's).
- **The change:** `charges.CHARGE_TABLE_LB` filled by kind and calibre; `MAGAZINE_NOTES["charges"]`
  (`gen_ships.py:3680-3687`) and `charges.py`'s docstring cite the table in place of
  "UNVERIFIED". The comment at `parts.py:575-582`, B3's file, already points to `charges.py`
  (stage 0, item 15). The *Indefatigable*'s fits come out the same to the ounce (Indf §5.4).
- **Left out, said:** the two-shot charge (a double-shotted round draws one service cartridge,
  `parts.py:761-773`), the salute's charge, the advice to restrain double shot after twenty
  rounds. Each changes the gunnery's cycle, 77's.

*As built (SW-1, 2026-11-09):* `charges.CHARGE_TABLE_LB` holds the table's eighteen figures under
twenty keys: the guns' row as long guns from the 42 to the half-pounder, its half-pounder as the
swivel, and its 1-pounder for the swivel too (the row names no mount, so its two least calibres
serve both kinds, though no file carries a swivel of a pound or a long half-pounder: the review's
mend), and the six carronades; the page image (IA b22017033_0001, leaf n533) agrees with the reading above figure for
figure. `charge_lb` reads it; a kind and calibre the table does not name keeps its share to the
nearest ounce (`parts.share_charge_lb`, split out of `charge_lb` and said in its docstring and in
`charges.py`'s). **Confirmed:** every figure is a third of the shot for a gun (the half-pounder
too) and a twelfth for a carronade, rounded down to the ounce, and the column's head gives the
third; the long 2-pounder and half-pounder and the 68-pounder carronade lose an ounce too, and a
swivel of a pound three, though no file carries them. **The lead's rule, applied** (the stage 0 read of 2026-10-28, item 1; restated for SW-1 on
2026-10-29): the gate, the generator run with the table serving every file, moved a figure in five
of the eight files, six fits: the 32-pdr carronade 2.6875 → 2.625 (the frigate, the brig), the swivel 0.25
→ 0.125 (the cutter's "long guns", the privateer's "long tom" and "letter of marque", the topsail
schooner's "letter of marque", SW-4's), and the cutter's "long guns" `powder_barrels` 3 → 2. So
the table serves the new ships alone: the eight's fits call `fit_magazine(..., as_filed=True)`,
which writes the shares as filed (`share_charge_lb`) under a note of their own
(`charges_as_filed_note`: the shares, the rule that keeps them, and where the table differs in that
fit, or that it gives each charge the same); every other fit takes the table through `charge_lb`
and the shared `MAGAZINE_NOTES["charges"]`, which cites it in place of "UNVERIFIED". The
*Indefatigable*'s four fits come out the same to the ounce, and her own note gives way to the
shared one (Indf §5.4); the *Neufchatel*'s two calibres the same, her own note kept for Adye's page
beside the table; the bilander's swivel 4 oz → **2 oz** (her one barrel the same: 126 lb filled,
was 148), her own note gone. The 74 takes the long 32's 10 lb 10 oz with no keyword. **Bytes
moved:** no figure of the eight; their eleven charges notes (one to each fit with charges); the
bilander's swivel charge and her note; the 64's and the razee's four notes; the *Neufchatel*'s one
note line, which cites the shares at `parts.CHARGE_SHARE` where it cited `charge_lb`, since
`charge_lb` now gives the table first (the review's mend). The comment above `CHARGE_SHARE`
(`parts.py`) confirms the shares in place of "UNVERIFIED". **The readers of a charge, by the same
rule** (the review's mends): the table reaches a fit only through its file ("read only where a
file asks"). A gun's charge is read from its fit by `parts.filed_charge_lb`: the fit's `charges`,
else the shares as filed. The magazine reads it (`Magazine.charge_of`, `_charges_of`), so a fit
pickled without charges, an old save's from before practice and resupply and so one of the
eight, fills at the shares as a new game from her file does (§16.2; the builder's first pass had
it fill at the table's, the privateer's swivels at 2 oz against her file's 4). The viewer's plume
reads it too (`viewer_guns.served(..., charges)`, package 81's file, passed the ship's fit at
`queries.ship_graph`), so the eight's guns are served their files' charges and the new ships' the
table's (the first pass served the table to every gun, the eight's 32-pdr carronades and swivels
an ounce and two ounces under their files).

## 11. The frigate-36's quarterdeck: corrected (V-g51, V-g82)

Kept, marked INCORRECT against Winfield 1793-1817 p. 143, by the owner's ruling of 2026-10-25; put right
on the owner's words of 22 December 2026 and 1 January 2027 (`Report-Ships-Guns.md`, her places and
every figure, old beside new). What was foretold here of correcting it, by the generator's own rules
(measured by the shared draft):

| What | As the fit has it | Corrected |
|---|---|---|
| Quarterdeck | 8 × 32-pdr carronades (pairs 14-17), 2 × 9 (pair 19) | 8 × 9, 6 × 32-pdr carronades |
| Pieces | 40 | 44, renumbered from 14 |
| Gun crews | 176 | 192 |
| Cartridges; shot | | +474 long 9 and −158 32-pdr carronade; +432 9-pdr and −144 32-pdr |
| Filling party | 10 | 11 |
| Broadside a side, by 70's rule with every chaser | 421 lb (Indf §5.5) | about 416 lb (Indf) |

The truths that would move are 7-133 onward where the frigate fights and 86's 7-161 to 7-171,
and with them the *Indefatigable*'s broadside truth (7-188), measured against the fit as it
stands and saying so; its band holds the corrected figure too. What 75 changes there: only the
quarterdeck's sill and the guns' heights from the profile.

## 12. The scenarios' common ground (B6)

### 12.1 The scenario's nations (for the lead)

`data/nations.yaml` stands at June 1805 (`as_of: 1805-06-01`). **Proposed:** a scenario may carry
`nations: {as_of, wars, letters_of_marque, source}`; the loader validates the ids as `nation:` is
validated (`world/scenarios.py:390-401`), and the World (`core/world.py:703`) replaces the
table's wars and letters with the scenario's. Inert while no scenario carries it. **Plainly:**
`world/scenarios.py` and `core/world.py` are outside the brief's file list, so it is the lead's
to rule; the *Neufchatel*'s 1814 needs it (Britain at war with the United States), and the 74's
1815 and the bilander's 1794 are served by the 1805 table but for Spain. If ruled in, it is laid
in stage 0b. The wars' dates are from memory until checked against James (vol. 1 for 1793-96,
vol. 6 for 1812-15) and cited by page.

### 12.2 The four scenarios

| Ship | Frame | Others | Open |
|---|---|---|---|
| The razee | **D25 open.** Proposed (c), off the Lizard, 20 April 1796, a fresh south-easterly: the *Virginie* chase with *Amazon* and *Concorde* in company (Ind §8.1; Gazette 13887 p. 388; Osler pp. 125-128; the lead's view). Indf §11.2 lays out (a)-(d) and what each needs | the frigate-36 under French colours for the *Virginie*; two frigate-36s as *Amazon* and *Concorde* | D25; D48 against a named fit (§19.2) |
| The *Neufchatel* | an American privateer of 1814 in the western Channel, August, a convoy of four under a brig-sloop working up from the Lizard (plan §3; Neuf §5.1) | 72's convoy | the `nations:` block; her date; her names American (D39) |
| The bilander | an old survivor out of Poole, Falmouth to Plymouth, a summer forenoon of 1793-95, a lugger about (D26) | a "privateer lugger" (§8.2); a trader | the lugger's calibre |
| The 74 | Basque Roads, July 1815, the 1815 fit (Bel §8.3; §13.1 answer 15) | the frigate-36 under French colours for *Méduse* and *Saale*; the brig for *Épervier* | the stand-ins' names and fits |

Each is played by the rules captains at seed 7 under pinned weather (`first-action.yaml:30-48`),
names its fit, and is proven by B6's tests: it loads, round-trips, and sails its first hour. What
is built for the razee before D25 is answered: both files with both fits, the descriptions and
roles, and a test that each sails under rules captains at seed 7 in a world with no named fit
(Indf §11.2).

---

# Part C: the ships designed later

## 13. What is laid for them, and what their designs must settle

Each is designed before her build, by the plan's Phase 3 method (two drafts, judged), from her
note and the answers. Each design is written as `docs/design/Design-Ship-<name>.md` and names her
stage 0, her files, her truths' measures and her pins.

### 13.1 The *Prince de Neufchatel* (B2)

**Laid:** the stub `tools/ships/neufchatel.py`; the key `hermaphrodite brig` at rank 2; truths
7-192 and 7-193 reserved; her place second.

**Her design settles:**
- her file's name and description: "hermaphrodite brig" made out, "a brig" at a distance (D15(a));
- **D10, her main topgallant.** (a) is an opt-in key whose yards the handling ignores; it would
  sit beside `under_bowsprit` at Ext §4.2's places 1 and 3 and at the brace consumers of
  `is_yard` (map-engine §3.3), all in B3's files. **Proposed:** her design reports the key to the
  lead with her design (the brief: a rig the engine lacks is reported); if the lead agrees, B3
  builds it as a fourth step after B3.2, and her stage 0b lays the key; until then her file takes
  D10(c), leaving the sail out (about 3% of her canvas: D10), never (b). **Plainly:** the
  sheet keeps D10 at (a); (c) here is the sheet's own fallback ("(c), not (b)"), taken only
  while the lead has not ruled on a fourth engine step outside the gate's three;
- D21 her fore gaff sail, D22 her guns and fits (the privateer's; a pivot by §9.2 if she carries
  one), D23 her stiffness, D11 her sweep ports recorded, not swept;
- her profile from ZAZ6177 and ZAZ6179 (her deck at side about 1.16 m: Neuf §2.9), her sills;
- her company and prize crews, her names American, the basic marines' kit; no nation in her file
  (plan §0);
- her scenario's year and the `nations:` block (§12.1);
- the band of her polar's best point from her accounts (7-193).

*As built (B2, 2026-11-07; `Design-Ship-PrinceDeNeufchatel.md` and `docs/dev/TuningNotes.md`, "The
*Prince de Neufchatel*"): D10 settled by the lead's ruling of 2026-11-06 on her design's §12.2a, the
rule in the key's place built at B3.4, so no key and no (c): her main topgallant on its two light
yards written from her first commit, the rule reading her main as a schooner's. Her file
`hermaphrodite-brig.yaml`, "hermaphrodite brig" made out, "a brig" at a distance, rank 2, her
fit "as taken 1814" (16 × 12-pdr carronades and 2 long 6s, no pivot) written in her description
by SW-4's form (§8.1). Her profile from ZAZ6177 and ZAZ6179, her deck at side 1.16 m, eleven sills,
her lowest 1.50 m shutting at 18.2° (7-190's line, her own tests until the shared table takes
it); her stern measured `raked` where §5.7's row says square (her design's lead item 8). Her
company of 130 and its prize-masters, the american names, the United States' basic marines' kit.
Her scenario's year August 1814 (B6's, out to a supplemental package) and the `nations:` block
laid at her stage 0b, parsed and kept. **The band of her polar's best point: 11.5-13.0 kn in 25
kn of wind, her file's 12.27 kn at 90° pinned by 7-193 with her pointing above the frigate-36's;
the angle and her running speeds reported**, `hull_speed_kn` 12.9 and GM 2.1 kept, `clr_x_m` tuned
+0.3 to +2.0 for her helm.*

*After the reviews of 2026-11-07 (her design's §4.6 and §2.1, As built): the jib's centre mended to its
triangle's, where the schooner's rule had put it above its own stay, and `clr_x_m` re-tuned to +0.1;
her best 12.22 kn at 90°, her pointing held by 1.18 kn at 70° in 25 kn.*

### 13.2 The *Bellerophon* (B7)

**Laid:** the stub `tools/ships/bellerophon.py`; the key `seventy-four` at rank 4, with "ship of
the line" and "two-decker" among the size words; the man-of-war sets; the King's ship's doctrine
in `role_of_vessel`; `period.py`'s patterns for her guns (Bel §13.1 answer 12); `DECK_WORDS`;
`exercise_allowance(n, decks=2)`; the profile form and the lee port; truths 7-194 to 7-196
reserved; her place third.

**Her design settles:**
- one file, one rig (Bel §13.5): her mizen course through B1's `mizen_yard.py` (the same sail as
  the 64's), and her spritsail yards through `spritsail_yards.py`; the 1773 driver abaft the
  mizen course, which no engine path can hang (Ext §14 item 10): left out or asked of the lead
  (*reopened by the owner*, §19.1 item 13: Ext §17 proposes Steel's driver boomsail for her by
  the same function as the 64's, which the owner chose);
- **the foot between the drawing and the ship** (Bel §13.2): her profile reconciled with the
  *Bellona*'s reported 5 ft 2 in at Channel draught, the shut heel 10.6° on 22.7 ft (7-195);
- her displacement at the load line the file takes (answer 6);
- her fits: 1793 (74 pieces), 1795-1805 (82, the default), and the late fit after the *Bellona*'s
  1812 list (78) (the decisions sheet's summary of answer 3);
- **the bill by deck** (answer 9): a deck key on each gun, with orders, divisions, stations and
  robbing by deck, and two lieutenants on each gun deck. Numbering on across decks (Indf §5.2) or
  a deck-aware `pair_key` (`parts.py:553-559`); `crew/quarters.py`'s divisions; her stage 0c's
  keys. Her files are named in her design, and any of B3's files taken after B3's merge;
- the rear-admiral's flag (answer 10): a fit changes only guns and stores (`FIT_KEYS`), so the
  flag's 15 supernumeraries are not a fit; her design finds its place within the schema.
  **Plainly:** the decision sheet's summary says "as a fit"; Bel §13.1 answer 10 leaves fit or
  role to the design, and the schema cannot carry men in a fit;
- her company of 590 and her marines (answer 11); four bowers of 67 cwt and six boats by Steel
  and Lavery, through `b.ground_tackle` directly, since `ground_tackle_for` gives two bowers
  (map-generator §0 item 10);
- the tack at quarters (answer 17), her brace limits (answer 14), her best of about 11 kn and the
  close-hauled gap against the *Bellona*'s reports (Bel §13.2), before any polar truth;
- her description words: "a ship of the line" names her description, moving
  `tests/test_ships.py:99`, `:188` and `tests/test_world_orders.py:98`, old beside new;
- a rank-4-aware rule for King's frigates, or a truth that pins a cruiser's role (Bel §7: the
  King's ship's and commodore's books haul off from nobody);
- her pace: a mode in `tools/pace.py` (its `SHIPS` holds four files, :34-45), the 74 crewed against
  `CREWED_FLOOR_TICKS_S` 60 (`world/crews.py:88-91`) and alone against `BUILD_MACHINE_FLOOR` 500
  (`tests/test_known_truths.py:2143-2162`); her truth named `..._holds_truth_51s_floor` or
  marked `pace`, so that `tests/conftest.py:490-500` routes it (7-196).

*As built (B7, 2026-11-10), her road's steps 1 to 6 (`docs/design/Design-Ship-Bellerophon.md`, its
as-built notes; `docs/dev/TuningNotes.md`, "The 74, the *Bellerophon*"): one file, one rig, the mizen
course cut at the mast on its lateen yard (its tack 9 ft above her poop, which task 5 measured over the
mizen: for the lead), the driver at 6 ft of head room (`DRIVER = True`), the spritsail yards under the
bowsprit; her water the Channel line, the lowest sill 1.57 m on 7.04 m of side, shutting at 10.35
degrees heel alone (7.02 m and 10.38 until her review's re-trace of the body plan) (10.6 the brief's on the moulded side: truth 7-195); 2,600 t; her three fits of 74,
82 and 78 pieces, 781, 867 and 938 lb by 70's rule; 590 with 111 marines and the bill's `marines` 95;
the rear-admiral's party of fifteen in her crew's `flag:`, inert; four bowers of 67 cwt and six boats;
her description `seventy-four`, "a ship of the line" hers, the three assertions moved; her polar tuned
within its bands (`clr_x_m` 5.5 to 4.8 for the helm, `hull_speed_kn` 12.0 kept; her best in 25 kn
11.03 kn), the close-hauled gap against the Bellona's reports recorded for both files; the bill by
deck (B7.b) in `crew/quarters.py` and `orders/gunnery.py`, keyed on her bill's `marines`, on two gun
decks and on a `lower` deck; truths 7-194 to 7-196 drafted in `tests/test_bellerophon.py`, 7-196's
crewed clause 106 ticks a second and its clause alone 474-490 on the owner's machine (under the floor of
500 there: the lead's build machine decides). Not built here: B7.c, B7.d and B7.e (step 7, on the
lead's word), the trim's reply by the alias (the lead's note of 2026-11-09, (2)).*

### 13.3 The bilander (B4)

**Laid:** the stub `tools/ships/bilander.py`; the key `bilander` at rank 1 with its size word;
Ext's settee contract (§5.1 there) and 0E's keys; B1's `spritsail_yards.py` for her spritsail
yard; truths 7-197 to 7-199 reserved; her place last.

**Her design settles:**
- her size, spars and hull (D6, D7); the settee's cut to Gwyn (D5(a)) through her own
  `tools/ships/settee.py` (Ext §9.3); whether a sail is bent to her spritsail yard (D8(b));
- her company of eight (D43), with a main-top pair (Ext §5.1, risk 10); `heave_to_aback` on her
  main; her groups (the settee in "courses" and "plain sail", never "gaff sails");
- her fits: unarmed by default and an armed merchant fit (plan §0);
- her description: "merchant" in what she is made out to be, so that a cruiser takes her for a
  weaker mark (D16(a)); her far rig word;
- her scenario (D26; §12.2);
- B4's checks of Ext §5.7 (her lie hove to, both ways, before any pin) and §5.9 (the sheet's
  block against the taffrail);
- her truths' measures (7-197 to 7-199; §15).

*As built (B4, her road's steps 1 to 5, 2026-11-08, uncommitted; `Design-Ship-Bilander.md` and
`docs/dev/TuningNotes.md`, "The bilander (package 75, B4)"): her file `bilander.yaml`, Chapman's
No. 5 unscaled (70.6 by 19.4 ft, 118-128 tons) drawn as Gwyn's coaster on Steel 1805's brig
collier's body, rigged to Gwyn's heights with Chapman's yards, her settee 73.4 m2 cut to D5 (a)
through `tools/ships/settee.py`, its yard cut to its head; a spritsail bent to her spritsail yard
(D8 (b)), out of plain sail. Her company of eight with a main-top pair; `heave_to_aback` on her main;
the settee in "courses", "plain sail" and "all sail". Unarmed by default; "armed merchant" four long
3-pounders in ports cut in her waist (the owner's answer) and four swivels on her quarterdeck rail.
Her description "a bilander", "merchant" in its what, rank 1. Her scenario B6's, out to a
supplemental package. **Ext §5.7 on her file:** the driver rule stands, kept 63.9-64.2 degrees off
in 15 kn and 63.9-64.0 in 20, clewed up inside the band too at her `clr_x_m` as tuned (+0.40 to
+2.25 for her helm; +2.0 at her review, 2026-11-08, her heave-to kept lying to in 8 kn, 64.8-70.0
degrees off, where at +2.25 she was forced round). **Ext §5.9:** the block 0.31 m inside her taffrail. Rule 5: the static case
holds, D44 (c) not taken. Truths 7-197 (whole), 7-198 and 7-199 drafted in `tests/test_bilander.py`
on her file. Her watches of three and two leave the larboard watch's two unable to begin a settee
request by night: recorded, for the lead.*

---

# Part D: tests, truths, pins

## 14. Tests

### 14.1 Each builder's tests (in its own new files)

- **Stage 0:** `tests/test_profile.py`, `tests/test_rig_classing.py` (§3.1); 0E's fixtures and
  guards (§3.2); 0H's `tests/test_hull_form.py` (§3.5):
  - the shape keys' refusals in words;
  - the drawn side through every given point within 1 mm, and the ends closed;
  - a profile without `section_m` or shape keys drawn as §6's three points at each station;
  - a `HullProfile` without them pickled as before 0H;
  - the guard: no module outside `schema.py`, `ship/form.py`, `api/queries.py` and the tools reads a `HullProfile`'s shape fields (an attribute read off a profile, since `form` and `marks` are common names elsewhere);
  - the rule against measured lines, typed from the notes with the source in a comment: Steel's
    36 (`pages-steel-1805-bodies.md` §3.1), the widest point within 0.20 m and the band 15° of
    heel lifts out within a mean of 0.25 m; the 64 (Ind §2.3.2) and *Lynx*
    (`pages-chapelle-fig17.md` §5.2), the band within a mean of 0.20 m.
- **B1** (`tests/test_indefatigable.py`), in the band form with the source in a comment
  (`tests/test_ship_particulars.py:93-104`): her hulls, profiles and sills against the measured
  lines; her spars against Steel p. 49; her sails against table IV (±10%); her guns, fits, crews,
  exercise and filling against Winfield, James, Adye, Falconer and the Regulations; her company,
  posts and marines against the columns and her wardroom files (the check of
  `tests/test_wardroom.py:42-57` on her two files); her ground tackle against Steel's 64; her
  descriptions and size ranks; her polars in `tests/test_ships.py:74-93`'s form with her own beam
  reaches; the round trip under rules captains at seed 7 with no named fit (Indf §14).
- **B2, B7, B4:** the same kinds, on their designs.
- **B3:** `tests/test_lateen.py`, `test_bowsprit_yards.py`, `test_settee.py` (Ext §10.2);
  `tests/test_driver.py` at B3.5 (Ext §17.7; truth 7-230).
- **B5:** the new `tests/test_view_geometry.py` cases (§6; Ext §6.5): the strips' and the head
  rule's from B5.1, and the form's from B5.6.
- **B6:** `tests/test_scenarios_75.py`: each new scenario loads, round-trips and sails its first
  hour; the 64 sails the razee's scenario by the command line (D48(a)) under the way the lead
  chooses.
- **B8:** `tests/test_profiles.py` (§5.6); `tests/test_magazine.py`'s two rows (§16);
  `tests/test_lee_ports.py` (the rule at each file's shut heel, the reopening margin, a shut gun
  neither run out nor fired, the log once a change, an old `Battery` with no `_shut`, no sea no
  roll); `tests/test_subtypes.py` (every description's fit a fit of its file, its roles in
  `ROLES`, a far ship's `role:` refused outside them, the unarmed defaults, the arc from the rig);
  from SW-2b.2, in `tests/test_profiles.py`, a mark on every shape line, the pair check, and the
  triple gaps, drawn depth and drawn displacement reported (§5.6).

### 14.2 The guard set every step runs

- The byte test, two-way.
- The golden classing table (and after 0E the key probe).
- **The lugger's guard set** at each B3 step: `tests/test_lug.py`, truth 7b-111
  (`tests/test_known_truths.py:6186`), her getting under way (:7256-),
  `tests/test_captains.py:583-588`, the lug cases of `tests/test_view_geometry.py` (:728-826).
- **The classing's** at each B3 step: `test_gale.py`, `test_rig_geometry.py`, `test_staying.py`,
  `test_lying_to.py`, `test_evolutions.py`, `test_captain_trials.py`, `test_catalogue.py`, and the
  truths that tack, wear or heave to the frigate and the brig (Ext §10.1).
- **A trace**, a lens check rather than a test: the lugger's tack and wear and the frigate's tack
  and heave-to at seed 7, their log lines and ticks before and after each B3 step.

## 15. The truths 7-185 to 7-199

The last at this head is 7-184 (`tests/test_known_truths.py:10426`). Each truth pins states,
counts, orders of events, ticks and bands, never a digest; its docstring gives the scenario, the
source, the figures measured at seed 7 and the machine. Each is written against the names the
Hull keeps. Each builder drafts its truths in its own test file under the numbers below; Phase 5
moves them into `tests/test_known_truths.py` by number and re-measures them on the merged tree.

| No. | The claim | What it pins | Builder; when | Source |
|---|---|---|---|---|
| **7-185** | the generator writes every ship file byte for byte, and every port gun stands on its port | the generated set equals the committed set; each file equal; every port gun's `(x_m, height_m)` on a triple of its deck within 0.01 m; each existing file's lowest sill in its source's band | B8 at SW-2; re-run in Phase 5 with every file | the brief item 6; the shared draft |
| **7-186** | the *Indefatigable*'s particulars hold their sources, and the razee is the 64 cut down | Indf §14 truth 1: beam 13.5 ± 0.1 m; LWL 48.8 ± 0.3 m; draughts 6.33 and 5.88 ± 0.1 m; the razee's profile below the old upper deck the 64's raised 0.44 ± 0.02 m; lowest sills 1.53 and 1.98 ± 0.03 m; the lower masts' heads lower by c less the rise; 26 × 24 in every fit; complements 491 and 330, marines 84 and 50; four bowers of 57 cwt | B1, stage A | the brief item 6 |
| **7-187** | the razee is lighter, stiffer and faster than the 64 she was cut from | Indf §14 truth 2: displacement less by 238-244 tons of 35 cu ft; draught less by 0.44 ± 0.03 m; righting moment at 10° greater by at least 4%; heel at 90° in 15 kn under plain sail less; speed greater from her closest to 180° in 15 and 25 kn. **And, only if Indf §9's measure bears it out after tuning within D24's bounds**, Indf's truth 4: her polar above the frigate-36's at 60-70° and 120-150° in 15 kn and her best in 25 kn at 11.2 kn or more; else reported, not forced | B1: the first four at stage A; the speed clauses after stage B (on the stand-in, said so, if the gate slips) | the plan, Phase 5 |
| **7-188** | her broadside's weight and rate against the frigate-36's, by 70's rule | Indf §14 truth 3: `far_ship(...).broadside_lb` 510 and 714 against 421 (ratios 1.21 and 1.70 ± 0.05); a starboard 24-pdr's mean interval over twenty minutes at a mark abeam in 7-135's form, 90-125 s with the full company and 140-210 s with a quarter of each crew struck down | B1, stage A | the brief item 6 |
| **7-189** | the 64 handles as a ship with her mizen yard and her spritsails | Ext §10.3 item 4: her classing as the frigate's row; "mainsail haul" swings the main and mizzen yards only; the mizen yard never braced; the mizen course hauled aft at helm's a-lee and brailed up hove to; the spritsails clewed up hove to; she lies to within truth 12's band | B1 at stage B, after B3.1 and B3.2 | D8(b), D9(c) |
| **7-190** | every armed file's lowest lee port is open half a degree below its shut heel and shut a degree above it, and a roll lowers that heel by itself | for each armed file's default fit, at its own threshold: open, then shut; with a roll set on the World's motion, shut a roll's amplitude sooner; the frigate's lee ports open at the 74's shut heel (Bel §6.1 P5) | B8 at L3 | the lead's ruling; Bel §13.1 answer 7 |
| **7-191** | an armed Indiaman holds her colours through the broadside that brings a merchantman's down | the merchant brig in the `indiaman` role and in the `merchant` role, under one scripted broadside: not struck, struck | B8 at SW-4 | the brief item 4 |
| **7-192** | the *Prince de Neufchatel*'s particulars hold their sources | her design | B2 | the brief item 6 |
| **7-193** | the *Neufchatel*'s polar's best point | her design, from her accounts | B2 | the brief item 6 |
| **7-194** | the *Bellerophon*'s particulars hold their sources | her design | B7 | the brief item 6 |
| **7-195** | her lower-deck ports shut at the heel the sources give | 5 ft 2 in at Channel draught on 22.7 ft: shut at 10.6° heel alone (Bel §13.1 answer 5, §13.2), and a roll's amplitude sooner | B7, after L3 | the brief items 3, 6 |
| **7-196** | a 74 crewed holds the floors | her design's measure against `CREWED_FLOOR_TICKS_S` and `BUILD_MACHINE_FLOOR`, routed as a pace test | B7 | the brief items 3, 6 |
| **7-197** | the bilander's particulars hold their sources, and by the wind she lies as close as a brig | her design; her polar's `closest_deg` and `beat_deg(15)` no wider than the brig's 50° and 60° (rule 1: Ext §5.9) | B4 | the brief item 6; D46 rule 1 |
| **7-198** | the settee in stays is kept drawing, its ourse to leeward, and dipped last | Ext §10.3 item 1 (D46 rules 2 and 3), and rule 5's case if Ext §5.10's measure holds (else that half goes to the lead) | B4, on B3.3 | D3(b), D46 |
| **7-199** | in wearing the settee is lowered as she bears up and hoisted on the new lee once the stern is past the wind | Ext §10.3 item 2 (D46 rule 4) | B4, on B3.3 | D46 |
| **7-230** | the driver, filed as the frigate's spanker, is the spanker to the physics, and the shift of the mizen for the driver takes about seventeen minutes at her company, its boom out with it (Ext §17.11; thirteen as first allotted) | row 3′'s equality (Ext §17.5); the shift's phases and ticks in a band | B3 at B3.5, in `tests/test_driver.py` | the lead's allotment (the lead's notes of 2026-10-29, at ea5ad59 on the lead's branch, brought in at the next merge) |
| **7-231** | a far ship of war that engages from her passage keeps the sea and closes her enemy, and keeps a mark in hand as chasing does | two far 74s a mile apart on their passages at seed 7: both `engaging` from `on passage` at tick 120, each the other's mark with a chase leg at her doctrine's range; both on the sea every minute; the range never opened, under a fifth of a mile from 900; the Hero struck at 1200 after seven rounds a side and possessed at 1260; engaged, the mark lost from sight and an enemy within the breaking-off distance, she takes her; none in sight, the mark kept; none on the sea, she lies to, and `resolve_state` lays no chase of nobody; the action done, she takes up the passage she held (the review's mends: the Foudroyant on passage at 1320 with her plan of 120, closing its first mark) | package 75, the lead's ruling (2) of 2026-11-13, in `tests/test_far_action.py`, the truth beside the far fight's (after 7-369) in `tests/test_known_truths.py` | the lead's ruling (2) of 2026-11-13 ("a truth in your numbers"); the number the next of the spare block 7-230 to 7-239 the lead gave the package (the gate's ruling of 2026-10-28, Ext §14 item 11) |

**Not truths, said:**
- **Each scenario's round trip** (the shared draft's 7-188; Indf's truth 5): B6's tests. The
  fifteen numbers go first to the brief's named claims, and a round trip is a test of a file's
  form, not a claim of the period. **Plainly:** the plan's Phase 5 lists the round trip among
  the truths; the brief's item 6 names the fifteen claims, and binds first.
- **The bilander's heave-to** (D4(a)): a test, since no source says how a bilander lay to (Bil §4;
  Ext §10.3).
- **The razee's lee ports** (10.6° and 14.5°, heel alone: Indf §3.4) are lines of 7-190.

## 16. Pins expected to move, and the checkpoint and replay risks

### 16.1 By step

| Step | What moves | How it is shown |
|---|---|---|
| Stage 0, 0E, 0b-0d | nothing | the byte test, the guards, the fast tier |
| B1, B2, B7, B4 | nothing of the existing ships; their own files only | — |
| B2, as built (2026-11-07) | *nothing of the existing ships: her module writes her file alone, every other file of `data/ships/` byte for byte as it was at each step; her rows in `world/ships.py` new keys and words only, "a brig" the merchant brig's still. The shared lists her file joins: `tests/test_profile.py`'s `MODULE_FILES` (her stage 0b's item 3, committed directly before her file) and `tests/conftest.py`'s `SLOW_TESTS` (her round trip, 7.1 s). Shared guards that read every file and fail on hers until their owners name her, none of hers to amend (her design's §13): `tests/test_lee_ports.py`'s "every armed file a row" (her row `(hermaphrodite-brig, "as taken 1814", "upper", 18.18, 3)`, held in her tests); four of `tests/test_schooner_mast.py`'s guards written for "no committed file" on a schooner's mast (the rule's first committed rig: her two light yards and main topgallant, the count of sixteen files, her short after swing by ruling 1, her course reefed by ruling 4); seventeen of the viewer's cases on her file (`tests/test_view_geometry.py`'s tables without her rows, its galleried-stern and widest-knuckle assumptions; `tests/test_view_action.py`'s 2-mm port top at her No. 8). Her own tuning, old beside new: `clr_x_m` +0.3 to +2.0 (her helm, tack, wear and heave-to; not her polar). After the reviews of 2026-11-07: the jib's centre mended and `clr_x_m` +0.1 (her helm, tack, wear, heave-to and, by the jib's place, her polar by 0.05-0.09 kn), the main topmast staysail's nock, the fore gaff sail's lines in her sources' words. The shared guards named her the same day: twenty-one in B3's, B8's and B5's files, each naming her exactly; the twenty-second, 81's port at her No. 8, a recorded departure (`CUT_AT_A_CORNER_M`) for the lead's ruling. **B2b, her ruled fixes (2026-11-08; the lead's note of 2026-11-07, 21:48 UTC, (2), (3) and (4)):** `form._closure` takes levels within a millimetre as one (her stem's foot served once; every other file's served stations as before, the generator's files byte for byte); `readings.ship_words` names a navy by its nation's adjective ("a ship of the French navy"); `brains.sub_type_role` reads the first role of every row that files roles but the rows sailed before package 75 (`INTENT_RULED_ROWS`), and a crewed World's captain takes his own file's first row's (`own_sub_type_role`): she is a privateer wherever no scenario or intent names a role, no other row's role moving; the gale's reduction takes in a boomless gaff sail beside a course (hers alone) with the topsails' second reef and lie a-try hands it, its line naming her two gaff sails; the grounding's "no water by the chart"; her transom's knuckle 2.41 to 2.53 m (`FLARED_TRANSOM` emptied, kept); her fore staysail 93 to 46 m², the triangle that fits (her polar, best point, helm and handling re-measured, 7-193's band standing; her helm test's close-hauled band, moved to her measure at the build, restored at the review of 2026-11-08 as a strict known failure, the lead kept). Pins moved, old beside new: her tests' (her index row's role, the stern, the report's arithmetic, the polar's figures, the helm, the gale's lines, the round trip's speed), `tests/test_schooner_mast.py`'s gale guard and the three rigs in memory with a fore course (sailed at the review: they gripe up once the jib is in, as she does, and lie on their beam ends 0, 0 and 1 times where ruling 4's record has 4, 4 and 6), `tests/test_view_geometry.py`'s `OUTLINE_MET_TWICE_AT` (gone) and `FLARED_TRANSOM` (emptied). The trim's reply by the alias and "take in the square sail" left for the lead, neither one line. **B2c, the owner's two rulings for the lead (2026-11-08):** "At lie a-try": the gale's reduction takes in no gaff sail (`orders.storm._after_sail_lines` as before B2b but for its docstring), lie a-try's handing and its line as B2b built them; and "Re-tune, widen bands 0.2 degrees": her `clr_x_m` +0.1 to −0.6 (her file by the generator, the other sixteen byte for byte), her helm test's bands each widened by 0.2° (close-hauled −1.0 to +1.7, abeam and at ten points +0.3 to +4.0) and its known failure taken off. Pins moved, old beside new: back to before B2b, `tests/test_schooner_mast.py`'s gale case on the three rigs in memory, its course with no reef bands and `COURSE_REEFED_BY_THE_GALE`'s row for her, and her gale test's lines; by her lead, her helm tests' bands and lead and her round trip's speed (6.19 to 6.22). Her gale and the three rigs' gales sailed old beside new: the griping from the jib's take-in to lie a-try gone (hers by the two rulings together), the rigs' lines those before B2b until lie a-try; her polar unmoved, cell for cell. After the review (2026-11-09), nothing of B2c's code mended: two trim lines in her gale after lie a-try has taken the fore gaff sail in that name it (the runner's trim group's line, older than B2c), recorded for the lead* | *test by test against the bases on the same files, no other outcome moved; her tests and the tuning notes, "The *Prince de Neufchatel*", "Her ruled fixes (B2b, 2026-11-08)" and "The owner's two rulings (B2c, 2026-11-08)", old beside new* |
| B7 | `tests/test_ships.py:99` and `:188`, `tests/test_world_orders.py:98`: "a ship of the line" names her description | old beside new, the reason |
| B7, as built (2026-11-10), steps 1 to 6 | *nothing of the existing ships' files: her module writes her file alone, every other file of `data/ships/` byte for byte at each step. Moved, old beside new: the three assertions (`tests/test_ships.py`: "a ship of the line" names her, the refusal kept as "a first rate"; `tests/test_world_orders.py`: 'a first rate "Victory"' refused) and a fourth of their kind her design did not name, `tests/test_indefatigable.py`'s "a ship of the line" naming no description (None to "seventy-four", found at her step 6); her `MODULE_FILES` row (`[]` to `["seventy-four.yaml"]`, for the commit directly before her file); the shared guards that list every file, named her by their own arithmetic: truth 7-190's row (her No. 8 at 10.38 degrees) and its count of nine armed files, the schooner guard's eighteen files, `ROLE_BY_INTENT` and the crewed captains' roles by file (hers `kings-ship`, by `INTENT_RULED_ROWS`), the stage-0c inert test narrowed to the files without the keys, fifteen of `tests/test_view_geometry.py`'s cases by her rows (no viewer code changed); `tests/conftest.py`'s `SLOW_TESTS` (her eight sailed tests over the threshold). **B7.b, the bill by deck (step 6)**, keyed as the lead answered: the bill's `marines` at the beat (hers alone: her division 111 / 95 / 95 on her three fits, her trimmers the bill's 55); `GunCrew.deck`, the deck lines and robbing by deck on a `lower` deck, so that **nothing of a one-gun-deck file moved** (every armed file's beat line for line and man for man, their quarters' pickles byte for byte, the robbing order and its words the same, every phrase `guns_named` answered before the same: measured and held by her tests); **the 64, old beside new:** her beat gains four deck lines, her crews and divisions as before; heeled and engaged her robbing takes the lower deck's shut crews first ("from the guns, Nos. 12 to 13 and 24 to 26 and 30 to 31" to "from the lower deck, Nos. 5 to 10, their ports shut"), pinned by none of B1's tests; the deck words new in `orders/gunnery.py`, refused as before where a ship has no such deck. `tests/test_lee_ports.py`'s `SEVENTY_FOURS_SHUT_DEG` 10.6 to 10.38, her file's, and 10.35 at her review (her body plan re-traced, the side at the sill 7.04 m), the 7-190 row with it. Recorded for the lead: the 64's and the razee's bills without `marines` (with 84 and 14 their trimmers meet their bills exactly); her tack at quarters, unmoved by B7.b; truth 7-196's 74s engaging the frigate of truth 88's world, who has no private signal aboard; its clause alone under 500 on the owner's machine* | *her tests and truths, each broken on purpose by an in-memory mutation; the generator's byte test, `cmp` of every committed file; her file's suites and the files B7.b reaches run against the fast base on the same files; the tuning notes' "The 74, the *Bellerophon*", old beside new* |
| B7.c, as built (2026-11-11), the tack at quarters | *every armed file's tack at quarters, on the lead's word ((4) of the answers to her §17.2): in `freesail/evolutions/runner.py` alone, an all-hands request at quarters given a party of one watch (the bill's deck with no call, or the file's own party where less) and the guns robbed by Bel-D §6.4's order only for what it wants beyond the hands idle at their quarters, the told-off half of every crew gone; nothing robbed or moved anywhere but at quarters. In truth 7-136's world from 290, 292.5 and 295 degrees, old beside new (sail before guns; guns before sail; seconds): the 74 382-405 with 175 lent to her cleared 237, 243, 258 with 72; 479-556 to 331-391; the 64 362-401 with 135 to her cleared 244, 251, 266 with 39; 437-520 to 295-350; the frigate-36 424, 436, 455 with 84 to 334, 468, 469 with 44; 614-660 to 436, 433, 453; the razee 534-538 with 89 to her cleared 427-484 with 29; 558-567 to 499-502; the brig, the hermaphrodite brig and the cutter, which lend nothing now, to their cleared tacks under either priority (494-495, 172-178, 114-116; 269-552, 221-229, 128-129 before); the privateer schooner 154-157 with 8 to 142 with one from the swivels; 176-178 to 142; the merchant brig no tack ended in that world, before or after. **Truth 7-136 moved**: the hands lent 84 to 44 (banded 35 to under 84), "taken from the guns" to "from the bow chasers and the guns, Nos.", "guns before sail" 642 s against "at least 1.25 times cleared" to 433 s, short 76 of 111, banded 285-600 s. Truth 7-196's crewed clause (her tests, routed to the pace run) moved with it: S2 3.59 to 6.21 miles off at the third timed thousand against `CREWED_NM`'s 4, failing here, her world's places not re-settled, for the lead. New: her tests of the party (hers, the 64's, the brig's) and her tack at quarters beside her cleared tack, the latter in `SLOW_TESTS`* | *old beside new in the tuning notes' "B7.c, the tack at quarters" and her design's §6.7; bisected: the base head and this commit differ in `runner.py`'s rule alone among the code; the files' suites, the moved truths, the files that beat to quarters, the action truths, the captain's trials and the four whole logs against the base, no other outcome changed* |
| B7.d, as built (2026-11-11), numbering by deck | *the 74's guns and the 64's numbered by deck, each deck's pairs from No. 1 forward, on the lead's word ((3) of the answers to her §17.2: both two-deckers together; `ship/parts.py`, `ship/graph.py` and `tools/ships/indefatigable.py` allotted for the step, returned at its merge), in two commits. **Stage 0, inert:** `schema.py`'s armament `numbering` (`BY_DECK`, its refusals in words by deck) and `parts.py`'s `Gun.by_deck`, a plain class default left out of the pickle while false: 1,500 digests alike before and after, the generator's 18 files byte for byte, the head's 45 checkpoints read alike. **The step:** her module and the 64's write `numbering: by deck` and re-key each id by its deck (`gun.lower.3.starboard`); `graph.py` sets `Gun.by_deck`; `pair_key` `gun:<deck>:<n>`, `name` "No. 3 starboard gun of the lower deck" (`parts.DECK_SAID`, the poop for the `roundhouse`); `crew/quarters.py`'s parse sites taught the key (`_crew_number`), a pair's muster line its deck; `orders/gunnery.py` a number with its deck, a bare number refused in words naming the decks. Moved, old beside new: her file (234 ids, the 150 numbers off her lower deck, four notes and the key: her upper deck 15-28 to 1-14, quarterdeck 29-35 to 1-7, forecastle 36-38 to 1-3, poop 39-41 to 1-3) and the 64's (136, 84, three and the key: upper 14-26 to 1-13, quarterdeck 27-31 to 1-5, forecastle 32-33 to 1-2, roundhouse 34-36 to 1-3); every gun name and crew key of theirs, the viewer's served names and its checker's lines with them; the muster's pair lines; robbing's words on their upper works' numbers, the same crews in the same order; a bare number (refused now) and a number with its deck (refused before) in the orders; the shut port's line; her tests' pins and B1's fits test (`(deck, number, side)` one gun on the 64). The same as before, measured: their beats man for man, their divisions and pickles, robbing's men and order. **Nothing of a one-gun-deck file moved**, the razee's included: her file byte for byte; every gun name, crew key, beat, crew, division, pickle, robbing line and phrase of the nine other armed files the same. The razee is not renumbered (one gun deck; Bel-D §5.2 item 7 named her, the lead's word the two two-deckers). For the lead: the shut port's possessive line (`combat/guns.py`), the marines' return by key as text (`Quarters.marines_to_guns`)* | *old beside new in the tuning notes' "B7.d, numbering by deck", her design's §5.2 and §12.1 and Indf §5.2; bisected: stage 0 behaviour-free by its digests, every move the step's, the stage-0 head and the step's tree by the same scripts; the files' suites, the touched files' slow tests, the captain's trials and the four whole logs against the bases, no other outcome changed* |
| The trim's words by the alias, as built (2026-11-11) | *every sailing file's trim reply, on the lead's word ((2) of the note of 2026-11-09, with the 74's window): `orders/verbs.py` alone, `_the_sail` naming every sail the trim's reply names by `runner.part_name`, the file's first plain alias, as the runner's started and done lines name the same sheets; `display_name` and its callers unchanged, a yard, a line and the captain's own noun as before. Words only: 122 of 527 trim lines over the 18 files moved (every one at its tick and kind), 41 of 304 refusals of a sail not set; the *Neufchatel*'s "the fore sail" now "the fore-and-aft foresail", the frigate's and the razee's "the mizzen spanker" "the spanker", the cutter's "the fore staysail" "the foresail"; the five boats none. Pins moved, old beside new: five test files' words (`test_trim_order`, `test_orders_m4a`, `test_staying`, `test_lateen`, `test_orders`); five digests that pass here re-pinned (gate 5a's day, gate 5b's passage and its thick weather, the naval cruise, the station trial with the stranger); seven that fail here at the base reported with both figures for the build machine (three captain's trials, the merchant passage, the gate 5b schooner, the schooner on an intent, the fake captain's passage)* | *old beside new in the tuning notes' "The trim's words by the alias" and Neuf-D §4.8's as-built note; bisected: the base head and this commit differ in the trim's naming alone among the code; the four whole logs line by line and the schooner's four gate runs, every tick and kind the same* |
| B7's review mends (2026-11-11) | *the review of B7.c, B7.d and the trim's words: Bel-D §6.7's words binding on who works the tack, in `freesail/evolutions/runner.py` (B7.c's file): an all-hands request at quarters drawn from the trimmers, the marines' division, the hands the guns lend and any not quartered, the helm, the powder, the carpenter's crew and the surgeon's mates keeping their stations (`_quarters_pool`), one short made up to its party from the whole crews freed alone (`hands.top_up`), the rest back to their guns, the robbed line counting the hands taken; numbered sail work at quarters as before. In truth 7-136's world from 290, 292.5 and 295 degrees every cleared tack and every tack under "sail before guns" the same to the second, the hands lent exactly the party less its workers (the 74 72 to 118, the 64 39 to 81, the frigate-36 44 to 67, the razee 29 to 53, the brig, the cutter and the privateer schooner none, none and one to 6, 3 and 6, the hermaphrodite brig none); under "guns before sail" each short by the stations kept (the 74 331-391 to 409-446 s, the 64 295-350 to 396-422, the frigate-36 433-453 to 453-528, the razee 499-502 to 543-545, the brig 440-455 to 469-471, the cutter 106-107 to 116-118, the privateer 142 to 154-157). **Truth 7-136 moved again**: 67 hands lent, asserted exactly; under "guns before sail" short 44 of 111, the crew factor 111/44, and slower than cleared asserted again (453 against 447 s). **Truth 7-196's crewed clause passes** on her places unmoved (the 74s at 0.08-3.11 miles, 6.21 before the mend). `crew/quarters.py`'s told-off share, read by nothing, taken out. Served words brought to the engine's: the primer's tack at quarters (`22-an-action.md`) and the harness's robbed line, the primer's five trim replies ("the spanker"). For the lead: the spec's two as-built passages of 7-136's figures, and the possessive after a gun's name by deck in `combat/`* | *old beside new in the tuning notes' "Package 75, B7's review mends" and her design's §6.7; bisected: the head and the mends' tree differ in code by `runner.py`'s pool and `quarters.py`'s dead share; the base's slow candidates, the captain's trials, the four whole logs and the whole fast tier against the bases* |
| B7.e, as built (2026-11-11), the rank-4 rule | *a lone King's ship of rank 3 or less hauls off from an enemy ship of the line made out within two leagues, on the owner's "Yes, build the rule" (2026-11-11) and the lead's (10) of the answers to her §17.2 (`world/captains.py` and the two doctrine books B7.e's for the step alone, returned at its merge): `line_of_battle_nm` (6 nm) in `kings-ship.yaml` and `commodore.yaml` alone, read by `_overmatched` for that case alone (`LINE_OF_BATTLE_RANK`, `_line_of_battle_nm`, `_alone`: in no set, neither member nor commander); the cruiser's `overmatched` rows, `evading`'s ways out and its book in both books (the commodore's by the design's lean, said); `Captain._haul_off`'s reach three times the knob. Moved at seed 7, old beside new, with no hull promoted: a lone French frigate meeting the 74 or the 64 evades where she chased; a lone commodore a mile and a half off evades where she stood on; the player's frigate under her rules captain hauls off from a French 74 or 64 where she engaged. As before: a cruiser, a King's 64, a frigate meeting a frigate, a frigate in a set or commanding one, a commodore commanding a convoy. **No scenario's pin moved**: no shipped scenario names a ship of the line and the business draws none (grep); one test moved, her own record of the engine's then (`test_a_cruiser_keeps_away_from_her_and_a_kings_frigate_does_not_today[kings-ship]`), now `[kings-ship-the-74]` of `test_a_cruiser_and_a_lone_kings_frigate_keep_away_from_her_and_the_64`, its cruiser case renamed and given "investigating a stranger" before "evading", the two 64 cases new, both old slow node ids renamed in `tests/conftest.py`. The 64's scenario tests re-run, as before (B6's not yet written). A save from before keeps its captains' books by the checkpoint road (the doctrine pickled with its captain), the rule off for them until a new intent loads the book anew, a ship made after the load taking B7.e's; by the replay road every captain is made anew under B7.e's, the rule on: among the owner's saves, those of the 64's tender scenario (a British 64, French ships of a lower class in the King's ship's role) whose checkpoints do not read here (seed 7 at 1852, seed 609627938's) take only the replay road (§16.2). For the lead: a ship of the line within hail is no superior force to `_overmatched` (package 43's filter, the cruiser's too); package 71's least relation without a set counts as alone.* *The review's mends (2026-11-11): the record corrected where the rule acts, not at the two leagues: the far brain hauls off where her colours are made out (3.0 miles investigating with the glass, 1.8 on passage), the near body (every promoted hull and the player's ship) only once what she is is made out (1.3 to 2.0 miles), a two-decker's words at her rig and her colours being "a ship"; at the crewed cap as shipped, a member lost to her set as a straggler while engaging her evades at 0.45 miles, the older rows from `engaging` and `taking possession` to `evading` live since B7.e; the saves by road; the moved pin's words. Two tests run the rule on a promoted hull with the crewed cap as shipped. For the lead, not built: a two-decker's rig-level words naming her tiers (`ships.DESCRIPTIONS`, not B7.e's); a ship already engaged breaking off for a ship of the line at close quarters* | *old beside new in the tuning notes' "B7.e, the rank-4 rule" and her design's §8.3; her tests broken on purpose by eight scratch mutations; the named files' suites, the captain's trials and the four whole logs against the bases; at the review's mends, the two crewed tests by four more, the base's slow candidates, the captain's trials, the four whole logs and the whole fast tier against the bases* |
| The lead's rulings of 2026-11-10, (1) and (6) of 09:55, as built (2026-11-12) | *the bilander's settee work and the three files' "make all sail" reply alone. **(1)** A watch too few to begin a work of her settee calls all hands for it and pipes down after: `too_few: all hands` on the settee's four evolution files, read by `crew/hands.py` (`CrewRequest.calls_all_hands`, `too_few_on_deck`, `as_all_hands`) and `Runner._watch_too_few`; the forced round's line names the call ("The watch calls all hands to dip the mainsail, lying against its mast.", `scripts._hove_to_no_longer`). No other committed file carries a settee, so no other ship's work moves (the four whole logs and the captain's trials as before). Moved, old beside new, in `tests/test_bilander.py`: her forced round in the larboard watch (the dip begun at once by all hands, dipped at +423 s, where it waited), the wear after a take in in her larboard watch (now its own test; worn at +614 s, old +558 s); new: her larboard watch's four settee orders sailed (by night 87, 100, 338 and 225 s). **(6)** "make all sail" lists "set the square sail" only where the ship has a `square_sail` part (`storm.listed_lines`, as "take in" was): the reply's "Not done" in the *Neufchatel*, the topsail schooner and the privateer schooner loses "'set the square sail': 'set' was understood, but 'square' belongs with 'brace'"; the cutter and the smack keep the line; every other file passed it over already. **A recorded passage this moves, for the lead's re-pin:** the captain's trial of the merchant and the privateer (`TRIAL_TRADE_STRANGER_DIGEST`, `tests/test_captain_trials.py`, the topsail schooner under the merchant's book): three lines of 1,594, the standing order "make all sail to haul off"'s at ticks 14,631, 15,216 and 29,000, each loses that refusal from its list; every tick and every other line the same; the toggle (`storm.SET_SQUARE_SAIL_LINE` made a line none is) gives the old digest (on this machine 0b430d261669ba5a, now 13432e4b2659bcaf; the pin is the build machine's). Her other passages, the merchant's and the intent's of gates 5c and 6a and the schooner's of 5b, line for line the same here. Lines any ship may say that move: those two alone (a "Make all sail" line of those three under a standing order, a signal or a hail, and the bilander's settee work in a short watch). Figures in TuningNotes, "The lead's rulings of 2026-11-10, built"* | old beside new in the tests named; the four whole logs; the captain's trials (one digest, above) |
| B7, lie a-try from way on, as built (2026-11-12), the lead's ruling (1) of 2026-11-10 at 19:30 | *the 74's and the 64's lying a-try alone: a ship file's `timing:` (`ShipSpec.timing`, `schema._parse_timing`), the ship's own figures for a scripted evolution's timing in its file's own keys, read by `Runner._timing` over the evolution file's; the generator's `Builder.timing` writes it with its note, on her file (`lie_a_try: {helm_deg: 20}`) and the 64's (32), no other. `LieATryScript` unchanged. Moved: their lie a-try, from way on in a gale to six points and under 2 kn once what it hands is furled (the 74 87.6 to 67.6 degrees, 3.52 to 1.88 kn; the 64 90.7 to 71.3, 3.60 to 1.69), from rest truth 28's form holding (the 74 56.2-57.7 to 52.7-59.9 degrees; the 64 53.4-56.4 to 43.5-79.4); her lying-to line "her head six points from the wind" (eight) and the leeway lines as she comes up and falls off. Every other file's bytes the generator's as before; every other ship's and evolution's timing its file's (her test). Lines any ship may say that move: the two two-deckers' lying a-try alone. New tests in `tests/test_bellerophon.py` (four of them slow)* | the generator byte for byte; old beside new in TuningNotes; the four whole logs and the captain's trials |
| B1, the 64's and the razee's `marines`, as built (2026-11-12), the lead's answer of 2026-11-10 at 19:30 | *the 64's and the razee's beat to quarters alone: the bill's `marines` (the 74's key) written by B1's module through the generator, 84 and 14, each file's marines less its default fit's carronades' crews, with its note; the forecastle trimmers' note's words on the beat mended; the generator's report says the kept marines. Moved, old beside new: on the default fits the 64's beat "the trimmers 53, the helm 2, the powder 29, the marines 84" (old "the trimmers 137, the helm 2, the powder 29", 84 marines at the long guns), the razee's "the trimmers 79, the helm 2, the powder 22, the marines 14" (old "the trimmers 93, ..."); on their other fits three crews short on each, the long guns taking no marine (for the lead; Indf-D §6.4). Pins: `tests/test_indefatigable.py` (the beat at muster, the generator's report; new, the other fits), `tests/test_bellerophon.py` (`BEAT_LINE`'s two rows, the razee's division), `tests/test_bill_marines_and_flag.py` (the keyless files). No recorded passage holds either ship; lines any ship may say that move: the two files' "Beat to quarters!" line and what follows from their quarters (their trimmers, their marines' division, the robbing at quarters). With it, Bel-D §4.5's words on the mizen course's tack: the deck the mast stands through is the poop, the design's "quarterdeck" the slip (the lead's ruling (2) of 2026-11-10 at 19:30); nothing built moves* | old beside new in the tests named; the four whole logs and the captain's trials |
| The rulings' build, the review's mends (2026-11-12) | *the bilander's settee work waiting its turn alone, and two file notes. A settee order waiting its turn behind work that called all hands (a furl behind a take in, a take in behind a wear) is made all-hands work before the pipe-down where her watch would be too few for it the moment the hands were piped down (`Runner._after_all_hands`, `_too_few_piped_down`, `bill.on_deck_piped_down`, `Instance.held_up`), so that the hands are not piped down and called again on the same tick (the runner's own rule, playtest 7's finding 1); such work taken away before it began pipes down as all-hands work ending does. Gated on the settee's key and its own mark, so no other ship's work moves. Moved, the bilander's alone: one call and one pipe-down where there were two of each (the furl behind a take in by night done at +306 s, old +316). New: `tests/test_bilander.py`, three cases; `tests/test_bellerophon.py`, the 64 and a 74 with the far fight on, a strict expected failure for package 74's step 4's fault. The notes: the 74's mizen course's tack as ruled (the lead's (2) of 2026-11-10), the 64's lie a-try from rest as measured; each file's one note line by the generator. For the lead: the pipe-down falling while a group order's other sails wait for hands; the lie a-try's reading of "if the files can carry it". Figures in TuningNotes, "The review's mends"* | old beside new in the tuning notes; her tests broken on purpose by three scratch mutations; the generator byte for byte; the base's slow candidates, the captain's trials, the four whole logs and the whole fast tier against the bases |
| The lead's notes of 2026-11-13, (2) of 01:05, as built (2026-11-13): the far brain's mark | *a far ship of war that goes engaging from a plan state, in `freesail/world/brains.py` alone (package 74 closed and its files free, the lead's word): she takes the mark the stimulus read, as the near captain's `_mark` takes theirs (`FarCaptain._engaging_mark`: the mark in hand while in sight, else the nearest enemy within the breaking-off distance), in `resolve_state` where none is in hand and each minute in `engaging` (`_take_mark`, the `_work` branch it lacked), and keeps one in hand as chasing does: lost from sight, the nearest enemy within the breaking-off distance taken; none in sight, the mark kept while on the sea; none on the sea, she lies to; never a chase of nobody, which the body dropped, taking her from the sea (package 74's a4944b87). No new attribute; a checkpoint from before loads as it was. Measured at seed 7, old (94bfac27) beside new: the 64's case, the French 74 gone at tick 420 to on the sea, chasing the player's 64 to 0.28 miles, the 64 engaging her at 420; two far 74s from their passages, both gone at 180 to a fight of seven rounds, the Hero struck at 1200 and possessed at 1260; truth 7-358's world line for line as before; truth 7-196's places as before. **Truth 7-231 new** (the next of the spare block 7-230 to 7-239, §15), its bodies in `tests/test_far_action.py`. `tests/test_bellerophon.py`: the 64's case without the toggle, and the strict expected failure (the 64's case, the far fight on) one with it, its node id gone. **No recorded passage, digest or pin moved** (the four whole logs, the captain's trials, the gates and `TRIAL_TRADE_STRANGER_DIGEST` as at the base): nothing for the lead to re-pin by it. Lines any ship may say that move: a far ship of war (or an armed trader, packet or Indiaman under her book's `enemy in range` rows) going engaging from a plan state stays on the sea, so the lookout's "out of sight" of her that minute goes and the lines of the action now fought come (the far rounds, the guns heard, her strike or her mark's and the possession, her broadside at the player's ship where the cap has no room); no line's words changed. For the lead, not built: after the action her passage is not taken up (`engaging` no detour for the plan), measured: lying to "on passage" for good when the mark is gone, a captor bound on a passage chasing her prize at the engaging range (built for the plan-state road by the review's mends, below)* | *old beside new in the tuning notes' "The lead's notes of 2026-11-12 and 13, built", subsection 1, and Design-Prizes.md's step 4 note; the toggle (`brains.py` at 94bfac27) on an export; the new tests failing there and broken on purpose by three scratch mutations; the whole fast tier, the base's slow candidates, the far fight's file, the captain's trials and the four whole logs against the bases, no outcome changed but two pace tests under the machine's load (four slower), each of the four passing alone on both trees* |
| The lead's notes of 2026-11-13, (1) of 01:05, as built (2026-11-13): truth 7-196's crewed world | *truth 7-196's crewed clause alone, in `tests/test_bellerophon.py`: her world made honest and the clause kept. The three 74s, put where they were, are added to a squadron under the frigate's orders ("our squadron", the commander `the ship`, line ahead), where a member in company challenges nobody and is given her station on her (which she does not keep while the frigate lies to: the review's mends, below): the station moved from the station off the Lizard each kept alone to each one's station in her line, said; asserted at each thousand's end, as before, the cap and `CREWED_NM`, and now each 74 `in company`, and at the end no line of an action in her log. `CREWED_NM`, `CREWED_CAP` and `CREWED_FLOOR_TICKS_S` unchanged; no floor lowered. Measured at seed 7 on the owner's machine: the old world (S2 5.62 miles off at the third end) to the 74s at 0.29 to 2.79 miles at the ends and at most 2.79 at any tick, in company throughout, no shot; the best of three 150.3, 150.9 and 146.7 ticks a second in three runs. The roads that did not hold it, measured: the day's private signals alone (the frigate answers only by order: the same places); the signals answered by order (one of three challenging in a minute still judges her unanswered, the reply going to the last); a squadron under S0 (its commander changes state every minute, and with the frigate a member the set sails off). The docstring's "in action" taken out, old beside new. Recorded, not pinned: three crewed 74s in action, the thousand before the taking, 165.1, 165.6 and 167.0 ticks a second (the first thousand of the action 168.0 to 168.7). The frigate commanding 74s is the test's world, no claim of the period (JUDGEMENT). Nothing any ship may say moves; no other pin. For the lead, not built: three King's ships challenging one another in a minute take one another for enemies (each reply to the last challenge read); a King's ship commanding a set never speaks her own members and changes state every minute over a sail she knows* | *old beside new in the tuning notes' "The lead's notes of 2026-11-12 and 13, built", subsection 2, and her design's §14.4; the six worlds by the same script; her file whole, the far fight's file, `tests/test_known_truths.py`'s fast tier and the files reading the notes; the clause alone, run alone* |
| The lead's notes of 2026-11-13, (4) of 01:05, as built (2026-11-13): the marines by fit | *the 64's 'ardent class 1794' and the razee's 'as razeed 1795' alone: a fit's own `marines` (`schema.FIT_KEYS`, `FitSpec.marines`, a plain default left out of the pickle while None; refused in words beyond her marines), which the beat keeps in place of the bill's when she carries the fit (`Quarters.beat`); B1's module writes each by the bill's rule on the fit's guns, her marines less those at the fit's carronades, 68 (the 64's 84 less 16) and 38 (the razee's 50 less 12), JUDGEMENT in each fit's note, no establishment of private marines by rate or by year being on file (Ind §10.8, Bel §10 item 6; the owner's books give the class's men and no marines); the long guns take none, B7.b's rule. Moved, old beside new: the 64's 1794 beat 33 of 36 crews filled to 36 of 36, her 16 carronade marines at their guns, her division 84 to 68 ("Quarters: 36 gun crews manned, the trimmers 53, the helm 2, the powder 29, the marines 68.", no gun unmanned); the razee's 1795 the same men man for man (still three crews short, her trimmers set against 1796: for the lead); every other fit and file as before. Pins: `tests/test_indefatigable.py` (the other fits' beat, renamed; the generator's report); new in `tests/test_bill_marines_and_flag.py`. No recorded passage holds either ship; lines any ship may say that move: the 64's beat on her 1794 fit and what follows from her quarters there. For the lead: the 74's 1812 fit's figure by the same rule would be 83, not built* | old beside new in the tuning notes, "The lead's notes of 2026-11-12 and 13, built", subsection 3; the files that beat to quarters, pickle a fit or run the generator against the bases; the generator byte for byte |
| The lead's notes of 2026-11-12, (3)(b) of 21:20, as built (2026-11-13): a ship under another's orders | *the rank-4 rule's bound alone, six lines in `Judgement._alone` (`freesail/world/captains.py`): a ship under the orders of another, set or no set (package 71's least relation, read as `signals.commanded_by` reads it: the far body's vessel's own, a crewed hull's World's else her vessel's), is not alone, so she is left to her commander's book as a ship in a set is and the rule does not send her away on her own; a ship commanding others by the relation alone is alone as before. The two books' words (the head's comment and the knob's source) say it; no figure or row moved; no attribute. Measured at seed 7, old (ff58e07d) beside new: a frigate under her consort's orders and in no set, five miles north of the 74, investigates, chases and engages where she evaded (far and crewed), her consort, alone, evading in both; a British frigate under the player's 74's orders engages a French 74 alone and strikes where she evaded. **`convoy.yaml`'s escort:** as before, the player's brig-sloop under nobody's orders; with a French 74 put 2.5 miles north of her she evades at tick 900 and her four brainless merchant brigs, keeping company on her, go with her (0.2 miles); nothing of the scenario moves. New: `tests/test_bellerophon.py`, two slow cases (far and crewed), failing at ff58e07d. Lines any ship may say that move: a King's ship's or a commodore's of a lower class under another's orders and in no set meeting an enemy ship of the line: no hauling off, her own book's lines instead; no shipped scenario has one. For the lead: a commander alone hauls off and leaves the ships under her orders to stand on* | old beside new in the tuning notes, "The lead's notes of 2026-11-12 and 13, built", subsection 4; the files of the captains, the sets, the signals and the prizes, and `tests/test_known_truths.py` with its slow tier, against the bases |
| The lead's notes of 2026-11-12, (4) of 21:20, as built (2026-11-13): the gun named by deck in the struck carriage and the shut port | *the 74's and the 64's two lines alone, keyed on `Gun.of_deck`: the shut port's "The port of No. 3 larboard gun of the lower deck is shut; the sea is at its sill." (`combat/guns.py`, `Battery._drop_named`; old "The No. 3 larboard gun of the lower deck's port is shut; ...") and the minute's "the carriage of No. 3 starboard gun of the lower deck struck" (`combat/hits.py`, `_deck_hit`; old "No. 3 starboard gun of the lower deck's carriage struck"); every other gun's lines word for word (the frigate-36's, the brig's chaser). Every way of naming a gun by its deck with no side agrees with the trunk's rule for a bare number (`gunnery._of_the_side_meant`: the side engaged, else the mark's side, else the pair), measured in ten forms on the 74 and the 64; nothing mended there. Her design's words mended where they renumbered the razee (§5.2 item 7, §12.3, §15, §17.2 item 3; she has one gun deck); this document said otherwise nowhere. New in `tests/test_bellerophon.py`, three tests (the two lines on the 74, the 64 and the frigate; the ten forms), the by-deck cases failing on the old lines; no pin moved. Lines any ship may say that move: the two-deckers' shut port (`guns.port_shut`) and carriage struck (`action.hit`) alone* | old beside new in the tuning notes, "The lead's notes of 2026-11-12 and 13, built", subsection 5; the whole fast tier, the slow cases of the touched files, the captain's trials and the four whole logs against the bases |
| The lead's notes of 2026-11-12 and 13, the review's mends (2026-11-13) | *the five commits' two reviews, each finding reproduced first, in one commit. (a) `freesail/world/brains.py`: a far ship gone engaging from a plan state holds her plan (`PASSAGE_HELD`, a key of the brain's business; no attribute), saved as a detour's, not saved over by the action's detours, taken up at her next plan state; her mark kept each minute only on that road, so package 74's road (engaging from a detour) is as at 94bfac27. Measured at seed 7, old (dfbe4031) beside new: a French 74 bound for Brest, her prize taken, "on passage" chasing her prize for good to on passage for Brest (49.282 to 49.126 N in 4,620 ticks, the prize in company); truth 7-231's captor on passage at 1320 with her plan; 74's road's two cases back to 94bfac27's. (b) `freesail/world/captains.py`: the relation `under_orders_of` leaves her to her commander's book only while the commander is on the sea and has not struck (`_commander_on_the_sea`): her commander gone, a frigate under orders evades a 74 at 600 where she engaged and struck. (c) `freesail/combat/far_action.py`: at a crewed cap of nought a far ship engaging the player's ship replies by the tables (`_fallback_reply`), where she lay alongside and never fired: the 64's case at the cap nought, a broadside at 360 and every three minutes. (d) `freesail/crew/quarters.py`: the marines back from their muskets go to the carronades alone where a fit or the bill keeps marines (`marines_to_guns`, `_marines_kept`): the razee's 1795 "twelve back to the carronades" for "40", no marine at a long gun. (e) Truth 7-196's records: the 74s in company do not keep their stations while the frigate lies to (straggling by the set's own lines; S2 2.79 miles at the third end, past 4.0 at about tick 8,500); the docstring's in-action figures and the JUDGEMENT moved as the ruling has them. (f) The pumps' record: the owner's 29 tons an hour the first chain pump by four tired idlers, the reading naming every pump. (g) Words: "her orders"; `tender.yaml`'s Raven names the relation (nothing of hers moves); Design-Prizes' postscript. New tests: two in `tests/test_far_action.py`, one in `tests/test_bellerophon.py`, two cases in `tests/test_indefatigable.py`; 7-231's body and its three cases assert the passage held and taken up. Lines any ship may say that move: such a far ship's passage after the action; 74's road back to 94bfac27's; the hauling off of a ship whose commander is gone; the far reply at a cap of nought (`action.far_reply`, `action.hit`); the marines' "N back to the carronades" where a long gun is short. For the lead: 74's road after the action (one word, measured); the far body's strike to the player's shot; a crewed member's station on a commander lying to* | *old beside new in the tuning notes, "The lead's notes of 2026-11-12 and 13, built", subsection 6; the new tests failing on dfbe4031's code; the base's slow candidates, the captain's trials, the four whole logs and the whole fast tier against the bases* |
| The lead's ruling 10 of 2026-11-13, one road, as built (2026-11-13) | *the hands called when the watch is too few, the settee's road and package 109's made one, the settee's, on the trunk's merge at caec1983: `send_boat`'s file takes the key as `too_few: all hands until manned` (`crew/hands.py`, `CrewRequest.until_manned`; the same call by the settee's trigger, the work keeping its number, the hands piped down once it is manned, not at its end), read in `Runner._take_hands`, `_manning` and `_after_all_hands` (its gate `all_hands or held_up`; until-manned work waiting its turn held up on its number); `CALLS_HANDS_WHEN_SHORT`, `HANDS_CALLED_FOR`'s road, `_hands_called_for` and `_pipe_down_after` gone; 109's mark on a trunk checkpoint's boat read on load as `held_up` (`Instance.__setstate__`). Measured old (caec1983's export) beside new: the bilander's boat in both watches by night and by day, the smack's and the merchant brig's in their short watches, 109's own case and the settee's four orders by night and by day, every whole log the same digest line for line; a trunk checkpoint taken mid-call runs on to the export's own digest. Moved, one case as first recorded (the review found three more and a save that never called, the next row): work that called all hands with the boat waiting behind it (the settee set, then `go ashore`, the bilander at 04:30): one call and one pipe-down at +157 s, the boat begun then with six, away at +554 s, where 109's piped down, called again and began her with four at +158 s, away at +558 s. Truth 7-542 and 109's step 2 tests unedited and passing. For the lead's ruling: `tests/test_settee.py`'s `test_only_the_settees_files_call_all_hands_where_the_watch_is_too_few` fails as it stands (its files saying `too_few` now include `send_boat`, which the ruling gives the key), left unedited, the one-line move proposed. New: one test in `tests/test_hands.py`. Lines any ship may say that move: the boat's call and pipe-down where she waits behind work that called all hands in a short watch. Figures in TuningNotes, "The lead's ruling 10, one road (package 75)"* | *old beside new in the tuning notes; the guarding tests broken on purpose by three scratch mutations; the named files' suites* |
| The lead's ruling 10, the review's mends (2026-11-13) | *the review of 7b067c6b, each finding reproduced first, in one commit. (a) `Instance.__setstate__`: a boat waiting for hands in a save written before her file said `too_few: all hands until manned` (on the trunk, where 109's road called for her by her evolution's name, or before 109) loads with the key read from her file as it is now; as first built she never called on this tree. Measured on the review's checkpoints, the bilander at 04:30: a save of 79478482 loaded on the tree runs to eeaa5bb6, the trunk's own (as first built 768f2276, still waiting after 4,000 s); saves of caec1983 and of the trunk waiting behind the log call at +1 from the load, in at +3,050 (a29b97b9; as first built begun only at 06:00, in at +9,247); the mid-call saves still f4cdd3f8. (b) The record: three more cases where the boat's lines move, old (caec1983's export) beside new. The boat ordered while the short watch is at other work (`heave the log`, `go ashore` 2 s after, the bilander at 04:30): all hands called at once (+3), where 109's said the waiting line and called when that work was done (+39) (f2829534 beside badb8a8a). A deck enough counting a hand busy at no work of the runner's (a hand at the pumps, by reading; the bilander at 02:30, a hand made busy in the probe): the waiting line, where 109's called (250df54c beside 3b7dc776). The boat belayed while all hands come up to man her: piped down at the belay, where 109's left them up (a6113da4 beside 3e87bbe7). The record's "by reading, not met in any measured case" and "No line of the boat's moved" corrected; 109's step 2 postscript amended. New: cases in `tests/test_hands.py`'s test of the key. Lines any ship may say that move: the boat ordered while the short watch is at other work (the call at once, not the waiting line); the boat ordered where a hand at the pumps makes the deck enough (the waiting line, not the call); the boat belayed while the hands come up (the pipe-down). For the lead's ruling: the boat's trigger, (a) as built, (b) the review's one line, or (c) 109's own trigger for until-manned work (my pick: every measured case at caec1983's digest but the two where the one road's call and pipe-down differ, the boat behind all-hands work and the belay mid-call). Figures in TuningNotes, "The lead's ruling 10, one road (package 75)"* | *old beside new in the tuning notes; the new cases broken on purpose by a scratch mutation; the slow candidates, the captain's trials, the four whole logs and the whole fast tier against the bases* |
| The lead's ruling 10, (c) built (2026-11-13) | *the boat's trigger made 109's own for work manned and piped down at once (`until manned`), two lines in `Runner._watch_too_few`: it calls where its request came back too few and no work of the runner's has the hands, all hands not up, not at quarters, no party named; the settee's `too_few: all hands` keeps its own trigger. The road stays one (one key, one call, `held_up`, one pipe-down); the boat's lines are kept. Measured in memory beside caec1983: the seven boat cases, 109's own and the settee's eight orders at caec1983's digests; `heave the log` then `go ashore` back to f2829534 (the waiting line at +3, the call at +39); a hand busy at no runner work back to 250df54c (the call at +1). Still differing from 109's, both mends: the boat behind all-hands work (413d04b1) and the belay mid-call (3e87bbe7). `tests/test_settee.py`'s file set moved, old `set(SETTEE_FILES)` beside new `set(SETTEE_FILES) \| {"send_boat"}`, with the settee's four not until manned. Figures in TuningNotes, "The lead's ruling 10, one road (package 75)", "(c) built"* | *old beside new in memory; the named files' suites; the whole tiers in ruling 11's gate* |
| The lead's ruling 11 of 2026-11-13, as built (2026-11-13): the working officers | *a merchantman's master or mate counted a hand of their own watch for deck work only where the watch's whole number (every hand of it on board and fit, whatever they are doing) is under the work's want (the request's own `wanted`), on ruling 9's probe otherwise: never aloft, for all hands, at quarters or for one of the twelve manoeuvres, taken last, and back to the conn when a manoeuvre begins (`Runner._working_posts`, `_watch_whole`, `_to_the_conn`; `hands.post_watch` and the pool's `posts` flag; `Script.crew_away`, the boat away). The watch a post heads is its people file's (`watch:` on the master's and the mate's entries, the master the larboard and the mate the starboard, JUDGEMENT), read at the muster into `Crew.post_watches`: the merchant brig's, the smack's and the topsail schooner's here, the bilander's in the next row. No ship file and no muster moves (ruling 9's unapplied diff wrote the watch into the three files and the posts' own watch, and four tests of theirs moved by it: for the lead, in the tuning notes). Moved: nothing of the three's passages, digests, truths or tests; their lines of who hauls only, where their watches are too small (the smack's three and two, the merchant brig's seven and three); the schooner's seventeen and sixteen are over every want of her watch's work on deck, so her post is never counted for it* | *the merchant vessels' and the crew files, the settee's, 109's, the generator's and the guards that list every file, and ruling 9's fast and slow movers, with a count of every post put in a pool by ship; the five recorded passages sailed whole beside ruling 9's base; old beside new in the tuning notes' "The lead's rulings 8 and 11"* |
| B4, the bilander's nine, as built (2026-11-13), the lead's ruling 8 on ruling 11 | *her company nine (`tools/ships/bilander.py`: complement 9, the afterguard two, an able seaman and the boy, one to each watch; her shares as they were), JUDGEMENT within the sourced range of eight to nine, the three sources by page in her complement's note (Macpherson's register figures for 1793 and 1794, the Transport Board's rule of 1797, the prize papers' medians); her people file's `watch:` on the master (the larboard) and the mate (the starboard); her description's "nine hands". Her file alone of the eighteen moves, through the generator. Her watches three and three: either begins every request that is a watch's work on deck by night and by day, the post making it four by night and five by day with the cook, her work aloft begun by its three, while the post who heads the watch is free on deck (their person below or busy, by night the work wanting seven waits, as at eight: the next row); nothing calls all hands with her watches whole (with a hand of the watch sick, the settee's loosing and furling aloft do). A save from before loads from its checkpoint with her eight and goes on as at bfb10c6f. Moved, her own tests alone, old beside new: her company (renamed to nine), her muster, the generator's report, her quarters, her helm close-hauled and in the polar harness, truth 7-198's dip, the wear after a settee order (a larboard case new), and the settee's road sailed on her eight as a save from before holds it; three tests new at nine* | *her tests whole with the slow; the merchant vessels' and crew files, the settee's, 109's, the generator's and the guards again; condition (c) measured in memory, each watch by night and by day, old beside new, in the tuning notes' "The lead's rulings 8 and 11"* |
| The lead's rulings 8 and 11, the review's mends (2026-11-13) | *the review of 04858415 and d6a88e2e, each finding reproduced first, in one commit. (1) A post's hand never outlasts what counted it: each tick `Runner._posts_off_the_work` takes a post off the work they hold where their person is no longer aboard, well, free and on deck (`People.off_the_deck`), at quarters, or with all hands called or coming; the work goes on short or is held, said ("Belayed setting the foresail: the master gone below."), and taken up again when hands come (old: her captain gone below hauled at the fore sheet from the cabin). Condition (c) is recorded with its limit: it holds while the post who heads the watch is free on deck. Whether that watch should begin its seven-handed work otherwise is the lead's. (2) The post hauls at the boat's falls and stays aboard when she leaves the side, the boat going on with the rest (`Script.crew_away`, now the kedge's boat too, from her pull out to her pull back); old, the master an oarsman at the quay while their person stood on the quarterdeck. (3) An order naming a watch counts its post where it begins as where it was judged (`_pool`, as `_check_party`). (4) At quarters or with all hands called the post goes to the conn, by (1). (5) `_to_the_conn` is called by `_take_hands` before the manoeuvre's line, the hands of the work it holds topping the manoeuvre up, and says the hold as a manoeuvre's belay does ("Belayed battening down: stations for wearing ship."; old, a short line naming hands that joined the wear that tick). (6) Which ships haul: the lugger's and the cutter's files, whose people serve a privateer and the King's, the revenue and the hired cutters too, are given no working officers; the coaster lugger and the coasting cutter for the lead. (7) A far prize's prisoners keep the watches their posts head, so that retaken they haul again. (8) A comment named the unbuilt `works_with_the_watch`. Moved: one call in this step's own test in `tests/test_hands.py` (`_to_the_conn`'s arguments), its assertions kept; nothing of another ship's passages, digests, truths or behaviour. New: five tests of hers, one in `tests/test_hands.py`. Figures in TuningNotes, "The lead's rulings 8 and 11", "The review's mends"* | *the review's probes and a tree of d6a88e2e beside the clone, old beside new; the new tests failing on d6a88e2e; the merchant vessels' and crew files, the prizes' and 109's; the slow candidates, the captain's trials, the four whole logs, the generator and the whole fast tier against the gate's runs* |
| Phase 5, the made-out rule (2026-11-14), the lead's 12th's (1) and ruling 17 | *the 64's and the 74's rig word "a ship of the line" (old "a ship", the frigate's), through the generator and the index, so that the tops rank a two-decker 4 at her rig's distance (`RIG_MADE_OUT_NM`, JUDGEMENT on the distance); the razee "a ship" as before. A far vessel's `size` of another read from what is made out (`size_of_words(words_at(level))`, nought while "a sail"; old `_size_of`, her true class at any distance, gone). Every other description ranks the same by its rig word, its words made out and its class. Moves nothing in B7.e's world, said so that the truth is not read as proving more: the crewed frigate makes the 74 out a ship of the line at 2.92 miles but no nation until a mile and a half, and hauls off there as before, the rule acting on an enemy known. (b), the cautious frigate, not built: package 71's road (the private signal's reach). Pins moved: the two descriptions' tests (the rig word). Figures in TuningNotes, "Package 75, Phase 5"* | *the files that judge strangers, far and near, with the slow; a crewed probe old beside new; the generator byte for byte but the two files* |
| The lead's readings of cda12ec9, the far fight, as built (2026-11-14): (F1) to (F6) and (C7)'s far fight | *9f3140b1, 2e5700a3 and 40ef299e, merged on the package's branch at 667164e2. (F1) the reply at a cap of nought out (`far_action._fallback_reply` as before 2d2bbd8b), its one mend package 77's (a far body that fires on the player and one he can hurt, together). (F2) to (F5) one cause, a relation kept after the thing it stood on is gone, and one answer to it where it lives: `freesail/world/relations.py` `still(world, holder, other, what)` (MARK, STRUCK, PRIZE, SUPPORT), asked in every place a relation is held, for both bodies (the far rounds' `_pairs`; the far brain's `_may_fight`, `_engaging_mark`, `_take_mark`, `_enemy_struck`; `Judgement._prize_taken` and `_alone`; the rules captain's `_take_possession` and `_enemy_struck`; `prizes.far_minute`, `prizes_of`, `_captor_near`; `squadrons._covered`; `signalling._obey`); SUPPORT within the set's `lost_nm` (squadron 8, convoy 6, blockade 12; the squadron book's 8 for a ship under orders in no set), JUDGEMENT; the set's pace counting its prizes (a captor with a slower prize at nine tenths of the prize's best, JUDGEMENT, moving 72's and 74's roads for every far captor with a prize); the far record's `struck_to`; `_obey`'s lines naming the sender by her name ("By the Amethyst's signal: ..."). (F6) recorded, not mended. Moved: `test_a_far_ship_replies_to_the_players_ship_by_the_tables_at_a_cap_of_nought` out (its replies at 360 and 540 and its line), in its place none in the half hour; two docstrings of `tests/test_bellerophon.py`; no other assertion, and no recorded passage, digest, line count or tick; two scratch worlds' own log digests (7-231's, the 74-and-frigate world), pinned by nothing. New: `tests/test_relations.py` (ten), the cases in `tests/test_far_action.py` (F2's three roads, F3's cut-out and `_pairs`, F4, F5 and a control, a save in mid-engagement, F1). Figures in TuningNotes, "The lead's readings of cda12ec9: the far fight"* | *each new test failing on 53c14457; the named files' fast and slow tiers against the bases cut to them, no outcome changed; the four whole logs and the trials' three digests as at the base; the generator 18 of 18* |
| The lead's readings of cda12ec9, the crew and the evolutions, as built (2026-11-14): (C1) to (C8) | *3e7226b9 (C2), d039243e (C6, C1, C3, C8, C7), 594234b4 (C5), 32372167 (C4, C7) and 0e2d65b5 (the record), merged on the package's branch at b30c0553. (C1) one cause, work paused and begun again as if new: the script's beginning check read only as work begins (`_failing_condition(begun=...)`), a resume and the next step reading the file's `requires` alone; (C6) the pause, the release and the "Belayed" line one road, `Runner._hold`; (C3) the post's leaving said in the short line's words where the work goes on short; (C8) ship work named by its file's `doing:` key (21 evolution files), read in `Runner._doing` alone and by its two copies; (C2) the bilander's own `hands:` figure, six, for heaving to and filling away (a new ship-file section, `ShipSpec.hands`; JUDGEMENT; her file alone moves); (C4) the schooner's test saying what is so; (C5) one road to all-hands work for itself (`Runner._made_all_hands`) and one judge of the call (`Runner._calls_for_itself`); (C7) the owed tests, two real checkpoints written on the trunk at 1eea8d18 kept under `tests/fixtures/saves/`. Moved, old beside new: the cutter's two belays ("Belayed heaving lead" to "Belayed heaving the lead"); the bilander's forced-round fill-away hoisted +177 to +144 s, the same band; her nine sweep extended by `NINE_MANOEUVRES`; the schooner's test renamed (`test_the_schooners_posts_are_counted_only_for_the_anchor_work_that_wants_twenty`). Digests moved by words alone, the lead's to re-pin: `TRIAL_STATION_GALE`, `TRIAL_TRADE_THICK`, `GATE_5B_SCHOONER`, `GATE_5C_MERCHANT`, `GATE_6A_FAKE_CAPTAIN`, the first action's whole log. New: `tests/test_held_work.py` and four bilander tests. Figures in TuningNotes, "The lead's readings of cda12ec9: the crew and the evolutions"* | *every scripted evolution held and taken up again, and the 23-case sweep, failing on 53c14457; the generator 18 of 18 but her file; check_viewer_guns clean; the named files' tiers against the bases* |
| Phase 5, the razee's trimmers by fit (2026-11-14), the lead's ruling 13 | *1a0f5fac, merged on the package's branch at d7fbea68: one road for every key a fit may give (`schema.FIT_OWN_BILL = ("marines", "trimmers")`, a fit's `trimmers` in the bill's form and refused in words where it cannot be; `quarters._on_her_fit`, read by the marines kept and the trimmers alike; the generator's `fit_bill`, the bill's own rules run on each fit's guns, writing a figure only where it differs). The razee's 'as razeed 1795' tells off its own 51 (9, 12, 14, 7, 9), JUDGEMENT: the beat mans 22 crews where it manned 19, no gun unmanned. Moved: the razee's file by seven lines (the other 17 byte for byte); `tests/test_indefatigable.py`'s fit-beat row of the razee (crews 19 to 22, trimmers 79 to 51, the unmanned guns to none; a `powder` column added, two ids new) and its generator-report test; the pickled-state pin of `tests/test_bill_marines_and_flag.py`. No digest; a real checkpoint of the fit made at 53c14457 kept (`tests/fixtures/saves/pre-ruling-13-razee-as-razeed-1795.checkpoint`), loading and beating as before. Figures in TuningNotes, "The razee's trimmers by fit (the lead's ruling 13, 2026-11-14)"* | *every fit of every file whose bill keeps marines beaten at muster; the generator byte for byte but her file; check_viewer_guns clean* |
| Phase 5, the truths moved (2026-11-14) | *nothing: the drafts of 7-185 to 7-199 and 7-230 (25 test functions) moved by number into `tests/test_known_truths.py`, their helpers imported where they live; 7-231 there already, checked; `SLOW_TESTS`' node id of 7-191 moved with it. No assertion, band or figure changed. Figures in TuningNotes, "Package 75, as built (Phase 5)"* | *the touched files whole, `--slow`, four workers, before and after the move, each moved truth's outcome old beside new by its node id* |
| Phase 5, the whole-change review's mends (2026-11-14) | *one commit on the package's branch, "Package 75, Phase 5: the whole-change review's mends", the review of 80e703c7 by four lenses, twenty-one findings each reproduced first, none refuted. By cause: a change of hands makes her a new party to every judge on the sea (`relations.changed_hands` from `prizes._nation_words`); one mark rule for both bodies (`Judgement._may_fight` the one answer's `MARK`, `Captain._mark`, the order's "her"), and a crewed cruiser retaking a far prize of her nation by coming up; `STRUCK`'s taker within her set's distance (JUDGEMENT) and the strike's record ended with its colours up (`prizes._set_colours`); how she is rigged apart from what the tops make of her (`ships.rigged`: the hail and the glass of a two-decker as before 53c14457, the two lines 53c14457 moved unrecorded); the files' words read from the files at load (the work's name from the registry by id, a far vessel's rig's word from her description); why work is held (`Instance.held_by`: the anchor keeps the ship's work a post's leaving held, the reading says "held for hands"); what stands through held work (`Script.standing`, three scripts); a part's work by its file's `doing:` ("cutting away the main mast", "goose-winging the foresail"); the pipe-down refusal by the request as made; a ship file's `hands:` read over a numbered line alone, every file's held to the registry; the new ships' powder barrel by Adye 1804 p. 46 (five files by their notes). Records brought true: (C2) is the symptom's mend (its row above), the one answer is asked where a relation was found (the far fight's row above: not everywhere), the fit's road the marines' and the trimmers'; the designs' as-built notes. Not built, the lead's: the razee's lie a-try, the merchant brig's opening anchor (nudge 11), the filling by fit (TuningNotes' one list, items 23 and 40 to 44). No digest moved. New: `tests/test_mends_75.py`, a trunk checkpoint of a far 74 kept. Figures in TuningNotes, "The whole-change review's mends"* | *every new test failing on 80e703c7 but its controls; the slow candidates, the trials, the four whole logs, the generator and check_viewer_guns, the whole fast tier and ruff, once on the final tree (the same section)* |
| The lead's last list (nudge 12), its two builds and their review's mends (2026-11-14) | *2f7efc11 (the far fight and the relations, items 1 to 7) and 7941856a (the crew, items 8 and 9), merged on the package's branch at 6eb5d513 and 0dcdb8cf, and one commit, "Package 75: the last list's review mends", the review of 0dcdb8cf, seven findings each reproduced first, none refuted. By cause: an order with no mark never falls back to any sail (the order's "her" the nearest sail her captain holds an enemy and may fight, else refused in words; refused in her own state's words while her colours are struck); who has fired on whom is one record on the sea's World by the ships' ids (`relations.fired`), written by every road of fire and read by both bodies' judges, so that false colours end no far fight; a change of hands ends every relation held on her (`relations.changed_hands`: the sails spoken and the chases given up, the player's hail of her in both its flags, the shots, the orders, the far rounds' book, and the batteries laid on her, which hold their fire with a line); `still` answers the holder's being and `SUPPORT`'s side (JUDGEMENT); the player's ship's own names read on her own hull whichever hull is current (`relations._players`); held work taken up is refused where what must still be true is not, for every script a post can hold; a work's words from one key in its file (`work:`), both forms by one road, the clearing of a wreck and the striking of the topmasts in their own; the library's conditions worded as the runner reads them. Moved, old beside new in their sections: truth 7-141's order named, the signal test's two lines, truth 7-542's call and four other tests' words, the two naming sweeps' pins, the catalogue's refusal read to the work's words. Recorded lines by their words alone, every tick, kind and count the same: the first action, the encounter, the station lee shore and gale, gate 5b's schooner, the trade stranger, the merchant intent and gate 5c's naval cruise (7941856a's item 9); no digest moved by the far build or the review's commit; the build machine's pins the lead's. Not built: items 40, 41 and 23, the JUDGEMENT calls, the cold review's two, the listed items and the older finds (TuningNotes' one list, 45 to 67). New: `tests/test_far_last_list.py`. Figures in TuningNotes, the two builds' sections and "The last list's review mends"* | *every new test failing before its mend (the list's on 20a8e2e3, the review's on 0dcdb8cf); the four whole logs and the six recorded passages sailed with their lines on both trees; the slow candidates, the trials, the four whole logs, the generator and check_viewer_guns, the whole fast tier and ruff, once on the final hash* |
| The lead's last list, item 5 as sent back (2026-11-14, nudge 13) | *at a change of hands every battery laid on her gives her up as its mark where the one answer (`MARK`) says she is no mark, whether or not it is firing (`combat.action._watch_changed_hands`), the fire held and the deck told once ("... is retaken: the guns hold their fire." or "... she is the guns' mark no longer."); a fire-mode order with no mark standing answered as one with no mark is (`orders.gunnery._mode`, "No mark is engaged: ..."). Old (2190ce29): a held battery kept the retaken mark, a later "fire as they bear" fired into her and a book's standing "open fire" put 34 shot into her; now neither fires. No recorded passage moves. The readers' twelve items not asked go on the one list (68 to 79). Figures in TuningNotes, "Item 5, as sent back"* | *three tests through the player's and a crewed hull's doors, each failing on 2190ce29; the four whole logs and the captain's trials as at 2190ce29; the files that fire, hold or retake* |
| B4, as built (2026-11-08) | *nothing of the existing ships: her module writes her file alone, every other file of `data/ships/` byte for byte as it was at each step; her rows in `world/ships.py` new keys and words only. Her own tuning, old beside new: `clr_x_m` +0.40 to +2.25 at her step 4 and +2.0 at her review (her helm, tack, wear and heave-to; not her polar; at +2.25 forced round hove to in 8 kn). The shared lists her file joins: `tests/test_profile.py`'s `MODULE_FILES` (`[]` to `["bilander.yaml"]`, made for the commit directly before her file) and `tests/conftest.py`'s `SLOW_TESTS` (her first hour, 13.3 s alone; her sailed beam reach with truth 6's form, 9.3 s). Shared guards that read every file and fail on hers until their owners name her, none hers to amend (her design's §13): `tests/test_schooner_mast.py`'s count of sixteen files; `tests/test_neufchatel.py`'s role guard, wanting her row in `ROLE_BY_INTENT` (merchant four times, then privateer, fisherman, packet, commodore) and `bilander.yaml` in its `own_sub_type_role` table; twenty of `tests/test_view_geometry.py`'s cases (its per-file tables, the first round stern, her settee's sheet, and `test_no_committed_file_carries_a_settee_so_none_draws_one`), B5.6's. No engine file and no data table changed: D44 (c)'s `settee` row not taken (rule 5's static case holds on her file), so `tests/test_sails.py` is unmoved; no B3 follow-up (the heave-to's way and the untried manoeuvres as B3.3 built them). The shared guards named her the same day, the whole fast tier run once with her file in: twenty-two in B2's, B3's and B5's files, each naming her exactly (her role row and the count of seventeen files; the viewer's tables by file, her round stern with lights and no gallery, no boom, her settee's sheet to its block, the settee guard turned to hers alone), no viewer code changed; one recorded departure, her settee's block drawn 0.76 m outboard of her round counter (`BLOCK_OFF_HER_SIDE_M`), for the lead's ruling* | *her tests and the tuning notes, "The bilander (package 75, B4)" and "The shared guards name her", old beside new; her tests broken on purpose by scratch mutations; the junit against the fast base on the files that read hers, and the whole fast tier against it* |
| B1 stage B | the 64's own figures (her polar, her balance: the mizen course's offset from 0.8√A in place of the stand-in's 11.1-m head; the driver); both files' bytes for the hull's shape keys and marks (no behaviour, no port triple) | old beside new in her notes |
| B3.1-B3.3, B3.5 | none expected: every change is keyed on something no existing file carries (Ext §11). The library's count of evolutions (`tests/test_agents.py:1873`), a count of data files, moves with each step that adds evolution files: B3.1 98 → 104, B3.3 → 108 | the guards; the trace; the count old beside new |
| B3, B5 (conditional) | `tests/test_sails.py:65-74` (B3's), only if rule 5 fails and a settee row is added (D44(c)); `tests/test_view_geometry.py:572-602` (B5's), only if the new files join its list and the sprit topsail's trapezoid falls short | old beside new, bisected; never a sail left out of the test |
| B5 | the drawing; the pictures' standard deviation and dark fraction (thresholds expected to stand) | old beside new in the notes; screenshots |
| 0H | nothing: no file carries a shape key; the served graph gains `hull.stations`, which nothing draws until B5.6 | the byte test, the guard, the fast tier |
| SW-2b.1 | nothing: helpers only, no file written | the byte test |
| SW-2 with SW-2b.2 | the eight files' bytes (profile, port guns' `height_m` and `deck`, the shape keys and marks; three keys of text, the brig's and the cutter's era notes and the letter of marque's source); no behaviour: every log line, tick and dynamic of the eight identical, all ten polars byte-identical. **Pins moved, as landed:** truth 7-185's brig band, the one pin the lead moved, drafted in `tests/test_profiles.py` for Phase 5, 1.22-1.52 m to 1.555-1.585 m (the lead's point 4); `tests/test_scenarios.py`'s `test_a_merchant_brig_free_sails_a_merchant_brigs_own_file` compares her hull but for `profile.ports_m`, which the lead's point 5 makes differ, the difference pinned by `tests/test_hull_brig.py`. The shared tests that named a shipped file as having no profile now build one in the test (`tests/test_profile.py`, `test_hull_form.py`, `test_ship_particulars.py`) | old beside new in the tuning notes, "The eight hulls"; the trace on a clean archive |
| B5.6 | the drawing; the pictures' standard deviation and dark fraction (thresholds stood, unmoved). **The hull step's mends, as landed** (the lead's point 10): the band on the drawn side, the head's back strip, foot and wedge, the taffrail by the stern's line, the painter's order (§6); `tests/test_view_geometry.py`'s tables and `RIGHTLY_WITHOUT` | old beside new in the tuning notes, "The eight hulls"; the owner's sheets, `docs/playtests/2026-10-31-hulls-the-eight/` |
| SW-1 | the hull step's standing comparisons against its base commit, which take the whole document or each fit's keys, to rebase old beside new: `tests/test_hull_frigate.py` and `tests/test_hull_brig.py`'s `test_no_figure_the_physics_or_the_gunnery_reads_moved`, `tests/test_hull_cutter.py`'s `test_a_diff_of_her_physics_keys_against_git_shows_none`, `tests/test_hull_schooner.py`'s `test_no_figure_the_physics_reads_moved`; the `charges` and perhaps `powder_barrels` of the frigate, the brig, the cutter's "long guns" and the privateer's two fits (bytes); `tests/test_magazine.py:59` (`("carronade", 32, 2.6875, 160)` → `2.625`, 159) and `:61` (`("swivel", 0.5, 0.25, 124)` → `0.125`, 122): `fill_seconds` gives 159.4 and 121.9 against the test's ±0.5 (the shared draft, measured); 86's 7-161 to 7-171 where they pin powder, barrels or filling times (measured). *As built (2026-11-09): the lead's rule (the stage 0 read, item 1) applied, since the gate moved a figure in five of the eight files (§10's as built), so the eight's charges stay as filed and none of this row's file pins moves: the standing comparisons (they read the parsed document, and no figure of the eight moved), the eight's `charges` and `powder_barrels`, 86's 7-161 to 7-171 and every other truth (7-162 to 7-165 and 7-169 in the fast tier, 7-161, 7-166 to 7-168, 7-170 and 7-171 in the slow, each passing as at the base; the first pass's record had them all in a fast run, where the slow six are not). Moved, old beside new, each bisected (the old form passing at the base and failing here, the new the reverse): `tests/test_magazine.py:59` and `:61` as this row has them (now `:68` and `:72`); `tests/test_bilander.py`'s fit, her swivel 0.25 → 0.125, a new ship's. `test_an_old_fit_and_an_old_bill_read_their_plain_defaults` keeps the base's swivel 0.25: the first pass had moved it to the table's, and the review's mend (§10's as built, §16.2's) has a fit without charges keep the shares as filed. The bytes: the eight's eleven charges notes, the 64's and the razee's four, the bilander's note and swivel charge, the *Neufchatel*'s one note line. The end runs on the final tree, against the base's junit: the slow candidates (B4's 84 files) 294 passed, 9 failed, 9 xfailed and 1 skipped, the two changed outcomes the pace floors of truth 51 (failure → passed: wall-clock, the base's run under a heavier load) and the nine failures the base's; the captain's trials the base's three on this machine's digests; the four whole logs the base's in every field; the generator `cmp`'s 17 of 17; the viewer's guns clean; the fast tier 7,063 passed, 2 skipped, 1 xfailed, changed outcome none, 27 new cases, all `test_magazine`'s and passing (the two re-pinned rows under their new ids, whose old ids are gone; the table's twenty keys, its set, the shares it confirms, a gun it does not name, the eight as filed and the new ships by the table, the viewer and an old fit by the file).* | old beside new, on the one commit |
| SW-4 | the same standing comparisons as SW-1's, and `tests/test_hull_smack.py`'s `test_her_file_but_for_her_lines_is_what_it_was_against_git`, her fits landing; the privateer's arc, if it moves from [60, 140]: `tests/test_pivot_gun.py:184` and her pivot's pins; quarters beaten in an unarmed schooner, lugger or smack (measured); §8.4 only if ruled in: far and crewed merchant brigs, `tests/test_ships.py:103`. *As built, the files' side (the first pass): the standing comparisons rebased on the keys it writes alone (the frigate's, the brig's and the merchant brig's, the cutter's, both schooners', the smack's); the arc 60-140 to 62-141 (`tests/test_pivot_gun.py`'s two pins, `tests/test_profile.py`'s); stage 0's description pin, the Speedwell's and the lugger's and the smack's "no armament" pins; the quarters beaten unarmed meet the bill (helm 2 to 1, the powder by one), no pin; the brig-sloop's "ten ports a side" moves two digests with no tick or line (the naval cruise's, the station's stranger's), re-pinned, and the trade trial's stranger, which fails on this machine at the base, reported with both figures; no whole log moved. The merchant brig's index row is the second pass's.* *As built, the world side (the second pass): §8.4's pins, each for the far and crewed merchant brigs' file alone (bisected: each old form passes with the row put back on `brig.yaml` and fails without): `tests/test_ships.py:103` (her file `merchant-brig.yaml`, the brig-sloop's `brig.yaml`); a crewed merchant brig's people, eleven of the brig-sloop's to her own six (`tests/test_crews.py`); stage 0's description pin as the files' side rebased it, the merchant brig's now with her fit and roles (`tests/test_profile.py`); truth 7-389's say ashore (`tests/test_knowledge.py`: her master's station is her mate's, her master commanding her) and truth 7-401's boat (`tests/test_boat_names.py`: the posts every hull shares the master, the boatswain and the carpenter, no merchant brig having a gunner, and her mate refused where the lieutenant was); the word ashore (`tests/test_people.py`: her mate ashore, apart from her captain) and a far hull told as herself (`tests/test_the_ship_herself.py`: "a merchant brig ... 4 long 6-pounders ... 16 souls ... Mr Bradley" where she was the Diligence-class brig-sloop under Captain Pope); and `tests/test_subtypes.py`'s own (the `NEW_ROLES` allowance gone). No digest, truth's figure or trial moved, the convoys and the trade trials among them (the trade trial's stranger 826d8855f87befdc as the first pass left it); the four whole logs the base's; the player's merchant brig's own class 0 to 2 (`size_of_file`, now that a row names her file) moved no pin; an old checkpoint, save and replay with far and crewed merchant brigs load and run on; quarters beaten unarmed pinned (`tests/test_subtypes.py`); truth 7-191 drafted there* *As built, the reviews' mends: `tests/test_captains.py:102` (a row's `unless` one stimulus or several); `tests/test_crews.py:47` and `:359`, whose `endswith("brig.yaml")` had changed subject with §8.4 and still passed, now `"/merchant-brig.yaml"`; `tests/test_subtypes.py`'s own (the refusal of one role in the singular, the revenue cutter's way out of `evading`, the sub-types after "the", the crewed first role); the four ship files' notes and sources (no key the physics, the gunnery or the served words read). No outcome, digest, truth's figure or trial moved against the base (the candidates by junit; the trade trial's stranger 826d8855f87befdc as before); the four whole logs the base's; an old checkpoint, save and journal written at 5dd7d67a load and run on to the base's own continuation (§16.2)* | old beside new, bisected on the commit |
| SW-5 L2 | actions heeled past their new shut heels (the privateer's 10.2°, the cutter's 13.9°, the brig's 17.1°, the frigate's 18.8°; §5.4; on the drawn hulls 10.5°, 14.7°, 17.5° and 19.7°, §7.3). *As built, no action moved; stage 0's two hook tests did* | old beside new, the reason, the bisection of §7.3 |
| SW-5 L3 | actions in a sea, on the player's ship. *As built, no action, truth or trial moved: no scripted action keeps a sea, and the three shipped Worlds that put an enemy before her in one (the blockade's evening, the naval cruise, the station-stranger trial) have no pin that plays it. Two pins moved, in `tests/test_lee_ports.py`: L2's `test_the_roll_is_held_at_nought`, now `test_the_roll_is_read_and_shuts_both_sides_by_itself`, and the last line of L2's chaser test (a port shut upright said by its side's name, the reviews' mend); truth 7-190 drafted in that file for Phase 5* | the bisection L2 → L3, the commit itself; the candidates by junit, test by test; the whole logs and the captain's trials the base's |
| SW-5, the hold | the lead's ruling of 2026-11-06: a shut port opens only once the sea has kept from its sill a minute (`ports.PORT_HOLD_S`). *As built, no action, truth or trial moved* (the candidates, the captain's trials and the whole logs against L3's commit). *L2's and L3's pins that open a port moved to open it a minute after the sea left it, each with this ruling as the reason; `ports.update` takes the tick* | the candidates by junit against L3's commit; the tuning notes' old beside new, "The lee ports held a minute" |
| B3.4, the schooner's mast | the lead's ruling of 2026-11-06 on the *Neufchatel*'s §12.2a, the rule in the key's place: `Ship.on_schooner_mast` read at Ext §4.2's places 1 and 3 alone, from the parts as filed, once a ship (and, by the lead's rulings 1 and 3 of 2026-11-06, built 2026-11-07, for the tack's after swing and at place 2 with no mast carrying yards). *As built, nothing moved: no committed file trips the rule (the guard on the fifteen files, the boats among them), the golden table and the razee's and the 64's rows unmoved, every pickle and checkpoint as before; the five rigs in memory (trial A, the main topgallant, trial B, the tartane and the polacre) join `tests/test_rig_classing.py`'s load list, their classing `tests/test_schooner_mast.py`'s. Two of §12.2 item 8's triggers fired (the swing at "mainsail haul": trial B 70 s slower than trial A's 149, 64 s of it the separate swing; its word on a schooner's main, Luce's "Main-topsail haul" when no main course is set) and are reported to the lead, with two the reviews found beside them (the gale's reduction no longer reefing the two rigs' course; with every fore yard shot away the main's yards in neither of place 2's lists, pinned as it stands); no place added. The lead's ruling 1, built (2026-11-07): place 2's timing after Luce 1884 p. 417, a schooner's light main yards swung at "mainsail haul" in the short after swing (`light_after_swing_s`, 20 s) and not `brace_s`'s 45, before the head yards and never with them: trial B tacks in 151 s for 219, the main topgallant in 172 s for 232, trial A in 149 s, the brig and the frigate as before, no log or digest moved. The lead's ruling 2, built (2026-11-07): the word by Luce 1884 p. 417, "Main-topsail haul" for every ship whose main course is not set and "Rise tacks and sheets. Mainsail haul." kept for a main course set, "Rise tacks and sheets" only while a course is set: trial B and the main topgallant say "Rise tacks and sheets. Main-topsail haul.", a ship with her courses hauled up "Main-topsail haul.", the one line moving and every time as before; no whole log moved, three pins old beside new (two tests' words, and gate 5b's thick passage's digest, the frigate put about there with both courses hauled up). The lead's ruling 3, built (2026-11-07): place 2 with no mast carrying yards, every fore yard shot away: the schooner-mast's yards her after yards, no longer left standing, and no head yards; trial B tacks in 164 s for 289, the main topgallant's rig in 186 s for 350, both full on the new tack, and the wear braces them round (468 s and 483 s for 152 and 149); no file's log or digest moved, B3.4's pin (in neither list) moved old beside new. The lead's ruling 4, built (2026-11-07): `orders/storm.py`, granted for it, the courses' reef at the topsails' second reef kept for any rig with topsails and only the after take-ins (the aftermost course's, the driver's) gated on square-rigging: in the gale of the reviews trial A, trial B and the main topgallant reef their fore course once (4,854, 4,864 and 4,877 s), the mainsail kept, and lie a-try as before; the cutter, the smack, the two schooners as filed and the four whole logs line for line as before; no pin moved. The review's mends (2026-11-07): the word at the haul reads the main course from her own "courses" group (the bilander's settee, lowered at helm's a-lee to be dipped, so her line stays as ruling 2 made it, "Rise tacks and sheets. Main-topsail haul.", and no log moved); the gale's reduction names no course without reef bands, as before the ruling; the docstrings and the record brought true, trial B's two tacks in the fast tier; the fore course's rise beside "Main-topsail haul" left the lead's* | the candidates by junit against the base; the captain's trials; the four whole logs against the tree's; the fast tier whole; the tuning notes' old beside new, "The schooner's mast" (rulings 1 to 4: "The lead's four rulings, built") |
| B3.3, the settee | Ext §5 whole on the settee brig in memory (`tests/rig_fixtures.py` `brig_with_settee()`), with the lead's rulings on Ext §14 item 3 (the driver rule hove to unless the figures say otherwise) and on the bilander's §17 lead item 4 (the sheet's block from her corners). *As built (2026-11-07), nothing of the committed files moved: every change keyed on `settee`, `heave_to_aback` or the set settees, which no committed file has; the sixteen ship files byte for byte as generated; the trace (the lugger's tack, wear and heave-to, the frigate's and the brig's tack, wear and heave-to at seed 7, every line, tick and the state every 30 s) identical before the step and after; old checkpoints mid-tack, mid-wear and mid-box-haul load and run on as the old tree's own continuation. Pins moved, old beside new, each on the fixture or a count: `tests/test_agents.py`'s library count, 104 to 108 evolutions (the four settee files); B3.4's two pins on the fixture in `tests/test_evolutions.py`, written while the settee was lowered at helm's a-lee: the word at the haul with the settee set, "Rise tacks and sheets. Mainsail haul" to "Rise tacks and sheets. Main-topsail haul" (and with the fore course hauled up, "... Mainsail haul" to "Main-topsail haul"), the settee now no course hauled at the order (judgement, for the lead); her tack's first line, "Ready about. Helm's a-lee; lower the mainsail." to "... haul aft the mainsail sheet and brace the ourse to leeward.", and the dip's line moved after "Let go and haul" (D3(b)). Two guards added for the untried manoeuvres, keyed on the settee: the box-haul and wearing short round lower it and hoist it past the stern, as wearing; backing and filling clews it up with her courses. Measured on the fixture: hove to with the settee kept eased, 63.5 degrees off from +300 s to +900 s in 15 and 20 kn; clewed up aloft (D4(a)'s words), past seven points by +600 s: the driver rule stands, both figures to the lead and the owner. Rule 5: the tables borne out to the third place; in her own tack and a shift of two points the settee is never aback in the engine, so 7-198 is drafted without its clause, that half to the lead; no `settee` row. Truths 7-198 and 7-199 drafted in `tests/test_settee.py` for Phase 5, to be measured again on the bilander's file. The review's mends (2026-11-07), each reproduced first and keyed on the settee: boxed off from aback, a settee on the weather side of her tack is lowered with the mainsail and hoisted on its lee (left, it stayed against its mast with no word), and gone round by the stern it takes the other tack's lee; the tack changes only a settee off the new lee side; the box-haul's hoist waits for her coming to, its line saying no word of the stern where her head went through the wind by the bow (so it does at the settle in 8 to 20 kn, the brig's as filed too: the engine's box-haul, for the lead); lying a-try clews it up aloft with her courses, the line true as it stands (the lean of Ext §5.1 and E15; kept and named, for the lead); getting under way looses it aloft with the topsails; the tack's served estimate counts its change; the set and furl lines from the gear true of a yard on deck; the rounding-to test trims after the first tick, the figures measured again; the heave-to's way through the water recorded beside the brig's (a quarter to a third faster, kept). No committed ship's line or tick moved by them (a trace of ten files on lying a-try, the box off from the settle and from aback, the box-haul, wear short round, the tack and getting under way, base against tree, identical; mid-manoeuvre checkpoints of the base load and run on as its own continuation)*. *B3.3b (2026-11-08), the follow-up the bilander's design §17 lead item 8 provides for, keyed on `settee` alone (her review's finding 1, reproduced first on her file and on the fixture): at "fill away" a settee kept hove to and left on her weather side by a forced round is dipped first, as she lies, her hands tending her meanwhile, and hoisted on her lee trimmed for full and by as the tack hoists it, the tack's words; then she is filled away as from any heave-to (dipped as she fell off instead, her file went astern after "Filled away" in 15 and 20 kn: not kept). Nothing of the committed files moved: a trace of seven files without a settee (the frigate, the brig, the lugger, the Neufchatel, the topsail schooner, the cutter, the merchant brig: heave to and fill away, forced round and filled away, filled away to a course) identical tick for tick, the base's checkpoints mid-fill-away run on as its own, the fill away's pickle as it was; seventeen ship files byte for byte. No pin moved: four tests added, three in `tests/test_settee.py` and one in `tests/test_bilander.py`. The review's mends (2026-11-09), each reproduced first: with a settee set, the dip read at the first tick from the wind, not at the order from the deck's reading (one on her lee by the wind was lowered and hoisted again where it hung, one on her weather side found only after the head sheets' line); belayed mid-dip, the settee said to be left on deck. On her file and the fixture every tick's state as before, the order's first line after "Fill away; man the after braces."; the files with no settee line for line as before; the base's checkpoints mid-fill-away run on as its own. Pins, old beside new: the script's turn in `tests/test_settee.py`, three cases to five, "the deck's reading behind" re-pinned (not dipped); the belay's test added. Two choices named judgements, for the lead; her polar and 7-197's rule-1 clause the same to the last bit, old beside new; the runner's static holds found, for the lead* | the trace before and after; the byte test; the fast tier whole and the slow candidates by junit against the bases; the four whole logs against the bases'; after the review, the slow candidates, the touched files' fast tests, the captain's trials, the whole logs and the byte test again; the tuning notes' old beside new, "The settee in the engine (package 75, B3.3)"; B3.3b: the trace and the checkpoints against 8b327687, the byte test, `tests/test_settee.py`, `test_bilander`, `test_evolutions` and `test_lateen` whole, the tuning notes' "B3.3b, the settee kept and forced round hove to"; its review's mends: the trace and the checkpoints against d622c4d5, the slow candidates, the captain's trials, the four whole logs, the byte test and the fast tier whole against B4's bases, the tuning notes' "B2c and B3.3b, the review's mends" |
| The caches | none (the results unchanged) | the pace measured |

**None of the existing ships' sailing passages moves:** no hull figure, spar or sail of an
existing file changes in this package. The lugger's tuning pass, if the lead's point 9's bowsprit
comes to it, rebases `tests/test_hull_lugger.py`'s `test_a_diff_of_her_files_physics_keys_against_git_shows_none`,
which holds her spars.

### 16.2 Checkpoints and replays (old saves must load)

| Risk | Mitigation |
|---|---|
| A `HullSpec`, `GunSpec`, `Gun`, `Sail`, `Spar`, `Battery`, `Vessel` or `TackScript` pickled before its new field | every new field a plain class default (`None`, `False`, `""`, `frozenset()`), never a `default_factory`, so an old object reads the class attribute (the plan §4's guard; Ext §10.4) |
| An old ship with no profile and no gun decks | the lee port falls back to the gun's pickled height and half the beam; the viewer draws the lens. Documented: an old save fights with its old heights |
| An old save resumed after L2 or L3 | the ports now shut by the rule: a behaviour change on resume, as any rule's. Documented |
| An old save's magazine after SW-1 | cartridges filled after the load take the table's charge (an ounce less for a 32-pdr carronade). Documented. *As built (SW-1, 2026-11-09): the lead's rule applied (§10's as built), so nothing moves. A magazine already made keeps the charges pickled in it; a fit pickled without charges (before practice and resupply, so one of the eight) takes the shares as filed (`parts.filed_charge_lb`), the charges a new game from her file has, the privateer's swivels 4 oz and the frigate's 32-pdr carronades 2 lb 11 oz (`tests/test_magazine.py`'s old fit, the base's pin, and `test_the_viewer_and_an_old_fit_read_a_guns_charge_as_its_file_gives_it`)* |
| An old checkpoint after SW-4 | its pickled ships keep their files, arcs, bills and books: the privateer's pivot 60 to 140; a far or crewed merchant brig on `brig.yaml`, a crewed one with her 121 and eleven people, the player's shadow on `brig.yaml`; the Speedwell, the lugger and the smack with no armament and no bill (quarters reckoned, the helm two); a privateer's captain with the book he was pickled with, his way out of `evading` guarded by `overmatched` alone, until a new intent loads it anew; every captain's `sub_type_role` the class's `""`. A replay makes them anew (62 to 141, sixteen men and six people, the bills, the books). Measured on a checkpoint, a save and a journal written at 5dd7d67a: each runs on to the base's own continuation. Documented |
| `ArmamentSpec.fit` returning None | the three callers handle it in stage 0; old specs carry FitSpecs as before |
| Recorded replays across SW-1, L2, L3 | the replay truths (7-170, 7-171, 7-183) re-run at each of those commits; any move shown old beside new |
| The kept saves (`tests/fixtures/saves/`) | loaded by the fast tier at every step |
| 84's later steps merged under the package | the fresh merge before each stage; new code reads only the names the Hull keeps; `World.__setstate__` (`core/world.py:861-`) is 84's |
| A `HullProfile` pickled before stage 0H | the eight shape fields are plain class defaults, left out of the pickle while empty (`HullProfile.__getstate__`, 0H), so a profile without them pickles as before and an old one reads the defaults |
| A `Scenario` pickled before the *Neufchatel*'s stage 0b | `nations` a plain class default (`None`), left out of the pickled state and of the save's dict while `None` (`Scenario.__getstate__`, `to_dict`), so an old one reads `None` and pickles and saves as before (measured at the reviews of 2026-11-07: seven saves made at c3d46cca and the three kept fixtures, by the checkpoint road and the replay road) |
| An old save naming "a privateer brig", "privateer brig" or "a"/"an hermaphrodite brig" | before the *Neufchatel*'s rows those words took the merchant brig by their last word, and now take her file: a replay of such a save makes her hull where its checkpoint keeps the merchant brig. Documented; no shipped scenario names the words (grep), nor any save or scenario in the owner's harbour folder (they name a privateer brig in names, briefs and letters only, never as a `description:` or in a world order) |
| An old checkpoint or save after B7.e (the rank-4 rule) | by the checkpoint road its pickled captains keep the books they were pickled with, `line_of_battle_nm` absent and read as nought, the rule off for them, a hull promoted after the load taking her far brain's (`fold_in`), until a new intent loads the book anew (`set_intent`); a ship made after the load takes B7.e's books. A replay makes every captain anew under B7.e's, the rule on. Measured at B7.e's review: a checkpoint written at 62cf52c6 (a lone King's frigate and a commodore) read and run forty minutes here gives the base's states and log digest. Documented: among the owner's saves, those of the 64's tender scenario (a British 64, French ships of a lower class in the King's ship's role) whose checkpoints do not read here (seed 7 at 1852, seed 609627938's) take only the replay road |

### 16.3 Pace

The per-tick additions: one `curve_class` read a sail in `_read_rig` (the driving sails' curve
and the idle sails' furled windage), held for the tick's four substeps; one predicate a square sail in the helm's mark (B3.2); one clause in `boom_sails`;
a sine and a compare a port gun (L2); the settee's change only in a manoeuvre. Measured with
`tools/pace.py` alone and crewed before and after B3.2 and L2, the runs alternated (Eng §2.7's
first-world artifact), and with thirteen files and caches of 32. The floors stand
(`BUILD_MACHINE_FLOOR` 500; `CREWED_FLOOR_TICKS_S` 60); the pace tests are the lead's on the build
machine.

## 17. Review lenses

Each builder's branch is reviewed as soon as it is done, then fixed (plan Phase 4):
1. **Sources and fidelity:** every figure cited or marked; private books as facts and pages only.
2. **Sailing:** the polars, the balance, truth 9's strain behaviour, against the period's
   accounts (the *Bellona*'s reports; the razee's chases; Lever on the spritsail).
3. **The generator:** every file not meant to change byte-identical; the call order kept.
4. **The gun deck:** armament, the bill, the magazine, the lee port's bisection.
5. **The viewer:** screenshots against the current ships; the drawing against the physics.
6. **The gate** (B3): `physics/` holds only Ext §1's lookups and memberships; the lugger unmoved.
7. **84's names, pace, checkpoints:** no `world.ship` or `CrewedWorld` beyond the Hull's names; the
   pace measured; an old checkpoint loads.

## 18. What is left out, and why

- **The ports themselves, the guns drawn, the flash and the smoke:** 81's, from the drawn hull.
- **The fillers as posts:** 77's, unless the lead says otherwise (§9.3).
- **Table No. 29's double-shot and salute charges:** 77's cycle (§10).
- **The far fight's lee ports:** a far ship has no heel; the far fight is 74's.
- **The frigate-36's quarterdeck and draught:** the owner's ruling; recorded (§5.4, §11).
- **The armed Indiaman's hull, the packet's hull:** later ships (§8).
- **The smuggler and the search; sweeps** (D11(a)): not modelled.
- **The razee's first rig** (D17): no file.
- **Steel's occasional driver on the 64's mizen yard, the 74's 1773 driver:** no engine path
  (Ext §14 item 10). *Reopened by the owner (§19.1 item 13):* Ext §17 proposes Steel's driver
  boomsail for both, which the owner chose (2026-10-28; its §17.9 item 1); the 1773 sail stays
  unbuilt.
- **The spritsail yard's topping, the sprit-topsail traveller, Steel's diagonal reefs, the
  spritsail yard got fore and aft:** Ext §4.4.
- **The vangs, ourses and derrick drawn:** the current standard (Ext §6.3).
- **The tartane's full lateen and its curve:** a later package (Ext §3.7).
- **The bowsprit's hands mapped to the forecastle:** could move pins (Ext §4.3).
- **`PEAK_COEFF["studding"]`'s 1.25 against the curve's 1.44:** not this package's to change
  silently (map-engine §10).
- **The privateer schooner's wardroom file** (§9.5); **HMS *Dolphin*'s arc** (§9.2).
- **The French 74, the Bermuda sloop, the boats as files:** later, by the brief and the owner.
- **The keel and the body below the drawn depth, drawn:** for careening and heaving down, which the model "should not preclude" (`docs/DesignProposal.md` l. 517), or for a close view. Kept as data where sourced (`keel_m`, `sections_m`, the reserved `floor_m` and `rabbet_m`), not drawn (§5.0 principle 11).
- **Carving, head rails, catheads, channels, window detail, paint and bands:** a later pass. Recorded in words where sourced: Gwyn's blue stern with a red band (Bil §2.3); the privateers' colours (Chapelle 1930 p. 170).
- **A raised camera, a zoom:** later. A hull close-up only if the owner asks for it (§19.1 item 19).
- **The sheets, braces, stays' feet and bowlines re-rooted on the drawn rail:** later, unless B5.6 finds it cheap.
- **The lugger's lines under the water:** Chapelle 1930 fig. 1 (p. 7), *Le Coureur*, to be read on the page image.
- **Steel 1805's unread bodies tables:** the 74 p. 4, the 64 p. 5, the sloop of 18 guns p. 15, the brigantine p. 16, the merchant ship of 329 tons p. 24, the packet and schooner p. 25, the brig collier p. 26. Their OCR (l. 26683-28423) is garbled, so they are to be read on the page images.

These would raise `rule` and `judged` lines in a later pass. Nothing waits on them.

## 19. Open

### 19.1 For the owner

**Answered by the owner (2026-10-28; Decisions, "The design's questions").** Item 3: "as carried
1796". Item 4: the spritsail yard only, out of plain sail. Items 5, 6 and 8: as proposed. Item 7:
as proposed, except the lifts, now drawn on every yard (§6). Item 10: the six-inch margin. Item
11: fetched and read (below). Item 13: carried (below). Still open: 1, 2, 9, the weather side
of 10, and 12. Item 13's second question, which sail, is answered: Steel's driver boomsail for
both (below, Ext §17). *The hull (2026-10-28):* items 14, 15, 17 and 20 answered; 18 taken
from item 3; 16 and 19 open, for the owner to decide on the sheets (below).

1. **D18:** (a) proposed for every file (§5.5); the razee's gun deck at 1.39 m, or (c) her old
   upper deck at 3.66 m; decided on B5's screenshots. *Answered (2026-10-29): (c) for the razee
   (§5.5).*
2. **D25:** (c), the Lizard of April 1796, proposed (the lead's view and the shared draft; Indf
   §11.2 lays out all four); held open by the owner.
3. **The razee's default fit:** "as razeed 1795" by the brief, or "as carried 1796", her guns in
   every action read (Indf §5.1); it also settles D48's second way.
4. **The razee's spritsail yards:** Steel 1794 p. 49 gives the 44 and the 38 both yards; D8(b) as
   answered named the 64's and the bilander's (Indf §4.6).
5. **Steel's topgallants and royals** for the 64: Steel's spar and sail tables disagree above the
   topmast caps; proposed that the spars rule (Indf §4.3).
6. **The judgement figures** of the *Indefatigable* (Indf §17 item 10): the 64's 76 private
   marines; her 18-pdr at 40 cwt; the split of the 1795 establishment's 12s and carronades; the
   small-arms men; the exercise read as a third of her upper-deck guns.
7. **The engine's judgement figures** (Ext §14 items 5-9): "furl the mizen" furls it aloft; the
   settee's dip when the head yards' swing ends; its times and hands; the spritsails out of
   "plain sail" and taken in first; lifts drawn on a lateen yard only.
8. **The brig's sill** falls from 2.1 m to Steel's sloop band, 1.22-1.52 m (§5.4). (Since, the
   sheet's 1.57 m, 0.05 m over that band: the lead, 2026-10-31.)
9. **The swivel's charge** halves, 4 oz to 2 oz, by the table's half-pounder (§10).
10. **The weather side's ports** under a roll beyond the heel, and the six-inch reopening margin
    (§7.1).
11. **Pages to read** (filed with provenance): Steel 1805's bodies tables for the 36-gun
    frigate, the 273-ton cutter and the 60-ton sloop; ZAZ6306; Chapelle's fig. 17; Chapman's
    Pl. LIX. *Done (2026-10-28):* the four notes `ships-design/pages-*.md`, the images cached
    outside the repository (`docs/references/README.md`). ZAZ6306 is Crown copyright: read and
    measured, never copied.
12. **The revenue cutter's guns** (the hired cutters' long guns stand in) and the *Éclair*'s
    calibre.
13. **The driver** of the 64 and the 74 (Indf §4.4; Ext §14 item 10): the occasional light-weather
    sail hoisted to the mizen yard's peak on its own small yard, abaft the mizen course. The
    mizen course itself stays her after sail. *Carried (the owner, 2026-10-28):* Lever sets it like
    a studding sail, its yard hoisted to the peak, the tack to the weather fife rail, the sheet to
    a pole run out over the taffrail
    (`docs/references/lever/lever-1827-young-sea-officers-sheet-anchor-ocr.txt:8264-8270`).
    Proposed as a ringtail whose host is the mizen course, which has no boom (`physics/sails.py`
    `_gaff_host` finds a ringtail's host by its boom): an addendum to Ext for the lead's gate,
    built with the 64's stage B and the 74. *For the owner (Ext §17, the addendum,
    2026-10-28):* from the evidence, the addendum proposes for both ships, in place of the sail
    above, Steel's driver boomsail of 1794: four-sided, its luff laced to the mast, its head
    along the mizen yard and on along a small driver yard, its foot on a boom over the stern
    (Ext §17.1; for the 64 the evidence is weak). In their day it was bent beside the course,
    which was brailed up while it drew; the game would shift one for the other (`in_place_of`),
    so the course would be unbent while the driver is bent, against "The mizen course itself
    stays her after sail" above (Ext §17.3). Which sail each ship carries was put to the owner.
    *Answered (the owner, 2026-10-28):* Steel's driver boomsail for both, as proposed, chosen with
    the two sails drawn side by side. *Approved by the lead (the lead's notes of 2026-10-29, at ea5ad59 on the lead's branch, brought in at the next merge), truth 7-230
    allotted.*
14. **The merchant brig's hull.** *Answered (the owner, 2026-10-28):* "Keep her like the brig, for the purposes of hulls that currently are shared between navy and merchant roles, we shall consider them one class in two purposes, so the hull may stay the same between the roles for current examples." She is drawn as the brig (§5.0 principle 10).
15. **The two schooners.** *Answered (the owner, 2026-10-28):* "Alike for now, same reasoning as the brig, they are one class in two roles, so they would look alike except for where they specifically differ in details. In the future, for ships purpose-made to certain roles that we do not expect to be repurposed, they shall gain the hull that they are built to represent." Both are drawn as *Lynx*, alike except where they specifically differ in details (§5.0 principle 10).
16. **Below the waterline.** Proposed: hidden by the sea, as in life, so that only what heel lifts out shows. Or faintly visible, or a solid band as today. All three are shown on the sheets.
17. **Stern windows, quarter galleries and figureheads.** *Answered (the owner, 2026-10-28): plain shapes, as proposed.* Drawn as plain shapes where a source shows them, or where her type certainly had them; nothing invented. Carving and paint come later. If the owner photographs Lavery 1985 pp. 54-57 (the decoration drawings), the 74's stern and head can be drawn from her class's own drawings.
18. **The razee's stern.** Proposed: as in 1796, with the roundhouse as shortened by the Navy Board's warrant of December 1794 (ZAZ2371's note, read, tentative: Ind's table V10), to match her default fit "as carried 1796" (item 3). **Plainly:** not answered as a question of its own; taken from item 3 unless the owner says otherwise. Her one tier of gallery windows is a tentative reading, to be checked. The alternative is the stern as reduced by April 1797.
19. **A close-up of the hull.** In the page's panel at the built-in 800 × 600 window a metre is 3-9 px, so a foot of tumblehome is about 1 px. Proposed: decide on the first sheet. If the differences are lost in the panel, a hull close-up is added to B5.6. *The owner (2026-10-29), on the sheets:* "the viewer is certainly large enough to show these details, and the final decision will be after I've seen it in the browser window"; no close-up is planned unless that look asks for one.
20. **The scope of the hull's drawing.** *Answered (the owner, 2026-10-28): as proposed* (§5.0, §5.7, §6): every hull, with her sheer, sections, stern by type, head and wales, and galleries and lights as plain shapes, in B5.1 and B5.6, first on the *Indefatigable* (§2.6).

Items 16 and 19 stay open until the owner decides them on the sheets.

### 19.2 For the lead

1. **The gate:** Ext as it stands with this document's three edits (§20), above all its §14
   items 1-2: the mizen course as class lateen read through `curve_class` with the gaff's curve,
   and the physics' readings (`curve_class` at thirteen lookups; `_square_rigged`, the helm's mark
   and `_spar_x` leaving out the yards under the bowsprit) as within "the physics' equations are
   not changed".
2. **Stage 0E after the approval** rather than in stage 0 (decision 4), and the four
   `curve_class` lookups moved into stage 0 (decision 22).
3. **D48 against a named fit** (Indf §11.1): three ways. (1) the scenario names no fit; (2) the
   owner makes "as carried 1796" the default; (3) a command-line ship lacking the scenario's fit
   takes her own default with a line in the log (`world/scenarios.py:738-748`), which serves every
   file with named fits and changes behaviour only where today raises, but is world code outside
   the brief's list. Lean: (3), built by B6 if ruled in.
4. **The fillers as posts** left to 77 (§9.3). *Ruled (the lead, 2026-10-28): "to 77, as
   proposed." SW-4 makes no filler a post: the three bills it writes (the topsail schooner's, the
   lugger's, the smack's) leave `filling` to Falconer's rule, reckoned from the fit she carries
   (`combat/filling.py`).*
5. **The merchant brig's description** moved to `merchant-brig.yaml`, and the packet's
   description (§8.4). *Ruled (the lead, 2026-10-29): as §8.4 proposes. **Built** (SW-4, the
   world side, 2026-11-06): the description sails `merchant-brig.yaml`, `SHADOW_FILES` removed,
   the pins it moved old beside new and bisected (§16.1's SW-4 row; the tuning notes, SW-4); no
   trader cutter is named in the data, so "coasting cutter" replaced none; no packet fit (a fit
   cannot change a complement), the packet one of the merchant brig's roles and her own
   description left for her own hull.*
6. **The scenario's `nations:` block** (§12.1), outside the brief's list.
7. **D10(a)'s key** for the *Neufchatel* built by B3 as a fourth step (§13.1).
8. **The order of the ships** after the *Indefatigable* (§2.3), and whether the lead merges
   the package's branch after each ship or once at the end (the road works either way: no description
   row dangles, and each window closes with a merge). *Ruled (the lead, 2026-10-28):* the order
   as §2.3 has it; the lead merges after each ship, and the window closes with the merge.
9. **The names:** `sixty-four.yaml`, `razee-44.yaml`, `hermaphrodite-brig.yaml`,
   `seventy-four.yaml`, `bilander.yaml`; the modules; the fits "ardent class 1784", "ardent class
   1794", "as razeed 1795", "as carried 1796"; the description keys.
10. **The workflow's shape:** stage 0's ownership of `schema.py` for the whole package; truths
    drafted in the builders' files and moved in Phase 5; a file passing between owners only at a
    merge; the two-way byte test.
11. **The head:** the go-ahead names 8db8b9a and the clone merged 3421829; the ancestor check of
    §2.1 settles it before stage 0.
12. **The frigate's draught** (15 ft against Steel's 17 ft 10 in) and the frigate-36's trimmers,
    which spend her marines at the guns (Indf §18 item 13): recorded for the frigate's own file.
13. **For your approval: the hull's principles and design, and the order of §2.6.** The owner asked that this be put to you, and that nothing past B1's stage A start before your approval. *Approved (the lead, 2026-10-29: items 13-21 ruled in the lead's notes, `docs/dev/M7-WorkPackages.md`). The inert steps (0H with SW-2b.1, B3.1, B3.2, B3.5) may be reported for merge at their boundaries; SW-1 runs beside the pilot; SW-4 beside it but for its rows in `world/ships.py`, which wait for B1's window to close and for 84's step 7; the far ship's length (item 21) is booked to package 74.*
    - The owner's end goal and the twelve principles (§5.0), and the plan hull by hull (§5.7).
    - The design: the shape keys and the computed stations on `/api/ship` (§3.5, §5.1-§5.3, §6). They go beyond the brief's "a dozen sourced points" (M7 l. 1655) and §5.1's first form, so they are put plainly, as the five extensions were.
    - The order of §2.6, by the owner's direction: the *Indefatigable* built whole, with the hull's form built and drawn first on her two files, and held for the owner's first test before any other ship or the eight's hulls.
    - The lens: drawing only (the guard test; no port triple is written from the drawing, and the lee port reads only stored triples); no file moving at 0H (the two-way byte test); checkpoints (`HullProfile.__getstate__`); nothing under `physics/`.
    - By the owner's direction everything past B1's stage A waits for your approval. As a dependency of the work itself, only 0H, SW-2b, B5.6 and the ships' shape keys need it.
14. **Stage 0H** (§3.5): its four items. Its place: after B1's stage A and your approval, then SW-2b.1's merge, before B1's stage B (§2.6), so that she can write `form` and `marks` through B8's helper.
15. **`form.py` and `profile.py` pass to B8 after 0H.** `profile.py` has had no owner after stage 0.
16. **The eight files move in bytes once.** SW-2 waits for the owner's test of the pilot and is taken with SW-2b.2 as one step, before SW-5 L2 (§2.2). Port-triple gaps over 0.05 m are reported before L2, so no lee-port pin moves twice.
17. **B5's wider step.** The strips and the head rule at B5.1; B5.6 for the form, first on the pilot's two files; the hull below the water drawn as the owner chooses (§19.1 item 16); the astern view and the owner's sheets; a hull close-up if the owner asks (§19.1 item 19).
18. **The drawing may depart from the file's figures, recorded and never moved** (§5.0 principles 7-8). Cases:
    - the stand-ins scaled, their angles kept and their drawn depth recorded (the frigate about 5.4 m against 4.6 m; the cutter about 2.1 m against 2.6 m);
    - the drawn displacement reported.
19. **Package 81's boundary.** Package 75 draws no port, lid or opening, and its stern lights are plain marks.
    - 81 draws the ports from the triples and `port_size_m` (§5.1); the drawn side passes within 0.05 m of every new ship's measured triple, and the eight's gaps are reported. Reading `form.half_breadth_at` instead would change §5.1's contract, for 81's design to put to the lead.
    - Proposed reading: "package 81's hull work" (M7 l. 1843) means the ports, the guns, the flash and the smoke, as the owner reads it (Decisions, "Beyond the brief" item 1).
    - Also, from the session: the brief's line "the viewer itself stays at the current standard in this package" (M7 l. 1658), for the lead to amend.
20. **Beside the pilot, your word.**
    - SW-1 (Table No. 29) and SW-4 (the sub-types and fits) change no hull. They may run beside the pilot or wait for the owner's test.
    - B1 is reported done when she is whole (§2.6 step 7), and merged as each ship is; no later ship's window opens before the owner's test. SW-4's rows in `world/ships.py` wait for her window to close (§4.2).
21. **Found on the way, not this package's.** `combat/far.py:111` reads `spec.hull.length_m`, which `HullSpec` does not have (it has `length_waterline_m`, `freesail/ship/schema.py:417`). So every far ship's length is 0.0, and `combat/shot.py:167` floors her size at its least, 0.5, whatever her length. Correcting it moves the far fight's pins, so it is for the far fight's own package or a later one.

## 20. What this document changed in the two designs

The smallest edits that make each agree with a settlement above. Nothing else was changed.

**`Design-ShipsEngineExtensions.md`:**
1. §8's opening: its interfaces are laid as stage 0E, after the lead approves the document and
   before B3 starts, and the four `curve_class` lookups outside B3's files (`world/ships.py:391`,
   `api/queries.py:334`, `api/readings.py:873`, `tools/gen_ships.py:869`), with
   `PEAK_COEFF["lateen"]` and the property's first form, are in stage 0 (decisions 4 and 22).
2. §9.1, B3.1: "the thirteen `curve_class` lookups" becomes the nine in its own files; §13 risk
   4's mitigation says the same.
3. §10.3: the candidates' numbers (7-198, 7-199, rule 1 in 7-197, the 64's in 7-189).
4. §9.1, §17.2, §17.7, §17.8 and §17.9: the addendum approved and 7-230 allotted (the lead,
   2026-10-29); the driver taken at the 64's stage B, which waits for B3.5 and its drawing (§2.6).

**`Design-Ship-Indefatigable.md`:**
1. §1.2 and §12.1 item 1: `SHIP_MODULES` names the four modules from stage 0, each a stub.
2. §3.1: the profile's form gains `breadth_m`; the form is fixed in Build-Ships.md §5.1. §3.5
   item 2: the half-breadths by station at the water and the rail.
3. §4.4, stage B: the yard's lines are Ext §3.4's (no truss or brail lines), and Steel's
   occasional driver is left out (Ext §14 item 10).
4. §5.4: the 64's exercise by stage 0's `exercise_allowance(26, decks=2)`; her charges note
   overridden only until SW-1 lands.
5. §6.3, §13: her tests in `tests/test_indefatigable.py`, her truths drafted there and moved in
   Phase 5, her tuning notes folded in Phase 5; B1 also owns `mizen_yard.py` and
   `spritsail_yards.py`.
6. §8 and §12.1 item 5: her `DESCRIPTIONS` rows and words land with her files; the keyed rows in
   stage 0.
7. §10: the roll as `Firer.roll_deg`.
8. §12.1 item 6: the two-way byte test taken; the list's lines are :563-572 at this head.
9. §12.2: Ext's answers to items 3, 5, 8 and 9.
10. §14: the truths' numbers (7-186 to 7-189; her truth 4 a clause of 7-187; her truth 5 a test of
    B6's).
11. §3.5: item 8, the hull's shape at stage B (§5.0, §5.7; stage 0H), the port triples kept on their own sources.
12. §3.5 item 9 and §12.3: the strips and the head rule after stage A, on `stem_m` ending at the stem head; the knee of the head in `head_m`; the shape keys drawn by B5.6 at stage B.
13. §13: step 7 gains `DRIVER` and the shape keys in "What", the triple gaps in "Proves", and B3.5, the lead's approval, 0H and SW-2b.1 in "Waits on"; a step 8, the hold for the owner's first test (§2.6).

**The adversarial check's edits** (by an agent that wrote none of the three, against the code
at 6b94731 and the notes; the smallest that make each agree):
- *Here:* the import lines (:110-118); the rounding's exact form; the tuple at
  `squadrons.py:467`; the byte test's list (:563-572) and `test_period_names_resolve` kept as a
  hand list; a module keeps its `SHIP_MODULES` name; `combat/guns.py` given to B8 and
  `parts.py`'s charge comment laid in stage 0, so that no file is orphaned or shared;
  `world/scenarios.py`'s passing; the files beyond the brief's heading said plainly; the
  razee's shut heel 14.5° (1.98 m on 6.67 m); the slice 238-244 tons (Ind §2.3.3); the
  frigate's 4.0° placed on the gate's day (Bel §6.1 P6); a description's default fit not set
  on a far vessel; the merchant brig's fit; "Plainly" on the roll, D10, the flag and the round
  trip; the view test's owner; Steel named in place of a pronoun (§19.1 item 5).
- *Ext:* the opening's stage 0 pointer; §3.4's citation of a sail's centre; §5.9's line
  (`trim.py:266`); §9.4's stage 0E; §13 risk 6 without a quotation.
- *Indf:* §0's stage B (no truss or brail lines, no driver, as §4.4 settles); the slice
  238-244 tons in §1.5 and §14; the razee's shut heel 14.5° and 14.3° (§3.4, §14, §16); the
  mizen topmast's hoist 10.34 m; the path note of §1.2; §9's polar test and §15's lists in her
  own test file; §13's one edit under `freesail/world/`; §16 risk 3 as answered; §12.1 item 6's
  lines.
