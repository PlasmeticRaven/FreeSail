# Report: package 90, the engine track

The engine track's builder reports here, one section per step, the file pushed last after each
step's commit (and pushed also when a step stops early, with why). Branch
`…/pkg-90-engine`, cut from package 90's stage 0L merged with the trunk, d8857629.

## Step A2: the words of a rig with no yards, mended at their cause (2026-11-20)

**Commit:** **00f0604bca22318016eaca7d92374edbf2dcbcb1** on `…/pkg-90-engine` (parent d8857629). One commit, to be merged alone
before A1a.

**Files (8, each in the engine track's §7.1 row or a pin §10.4 names for A2):**
- `freesail/evolutions/scripts.py`: the mend (two readers, `has_braced_yards` and `braces_manned`,
  and the lines that read them);
- `data/evolutions/tack.yaml`, `heave_to.yaml`, `fill_away.yaml`, `scud.yaml`: their fixed lines
  given a word from the script (`{fell_off}`, `{braces}`, `{braced_full}`);
- `tests/test_rig_words.py`: new (a name §7.1 gives the engine track);
- the moved pins: `tests/test_settee.py`, `tests/test_evolutions.py`,
  `tests/test_rig_geometry.py`, `tests/test_captain_trials.py`, `tests/test_known_truths.py`;
- `docs/dev/TuningNotes.md`: "Package 90, A2", every move old beside new with its reason.

No ship file moves (`python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte). No class is
added (two functions), so truth 7-606 and the checkpoint's list are not touched. LF only; ruff
clean; no line over 100 characters. Nothing under `docs/agents/consent/`; the primer not edited.

### The cause, and the mend

The going-about evolutions and their kin named braced yards and braces without reading whether
she has them. A lugger's and a boat's lug yards are no braced yards, and the cutter, the smack and
the two schooners have head yards alone. **Mended where the words are made, for every rig:** a line
that names a braced yard or its braces is said only where she has one, read from the yards the
evolution itself swings (`head_and_after_yards`; `working_yards` for the scud and the anchor), so a
ship whose yards are shot away is not told to brace them either. The new words are JUDGEMENT:
"full and by" (or "trimmed" before a course's clause) for "braced up"/"braced sharp up"; "head
braces" or "sheets" for "after braces"; "Right the helm." for "Braced the yards full."; the braced
or squared clause dropped elsewhere. The table of every line, old beside new, with the rigs it
moves on, is in `docs/dev/TuningNotes.md`, "Package 90, A2".

**The lines mended (16, in 10 evolutions):** the tack's end, its luff up for a course and its
fallen-off line after a miss; the wear's up-helm line (both branches), its wind-aft line and its
end; the heave-to's and the fill-away's first lines; the fill-away's falling-off line and its end;
the box-haul's, wear short round's and box her off's wind-aft line; the scud's two first lines;
the come-to-anchor's brought-up line; and get under way's two topsail-yard phrases on a boat at her
grapnel.

### The proof that every tick is the same

The session's scratch harness (`a2/harness.py`, `a2/compare.py`): all eighteen files from four
starts (the lugger transcripts' settle, seed 7, 15 kn; off the wind; the same settle in 5 kn; the
anchor's road in Carrick Road; and off Falmouth in three fathoms and a half, where a boat lies to
her grapnel), each order run from a copy of the settled world: tack, wear, heave to and fill away
(by the wind and for a course), box haul, wear short round, box her off, scud, back and fill, lie
a-try, a course across the eye and across the stern, a tack in 5 kn, come to an anchor and get
under way. For each run every event (tick, kind, text) and a 10-second trace of heading, speed and
position, at the base and on the mended tree.

**270 runs: in every one the ticks, the event kinds, the orders' answers and the trace are
identical. 88 lines move, in 51 runs, all words, all on the ten rigs the table names (the lugger
18, the cutter 9, each schooner 9, the smack 8, each boat 7); not one line moves on the eight rigs
with after yards.** The ground report's 18 lines in 11 runs are among them, line for line. The two
digests' passages (below) agree: every tick and kind the same, only those words.

### Each moved test, old beside new, with its reason (the reason of all: the words of a rig with no yards, at their cause)

| Test | Old | New |
|---|---|---|
| `tests/test_settee.py::test_the_luggers_tack_and_wear_are_as_they_were[tack ship-lines0]` | 180 s: "Tacked; braced up on the larboard tack, heading ENE (68°)." | "Tacked; full and by on the larboard tack, heading ENE (68°)." |
| the same, `[wear ship-lines1]` | 1 s: "Stand by to wear ship. Up helm; brace in the after yards."; 36 s: "Wind aft. Shifted over the sheets; hauled out and braced up. Lowered the foresail and the mainsail to dip them."; 171 s: "Wore ship; braced sharp up on the larboard tack, heading ENE (68°)." | "Stand by to wear ship. Up helm."; "Wind aft. Shifted over the sheets. Lowered the foresail and the mainsail to dip them."; "Wore ship; full and by on the larboard tack, heading ENE (68°)." |
| `tests/test_evolutions.py::test_with_no_head_yards_the_wear_squares_none[the lugger]` | "Wind aft. Shifted over the sheets; hauled out and braced up." | "Wind aft. Shifted over the sheets." |
| `tests/test_rig_geometry.py::test_going_about_lets_the_bowlines_go_and_steadies_them_out_again[wear-schooner]` | "Stand by to wear ship. Up helm; clear away the bowlines; brace in the after yards." | "Stand by to wear ship. Up helm; clear away the bowlines." |
| `tests/test_captain_trials.py::test_the_merchant_hauls_off_from_a_privateer_and_waits_in_the_road_for_a_wind` (slow): `TRIAL_TRADE_STRANGER_DIGEST` | 48c8948f87088a76 | 323b8966ceab6857: seven lines' words of 1,594, the schooner's "Hands to the head braces; heave to." (11094, 34488, 66601), "Fill away; man the head braces." (12493, 35890, 67820) and "Stand by to wear ship. Up helm." (34201); the states as pinned |
| `tests/test_known_truths.py::test_truth_77_...` (slow): `GATE_5C_MERCHANT_DIGEST` | 16272dee77120779 | 8259996fb122428e: five lines' words of 3,096, the same words (17461, 18301, 89192, 90359, 90475); the cruise's digest holds |

**Four digests more, moved by the wider reach** (found by the slow tier whole; each passes at the
base; every tick and kind the same, line for line, traced at both): the schooner's "Hands to the
head braces; heave to." and "Fill away; man the head braces.", and in two of them her wear's first
line, "Stand by to wear ship. Up helm.":

| Test (slow) | Constant | Old | New | Lines moved |
|---|---|---|---|---|
| `tests/test_known_truths.py::test_the_schooner_sails_the_passage_with_her_octant_and_the_log_every_two_hours` | `GATE_5B_SCHOONER_DIGEST` | be166d89d06a1992 | 0fef1c52128ce9b2 | 3 of 766 (28741, 30178, 56925) |
| `tests/test_known_truths.py::test_the_schooner_on_an_intent_alone_at_seed_7_has_its_own_constants` | `GATE_6A_INTENT_DIGEST` | 5d3cbbc5f4d33b84 | 7239b1a1ed45736f | 11 of 2,079 (ten heave-to and fill-away lines; the wear's at 88141) |
| `tests/test_known_truths.py::test_truth_78_...` | `GATE_6A_FAKE_CAPTAIN_DIGEST` | f47f7bc0daabc950 | 50529f09d4de955e | 5 of 3,108 (the merchant passage's five) |
| `tests/test_captain_trials.py::test_in_thick_weather_near_the_land_the_merchant_runs_for_the_road_and_waits` | `TRIAL_TRADE_THICK_DIGEST` | 506bf46eaa6d66fe | f2f52d500f050950 | 2 of 426 (3901, 5323) |

**These four are not among the pins the card names.** I moved them as "what the wider reach moves"
(nudge 22's own category), because they move by the head-braces words alone (and the card's own
"both schooners' wear's first line"); but they are my reading, and a reader may hold them a stop.
See "Unsure" item 2.

Nothing else moved: no fast test, and no slow test but these six digests (below).

**Not moved, as the card asked:** the primer. Its lines A2 makes untrue, old beside new from the
harness's run of the topsail schooner (seed 7, 15 kn), for A1b's edit of chapter 5 and for the lead
on chapter 7, which no step names:
- `docs/primer/05-going-about.md:357`, the schooner's wear: "Stand by to wear ship. Up helm; brace
  in the after yards." -> "Stand by to wear ship. Up helm." (Its line 359 stands: true of her; it
  lacks "shifted over the sheets" already, older than A2.)
- `docs/primer/07-a-first-passage.md:339`, the *Speedwell* hove to: "Hands to the after braces;
  heave to." -> "Hands to the head braces; heave to." (her own line before it: "braced the fore
  topsail aback").
- `docs/primer/07-a-first-passage.md:349`, her fill away: "Fill away; man the after braces." ->
  "Fill away; man the head braces."

Every other primer line holding these words is the frigate's or the brig's, and stands.

### The test sets run, with counts, and the base comparison

All from the tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`,
each junit kept in the session's scratch. **The base is d8857629**, a worktree beside the mended
tree; nothing was merged into the branch (see below).

| Run | Base (d8857629) | Mended tree |
|---|---|---|
| **Fast tier whole**, `--junitxml` | 8,471: 8,462 passed, 8 skipped, 1 xfailed, 0 failed (1 h 34 min, the box loaded by the measures) | 8,500: 8,491 passed, 8 skipped, 1 xfailed, 0 failed (1 h 18 min). **Test by test: every one of the base's 8,471 the same outcome; 29 new, all `tests/test_rig_words.py`, passed** |
| **Fast tier whole again, after the mend of the four digests** (the session's rule: the mended tests, then the fast tier with its junit) | as above | 8,500: 8,491 passed, 8 skipped, 1 xfailed, 0 failed (1 h 26 min), on the committed tree. **Test by test: every one of the base's 8,471 the same outcome; the same 29 new passed** |
| **Slow tier whole**, `--slow -m "slow and not pace"` | the five below re-run: 5 passed | 568: 552 passed, 11 xfailed, 5 failed (1 h 31 min): the four digests above, and the browser round-trip (`tests/test_harbour.py::test_in_the_browser_a_game_is_started_and_the_four_scenarios_round_trip`, "assert 'schooner' in ''": the page read before it was written, under the tier's load; **it passes alone on this tree**, 53 s, and at the base) |
| **The six moved digest tests**, after their pins moved | the two named pass at the base with the old digests (measured) | 6 passed (17 min) |

**The guard set of §10.2 at A2**, tallied from the fast tier's junits, base beside mended, every
case the same outcome: the byte test and the golden classing table (`tests/test_ship_particulars.py`,
`tests/test_rig_classing.py`, truth 7-185) 96 passed; `tests/test_schooner_mast.py` 74;
`tests/test_probes_90.py` 86; `tests/test_check_viewer_guns.py` 21; the lugger's set (`tests/test_lug.py`,
truth 7b-111, `tests/test_captains.py`'s and `tests/test_view_geometry.py`'s lug cases) 58; the
settee's, `tests/test_settee.py`, 75; the going-about set (`test_gale`, `test_rig_geometry`,
`test_staying`, `test_lying_to`, `test_evolutions`, `test_captain_trials`, `test_catalogue`) 261; all
passed, at both. Their slow cases are in the slow tier whole above (their only failure
`trade_thick`'s digest, moved and passing since). The lens of a trace of the lugger's and the
frigate's tack, wear and heave-to at seed 7 before and after is the harness's (identical).

**The slow tier of the files touched** is inside the slow tier whole: `test_settee`,
`test_evolutions`, `test_rig_geometry` and `test_rig_words` (no slow case) all passed;
`test_captain_trials` and `test_known_truths` failed only the four digests, passing since.

**The generator:** `python tools/gen_ships.py <scratch>`: 18 of 18 files byte for byte with
`data/ships/`; no new ship file, so no `load_ship` or viewer-guns check of one.

**The package branch moved while A2 ran** (`…/pkg-90` at 8b8a982: package 119, the
merchant brig's watches, and N1 to N3). A2 needed nothing of it, so **nothing was merged into this
branch**; the base of every comparison here is d8857629. Checked for the merge: A2's diff applied
on 8b8a982 in a scratch worktree, the only conflict `docs/dev/TuningNotes.md` (both append at its
end; resolved there by keeping both sections whole, A2's after package 119's). There,
`test_rig_words`, `test_settee`, `test_evolutions`, `test_rig_geometry`, `test_lying_to` and
`test_hands` passed (333), and the six moved digest tests passed (6): package 119's `too_few` on
the heave-to and the fill-away, in the same two evolution files, sits on other lines and moves
none of A2's figures.

### Where else the cause was looked for

By the cause, not the examples: every string of `freesail/` naming a brace, a braced yard, the
after or head yards or squaring (parsed, all modules), and every base line of the harness's 270
runs on a rig with no braced yard naming a brace, a yard or squaring, and on a rig with head yards
alone naming after yards or after braces. Every such line is mended or found true of every rig that
reaches it:
- **mended**: the lines of the table (the ground report's four, the card's wider reach, and found
  beyond it: the tack's luff up and its fallen-off line, the scud's two lines, the come-to-anchor's
  "square the yards", the cutter's and the schooners' heave-to and fill-away "after braces", and the
  boats' get-under-way "The topsail yard abox." and "brace round the topsail yard");
- **left, keyed already** (earlier mends of the same cause): "Mainsail haul" on after yards, "Let
  go and haul" and "the head yards aback to box her off" on head yards, the urgent missed-stays
  line's "square the yards", the wear's "Squared the head yards";
- **left, true where reached**: "Haul taut the lifts and weather braces. Steady out the bowlines."
  (only with a bowline steadied out; a bowline is a square sail's, and no yardless file carries one);
  the box-haul family's other lines and back and fill and lie a-try (each refused without the yards
  it works); the heave-to's "Braced the ... aback" (on the yards laid aback); get under way's ship's
  road (two masts with yards); `_brace_up_for_the_helm` (a square sail set);
- **outside the engine track's files**, read and found keyed: `physics/integrate.py`'s "the yards
  are not trimmed" (a square sail set), `orders/navigation.py`'s across-the-stern line (yards
  aback), `orders/verbs.py`'s brace order (refused, "This ship has no yards to brace.");
  `world/captains.py` holds none of the words. **No file outside the row was needed.**

### Unsure, and for the lead

1. **The two digests' premise.** The card has them "in tests already failing at the base ... their
   outcome does not change". At this base, d8857629, both **pass** (their digests are their pins;
   the ground report's 5067945e failed both). So A2 must move them or turn them red. They are named
   in §10.4's A2 row, so I moved them, old beside new with every line traced; if the lead would
   rather they were ruled first, it is these two constants alone.
2. **The wider reach on rigs with head yards alone.** "Hands to the after braces" and "man the after
   braces" on the cutter, the smack and the two schooners: no example of the card's names them; I
   took them as the same cause ("after" braces where she has no after yards), and the schooners'
   own primer log shows it ("braced the fore topsail aback", then "Hands to the after braces"). They
   move four digests the card does not name (gate 5b's, gate 6a's intent's, truth 78's and
   `trade_thick`'s), and add six lines to the two it does. "head braces" is JUDGEMENT; the engine
   already calls these yards her head yards ("Squared the head yards", "Brace abox the head
   yards!"). **Were it ruled no part of the cause,** it is `braces_manned`'s middle branch alone:
   gate 5b's and `trade_thick`'s digests go back to their old figures, and the other four move
   still, by the wear's first line, which the card names.
3. **The words chosen** (all JUDGEMENT): "full and by" and "trimmed" (the ground report's
   candidate's); "sheets" for a yardless rig's heave-to and fill-away (Luce's fore-and-after heaves
   to by her sheets); "Right the helm." where a yarded ship "Braced the yards full."
4. **Found on the way, not built** (another cause, which no step names): a boat's anchor work is
   said in a ship's words (the messenger, the bars and the capstan, sail-loosers aloft, a topsail and
   a jib she has not, "Hook the cat", "under the jib"), and the lugger and the boats brought up are
   told to "brail up the spanker". Only the two yard phrases of that road are A2's, and they are
   mended.
5. **Two new tests near the slow tier's line.** Under the measures' load,
   `test_the_lugger_brought_up_squares_no_yards` and `test_a_ship_with_after_yards_says_them_as_before`
   took 5 to 8 s (the conftest's line is 5 s); `tests/conftest.py`'s slow list is not in my row, so
   neither is marked slow. Measured alone on the quiet box: 6.05 s (of it about 4 s the Channel's chart,
   loaded once a process: 2.2 s with it loaded) and 5.47 s. Left in the fast tier rather than
   trimmed and the tier run a third time; if the lead wants them in `SLOW_TESTS`, that is
   `tests/conftest.py`'s line.

Stopped after A2, as briefed: waiting for the coordinating session's message before A1a.

## Steps A1a and A1b: the whole lateen's side, its routing and its going about with the yard's change (2026-11-20)

**Merged first:** `origin/…/pkg-90` at **00382c4** (A2's merge), into this branch by
fast-forward, before A1a; nothing merged since. Every comparison here is against a worktree of
00382c4.

**Commits** on `…/pkg-90-engine`, three, one merge (plan §6, §9.1: "A1a-A1b"):
- **ea1045e** A1a: the side, the shift by itself (`change_lateen`), its routing, the stern and
  bow watches, the heave-to refused;
- **4e6df32** A1b: `LateenChange` woven into the going about, the clause, the practice and its
  reading, the primer, and truth 7-606's list written again for A1a's script;
- **1b0f12c** A1b, a mend found before the tiers: the practice given in a standing order.

**Files** (each in the engine track's §7.1 row, or named by the card or the coordinating
session):
- `freesail/evolutions/scripts.py`, `runner.py`; `freesail/orders/verbs.py`, `grammar.py`,
  `vocabulary.py`, `navigation.py`; `freesail/api/readings.py` (the practice's row);
- `data/evolutions/change_lateen.yaml` (new), `set_lateen.yaml`, `tack.yaml`, `wear.yaml`
  (their last lines' `{lateens_said}`; no timing moved); `data/vocabulary.yaml`;
- `docs/primer/05-going-about.md` (the new section, and A2's line at :357, "Up helm.", from a
  run); `docs/dev/TuningNotes.md` ("Package 90, A1a", "Package 90, A1b");
- `freesail/core/checkpoint_names.py`, **written by its tool** (`python tools/checkpoint_names.py
  --write --jobs 4`, the brief's checkpoint rule), the diff one name (below);
- `tests/test_lateen_whole.py` (new), `tests/test_agents.py` (A1a's count).

No ship file moves (`python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte). LF; ruff
check and format clean; no line over 100. Nothing under `docs/agents/consent/`. Chapter 7's lines
(:339, :349) untouched. No truth added: none of 7-670 to 7-679 is used (every behaviour is pinned
in `tests/test_lateen_whole.py`, at the door it is met at, on the probes, since no committed file
carries a whole lateen).

### What was built

TuningNotes has each piece with its reason and its words; in short:
- **A1a.** The side found once at the set (`set_lateen`'s nought-second step) and kept brailed
  and furled; the lug's two-thirds on the bad hand; `shift`, `change` and `dip` of a whole lateen
  routed to `change_lateen` (peaked, the car abaft, 14.6 s a metre by itself, one able hand for
  2½ m and at least four, all hands), "for" keeping the sail room's; the whole lateens held by
  every manoeuvre that holds a settee; the stern watch and the new bow watch (a lugger's lugs at
  the same cause); the heave-to refused in the xebec's words.
- **A1b.** `LateenChange`, a plain class, built only when a lateen is to be shifted: 8.7 s a
  metre (read from `change_lateen.yaml`'s own `timing`, the tack's and the wear's untouched),
  together where her hands serve every party, else one after another, the main first. Woven in at
  the holds, the tack (through the wind), the wear (wind aft), the fill away, the hove-to watch's
  forced round, the box-haul, the wear short round and box her off; she is tacked or worn when it
  is done; the mizen hauled and eased; a lateen rig's tack waits to pay off. Which yards: the
  clause (`tack ship and leave the mizen`), else the practice (`leave the lateens in stays` and
  its kin, a new verb `leave` and the occasion), answered and read (`the lateen practice`); the
  plan read again as the change begins.

### The probes, old beside new

The three probes of `tests/rig_fixtures.py` with `dipping` on each whole lateen (`a1/goabout.py`
in the session's scratch: seed 7, 15 kn steady from the north, the starboard tack 67.5° off, plain
sail trimmed, settled 1,800 s, then the order and 900 s; "lost" is the ground she would have made
to windward in 900 s at her settled rate, less what she made). Base 00382c4; A1a the yards left
(A1a's commit, ea1045e); A1b the yards changed by the default practice, at the probes' own yards.

| Probe | Tack: base -> A1a -> A1b | Wear: base -> A1a -> A1b | After, kn |
|---|---|---|---|
| Tartane | 89 s, 29 m -> 157 s, 128 m -> **262 s, 193 m** | 487 s, 353 m -> 480 s, 517 m -> **480 s, 490 m** | 6.17 -> 5.83 -> 6.05 |
| Polacre | 164 s, 102 m -> 165 s, 128 m -> **292 s, 154 m** | 464 s, 455 m -> 462 s, 500 m -> **461 s, 472 m** | 4.84 -> 4.65 -> 4.76 |
| Xebec | 100 s, 51 m -> 100 s, 156 m -> **344 s, 318 m** | 255 s, 367 m -> 294 s, 459 m -> **308 s, 460 m** | 5.14 -> 4.60 -> 5.00 |

A1a's differences from the base are Eng §2.2a's "yard left" to the metre (+99, +27, +105 in
stays). A1b's (+164, +53, +266 in stays; +137, +18, +93 in the wear) are under §2.2a's at the
hulls' own seconds (+294, +69, +295; +250, +77, +122): the probes' yards are shorter (the tartane
probe's main 16.0 m), the change begins after "let go and haul" and not as her head passes the
wind, and each yard's sheet is drawn as it is set. The xebec's tack ends at the tack's own 300-s
timeout: with all three yards in their gear she pays off well past full and by (127° off at the
most) and comes back up slowly. The bare xebec (head sails furled) waits 31 s past it for her head
to pay off, the ruling's case.

**The eighteen files**: A2's harness (`a2/harness_v2.py`: each file settled 2,400 s, then her
tack, wear, heave-to and fill-away, box-haul and the rest, every event and a trace every 10 s) at
00382c4 and at A1b: **270 runs, every tick, kind, trace and line the same**.

### Moved, old beside new, with reason

1. `tests/test_agents.py::test_the_contents_says_what_each_topic_costs_measured_from_the_text_served`
   (A1a): "110 evolutions" -> "111 evolutions", `change_lateen.yaml`, the card's.
2. `freesail/core/checkpoint_names.py` (A1b's commit, for A1a's class): truth 7-606's `kin` case
   failed, `('freesail.evolutions.scripts', 'ChangeLateenScript')` lacking. Every script class is
   kin to the scripts the list admits, and A1a's `change_lateen` has its own. The list written
   again by its tool (`python tools/checkpoint_names.py --write --jobs 4`, 11 min), **the diff
   that one name**, as the brief's checkpoint rule asks. **A1a's commit alone (ea1045e) fails
   truth 7-606**; the merge, one, carries both. The plan held 7-606 unmoved by construction at
   A1b: true of `LateenChange` (no name, built only when needed), not of A1a's script.
3. `tests/test_lateen_whole.py`, A1a's own: four tests put the yards on the bad hand with a plain
   `tack ship`, which did nothing to them before A1b; given `tack ship and leave the lateens`
   (the first renamed for it). Same merge, same file.
4. `docs/primer/05-going-about.md:357`: "Stand by to wear ship. Up helm; brace in the after
   yards." -> "... Up helm." (A2's, from a run: the topsail schooner worn under plain sail, seed 7,
   12 kn, at 00382c4 and at A1b alike). The next line, "Wind aft. Squared the head yards; hauled
   out and braced up.", runs today as "... shifted over the sheets; hauled out and braced up." at
   the base too (B3.4b's words, before A2): not in my brief, so not edited.

No other pin moves (the tiers below).

### The test sets run, with counts, and the base comparison

All from the tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`,
each junit kept in the session's scratch. **The base is 00382c4**, a worktree of the merged hash.

| Run | Base (00382c4) | A1a-A1b (1b0f12c) |
|---|---|---|
| **Fast tier whole**, `--junitxml` | 8,509: 8,500 passed, 8 skipped, 1 xfailed, 0 failed (1 h 45 min, the box loaded by the measures) | 8,572: 8,563 passed, 8 skipped, 1 xfailed, 0 failed (1 h 15 min). **Test by test: every one of the base's 8,509 the same outcome; 63 new, all `tests/test_lateen_whole.py`, passed** |
| **The touched files' slow cases**, `--slow -m slow` (`tests/test_agents.py`, `tests/test_lateen_whole.py`, which has none) | | 15 passed |
| **The guard files whole with their slow cases**, `--slow`: `test_settee`, `test_catalogue`, `test_held_work`, `test_agents`, `test_readings`, `test_lateen`, `test_lug`, `test_evolutions`, `test_orders`, `test_grammar_book`, `test_staying`, `test_lying_to`, truths 7-606 and 7b-111 | | on the tree before the list and the mend: 1,313 passed, 2 xfailed, **1 failed, truth 7-606's `kin`** (A1a's script, above); then truth 7-606 whole and `test_lateen_whole` after the list: 127 passed. The mend after touches the practice's words alone |

**The guard set of §10.2 at A1a-A1b**, tallied from the two fast tiers' junits, base beside new,
every case the same outcome: the byte test and the golden classing table
(`tests/test_ship_particulars.py`, `tests/test_rig_classing.py`, truth 7-185) 96 passed;
`tests/test_schooner_mast.py` 74; `tests/test_probes_90.py` 88; `tests/test_check_viewer_guns.py` 21;
the lugger's set (`tests/test_lug.py`, truth 7b-111, `tests/test_captains.py`'s and
`tests/test_view_geometry.py`'s lug cases) 58; the settee's, `tests/test_settee.py`, 75; the
going-about set (`test_gale`, `test_rig_geometry`, `test_staying`, `test_lying_to`,
`test_evolutions`, `test_captain_trials`, `test_catalogue`) 261; A1b's own, `test_grammar_book` and
truth 7-606, 74; all passed at both. **The settee's and the lugger's guard sets held unmoved**, and
`tests/test_catalogue.py` with them. The probes' going about re-measured above; the eighteen files'
by the harness, every run the same.

**The generator:** `python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte with
`data/ships/`. **The checkpoint's list:** written by its tool, one name (above).

### Unsure, and for the lead

1. **The rate by itself** (`change_lateen`, `shift the mainsail` with no manoeuvre): 14.6 s a
   metre, the lugger's `dip_lug` by itself, the lean put to the lead and **not ruled**; now in
   `change_lateen.yaml`'s `timing` beside the ruled 8.7 in a manoeuvre ("the change's own file",
   Eng §2.3 item 4, read literally: `tests/test_catalogue.py` pins milestone 2's timings alone).
2. **`hands: all` with no party named** on `change_lateen`, the party and its numbers term the
   script's: the numbered party with `too_few`, a named party, or `requires`, each moved a guard
   pin (TuningNotes, A1a). The lateen's own evolutions are not given `too_few` for the same
   reason.
3. **A checkpoint while a `LateenChange` is in hand is refused** on loading
   (`CheckpointRefused`), as one while a `SetteeChange` is in hand always was: neither is
   admitted. By the plan's construction (no name added at A1b). A lateen hull's first scenario
   would need it admitted.
4. **"The lateens" by itself** (`shift the lateens` with no occasion) rests on the hull's file
   naming the group (Eng §2.3 item 3a); the probes have none, and answer "There is no such part as
   the lateens". The practice and the clause read "the lateens" whatever the file.
5. **The practice is the lateens' together**: one per occasion, as the plan's dict has it; a
   practice for one yard is refused in words, and one going about names one by the clause.
6. **The readings row is in every station's readings**, "no whole lateen aboard" on any other
   hull (the row's words for its None). Its one phrase, "the lateen practice", was chosen because
   "the practice of the lateens" became the cutter's nearest hint for "and leave the lateens" in
   place of "the lanterns".
7. **The new verb `leave` is every hull's**: a line beginning "leave" other than "leave the
   pumps" was "not an order this ship understands" and is now answered by the verb ("She carries
   no whole lateen; ..." or "no such part"). The clause and the occasion are read on a lateen hull
   alone.
8. **The words** (JUDGEMENT): the change's ("Shift ...: ease the parrel(s), cast off the runners,
   peak up the yard(s) and pass the car(s) round.", "Shifted the mizen; it stands to leeward of
   the mast."), the plan's ("the lateens to be shifted in stays", "... left on their masts"), the
   end's (", the mizen on the mast", ", but she has not paid off: ..."), the practice's ("Her
   practice: ...") and the refusals'. `LATEEN_PAID_OFF_DEG` (10°) is JUDGEMENT.
9. **Found and mended before the tiers**: a standing order of the practice was refused as the
   book read it whole (`orders.read_whole` seeks the object as a part); "the lateens" is now a
   mark, the object empty (third commit, 1b0f12c).

Stopped after A1a and A1b, as briefed: waiting for the coordinating session's message.

## Step A1c: the rules captain and `put her about` with a whole lateen (2026-11-20)

**Merged first:** `origin/…/pkg-90` at **033f42b7** (A3 merged, and stage 0's guards as one
table), into this branch by a merge commit, **686557d**, its message reworded before it was
pushed so that it names no branch. The one conflict, `docs/dev/TuningNotes.md`, both appending
at its end: kept both whole, the package branch's stage-0 section first and A1a's and A1b's after
it. Every comparison here is against a worktree of 686557d.

**Commit:** **0c98ff8** on `…/pkg-90-engine` (parent 686557d), one commit, merged alone.

**Files** (each in the engine track's §7.1 row for A1c):
- `freesail/orders/navigation.py`: `LATEEN_TACK_KN` and its words beside `WEAR_WIND_KN`; the
  readings' mean true wind as one reader (`mean_true_wind_kn`, `lateen_strong_wind_kn`);
  `put_about_choice`'s reason; `judge_course`'s eye branch;
- `freesail/orders/verbs.py`: the ordered tack's warning (`_warn_lateen_in_stays`);
- `freesail/world/captains.py`: `LATEEN_LEAVE_KN`, `BAD_HAND_S`; `Captain._lateen_work` in
  `_work`; `_across_the_stern`'s lateens and the bow's event (`_across_the_bow`,
  `_shift_lateens_left`). Not near A3's lines in `Captain._repairs`, nor package 121's l. 1080;
- `freesail/evolutions/scripts.py`: `lateens_on_their_masts`, read by the going about's last line
  as before and by the captain;
- `tests/test_lateen_whole.py`: A1c's part; `docs/dev/TuningNotes.md`: "Package 90, A1c".

No ship file moves (`python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte). No class
added, so truth 7-606 and the checkpoint's list are not touched (truth 7-606 in the fast tier
below). LF; ruff check and format clean; no Python line over 100. Nothing under
`docs/agents/consent/`. No book written: neither key is in any file of `data/captains/` (a test
says so of each). No truth added: none of 7-670 to 7-679 used.

### What was built

TuningNotes has each piece with its words; in short:
- **`put her about`** wears a vessel with a whole lateen set over 22 kn (the readings' mean true
  wind, as the gale's 30 kn is read), for every voice: "Put about: wearing, the wind 25 knots: a
  lateen is not put in stays in a strong wind." The tack regardless with the land to leeward, or
  no room to wear, stands before it.
- **The course's judgement** (`steer`, `shape a course`, the captains' hourly leg) wears her for a
  course across the wind's eye in the same wind and words, and tacks her regardless where there
  is no room to wear, saying so.
- **An ordered `tack ship`** there is obeyed, warned once in words (a note, `ship.tack_warned`:
  "The wind 25 knots: a lateen is not put in stays in a strong wind; she is put in stays as
  ordered."), never turned into a wear.
- **The rules captain**: the practice in stays by the wind at 12 kn, once at each crossing; a
  yard left on the bad hand shifted as the wind rises over 12 kn or after a board of 1,800 s;
  each lateen the stern's or the bow's line names shifted, as a lug is dipped. Nothing on a hull
  with no whole lateen, and nothing kept in his business there.

### Measured

- The xebec probe in 25 kn (seed 7, the starboard tack 67.5° off, plain sail trimmed, settled
  900 s): `put her about` wears her, the reason said; `tack ship` tacks her, warned; `steer 45`
  wears her for the larboard tack, full and by. In 18 kn all three tack her as before.
- The tartane probe under the rules captain (seed 7, 14 kn and 9 kn from 260°, her head 90°, a
  passage to the eastward): his first course carries the wind across her stern, the deck says the
  mainsail lies on the mast, and his next order is "shifting the mainsail (the wind across the
  stern)"; in 9 kn his first judgement leaves the lateens in stays.
- **The eighteen files**: A2's harness at 686557d and at 0c98ff8: **270 runs, every tick, kind, trace and line the same** (the two files byte for byte).

### Moved, old beside new, with reason

Nothing moves (the tiers below).

### The test sets run, with counts, and the base comparison

All from the tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`,
each junit kept in the session's scratch. **The base is 686557d**, a worktree of the merge.

| Run | Base (686557d) | A1c (0c98ff8) |
|---|---|---|
| **Fast tier whole**, `--junitxml` | 8,608: 8,599 passed, 8 skipped, 1 xfailed, 0 failed (1 h 29 min, the box loaded by the measures) | 8,627: 8,618 passed, 8 skipped, 1 xfailed, 0 failed (1 h 15 min). **Test by test: every one of the base's 8,608 the same outcome; 19 new, all `tests/test_lateen_whole.py`, passed** |
| **The lens with its slow cases**, `--slow`: `test_captains`, `test_captain_trials`, `test_captain_rules`, `test_subtypes`, `test_held_hulls`, `test_rig_words`, `test_ships`, `test_signals`, `test_settee`, `test_lug`, `test_orders`, `test_brains` | | 1,029 passed (16 min), on the tree as committed |
| **The touched files' slow cases**, `--slow -m slow` (`test_lateen_whole`, which has none, `test_captains`, `test_captain_trials`, `test_captain_rules`) | | 5 passed |

**The guard set of §10.2**, tallied from the two fast tiers' junits, base beside new, every case
the same outcome: the byte test and the golden classing table (`tests/test_ship_particulars.py`,
`tests/test_rig_classing.py`, truth 7-185) 96 passed; `tests/test_schooner_mast.py` 74;
`tests/test_probes_90.py` 89 (stage 0's table, from the merge); `tests/test_check_viewer_guns.py`
21; the lugger's set 58; the settee's 75; the going-about set 261; `test_grammar_book` and truth
7-606 74; all passed at both. `tests/test_subtypes.py`'s pairs of books pass (no key written).

**The generator:** `python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte with
`data/ships/`.

### Unsure, and for the lead

1. **The bow's lugs.** A1a's bow line names the lugger's dipping lugs too; the captain's answer
   to it is built for whole lateens alone. Dipping the lugger's lugs on it would move her
   captained runs, which no row of the card names. The deck says them, as before.
2. **The warning's place and words** (JUDGEMENT): a note of the ship's, after the tack's first
   line, kind `ship.tack_warned`; not given for a tack of the course's judgement, whose own words
   say why, nor for `put her about`'s tack regardless, whose note says why too (that tack is
   warned: it goes by `tack ship`).
3. **The captain's figures** (JUDGEMENT, ruled as defaults): his practice set at the first
   judgement where the practice differs from the wind's (a crossing from no reading), then once
   at each crossing; the board's timer runs while a yard is on the bad hand with no manoeuvre in
   hand, and starts again after any; his why's words ("the wind under 12 knots", "30 minutes on
   the bad hand", "the wind round ahead through the bow").
4. **Hove to for weather** the captain still sets the practice by the wind, but gives no shift
   while a manoeuvre ("hove to") is in hand: the hove-to watch's forced round (A1b) shifts them.

Stopped after A1c, as briefed: waiting for the coordinating session's message.

## Step A1d: a whole lateen aback, and on the bad hand, in a breeze (2026-11-20)

**Merged first:** nothing new. The package branch's A2 mended hash had not landed when A1d was
built (the coordinating session's word: merge it when it is said to have landed); the branch
stands on 686557d (the package branch at 033f42b7) and A1c. The base of every comparison here is
A1c, **0c98ff8** (a worktree; `be2c90f` above it adds the report alone).

**Commit:** **8dce637** on `…/pkg-90-engine` (parent be2c90f), one commit, merged alone.

**Files** (each in the engine track's §7.1 row for A1d, or A1b's places):
- `freesail/physics/sails.py`: `LATEEN_ABACK_LOAD`, `LATEEN_BAD_HAND_LOAD` beside
  `LUG_AGAINST_MAST_AREA`; `_carried_over_abaft_the_beam` in `_read_rig`; `lateen_load_factor` in
  `_apply_loads`, on the spars alone;
- `freesail/evolutions/trim.py`: `keeps_its_side`; `read_sheet`'s cloth on its yard's side;
  `set_sheet_angle` keeping a whole lateen's drawn side, the lee included;
- `freesail/evolutions/scripts.py` (A1b's places): the draw at "let go and haul"
  (`TackScript._draw_lateens_over`), the hang's eased mizen, the wear's "wind aft"
  (`WearScript._lateens_over`), `ease_off_sheets`' side, the take-in's test
  (`lateen_aback`, `lateen_take_in_waits`) and their words;
- `freesail/evolutions/runner.py`: the take-in's wait, at the start and in `_start_waiting`;
- `freesail/orders/navigation.py`: the bow watch's words for a lateen held aback;
- `tests/test_lateen_whole.py`: A1d's part, and A1a's bow line moved;
  `tests/test_known_truths.py`: truths 7-670, 7-671 and 7-672;
- `docs/dev/TuningNotes.md`: "Package 90, A1d".

No ship file moves (`python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte). No class added
(functions and constants only), so truth 7-606 and the checkpoint's list are not touched.
`physics/strain.py` is not touched. LF; ruff check and format clean; no Python line over 100.
Nothing under `docs/agents/consent/`.

### What was built

TuningNotes has each piece with its words. **The rule**: a whole lateen's cloth lies on its
yard's side, kept by its mast, and its sheet keeps the side it is drawn to; the wind come round
ahead onto that side holds it aback against its mast (the plate `_plate_force` makes, unchanged);
in the luffing band it shakes as before; with the wind abaft the beam on it the cloth goes over to
leeward, the bad hand. **The strain**: its pull on its yard and its mast (and any spar beneath)
times 2.5 held aback and 2.5 on the bad hand, its cloth and lines the plain pull; the strain model
as it is. **The evolution's part**: every lateen drawn over to the new lee at "let go and haul"
and at "wind aft", those left said; the aftermost eased in stays and in the wear as A1b eases it;
the bow's line "aback against the mast"; a take-in of a lateen aback over 22 kn waits till it
fills or is drawn over.

### Measured

- **The bands** (truths 7-670 to 7-672; the probes' lateen yards and masts rated by the
  generator's rule, the design's figures to the decimal): taken aback by a shift, the tartane's
  great yard 0.94 of its rating in 28 kn, 1.26 in 31, 1.46 in 34, 1.71 in 37, so it **strains from
  about 29 kn and may carry away from about 34½** (the polacre's fore yard 30 and 36½); her main
  mast, carrying more, from about 40. On the bad hand the polacre's fore yard 0.95 in 42 kn, 1.37
  in 46, 1.59 in 50: **from about 42½ and 48½**. The rules captain's board on the bad hand in 12
  kn for 1,800 s: the yards at 0.08 to 0.12 of their ratings, **under a fifth**, no condition lost.
  The lead's figures (28 and 35; 40 and 49) stand.
- **The probes' going about** in 15 and 25 kn, old (A1c) beside new: **−34 to +18 m**. The tack
  and the wear with the yards changed (A1b's figures) within 2 per cent but for the polacre's
  25-kn tack, +17.5 m, 5 per cent: her fore lateen stands aback 28 s across the main yard's swing,
  paying her head off, as the design means it to. With the lateens left the wear loses 5 to 20 m
  the less (its left lateens now drawn for the wind she comes to at "wind aft") and the polacre's
  25-kn tack 34 m the less (the design's own case, 76 m). The table is TuningNotes'. No "taken
  aback" line is said in any run.
- **The eighteen files**: A2's harness at 0c98ff8 and at 8dce637: **270 runs, every tick, kind,
  trace and line the same** (the two files byte for byte).

### Moved, old beside new, with reason

1. `tests/test_lateen_whole.py::test_the_bow_watch_says_a_lateen_left_on_its_mast_by_a_shift_of_wind_through_the_bow`
   (A1a's own): "... the foresail and the mizen and the mainsail lie on their masts; shift them
   when you will." -> "... are aback against their masts; shift them when you will.", the
   design's words (§2.4.3a) for the lateens A1d holds aback there.

`tests/test_strain.py`, `tests/test_lateen.py` and `tests/test_settee.py` as they are.

### The test sets run, with counts, and the base comparison

All from the tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`,
each junit kept in the session's scratch. **The base is A1c, 0c98ff8** (its fast tier's junit, run
for A1c's report on the same code as `be2c90f`).

| Run | Base (0c98ff8) | A1d (8dce637) |
|---|---|---|
| **Fast tier whole**, `--junitxml` | 8,627: 8,618 passed, 8 skipped, 1 xfailed, 0 failed (1 h 15 min) | 8,638: 8,629 passed, 8 skipped, 1 xfailed, 0 failed (1 h 16 min). **Test by test: every one of the base's 8,627 the same outcome; 11 new, all passed** (eight of `tests/test_lateen_whole.py`, truths 7-670 to 7-672) |
| **Slow tier whole**, `--slow -m "slow and not pace"` (a new rule of force in `physics/sails.py`, so the tier whole and not the touched files' alone) | | 568: 557 passed, 11 xfailed, 0 failed (1 h 26 min). The same 568 cases as A2's slow tier (`a2`'s run on its own tree) and the same eleven xfailed; A2's five failures there (its four digests, moved since, and the browser's flake) pass |
| **The guard and physics files with their slow cases**, `--slow`: `test_strain`, `test_lateen`, `test_settee`, `test_lug`, `test_sails`, `test_trim_order`, `test_evolutions`, `test_staying`, `test_lying_to`, `test_gale`, `test_rig_geometry`, `test_catalogue`, `test_captains`, `test_captain_trials`, `test_rig_words`, `test_held_work`, truth 7b-111 | | 590 passed, 1 xfailed (16 min), on the tree as committed |

**The guard set of §10.2**, tallied from the two fast tiers' junits, base beside new, every case
the same outcome: the byte test and the golden classing table 96 passed; `tests/test_schooner_mast.py`
74; `tests/test_probes_90.py` 89; `tests/test_check_viewer_guns.py` 21; the lugger's set 58; the
settee's 75; the going-about set 261; `test_grammar_book` and truth 7-606 74; all passed at both.
`tests/test_strain.py`, `tests/test_lateen.py` and `tests/test_settee.py` as they are.

**The generator:** `python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte with
`data/ships/`.

### Unsure, and for the lead

1. **The change in stays begins where A1b put it**, at the head yards' swing's end, "changed
   last, as the settee"; the design's §2.4.3a has it begin at "let go and haul". So that no lateen
   stands aback through the swing, every lateen still set is drawn over at "let go and haul" and
   the one to be changed fills on the bad hand until its change begins. On the probes the swing
   is short or none; on a hull with long head yards it is the swing's seconds on the bad hand.
2. **The aftermost lateen in the wear** is eased at "up helm" and hauled aft only as she comes to
   steady (A1b); at "wind aft" A1d takes it over to the new lee still eased. Drawn there at once,
   as the first draft did, the wear with the lateens left lost 53 to 132 m less than A1c: a change
   of A1b's act, not the rule's, so not built.
3. **The tartane probe on the bad hand from 34 kn**, and in a 12-kn wind's top gust of 15.6 kn,
   luffs and is taken aback by her own lateens, so her figures there are aback's; the bad hand's
   band is the polacre's. Her own file measures her (Tar-D T-9).
4. **The take-in's wait** is the runner's (no step of an evolution file can wait, and
   `registry.py` is not in my row): a take-in of a whole lateen held aback over 22 kn waits at its
   start and when its turn comes; its words are said once, at the order.
5. **Truths 7-670 to 7-672** take about 3 s each (the probes tick at about a millisecond), so they
   stand in the fast tier.

Stopped after A1d, as briefed: waiting for the coordinating session's message.

## Step A4: the boat in tow, stopped by the stop rule (2026-11-21)

**Stopped before building; nothing committed for it.** The branch stands at e2d6b92, A1d's report.
A4 needs three files that my §7.1 row and the card do not name for it, so by the brief's stop rule
it stops here, and none of them is edited.

**What A4 needs, and why** (read: every road by which a boat leaves and comes back to her ship):
1. **`freesail/world/boats.py`**, which my row names for A7 alone ("only so that the boat
   predicates stay a boat's"). The boat manned as a hull is hoisted out here and nowhere else:
   `man_boat` ("hoisted out and manned: her coxswain and N oarsmen in her, lying off the lee
   quarter", placed off the lee quarter, refused under way by `way_on_her`, "heave to or come to
   an anchor before the boat is hoisted out"), `tow_with_boat` ("hoisted out and manned for the
   tow"), and `hoist_in` and `come_alongside` ("alongside and hoisted in"). A towed boat is
   hauled up alongside from astern and manned, and veered astern again after, so each of these
   wants the boat's `towed` read: its words, its place (astern on her painter, not off the lee
   quarter), and whether the way rule, which guards a hoisting out, applies (JUDGEMENT: hauled
   alongside she can be manned with a little way on).
2. **`freesail/world/dealings.py`**, not named in my row. The boat's state on an errand says
   "hoisting out" (`phase="hoisting out"`, l. 2760) and the errand's schedule counts the hoisting
   out and in (`BOAT_HOIST_OUT_S`, `BOAT_HOIST_IN_S`, l. 2785-2786 and 3383-3384, the boat's
   other roads to the quay and to another ship); its words are the errand's (`boat_phase`).
3. **`freesail/world/ports.py`**, not named. The two times themselves (`BOAT_HOIST_OUT_S`,
   `BOAT_HOIST_IN_S`, 300 s each, l. 308-309).

In my row, and ready to take the same reading once the three are given: the errands' scripts
(`evolutions/scripts.py`: `SendBoatScript`'s and `LayOutKedgeScript`'s "hoist_out" and "hoist_in"
phases, 300 s each, and `send_boat.yaml`'s "Away {boat}'s crew! Hoist out {boat}." and "{boat_cap}
hoisted in."), and the clearing for action's "boats hoisted out to tow astern"
(`evolutions/action_scripts.py`, l. 103-134). Built in those alone, `send the boat ashore` would
say "hauled alongside" while `man the boat` still said "hoisted out" of a boat already in the
water: a mend at two places of one cause, not at the cause.

**Measured, for the drag** (A4's JUDGEMENT "left out as small beside the hull's, measured against
the trawl's form"), run in scratch with nothing changed: the engine's own resistance
(`physics/hull.resistance`, the form the trawl's drag rides beside in `integrate.step`) of the
16-ft yawl (`data/ships/boat-yawl-16.yaml`, the nearest committed boat to the tartane's 4.5 m)
beside the tartane probe's hull, upright:

| Her way | The yawl | The tartane probe | The boat's share | The trawl, for scale (`TRAWL_DRAG` u²) |
|---|---|---|---|---|
| 2 kn | 33 N | 561 N | 6 per cent | 1,270 N |
| 4 kn | 168 N | 2,308 N | 7 per cent | 5,081 N |
| 6 kn | 734 N | 5,836 N | 13 per cent | 11,433 N |
| 8 kn | 3,009 N | 13,453 N | 22 per cent | 20,325 N |

So the boat's drag is small at a towing pace and in light airs, but at the tartane's sailing
speeds (6 to 8 kn, the A1b probe's 6 kn close-hauled and 8.5 kn in 25 kn) it is an eighth to a
fifth of her hull's by the engine's form, well past the boat's own hull speed. **For the lead**:
whether it is left out, as the plan has it, or carried as a drag like the trawl's (veered long in
a blow, or hoisted in, by the tartane's design §11), the figure being the boat's resistance at her
speed. JUDGEMENT either way; the boat towed in the wake of a ship rides lighter than the bare form.

**Pins:** none moved; nothing built. **Stage 0's table** (`KEY_CARRIERS["towed"]`) stays empty: no
committed file tows a boat.

Going on to A5 and A6 meanwhile, as briefed; they touch none of these files.

## Steps A5 and A6: a yard's level from its order on its mast, and the pole mast's quick handing (2026-11-21)

**Merged first:** nothing new (the package branch's A2 mended hash has not been said to have
landed). **The base** of every comparison is A1d, **8dce637** (`e2d6b92` and `a7f8298` above it add
reports alone).

**Commit:** **effbaed** on `…/pkg-90-engine` (parent a7f8298), one commit for the two, as the plan's
§9.1 merges them.

**Files** (each in the engine track's §7.1 row):
- `freesail/ship/graph.py`: `Ship.yard_level`, `YARD_LEVEL_SPARS`, `_find_yard_levels` and its
  memo `_YARD_LEVELS` (a weak dictionary, never pickled); `Ship.is_pole_mast`, `Ship.on_pole`;
- `freesail/evolutions/scripts.py`: the level read at `lowest_square_sails`,
  `light_sails_forward_of`, `_topsails_on`, `_is_upper_square`, `_topsails`; lie a-try's refusal
  ("close-reefed" only of a topsail with reef bands); `mast_inventory` naming the pole;
- `freesail/evolutions/trim.py`: `_level` (and through it `stagger`, `by_level`, `eased_lowest`,
  `heavy_weather_trim`);
- `freesail/orders/verbs.py`: `_take_in_kind`, `_level_rank`, `evolution_key(..., ship)`'s
  `pole`, the pole sail's refusal of "haul up";
- `freesail/physics/sails.py`: `_yard_level` (the helm's mark) and `studding_level`, by
  `yard_level`;
- `data/vocabulary.yaml`: `take in` and `furl`'s `pole`, `take_in_words`' `pole: [lower, clew up]`;
  `data/evolutions/take_in_pole.yaml`, `data/evolutions/furl_pole.yaml` (new);
- `tests/test_yard_level.py`, `tests/test_pole_mast.py` (new); `tests/test_agents.py` (the pin
  below); `docs/dev/TuningNotes.md`: "Package 90, A5 and A6".

No ship file moves (`python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte). No class added
(methods, functions, constants and a module dictionary), so truth 7-606 and the checkpoint's list
are not touched; a test shows a checkpoint the same bytes whether the levels have been read or
not. No key written into a committed file: stage 0's `KEY_CARRIERS` does not move. LF; ruff check
and format clean; no Python line over 100. Nothing under `docs/agents/consent/`.

### What was built

TuningNotes has each piece with its words. **A5**: a braced yard's level is the level of the spar
it hangs on and one more for each braced yard on the same spar below it by height; a square yard
on a lower mast with no braced yard below it and a whole lateen's yard below it counts the
lateen's (the lead's lean, ruled); read at the twelve places in place of the parent spar's class.
A pure rank by height (the plan's first wording) was measured and not built: it made three
committed files' topsails courses. **A6**: the pole, read from the parts as filed with no key: a
lower mast with a braced yard above its lowest on the mast itself and no topmast; its upper square
sails taken in by the halyards let go, lowered onto the yard below and clewed up there
(`take_in_pole`, 60 s), and furled from the yard below (`furl_pole`, the lowering and a 120-s
furl), "lower" its word and "haul up" refused in its own words; the topmast evolutions refused in
words naming the pole. **Not built, as ruled:** `reef_pole`. The two new files' served notes are
the ship's work and its sources alone (a test says so).

### Measured

- **The guard over every file's yard levels** (`tests/test_yard_level.py`), old beside new: every
  braced yard of the eighteen files at the level its spar's class gave it, but the smack's
  `topsail.yard`, 0 -> 1. Of the committed files the smack's main alone is a pole, her topsail
  alone on it (`tests/test_pole_mast.py`).
- **The smack** (seed 7, her head 292.5°, the topsail set over plain sail and settled 900 s):
  hove to in 15 kn, her topsail now laid to the mast as a fore-and-after's ("Hove to on the
  starboard tack, topsail to the mast, helm a-lee."), 50.5° off at 2.87 kn by +900 s, where before
  it was hauled up as a course and she lay 47.3° off at 2.61 kn; in 30 kn she lies a-try under the
  topsail and the foresail, 49.3° off at 3.64 kn by +1,800 s, where before she was refused ("She has
  no topsail to lie a-try under."). Her topsail taken in 88 s from the order's start line, against
  154 s; furled 300 s against 350. The table is TuningNotes'.
- **The eighteen files**: A2's harness at 8dce637 and at effbaed, **270 runs: 267 the same in
  every tick, kind, trace and line; the smack's three move**, none of them pinned:
  1. `lie_a_try` (her plain sail, the topsail not set): the refusal's words, "She has no topsail to
     lie a-try under." -> "The topsail is not set; set it to lie a-try under it." (A5: she has a
     topsail now; the lie a-try's refusal mended at its cause for a topsail with no reef bands).
  2. `anchor` and `shoal_anchor` (come to an anchor, then get under way): getting under way now
     looses and sets her topsail before she casts, where it stayed furled; her cast's "She has
     paid off ..." 2 s earlier (3,603 s against 3,605; 3,115 against 3,117), the trace parting
     from +3,170 s in the one and +2,740 s in the other, and at the run's end, +3,900 s, she lies
     51 m and 63 m from where she lay before; in `shoal_anchor` her under-way line names the
     topsail. The cause: the cast looses and sets every topsail (`scripts._topsails`, one of the
     twelve places), and hers is one now. Each run, old beside new, is in the section for the
     lead's reader below. *Corrected (nudge 38)*: this item as first pushed (58b28ab) said "every
     line the same words", "34 to 39 m" (the two components of her end place's move in the one
     run, not its distance) and a cause in the trim's stagger; measured again, as here.

### Moved, old beside new, with reason

1. `tests/test_agents.py::test_the_contents_says_what_each_topic_costs_measured_from_the_text_served`:
   "111 evolutions" -> "113 evolutions": `take_in_pole.yaml` and `furl_pole.yaml` (the ground
   report's row 12, measured 110 -> 112 before A1a's `change_lateen`).

**The ground report's rows 13 to 16 do not move**: no `reef_pole` (13), and
`tests/test_held_work.py`'s two sweeps (14, 15) and `tests/test_in_world.py`'s catalogue case (16)
pass as they are (in the lens below and the fast tier).

### The test sets run, with counts, and the base comparison

All from the tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`,
each junit kept in the session's scratch. **The base is A1d, 8dce637** (its two tiers' junits, run
for A1d's report).

| Run | Base (8dce637) | A5-A6 (effbaed) |
|---|---|---|
| **Fast tier whole**, `--junitxml` | 8,638: 8,629 passed, 8 skipped, 1 xfailed, 0 failed (1 h 16 min) | 8,689: 8,680 passed, 8 skipped, 1 xfailed, 0 failed (1 h 27 min). **Test by test: every one of the base's 8,638 the same outcome; 51 new, all passed** (27 of `tests/test_pole_mast.py`, 24 of `tests/test_yard_level.py`); the moved pin's case passed at both |
| **Slow tier whole**, `--slow -m "slow and not pace"` (a level read in `physics/sails.py` and the trim's, so the tier whole) | 568: 557 passed, 11 xfailed, 0 failed (1 h 26 min) | 568: 557 passed, 11 xfailed, 0 failed (1 h 25 min). **Test by test: every one of the base's 568 the same outcome**, none new |
| **The lens with its slow cases**, `--slow`, `-n 3`: `test_yard_level`, `test_pole_mast`, `test_lateen_whole`, `test_settee`, `test_lug`, `test_evolutions`, `test_staying`, `test_lying_to`, `test_gale`, `test_rig_geometry`, `test_catalogue`, `test_captain_trials`, `test_held_work`, `test_agents`, `test_in_world`, `test_rig_classing`, `test_schooner_mast`, `test_fishing`, `test_sails`, `test_trim_order`, `test_orders`, truth 7b-111 | | 1,703 passed, 2 xfailed (11 min), on the tree as committed |

**The guard set of §10.2**, tallied from the two fast tiers' junits, base beside new, every case
the same outcome: the byte test and the golden classing table 96 passed; `tests/test_schooner_mast.py`
74; `tests/test_probes_90.py` 89; `tests/test_check_viewer_guns.py` 21; the lugger's set 58; the
settee's 75; the going-about set 261; `test_grammar_book` and truth 7-606 74;
`tests/test_lateen_whole.py` 90; all passed at both.

**The generator:** `python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte with
`data/ships/`.

### For the lead's reader at the gate (nudge 38)

**1. What "only the smack moves: her topsail becomes level 1, on a pole" changes in play.** Her
topsail's yard crosses her main's own head, the main's lowest braced yard there, so the engine
read it as a course; it is now a topsail, on a pole main. Her plain sail sets no topsail, so a
player who never sets it meets the change in three places: `get under way` looses and sets her
topsail with the mainsail and the jib before she casts, and she stands out under it ("Under way on
the starboard tack, under the topsail and the mainsail and the jib; ...", where it was "under the
mainsail and the jib"); `lie a-try` with it furled is refused in other words ("The topsail is not
set; set it to lie a-try under it.", where it was "She has no topsail to lie a-try under."); and
`strike the topmasts` (and `send down the topgallant masts`, `fid the topmast`) names her main a
pole ("... her masts are the main mast (a pole, the mast and topmast in one stick)."). With it set
(`set the topsail`), measured from one settled world, each order from a copy of it (seed 7, 15 kn
from 0°, her head 292.5° at 5 kn, plain sail and then the topsail set, trimmed every two minutes
after five, 1,320 s, as `tests/test_pole_mast.py`'s `_smack`; `a5/play.py` in the session's
scratch, at 8dce637 and at effbaed), times from the order:

| Order | Before (A1d) | Now (A5 and A6) |
|---|---|---|
| `heave to` | "Hauled up the courses."; "Hove to on the starboard tack, under her fore-and-aft canvas, foresail sheet to windward, helm a-lee." at +214 s; at +600 s 47.3° off at 2.61 kn, the topsail hanging in the gear | no course hauled up; "...; braced the topsail aback; helm a-lee."; "Hove to on the starboard tack, topsail to the mast, helm a-lee." at +202 s; at +600 s 50.5° off at 2.87 kn, the topsail set and to the mast |
| `lie a-try` | refused: "Could not bring her to: She has no topsail to lie a-try under." | "All hands! Shorten sail and bring her to under the topsail."; the jib taken in; "Lying a-try under the topsail and the foresail, helm a-lee." at +348 s; at +600 s 43.3° off at 1.06 kn. In 30 kn: lying a-try at +808 s, 49.3° off at 3.64 kn by +1,800 s, where it was refused at +386 s |
| `back and fill` | "Hauled up the topsail."; "Backed the square sail; her way checked." and "Filled the square sail; she forereaches." at +50, +223, +401 and +574 s; at +600 s her head 297.3° at 4.14 kn | the topsail kept: "Backed the topsail; her way checked." and "Filled the topsail; she forereaches." at +50, +224, +400 and +573 s; at +600 s her head 229.0° at 3.27 kn |
| `take in the topsail`, `clew up the topsail` | "Hands to the topsail clewlines and buntlines."; "Clewed up the topsail." at +138 s; "Took in the topsail; hanging in the gear." at +204 s: **154 s** from the start line at +50 s (her watch at the sheets first) | "Let go the topsail halyards; hands to the clewlines and buntlines."; "Lowered the topsail down onto the yard below and clewed it up there." and "Took in the topsail; lowered on the yard below, hanging in the gear." at +138 s: **88 s** |
| `lower the topsail` | refused: "A course is hauled up, not lowered; say 'haul up the topsail' or 'take in the topsail'." | obeyed, as take in |
| `haul up the topsail` | obeyed, as take in | refused: "A topsail or light sail on a pole mast is lowered, not hauled up; say 'lower the topsail' or 'take in the topsail'." |
| `furl the topsail` | "Lay aloft and furl the topsail."; "Clewed up the topsail." at +150 s; "Furled the topsail." at +400 s: **350 s** from the start line | "Lay out on the yard below and furl the topsail."; "Lowered the topsail down onto the yard below and clewed it up there." at +150 s; "Furled the topsail on the yard below." at +350 s: **300 s** |
| `take in all sail` | the topsail's lines and time as take in; the jib, last, hauled down at +412 s | the topsail's as take in now; the jib at +350 s |
| `get under way` (in Carrick Road, 12 kn from 225°, the topsail furled by `come to an anchor`) | the topsail furled through it | the topsail loosed and set with the mainsail; "She has paid off ..." 2 s sooner; at +1,500 s her head 136.2° at 3.78 kn against 125.3° at 4.19 kn |

The same line for line and tick for tick: `tack ship`, `wear ship`, `box haul`, `scud`, `shorten
sail`, `set the topsail`, `trim sails`, `square the yards`, `brace sharp up on the larboard tack`,
and `come to an anchor` with the topsail set.

**2. The three harness runs that move.** A2's harness (`a2/harness_v2.py` in the session's
scratch): each start settled once and each run from a copy of it (the checkpoint's own pickling),
every event and a trace every 10 s; A1d (8dce637) beside A5 and A6 (effbaed).

| Run | Seed and start | What moves | What parts, old beside new |
|---|---|---|---|
| `lie_a_try` | seed 7; at sea, 15 kn from 0°, her head 292.5° at 5 kn, plain sail braced sharp up on the starboard tack and trimmed every two minutes after five, 2,400 s; then `lie a-try`, 600 s | **a word** | the refusal alone: "Order not carried out ('lie a-try'): She has no topsail to lie a-try under." -> "Order not carried out ('lie a-try'): The topsail is not set; set it to lie a-try under it."; every tick and trace row the same |
| `anchor` | seed 7; Carrick Road (50.160° N, 5.034° W), 10:00 on 10 June 1805, 12 kn from 225°, her head 335° at 3 kn, plain sail set, 240 s; then `come to an anchor`, 2,400 s, and `get under way`, 1,500 s | **how she sails**, and the ticks with it | the same to +3,165 s, where getting under way looses her topsail (furled throughout before; set at +3,444 s); the trace parts from +3,170 s; "She has paid off; right the helm, draw the jib, haul aft the main sheet, brace round the topsail yard." at +3,603 s against +3,605; the helm's "Steady, full and by, the wind 68° on the starboard bow." at +3,706 s against "... 73° ..." at +3,815; the lookout's sighting of the pilot's cutter and his glass on her at +3,780 s against +3,720, the same words; his "made out" line on her, at +3,900 s before, past the run's end now. At +3,900 s her head 136.2° at 3.78 kn against 125.3° at 4.19 kn, 51 m apart (53 m at the most) |
| `shoal_anchor` | seed 7; off Falmouth in three fathoms and a half (50.152° N, 5.040° W), the same hour, 8 kn from 225°, her head 335° at 2 kn, plain sail and `set the lug`, 60 s; then `come to an anchor`, 2,400 s, and `get under way`, 1,500 s | **a word, the ticks and how she sails** | the same to +2,740 s, where her topsail is loosed (set at +3,000 s) and the trace parts; "She has paid off ..." at +3,115 s against +3,117; the helm's "... the wind 69° ..." at +3,212 s against "... 71° ..." at +3,527; "Under way on the starboard tack, under the topsail and the mainsail and the jib; the best bower catted and fished; full and by." at +3,437 s against "..., under the mainsail and the jib; ..." at +3,434; the pilot's cutter, which closes a ship in her cruising ground (`world/ships.py`), read "under way on the larboard tack, with the wind on the quarter" at +3,300 s where she was "running before it" (so read at +3,600 now); "St Anthony's Head ... closing" at +3,840 s against +3,900. At +3,900 s her head 135.0° at 2.54 kn against 127.6° at 2.88 kn, 63 m apart (110 m at the most) |

The cause in the two anchor runs, measured (`a5/cast.py`): at A1d her topsail stays furled through
both casts; at A5 and A6 it is loosed at +3,165 s and +2,740 s, where the traces part.

**3. The tartane's tréou** (Tar-D §5.1a and §15 risk 5; the lead's question 5). **A new case on the
tartane probe, not her file**, which is not on this branch:
`tests/test_yard_level.py::test_the_tartanes_topsail_is_a_topsail_whether_the_treous_yard_is_crossed_or_not`
(commit **109ee87**, above A4). The probe is `rig_fixtures.tartane_probe_doc()` with her pole main
as Tar-D §4.1 files it: no topmast, the topsail yard on the main's own head at 15.6 m, the jib's
stay to the lower mast. Her great lateen's yard crosses at 10 m, and the tréou's yard (the
cutter's square sail and its gear, renamed `main.treou`) is crossed on the main or not:

| The tréou's yard | Her topsail's level | The tréou's yard's level | The courses; the topsails | The pole |
|---|---|---|---|---|
| not crossed (her plain sail, decision 9) | **1**, by the great lateen's yard below it (the ruled clause) | none crossed | none; the topsail | the main a pole; the topsail on it, taken in and furled by the pole's way |
| crossed at 8 m, below the great lateen's yard | **1**, by the braced yard below it | 0, the course | the tréou; the topsail | the same; the tréou a course |
| crossed at 13 m, above the great lateen's yard | **1** | **1** | none; the topsail and the tréou | the same, and the tréou on it as well |
| **at her file's heights** (nudge 38's second case): crossed at 8.31 m, **the same height as the great lateen's yard**, the topsail's yard at 15.78 m; filed after the lateen's yard, as her file has it, or before it | **1** | **0**, the course, in either order | the tréou; the topsail | the same; the tréou a course |

So **her topsail reads the same whether the tréou's yard is crossed or not**, at either height.

**The tie, as `Ship._find_yard_levels` reads it.** Her file (her branch's `data/ships/tartane.yaml`)
crosses the great lateen's yard and the tréou's both at the main's hounds, 8.31 m, and the topsail's
yard at 15.78 m. The clause counts a lateen yard **only strictly below** a square yard
(`lat.height_m < sp.height_m`). At the tie the great lateen's yard is not below the tréou's, so
the tréou's yard is the main's lowest braced yard with no lateen yard below it: **level 0, the
course**. Her topsail is 1 by the braced yard below it. **The order of the spars in the file
cannot change it.** The file's order breaks a tie between two braced yards on one spar alone
(`(height, order)` in the count below), and the lateen clause compares heights alone. Pinned
both ways (commit **c6018aa**, the case's rows `her-files-tie` and
`her-files-tie-the-treou-filed-first`). Measured on the probe: 0 at 8.30 m and at 8.31 m, **1 at
8.32 m**, either order, so a centimetre above the great lateen's yard decides. Her own file loaded
on this tree in the session's scratch, not committed, reads the same: `main.treou.yard` 0,
`main.topsail.yard` 1, her main a pole, the courses the tréou. Pinned as it is; the clause is the
lead's to rule, not changed.
The case pins each row's levels, courses and topsails and her topsail's pole (five rows with the
tie's two below, passed; 56 passed with `tests/test_pole_mast.py`, `--slow`); the tréou's own pole, the last column, is the scratch
measure's (`treou/probe.py`). Once both are on `…/pkg-90`, the coordinating session checks the
same on her file.

**For the lead** (the third row; not built, the clause being ruled): the tréou's yard is the
main's lowest braced yard, so crossed above the great lateen's yard's crossing it takes the ruled
clause too and is read a topsail beside her topsail: taken in by the pole's way and not hauled up
as a course, and no course in her heave-to. Tar-D gives no height for either crossing. Two readings:
her file crosses the tréou's yard below the great lateen's yard's crossing, and the rule reads it
the course as it stands; or the clause is narrowed to a square sail set over the lateen and not one
set below it (the tréou's foot reaches near the deck, the topsail's does not). And **for her
builder**: with no tréou's yard crossed, her topsail's pole words say "Lowered the topsail down onto
the yard below and clewed it up there." and "Furled the topsail on the yard below.", the yard below
then being her great lateen's (measured on the probe, `treou/takein.py` in the session's scratch).

### Unsure, and for the lead

1. **The smack's getting under way under her topsail**, her cast 2 s earlier and her place 51 m
   and 63 m off at the harness's end: no truth or pin of hers reads it (the tiers), and it is the
   rule's own reach (her topsail a topsail, and the cast loosing every topsail). Said here rather
   than left to be found; whether a smack casts under her topsail, as a cutter does, is the
   lead's.
2. **The lateen-below clause** (the lead's lean) reaches no committed file: the tartane's topsail
   over her great lateen and the polacre's mizen topsail meet it with their files; the probes show
   it (`tests/test_yard_level.py`).
3. **The pole's times** are JUDGEMENT (no period time found): the brig's clew-up less its settling
   on the cap for the take-in, the square sail's furl less the climb for the furl.

## Steps A5 and A6 as ruled (nudge 39): the tréou her course, the pole's words at the hounds, the cast under her plain sail (2026-11-21)

**Their own hash, for the gate** (the lead's ruling 4): branch **`…/pkg-90-a56`**, cut from
**effbaed** (A5 and A6 as first built), A4 not in it. Its code is **e83f9e7**; the commit above it
adds this section alone. Brought across from `…/pkg-90-engine` by cherry-pick, in order:
58b28ab (this report's A5 and A6 section) as ca9d96b, 109ee87 (the tréou case) as e37fd53,
ca72113 (the section for the lead's reader) as 4aac105, c6018aa (the tie pinned) as ea24aa1,
da88dae (its report) as fcfc97a; then e83f9e7, the three rulings built. **Merged first:**
nothing new (A2's mended hash has not been said to have landed). **The base** of every
comparison is A1d, **8dce637**, as for A5 and A6's first section; where said, effbaed.

**Files** (each in the engine track's §7.1 row):
- `freesail/ship/graph.py`: the clause narrowed in `_find_yard_levels`; `_square_foot_m`;
- `freesail/evolutions/scripts.py`: `_plain_sail_topsails`, read at the cast's two places
  (`GetUnderWayScript._begin_loose` and its `loose` phase); `pole_words` and its two tables,
  `POLE_WORDS_ON_THE_YARD_BELOW` and `POLE_WORDS_AT_THE_HOUNDS`;
- `freesail/evolutions/runner.py`: the pole's words filled for `take_in_pole` and `furl_pole`;
- `data/evolutions/take_in_pole.yaml`, `data/evolutions/furl_pole.yaml`: their log lines' words in
  braces (`{pole_lowered}`, `{pole_hanging}`, `{pole_furl_from}`, `{pole_furled_on}`), and a
  sentence of the served notes for the hounds;
- `tests/test_yard_level.py` (the tréou case restated, the clause's narrowing, the pole's words
  by her case); `tests/test_pole_mast.py` (the smack's cast); `docs/dev/TuningNotes.md`, "Package
  90, A5 and A6" restated as ruled.

No ship file moves (`python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte). No class added
(functions, constants and a function inside one), so truth 7-606 and the checkpoint's list are not
touched. No key written into a committed file: stage 0's `KEY_CARRIERS` does not move. LF; ruff
check and format clean; no Python line over 100. Nothing under `docs/agents/consent/`.

### The three rulings, built

1. **The tréou is her course, wherever its yard crosses.** The clause is narrowed as ruled: a
   square sail is a topsail by the lateen's yard below it only where it is set over the lateen,
   its foot clear above the lateen's yard, and not where its foot comes down past that yard toward
   the deck. The foot is read from the cut as her file gives it, its head on its yard and its
   centre (`centre_height_m`) midway between head and foot: twice the centre less the yard's
   height (`graph._square_foot_m`). The yard below the square yard, and its sail a whole lateen on
   the same mast, are as before. A bare yard, with no sail to be set over the lateen, is not
   raised by it. **JUDGEMENT** on the foot: exact for a sail cut square; for a topsail cut wider
   at its foot its centre lies lower than midway, so the foot is read lower than it is and the
   clause errs toward the course. On her file the margin is 1.11 m: her topsail's foot 9.42 m,
   the great lateen's yard 8.31 m.
2. **The pole's words where the yard below is not a square yard.** `take_in_pole` and
   `furl_pole` take their words from the yard below (`scripts.pole_words`). Where a braced yard
   is crossed below the pole sail on its mast, the words are as before (the smack's, unchanged):
   "Lowered the topsail down onto the yard below and clewed it up there.", "Took in the topsail;
   lowered on the yard below, hanging in the gear.", "Lay out on the yard below and furl the
   topsail.", "Furled the topsail on the yard below.". Where none is, the pole's own: "Lowered the
   topsail down to the hounds and clewed it up there.", "Took in the topsail; lowered to the
   hounds, hanging in the gear.", "Lay aloft to the hounds and furl the topsail.", "Furled the
   topsail on its own yard, lowered to the hounds.". A yard whose sail is set flying and furled is
   not crossed: package 57's flying sail is sent down on deck with its yard, as her file's tréou
   is (`flying: true`) in her plain sail. So her topsail takes the hounds' words in her plain
   sail, and the yard below's words with her tréou set. The served notes say both. The times as
   before: **JUDGEMENT**, 60 s to lower and clew up and a 120-s furl (no period time found).
3. **Getting under way makes her plain sail.** The cast looses and sets the topsails of her plain
   sail alone (`scripts._plain_sail_topsails`), ruled by the plain sail and not by the vessel. A
   file with no plain sail group would have every topsail, as before; every committed file has
   one. Of the eighteen files the smack's topsail alone is not of her plain sail: every other
   file's topsails are (measured, each file's `_topsails` against its `plain sail`).

### Measured

- **A2's harness** (the going about and its kin, 270 runs; `a2/harness_v2.py` in the session's
  scratch) at 8dce637 and at e83f9e7: **269 the same in every tick, kind, trace and line.** The
  one that moves is the smack's `lie_a_try`, in its refusal's words alone: "She has no topsail to
  lie a-try under." -> "The topsail is not set; set it to lie a-try under it.". Her trace is the
  same. So **the cutter, every ship and the other files do not move by a line or a tick**:
  `cutter`'s fifteen runs, `seventy-four`'s, `frigate-36`'s and every other file's, all the same.
  Against A5 and A6 as first built (effbaed), the two that move back are the smack's `anchor` and
  `shoal_anchor`.
- **The smack's two anchor runs against the trunk** (f264f89, its harness run in a scratch
  worktree for the smack and the cutter): `anchor` and `shoal_anchor` the same as the trunk's,
  line for line and tick for tick, for both. She casts under her mainsail and her jib, her
  topsail furled throughout ("Under way on the starboard tack, under the mainsail and the jib;
  ...", +3,434 s in `shoal_anchor`). The two hulls' other runs that differ from the trunk differ
  in the same lines at A1d, the base: A2's going-about words ("Hands to the after braces; heave
  to." where the trunk has "head braces", the after yards' clauses), every tick and trace the
  same.
- **Every order of the smack's table** (`a5/play.py`, the first section's measure, at 8dce637,
  effbaed and e83f9e7). Everything listed there stands, being her topsail read as a topsail when
  the player has set it, but the cast:

  | Order, her topsail set over plain sail | At e83f9e7, as ruled |
  |---|---|
  | `heave to` | as first built: "...; braced the topsail aback; helm a-lee."; "Hove to on the starboard tack, topsail to the mast, helm a-lee." at +202 s; 50.5° off at 2.87 kn at +600 s (A1d: "Hauled up the courses.", under her fore-and-aft canvas, 47.3° off at 2.61 kn) |
  | `lie a-try` | as first built: lying a-try under the topsail and the foresail at +348 s in 15 kn and at +808 s in 30 kn (A1d: refused, "She has no topsail to lie a-try under.") |
  | `back and fill` | as first built: "Backed the topsail; her way checked." and "Filled the topsail; she forereaches." (A1d: "Hauled up the topsail." and "Backed the square sail ...") |
  | `take in the topsail`, `clew up the topsail` | as first built, the pole's way, in the yard below's words: 88 s from the start line (A1d: clewed up as a course, 154 s). **JUDGEMENT** |
  | `lower the topsail` | as first built: obeyed (A1d: refused, "A course is hauled up, not lowered; ...") |
  | `haul up the topsail` | as first built: refused, "A topsail or light sail on a pole mast is lowered, not hauled up; say 'lower the topsail' or 'take in the topsail'." (A1d: obeyed) |
  | `furl the topsail` | as first built, from the yard below: 300 s from the start line (A1d: "Lay aloft and furl the topsail.", 350 s). **JUDGEMENT** |
  | `take in all sail` | as first built: the topsail as take in; the jib, last, at +350 s (A1d: +412 s) |
  | `strike the topmasts` (and `send down the topgallant masts`, `fid the topmast`) | as first built: "... her masts are the main mast (a pole, the mast and topmast in one stick)." (A1d: "... her masts are the main mast.") |
  | **`get under way`** (Carrick Road, her topsail furled by `come to an anchor`) | **as A1d, line for line and tick for tick**: the topsail furled through the cast (first built: loosed and set, she paid off 2 s sooner and lay at +1,500 s 136.2° at 3.78 kn against 125.3° at 4.19 kn) |
  | `tack ship`, `wear ship`, `box haul`, `scud`, `shorten sail`, `set the topsail`, `trim sails`, `square the yards`, `brace sharp up on the larboard tack`, `come to an anchor` | as A1d, line for line and tick for tick |

  With her topsail never set, a player meets two changes: `lie a-try`'s refusal in other words,
  and the topmasts' orders naming the pole.
- **`lie a-try` on the trunk's cutter** (f264f89; `a56m/try.py`, settled as the harness's at-sea
  start, seed 7, the wind from 0°, her head 292.5°, plain sail braced sharp up on the starboard
  tack and trimmed, 2,400 s). Her plain sail sets her topsail. She is brought to: "All hands!
  Shorten sail and bring her to under the topsail.", then "Lying a-try under the topsail and the
  foresail, helm a-lee." at +296 s in 15 kn (36.5° off at 1.30 kn at +1,800 s) and at +420 s in
  30 kn (41.6° off at 1.72 kn). With her topsail furled first she is refused: "The topsail is not
  set; set it, close-reefed, to lie a-try under it.". **The smack follows the cutter, no
  further.** Her topsail set, the same order brings her to in the same words: lying a-try at
  +298 s in 15 kn (43.1° off at 0.97 kn) and at +546 s in 30 kn (49.4° off at 3.68 kn). Her
  topsail not set, as in her plain sail, she is refused in the cutter's words less "close-reefed"
  ("The topsail is not set; set it to lie a-try under it."), her topsail having no reef bands.
  The head's cutter is the trunk's in every line, tick and figure here. Whether a one-masted
  vessel lies a-try under a square topsail at all is the lead's look at the heavy-weather book,
  not settled here.
- **The tréou** (`tests/test_yard_level.py`, the tartane probe with her pole main; her own file is
  not on this branch). Each sail's cut moves with its yard (the cutter's cut), or her file's cut
  is given (her topsail's centre 12.6 m, its foot 9.42 m; her tréou's centre 5.8 m, its foot
  3.29 m):

  | The tréou's yard | Her topsail's level | The tréou's level | The courses; the topsails |
  |---|---|---|---|
  | not filed, at the probe's heights (the great lateen's yard 10 m, the topsail's 15.6 m, its foot 12.0 m) | 1, set over the lateen | none | none; the topsail |
  | not filed, at her file's heights and cut (8.31 m; 15.78 m, foot 9.42 m) | 1, set over the lateen | none | none; the topsail |
  | crossed at 8 m, below the great lateen's yard | 1 | **0, the course** | the tréou; the topsail |
  | crossed at **13 m**, above it (its foot 7.4 m) | 1 | **0, the course** (first ruled: 1) | the tréou; the topsail |
  | crossed at **8.31 m, with the great lateen's yard (the tie)**, her file's heights and cuts, filed after it as her file has it | 1 | **0, the course** | the tréou; the topsail |
  | the same, the tréou's yard filed before the great lateen's | 1 | **0, the course** | the tréou; the topsail |

  **The answer hangs on the sail's cut, not on the two yards' heights**: the clause compares the
  sail's foot with the lateen's yard, and the file's order breaks ties between braced yards
  alone. Beside it, the narrowing itself on the probe's topsail, its yard at 15.5 m with no
  braced yard below: cut down to near the deck (its foot 1.0 m), the course; its foot at the
  great lateen's yard's own height (10.0 m), the course, not clear above it; its foot at
  10.25 m, a topsail. The heights are exact in binary, so the tie is a tie. Her own file, read
  on this tree in the session's scratch and not committed: `main.topsail.yard` 1,
  `main.treou.yard` 0, the courses the tréou, her main a pole.
- **The pole's words, her case** (`tests/test_yard_level.py`, the probe at her file's heights and
  cuts, seed 7, 15 kn, plain sail set, then `take in the topsail` and `furl the topsail`). With no
  tréou's yard filed, and with her tréou set flying and furled as her file has it, the hounds'
  words. With the tréou's yard crossed (the cutter's square sail, not set flying), the yard
  below's. The smack's words are the yard below's, as `tests/test_pole_mast.py` pins them.

### Moved, old beside new, with reason

1. `tests/test_yard_level.py::test_the_tartanes_topsail_is_a_topsail_whether_the_treous_yard_is_crossed_or_not[above]`:
   the tréou's yard crossed at 13 m, its level **1 -> 0** (ruling 1). Its topsails were the
   topsail and the tréou, and are now the topsail alone; its courses were none, and are now the
   tréou. The case's probe moves each sail's cut with its yard (`_cut_moved`). Before, the sails'
   centres stayed where the cutter files them as their yards moved: the topsail's centre stood
   19.5 m high over its yard at 15.6 m.
2. The same case's two tie rows (c6018aa), **0 -> 0**, now by the cut and not by the clause
   counting a lateen yard strictly below. They now take her file's cuts.
3. `tests/test_yard_level.py::test_a_square_yard_over_a_whole_lateen_counts_the_lateen_yard_below_it`:
   its probe's topsail cut moved with its yard (its foot 12.0 m); every assertion as it was.

New: `tests/test_yard_level.py`'s `her-file-not-crossed` row,
`test_a_square_sail_whose_foot_comes_below_the_lateens_yard_is_the_course` and
`test_the_tartanes_topsail_on_her_pole_comes_down_to_the_hounds_where_no_yard_is_below` (three
rows); `tests/test_pole_mast.py::test_the_smack_gets_under_way_under_her_plain_sail_her_topsail_left_furled`.
No other pin moves (the tiers).

### The test sets run, with counts, and the base comparison

All from the tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`,
each junit kept in the session's scratch. **The base is A1d, 8dce637** (its two tiers' junits, run
for A1d's report), test by test.

| Run | Base (8dce637) | A5-A6 as ruled (e83f9e7) |
|---|---|---|
| **Fast tier whole**, `--junitxml` | 8,638: 8,629 passed, 8 skipped, 1 xfailed, 0 failed (1 h 16 min) | 8,700: 8,691 passed, 8 skipped, 1 xfailed, 0 failed (1 h 23 min). **Test by test: every one of the base's 8,638 the same outcome; 62 new, all passed** (28 of `tests/test_pole_mast.py`, 34 of `tests/test_yard_level.py`); the moved pins' cases passed. Against effbaed's fast tier: every one of its 8,689 the same outcome, 11 new |
| **Slow tier whole**, `--slow -m "slow and not pace"` (the level read in `physics/sails.py` and the trim's, and the cast, so the tier whole) | 568: 557 passed, 11 xfailed, 0 failed (1 h 26 min) | 568: 557 passed, 11 xfailed, 0 failed (1 h 28 min). **Test by test: every one of the base's 568 the same outcome**, none new |
| **The lens with its slow cases**, `--slow`, `-n 3`: A5 and A6's lens (their first section) and `test_anchor`, `test_neufchatel`, `test_ships` | | 1,833 passed, 2 xfailed (10 min), on the tree as committed |

**The guard set of §10.2**, tallied from the two fast tiers' junits, base beside new, every case
the same outcome: the byte test and the golden classing table 96 passed; `tests/test_schooner_mast.py`
74; `tests/test_probes_90.py` 89; `tests/test_check_viewer_guns.py` 21; the lugger's set 58; the
settee's 75; the going-about set 261; `test_grammar_book` and truth 7-606 74;
`tests/test_lateen_whole.py` 90; all passed at both.

**The generator:** `python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte with
`data/ships/`.

### Unsure, and for the lead

1. **The foot read from the centre** (JUDGEMENT, above): a builder who files a square sail's
   centre by its area, for a topsail cut wider below, gives a foot lower than its cut's. The
   clause then reads it the course sooner. Her file's margin is 1.11 m. The polacre's mizen
   topsail, over her lateen mizen, is the other sail the clause is for. Her file is not on this
   branch: the polacre's builder reads its foot against her mizen's lateen yard.
2. **The pole's words read the yard below as it is, crossed or sent down**, at the line's own
   tick. The level of each yard is read from the parts as filed, so the tréou's level and her
   topsail's do not hang on whether the tréou is set (ruling 1).
3. **The earlier sections' words on the cast** (A5 and A6's "Measured" item 2, "Unsure" item 1,
   and the lead's reader's item 1 and its `get under way` row) describe A5 and A6 as first built,
   effbaed. They stand as the record of that hash. This section supersedes them for the gate.

Stopped after A5 and A6 as ruled, as briefed: A4's section follows on `…/pkg-90-engine`, on this
tree merged.

## Steps A1a and A1b's second pass (nudge 46): what befalls the yard, the belay, and the words (2026-11-22)

**Merged first:** nothing. `…/pkg-90-a1ab` is cut from **0d5d2c56**, the package's A1a-A1b merge
(A2's re-mend and A3 under it, no A1c), as the coordinating session asked. **The base** of every
comparison is 0d5d2c56, and "old" before A1a-A1b is 2a19e8f, its first parent.

**Commits:** **75abacd** on `…/pkg-90-a1ab` (parent 0d5d2c56), the eight items in one commit;
**c8787cb**, TuningNotes alone, one count corrected (item 5's: 1,512 pairs and 560 moved, where
75abacd gave 756 and 280); then this report's commit. The tiers ran on 75abacd's tree: the two
commits after it change TuningNotes and this report alone, which no test reads. **On origin:**
`…/pkg-90-a1ab`, pushed once the owner allowed the new branch.

**Which lines were resolved or changed by hand:** no merge is made in this hash, so no line is
resolved by hand. The one hand-resolved line under it stands as resolved: 0d5d2c56's
`not (head or after)` in `HeaveToScript.check`, the coordinating session's at A1a-A1b's merge
(nudge 43). This pass adds `and not head_sails_carried(self.ship)` beside it (item 3) and pins
the two both ways. Every other changed line is this pass's own, in the files below.

**Files** (my row's, and one widened):
- `freesail/evolutions/scripts.py`: `lateen_shift_befallen`; `ChangeLateenScript.tick`;
  `LateenChange.advance`, `_begun`, `_waiting`, `belay_words`, `belay`; `Script.belayed`,
  `Script.changes_left_words`; `FillAwayScript.left_words`; `head_sails_carried` and
  `HeaveToScript.check`; `TackScript._not_paid_off_words` and `TackScript.words`;
  `lateen_plan_words` (and its two callers); the party's comment;
- `freesail/evolutions/runner.py`: the belay line's words for a ship (`_left_words`);
- `freesail/orders/grammar.py`: `LATEEN_ONLY_VERBS`, `_unknown_verb`, `_names_a_whole_lateen`,
  `_the_practice_said`, `_match_verb`'s `hidden`; the sail room's mark in `_parse`;
- `freesail/api/readings.py`: `idle_lateen_rows`;
- **`freesail/api/action_readings.py`, widened by nudge 46's item 6, for its two lines alone**
  (`idle_rows` reading `idle_lateen_rows`; held at the stop rule and allowed by the coordinating
  session, db715d8's section);
- `tests/test_lateen_whole.py` ("The second pass", and the two pins below);
  `docs/dev/TuningNotes.md`: "Package 90, A1a and A1b's second pass".

No class added (functions and methods), so truth 7-606 and the checkpoint's list are not
touched. No key written into a committed file. No ship file moves (`python tools/gen_ships.py
<scratch>`: 18 of 18 byte for byte). LF; `ruff check` and `ruff format --check` clean; no Python
line over 100. Nothing under `docs/agents/consent/`.

### The eight items, each with its proof

Each proof is in `tests/test_lateen_whole.py`, entered by the door the lead's reader met it at,
and each fails when its mend is undone: the session's scratch `n46/mutate.py`, fourteen mutations
(the three of item 3 among them, and the lead's two of item 8), each failing its pins.

1. **What befalls the sail while its yard is shifted** (`lateen_shift_befallen`): blown out, its
   yard or mast carried away, or its jeers parted. **By itself**, each ends the work in its own
   words, the sail as the casualty left it, on its old side: "Could not shift the mainsail: the
   main lateen yard jeers parted while it was being shifted; the yard came down and the sail
   hangs in its gear." (and "it blew out of the bolt-ropes while it was being shifted", "the main
   lateen yard was carried away ...", "the main mast was carried away ..."). Before, all four
   ended "Shifted the mainsail; it stands to leeward of the mast." set and drawing. **In stays**,
   the yard is let be and said in the same words, the foresail and the mizen shifted and she
   tacked; before, the jeers parted ended "Shifted the mainsail" and set. Proofs:
   `test_a_casualty_while_the_shift_by_itself_is_in_hand_ends_it_in_true_words` (four),
   `test_a_casualty_in_stays_lets_the_yard_be_as_it_left_it_and_says_so` (two).
2. **A going about belayed while the lateens are being shifted**: each yard whose change is begun
   is finished to the side it was going, and each waiting its turn is left set on its mast; both
   are named in the belay's line. The xebec probe, seed 7: "Belayed tacking ship; the helm and
   the yards left as they stand at steady; the mainsail and the foresail and the mizen, their
   change begun, shifted round to the starboard side." (the wear the same at "come to"; the
   polacre's box-haul at "come to", "the foresail and the mizen"). Ten minutes on, all three set
   and drawing, 67° off at 4.3 kn after the tack and 101° off at 2.1 kn after the wear. With
   twelve hands to give (the main first): "...; the mainsail, its change begun, shifted round to
   the starboard side; the foresail and the mizen left on their masts, not yet shifted." The fill
   away the same as she lies (before, "... the foresail in its gear, not yet shifted round the
   mast", and left so). Before: "Belayed tacking ship; the helm and the yards left as they stand
   at steady.", and she lay 107° off at 2 kn under three lateens in their gear. Proofs: three
   tests named for it, five cases.
   - **The bilander's settee at the same belay, on the trunk (c91e7cad):** the same silence. Her
     tack belayed with the settee lowered on deck: "Belayed tacking ship; the helm and the yards
     left as they stand at steady.", the settee in its gear on deck ten minutes on, she 68° off at
     4.1 kn; her wear at "bear away" the same, she dead before the wind at 3.3 kn with it down.
     **Mended at the one cause** (the belay's words, `Script.changes_left_words`, one rule for
     both): "...; the mainsail lowered on deck, not yet dipped." (the fill away's own words since
     package 75's B3.3b), the settee left on deck as before. **Declared as a move on a
     committed ship:** the bilander's belay line alone, when a tack or a wear is belayed while
     her settee is lowered. Proof, on the settee brig:
     `test_a_going_about_belayed_while_the_settee_is_lowered_says_it_is_on_deck`.
   - **Listed, older code, not mended:** the lugger's lugs at the same belay have the same
     silence: "Belayed tacking ship; the helm and the yards left as they stand at helm down.",
     her fore and main lugs in their gear ten minutes on (the wear the same at "come to"). Her
     `LugDip` is another field; naming it would move her, and no one has asked for it.
3. **The heave-to's refusal**: the lateens' words only where she carries neither a head sail nor
   a braced yard. A head sail carried is one she can still set, not blown out, unbent or carried
   away, as a yard sent down or wrecked is none of `working_yards` (JUDGEMENT). The xebec with
   her jibs furled: "No head sail is set to haul to windward, nor a topsail to lay aback."
   (before, "She will not lie to under her lateens: there is no sail to bring her to."). **Pinned
   both ways in this hash**, on the probes: the xebec with her jibs furled and with them blown
   out; the tartane with her jibs blown out, her topsail furled, and with its yard sent down.
   With the yards' check read of what is set, or dropped, or the head sails read of what is set,
   the pin fails:
   `test_a_rig_of_lateens_with_a_head_sail_or_a_yard_not_set_is_told_what_is_not_set`.
4. **`leave` on today's ships**: an order only on a hull with a whole lateen, and only in the
   practice's forms ("the lateens" after it, an occasion said, or a whole lateen of hers named).
   On every other hull it is neither matched nor hinted. Old beside new, 2a19e8f against the
   mended tree: nine forms of `leave` and four near spellings on each of the eighteen files, every
   answer the same ("'leave port' is not an order this ship understands. ..."). At 0d5d2c56:
   "There is no such part as the  in this ship.", "... as the ship in this ship.", "Leave what?
   ...", and "leav port" hinted "did you mean 'leave'?" on all eighteen. On the probes the other
   forms answer as at the trunk, and no answer anywhere carries an empty name. Proofs: one test
   for each of the eighteen files, and one on the xebec.
5. **The standing orders' contraries**: the sail room's mark is kept only when `shift` names a
   whole lateen of a hull with one. Old beside new on the cutter, and on every ship: 1,512 pairs
   of sail orders (84 on each file), every answer and every manner the same as at 2a19e8f. At
   0d5d2c56, 560 had moved on thirteen ships, 280 of them in the contrary itself, among them the
   cutter's "shift the jib" beside "shift the jib for a new one" (and "bend the jib" likewise), a
   contrary on the jib where it was a repetition. On the xebec probe the whole lateen's two
   shifts stay contrary, two works on one sail.
6. **The practice's row in the samples**: left out of the sample where she carries no whole
   lateen (`idle_lateen_rows`, read by `idle_rows`, the sample's own road); on the xebec probe it
   rides. **The rule of the readings that wants every row on every ship**, the lead's "say which":
   the readings tool's. It keeps the row on every ship, as every reading is named in the primer
   (`tests/test_grammar_book.py`) and the tool's own tests read every registry row. Proofs: one
   test for each of the eighteen files, and the xebec's.
7. **The words**: the bare tartane probe tacked (her topsail and head sails furled at once, seed
   7): "Tacked; through the wind on the larboard tack, heading NE by N (38°), but she has not
   paid off: she lies 38° off the wind with a knot of sternway." (before, "Tacked; full and by
   ... with no way of way.", she going astern at up to 1.4 kn); "with no way on her" under half a
   knot either way. `tack ship and leave the mizen` with the mizen taken in: "...; the foresail and
   the mainsail to be shifted in stays; the mizen, ordered left, is not set." ("the lateens" said
   only of all she carries); before, "...; the lateens to be shifted in stays." and the clause
   dropped. The comment's "six for 16 m" is seven. JUDGEMENT on the words.
8. **The pins the tests lacked**: the two-thirds on the bad hand, at the door it is met at (tacked
   with the lateens left, each draws two-thirds of the cloth it draws with its yard to leeward;
   made to draw fully, the pin fails); the least party of four, at the tartane's mizen (its 7-m
   yard takes three by the yard and four by the rule; shifted by itself with two hands to give,
   7 m at 14.6 s a metre times four over two; made one, the pin fails); and item 3's line.

### Ruled, declared: the lugger's bow watch

A move on a committed ship, allowed by the lead and declared here and in TuningNotes. The
session's scratch `n46/windshift.py`: each of the eighteen files settled as A2's harness settles
her (seed 7, 15 kn, plain sail braced sharp up, 2,400 s) on each tack, then the wind shifted at
a stroke toward her bow by 4, 8 and 10 points, the last two through it; every event of 600 s
kept, with a trace every 10 s, 108 runs. **2a19e8f beside 0d5d2c56: 104 the same in every event
and trace; the lugger's four through her bow move, by one line alone, her trace the same at every
tick.** With the wind through her starboard bow she now hears, at +3 s, "The wind has come round
ahead to the larboard bow: the foresail and the mainsail are against their masts; dip them when
you will." (on the larboard tack, "... to the starboard bow ..."), where before nothing was said.
**0d5d2c56 beside the mended tree: all 108 the same.** A2's harness (A1a and A1b's 270 runs) never
brought the wind through her bow, so "nothing moves" there was not so.

### Measured: today's ships, base beside the mended tree

- **A2's harness** (the going about and its kin, 270 runs on the eighteen files, A1a and A1b's own
  measure) at 0d5d2c56 and at the mended tree: **every tick, kind, trace and line the same**,
  3,205 events and 32,940 trace rows, the two files byte for byte.
- **The wind through the bow** (`n46/windshift.py`, above): 108 runs, the same at both.
- **`leave` and its near spellings**: 162 answers (nine forms on each of the eighteen files) and
  72 more (four near spellings on each), every one as at 2a19e8f, the trunk's.
- **The contraries**: 1,512 pairs, every answer and every manner as at 2a19e8f.
- **The probes** (seed 7, from the settle of `tests/test_lateen_whole.py`), each item's runs as
  set out above. Their going about with nothing befallen and nothing belayed is A1a-A1b's, none
  of its lines moved: the lateen file's 32 tests before this pass (63 cases) pass as they were,
  but for the two pins below.

### Moved, old beside new, with reason

1. `tests/test_lateen_whole.py::test_a_rig_of_lateens_with_no_head_sail_set_will_not_lie_to`
   -> `...with_no_head_sail_nor_braced_yard_aboard_will_not_lie_to` (item 3): the xebec with her
   jibs furled was refused in the lateens' words; it is her jibs blown out now. Furled, she is told
   what is not set, the new test beside it.
2. `tests/test_lateen_whole.py::test_a_hull_with_no_whole_lateen_answers_every_word_as_before`
   (item 4): the cutter's "leave the mainsail" was "She carries no whole lateen; ..." and "leave
   the mainsail in stays" "... but not 'stays'"; both now get the trunk's answer, "'leave the
   mainsail' is not an order this ship understands. ..." and the same for its own words.

### The test sets run, with counts, and the base comparison

All from the tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`,
each junit kept in the session's scratch. **The base is 0d5d2c56**, its two tiers run here for
this hash (its own worktree, its own junits), test by test. The mended hash's are of 75abacd's
tree (the two commits after it change TuningNotes and this report alone). Compared by the test's
id with the xdist group's `@...` stripped: the new module fixtures regroup the lateen file's
cases, so their ids carry another group.

| Run | Base (0d5d2c56) | The second pass (75abacd) |
|---|---|---|
| **Fast tier whole**, `--junitxml` | 8,665: 8,656 passed, 8 skipped, 1 xfailed, 0 failed (1 h 11 min) | 8,722: 8,713 passed, 8 skipped, 1 xfailed, 0 failed (56 min). **Test by test: every one of the base's 8,665 the same outcome but the pin renamed** (`test_a_rig_of_lateens_with_no_head_sail_set_will_not_lie_to`, now `...with_no_head_sail_nor_braced_yard_aboard_...`, passed); **58 new, all passed**, every one in `tests/test_lateen_whole.py` (57 new cases and the renamed one) |
| **Slow tier whole**, `--slow -m "slow and not pace"` (the runner, the readings' samples and the grammar touched, so the tier whole) | 569: 558 passed, 11 xfailed, 0 failed (1 h 8 min) | 569: 558 passed, 11 xfailed, 0 failed (1 h 5 min). **Test by test: every one of the base's 569 the same outcome**, none new |

**The guard set of §10.2**, tallied from the two fast tiers' junits, base beside new, every case
the same outcome: the byte test and the golden classing table 96 passed; `tests/test_schooner_mast.py`
74; `tests/test_probes_90.py` 89; `tests/test_check_viewer_guns.py` 21; the lugger's set 58; the
settee's 75; the going-about set 261; `test_grammar_book` and truth 7-606 74; all passed at both.
`tests/test_lateen_whole.py`: 63 at the base, 120 now, all passed.

**The lens of the touched files**, before the commit (`-n 2`): `test_lateen_whole`, `test_settee`,
`test_bilander`, `test_lug`, `test_hull_lugger`, `test_standing`, `test_orders`, `test_held_work`,
`test_evolutions`, `test_catalogue`, `test_probes_90`, `test_grammar_book`,
`test_practice_orders`, `test_mends_75` and `test_lateen`: 1,652 passed, 1 skipped; then, with
item 6 in, `test_agents`, `test_practice`, `test_practice_orders`, `test_knowledge`,
`test_agent_api`, `test_grammar_book` and `test_readings`: 238 passed, 1 xfailed.

**The generator:** `python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte with
`data/ships/`. **`ruff check`** and **`ruff format --check`**: clean.

### Unsure, and for the lead

1. **The yard begun is finished at the belay itself** (item 2), and its seconds left are not
   kept: a belay given just after a change begins finishes the yard for nothing (the xebec's
   19-m main, 165 s at 8.7 s a metre). The other road would hand the rest of the change on as
   the yard's own shift by itself, its time kept, and its line said when it is done. For the
   lead.
2. **The shift by itself belayed** is left in its gear and said, as A1a built it ("the mainsail
   in its gear, its yard not yet shifted round the mast"). Item 2's rule is said of a going about,
   and finishing this one at a belay would make the belay a free shift. For the lead.
3. **Two lines for one casualty in stays** where the casualty says its own: a sail blown out by a
   shot has its own line, and the change's "Could not shift the mainsail: it blew out of the
   bolt-ropes while it was being shifted." follows it.
4. **The lugger's belay mid-dip** (item 2's listed case): the same silence, older code, not
   mended.

**Next:** this hash goes back to the gate. Then `…/pkg-90-a1ab` is merged into `…/pkg-90-engine`
by a merge commit, so that A1c, A1d, A5-A6 and A4 sit on the mends. A dry run shows its
conflicts: `scripts.py`'s two (the tack's haul and the wear's "Wind aft.", A1d's against A2's
readers, as the look-ahead set out), `tests/test_known_truths.py`, `tests/test_lateen_whole.py`
and TuningNotes (each both sides' sections appended, kept whole). Each will be resolved by both
rules and named line by line in that merge's section, with `ruff check` before its tiers.

Stopped after the second pass, as briefed: the merge into the engine follows.

## Steps A1a and A1b's third pass (nudge 48): the yard finished in its time, and the end that says what she is (2026-11-22)

**Merged first:** nothing. On `…/pkg-90-a1ab` above **2e1e19b**, with no merge, as the
coordinating session asked. **The base** of the tiers' comparison is 0d5d2c56, as for the second
pass (its two tiers' junits), and 2e1e19b's tiers (75abacd's tree) are set beside it. "Old" in
the words below is the second pass unless said.

**Commits:** this pass is one commit, which carries this section with its code. **The fast and
the slow tier run on that exact commit**, whose hash is the one sent. Their results follow in a
commit after it that touches this report alone, as the lead's reminder allows when it is said
plainly. It is said plainly here.

**Which lines were resolved or changed by hand:** no merge is made in this pass, so no line is
resolved by hand. Every changed line is this pass's own, in the files below.

**Files** (my row's, and three widened):
- `freesail/evolutions/scripts.py`:
  - `_how_it_went` and `lateen_shift_befallen` (the mast named, "shot away", a sheet or a tack
    parted);
  - `LateenChange`'s `factor`, `handed`, `belay_words` and `belay`;
  - `Script.handed_on`, and `changes_left_words` with the lugger's lugs;
  - `HANDED_ON`;
  - `ChangeLateenScript`'s handed-on work (`handed`, `said_id`, `holds`, `begin`, `_tick_handed`,
    `_set_on_its_side`, `_lies`, `remaining_s`, `left_words`, `words`);
  - `lateen_plan_words` (the clause's lateens not set, "the lateens"), and the clause said with
    every lateen taken in, in the tack and the wear;
  - `TackScript._how_she_lies_words`, `_not_paid_off_words`'s `how`, `_jibs` and `_boom_names`,
    and the tack's head-sheet words;
- `freesail/evolutions/runner.py`: `_hand_on`; the belay's hand-on; `_begin` with no first line
  for work handed on; `_start_waiting` reading no beginning's conditions for it;
- `freesail/orders/grammar.py`: `_no_sail_before_the_occasion`;
- `data/evolutions/change_lateen.yaml`: its last line, `{it_stands}`;
- **`freesail/world/knowledge.py`'s `rows_elsewhere(senses, world=None)`, and its two callers,
  `freesail/agents/harness.py`'s `_readings_elsewhere` and `freesail/api/queries.py`'s
  `knowledge_block`, one argument each: the three widened by nudge 48's item 3** (allowed by the
  coordinating session, its answer to e1b5671's question);
- `tests/test_lateen_whole.py` ("The third pass", and the second pass's tests where the rule
  moved); `docs/dev/TuningNotes.md`: "Package 90, A1a and A1b's third pass".

**Form:**
- No class is added (methods, functions and a constant), so truth 7-606 and the checkpoint's
  list are not touched.
- The new fields are plain dicts and floats, with class defaults on `ChangeLateenScript`, so a
  save from before loads.
- No key is written into a committed file, and no ship file moves (`python tools/gen_ships.py
  <scratch>`: 18 of 18 byte for byte).
- LF; `ruff check` and `ruff format --check` clean; no Python line over 100. Nothing under
  `docs/agents/consent/`.

### The six items, each with its proof

Each proof is in `tests/test_lateen_whole.py`. Each fails when its mend is undone: the session's
scratch `n46/mutate48.py`, sixteen mutations, each failing its pins, among them the lead's two
survivors ("no way of way", the two-thirds made 0.9). The second pass's thirteen
(`n46/mutate.py`), run again on this tree, each still fail theirs.

1. **A yard begun is finished in its time.**
   - At the belay the manoeuvre ends as before. Each yard whose change is begun goes on as work in
     hand: one `change_lateen`, its subject the longest yard.
   - The runner begins it without the preconditions of its beginning, the yards being in their
     gear, and without its first line.
   - It is worked for the seconds each yard had left, at no lighter a rate than the manoeuvre's own
     at the belay (the runner's factor for it then). Each yard is said when it is set.
   - The yards waiting are left on their masts and said, as before.
   - The belay's line: "...; the mainsail and the foresail and the mizen, their change begun, still
     being shifted round to the starboard side."
   - Belayed in its turn, the work handed on is a shift by itself, "... in their gear, their yards
     not yet shifted round their masts" (allowed as built).

   Measured, seed 7, the seconds from the order until every lateen draws on its new side, plain
   beside belayed as the change begins: the xebec's tack 248 beside 248 (the second pass, 44); the
   tartane's 262 beside 263 (80); the polacre's 292 beside 292 (105); her box-haul 435 beside 436
   (246); the xebec's wear 258 beside 259 (55); the polacre's fill away 187 beside 190 (1). At
   0d5d2c56 none of the six belayed drew in 2,400 s. **Pinned:** a belayed going about is never
   sooner on the new hand than the plain one, on all six; and again with the handed-on work's own
   hands made to work at half the manoeuvre's factor, which only the rate holds.

   A floor in seconds was built beside the rate first. The mutations showed it to be the rate's
   twin: undoing either alone, the other held. It is gone, and the rate alone keeps the time.
2. **A sheet or a tack parted mid-shift:** "Could not shift the mainsail: the main lateen sheet
   parted while it was being shifted; the sail hangs in its gear, not set, till its sheet is rove
   afresh." (the tack's alike), by itself and in stays. Before, it ended "Shifted ..." set and
   drawing fully. Proofs: the casualty tests, two cases each more.
3. **The rows not to be had**, counted where they are hers. On the eighteen, from six places, at
   both doors (the stations' line and the player's `knowledge_block`), 2a19e8f beside the mended
   tree: all 216 lines the same, byte for byte. At 0d5d2c56, 180 had read "19 more" for "18
   more". On the xebec probe the row is still counted. Proofs: one test for each of the eighteen,
   and the probe's.
4. **`leave` on a lateen hull:** "leave in stays" and "leave port in stays" are answered "Leave
   what in stays? Her practice is said of the lateens together: 'leave the lateens in stays'."
   ("Shift what in wearing? ..." alike). Before, "There is no such part as the in stays in this
   ship; did you mean the main staysail ...".
5. **The words:**
   - With every lateen taken in, the clause is said ("...; the mizen is not set and is let be.";
     "the lateens are not set and are let be"), in the tack and the wear.
   - "ordered shifted, is not set" is now "is not set and is let be".
   - **The end's line says what she is**, on any hull with a whole lateen:
     - the polacre with her jibs furled: "Tacked; braced up on the larboard tack, heading NE
       (46°), but she has not paid off: she lies 46° off the wind with a knot of sternway.";
     - the tartane with hers furled, the same at 39°;
     - the xebec with her mizen furled: "Tacked; through the wind on the larboard tack, heading
       E (95°), but she has fallen off: she lies 95° off the wind with three knots of way." (it
       was "full and by").
   - **The mast named where it went**, "carried away" or "shot away" as the strain's own line has
     it.
   - **"Draw jib" with the jibs furled is the lateens' road** and is mended, not listed: the
     polacre's fore lateen was counted among the head sheets (A1b). It is now "ease off the
     foresail sheet" and "Draw the foresail; trim aft its sheet."; on today's ships the head sheets
     are the set jibs alone, as at the trunk.
6. **Two pins:** "with no way on her", at the words' own door; and the two-thirds against
   `2.0 / 3.0` itself.

### Ruled, declared

- **The bilander's belay line:** its true extent, by the lead's reader, is all sixty runs with the
  settee lowered at the belay (the tack, putting her about, the wear, the wear short round, the
  box-haul, boxing her off), each differing by that suffix alone.
- **The lugger's lugs at the same belay**, the third move on a committed ship, declared:
  - old, "Belayed tacking ship; the helm and the yards left as they stand at helm down.";
  - new, "...; the foresail and the mainsail lowered, not yet dipped." (the wear alike, at "come
    to");
  - words alone: her lugs are in their gear ten minutes on at both.
- **"lateen practice" typed on a ship with none** answers "The lateen practice: no whole lateen
  aboard.", declared: 36 answers in the reader's sweep, the only one on the eighteen that differs.
- **Unsure 3** (two lines for one casualty in stays): allowed.
- **The lugger's bow watch**, by the reader: 72 of 672 wind-shift runs, hers alone, the line 3 s
  after the shift, her trace identical.

### Measured: today's ships

- **A2's harness** (270 runs) on this tree: byte for byte as at 0d5d2c56.
- **The wind-shift runs** (`n46/windshift.py`, 108): byte for byte as at 0d5d2c56.
- **The lens of the touched files**, `-n 2`: 1,906 passed, 1 skipped, 1 xfailed. It ran over
  `test_lateen_whole`, `test_settee`, `test_bilander`, `test_lug`, `test_hull_lugger`,
  `test_standing`, `test_orders`, `test_held_work`, `test_evolutions`, `test_catalogue`,
  `test_probes_90`, `test_grammar_book`, `test_practice_orders`, `test_mends_75`, `test_lateen`,
  `test_agents`, `test_practice`, `test_knowledge`, `test_agent_api`, `test_readings` and
  `test_checkpoint`.

### Moved, old beside new, with reason

The second pass's own pins, where the rule moved:
1. Its three belay tests: from "..., their change begun, shifted round to the starboard side.",
   every yard set at the belay, to "..., still being shifted round ...", the yards set and said in
   their time.
2. `test_the_clause_names_a_lateen_not_set_and_the_lateens_are_all_she_carries`: "the mizen,
   ordered left, is not set." to "the mizen is not set and is let be.".
3. `test_a_whole_lateen_on_the_bad_hand_draws_two_thirds_of_its_cloth`: from the constant to
   `2.0 / 3.0`.

`change_lateen.yaml`'s last line reads "Shifted the {sail}; {it_stands}.", the same words where it
stands to leeward.

### The test sets run, with counts, and the base comparison

**The tiered hash is 1458b0e**, the third pass's commit itself. The commit after it, which
writes these results, touches this report alone.

All from the tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`,
each junit kept in the session's scratch, on 1458b0e's own worktree. Compared test by test with
the two junits of the second pass's section: **the base, 0d5d2c56**, and **the second pass,
75abacd** (2e1e19b's tree), by the test's id with the xdist group's `@...` stripped.

| Run | 1458b0e | Against the base (0d5d2c56) | Against the second pass (75abacd) |
|---|---|---|---|
| **Fast tier whole**, `--junitxml` | 8,766: 8,757 passed, 8 skipped, 1 xfailed, 0 failed (58 min 40 s) | **Every one of the base's 8,665 the same outcome but the pin the second pass renamed** (its new name passed); **102 new, all passed**, every one in `tests/test_lateen_whole.py` | **Every one of the 8,722 the same outcome**, none gone; **44 new, all passed**, every one in `tests/test_lateen_whole.py` |
| **Slow tier whole**, `--slow -m "slow and not pace"` (the runner, the readings' samples and the grammar touched, so the tier whole) | 569: 558 passed, 11 xfailed, 0 failed (1 h 6 min) | **Every one of the 569 the same outcome**, none new | **Every one of the 569 the same outcome**, none new |

**The guard set of §10.2**, tallied from the fast tier's junit, every case the same outcome as at
both: the byte test and the golden classing table 96 passed; `tests/test_schooner_mast.py` 74;
`tests/test_probes_90.py` 89; `tests/test_check_viewer_guns.py` 21; the lugger's set 58; the
settee's 75; the going-about set 261; `test_grammar_book` and truth 7-606 74; all passed.
`tests/test_lateen_whole.py`: 63 at the base, 120 at the second pass, 164 now, all passed.

**On 1458b0e's tree:** `python tools/gen_ships.py <scratch>`, 18 of 18 byte for byte with
`data/ships/`; **`ruff check`** and **`ruff format --check`**, clean.

### Unsure, and for the lead

1. **The work handed on calls all hands** ("All hands! (to shift the foresail)") where the
   manoeuvre had the watch (the fill away): it is the shift by itself's own file (`hands: all`),
   and its rate is never lighter than the manoeuvre's.
2. **A save taken while the work handed on is in hand** loads: the work is a `change_lateen` with
   plain fields. A save while the manoeuvre's change is in hand is refused, as the second pass had
   it.

**Next:** `…/pkg-90-a1ab` merged again into `…/pkg-90-engine`, as before.

## A1c's hash (nudge 49): the five that ride it, the work handed on in its place and on its hands, and the end where a course was given (2026-11-22)

**Merged first:** nothing. `…/pkg-90-a1c` is cut from `…/pkg-90` at **b3c68af4**: A1c and A3's
lists on the third pass, the trunk at 7a1bd65e merged in, and 7173281 (the third pass's tiers)
with them. No merge is made on it, so **no line is resolved by hand**. Every changed line is this
pass's own, in the files below. **The base** of the tiers' comparison is b3c68af4, its two tiers
run here on its own worktree. "Old" in the words below is b3c68af4.

**Commits:** this pass is one commit, which carries this section with its code. **The fast and
the slow tier run on that exact commit**, whose hash is the one sent. Their results follow in a
commit after it that touches this report alone. It is said plainly here.

**Files** (my row's; none widened):
- `freesail/evolutions/runner.py`:
  - `_hand_on`: the manoeuvre's place (`order`, `given`) and its hands (`assignment`, its hands'
    `at`, `want`, `all_hands`, `held_up`), the work begun at once;
  - the belay's hand-on before the manoeuvre is removed;
  - `_begin` and `_start_waiting`: the third pass's two skips for work handed on taken out, each
    line as on the trunk before it;
  - `_describe`: the parts a script names (`Script.parts_named`);
  - `HANDED_ON` no longer imported.
- `freesail/evolutions/scripts.py`:
  - `Script.parts_named`, and `ChangeLateenScript.parts_named` (the yards handed on);
  - `TackScript._how_she_lies_words(wind, aim, to_it)`, read in `_to_the_course` and at
    `_pay_off`'s end, and `words` leaving out the course's clause where she lies otherwise.
- `tests/test_lateen_whole.py`: "The five that ride A1c's hash", 22 cases; no pin of before moved.
- `docs/dev/TuningNotes.md`: "Package 90, the five that ride A1c's hash".

**Form:**
- No class and no field is added: a method on `Script`, one on `ChangeLateenScript`, and a
  parameter. So truth 7-606 and the checkpoint's list are not touched, and a save from before
  loads.
- No key is written into a committed file, and no ship file moves (`python tools/gen_ships.py
  <scratch>`: 18 of 18 byte for byte).
- LF; `ruff check` and `ruff format --check` clean; no Python line over 100. Nothing under
  `docs/agents/consent/`.

### The five, each with its proof

Each proof is in `tests/test_lateen_whole.py`. Each fails when its mend is undone: the session's
scratch `n49/mutate49.py`, ten mutations, each failing its pins.

1. **An order waiting behind a manoeuvre waits behind the work handed on.** The work keeps the
   manoeuvre's place in the order of work. Measured on the xebec probe, seed 7, the order given
   mid-change in a tack and then "belay tacking ship":
   - "take in the mainsail": old, "The mainsail is in the gear; there is nothing to take in." the
     next tick, the take in dropped and all three lateens set; new, it waits and "Took in the
     mainsail; brailed up to its yard." follows the last shift, as after a plain tack.
   - "take in all sail": old, the three lateens' take in dropped alike; new, the five sails taken
     in after the shift.
   - "shift the mainsail": old, "Could not shift the mainsail: The mainsail is in the gear; ...";
     new, "The mainsail lies to leeward of its mast already.", as after a plain tack.

   Proof: `test_an_order_waiting_behind_a_belayed_manoeuvre_waits_behind_the_work_handed_on`,
   the three orders (a later number given back, the three fail).
2. **The end's line where a course was given** is held to her state as the plain order's is, on
   any hull that carries a whole lateen. "Full and by" is read against her close-hauled angle,
   "the course ordered" against the course, and "trimmed for the course ordered" against the
   course she paid off to, each within 10°. Where she lies otherwise the course's clause is not
   said, and the line says how she lies. Measured, seed 7 (`n49/r2.py`), old and new:
   - the polacre probe, her jibs furled, `steer north-east`: old "Tacked; braced up on the
     larboard tack, heading NE (49°), full and by."; new "..., heading NE (49°), but she has not
     paid off: she lies 49° off the wind with no way on her.";
   - the same, `steer east-north-east`: old "..., the course ordered.", 19° short of it; new as
     above;
   - the same, `steer east`: old "Tacked; braced up for the course ordered on the larboard tack,
     heading NE (49°)." with 0.9 kn of sternway; new "..., but she has not paid off to it: she
     lies 49° off the wind with a knot of sternway.";
   - the xebec probe, her mizen furled, `steer north-east` and `steer east-north-east`: old
     "Tacked; trimmed on the larboard tack, heading E (94°), full and by." and "..., the course
     ordered."; new "..., but she has fallen off: she lies 94° off the wind with three knots of
     way.";
   - the same, `steer east`, on her course: "Tacked; trimmed for the course ordered on the
     larboard tack, heading E (93°).", old and new.

   Proofs: `test_the_tacks_end_where_a_course_was_given_says_how_she_lies` (the five above),
   `test_the_tacks_end_on_the_course_ordered_is_said_as_before`, and
   `test_the_course_ordered_is_read_against_the_course_not_full_and_by`. The last is at the
   tack's own door. No end in play lies between the two measures of a course steered as she
   lies (within half a point of close-hauled), and the mutation "read against full and by"
   passed every test in play. Her head 12° past full and by is 7° past a course 5° free of it,
   and is on it.
3. **Three rules no test held, each pinned:**
   - **A casualty in the work handed on:** `test_a_casualty_in_the_work_handed_on_ends_it_in_true_words`
     (the mainsail, the last yard, blown out, its jeers, sheet or tack parted, its yard carried
     away: the work ends in the file's words, the others finished) and
     `test_a_casualty_to_a_yard_not_the_last_is_said_and_the_rest_are_finished` (the mizen blown
     out, said, the foresail and the mainsail finished).
   - **The side's words where a yard ends to windward,** with the ruling:
     `test_a_wear_belayed_with_the_wind_aft_finishes_its_yards_and_says_where_they_lie`. Brought
     back to her old tack (`steer west-north-west`), each yard is finished to the side it was going,
     now the weather side: "Shifted the mainsail; it lies on the mast, to windward.". Left to go
     on, each stands to leeward.
   - **The work handed on made to wait: the branch is taken out.** With item 4 the work takes
     the manoeuvre's hands and begins at once, so nothing reaches it. `_start_waiting`'s skip of
     its preconditions and `_begin`'s skip of its first line are gone, each line as on the trunk
     before the third pass. On the trunk at 55b9658e, too, the work asked for all hands just after
     the belay had let the manoeuvre's go, and an all-hands request is too few only with no idle
     hand in its pool. The pin (item 4's test): it is never waiting, in the manoeuvre's place, on
     the very hands the manoeuvre had. Given its own request again, the pin fails.
4. **The work handed on takes the hands the manoeuvre had,** with its request and its call, and
   is named of every yard it still shifts ("shifting the mainsail and the foresail and the
   mizen").
   - On the polacre probe's fill away from hove to, her fore lateen to windward, belayed
     mid-change: old, "All hands! (to shift the foresail)" at the belay, and 70 hands; new, the
     fill away's twelve and no call, the foresail set at the same tick, 1489.
   - On the xebec's tack: the tack's 92 hands, all hands, piped down as the last yard is set.
     "take in the jib" given then waits with "...; the watch is shifting the mainsail and the
     foresail and the mizen.".
   - The six probes' times from the order until the lateens draw on the new side, plain and
     belayed (`n46/r48b.py`), are the third pass's, each to the second, old and new: the xebec's
     tack 248 and 248, the tartane's 262 and 263, the polacre's 292 and 292, her box-haul 435 and
     436, the xebec's wear 258 and 259, the polacre's fill away 187 and 190.

   Proof: `test_the_work_handed_on_takes_the_manoeuvres_hands_and_is_named_of_its_yards`, the
   tack and the fill away. Given its own request, or named of one yard, it fails.
5. **Read, not reached: `_try_resume` fails held work without handing on.** It is not reached by
   a manoeuvre with a change in hand, and so is left as it stands.
   - Work is held only by a manoeuvre's belay of the step-list work in hand (scripted work is not
     held: `_call_all_hands`) and by a post's leaving work they hold (`_post_off`).
   - No post is counted a hand of a manoeuvre, nor of any work while one is in hand
     (`_working_posts`). Every manoeuvre that makes a lateen change is a helm manoeuvre: the tack,
     the wear, the fill away, the box-haul and boxing her off.
   - A save is refused while a manoeuvre's change is in hand (the second pass's pin,
     `test_the_change_is_built_only_when_a_lateen_is_to_be_shifted`), so none comes back held.

   Proof: `test_no_post_is_counted_for_a_manoeuvre_so_none_with_a_change_is_held`. The polacre's
   master heads the watch on deck, and the watch is counted too few. The master is counted for a
   numbered take in, but not for the fill away nor while it is in hand. Gone below mid-change, the
   fill away goes on, never held, and its yard is shifted. With the manoeuvre rule undone in
   `_working_posts`, it fails.

### Ruled, nothing to build

- **The lugger's lugs at the belay**, the third declared line: its extent as measured by the
  lead's reader is written into TuningNotes. It is 180 of 1,420 belays (the tack 68, putting her
  about 68, the wear 44), at steady 92, come to 44, helm down 32 and mainsail haul 12.
- A wear belayed with the wind aft and brought back to her old tack, its yards finished to
  windward and said: allowed as built, pinned under item 3.
- The second pass's unsure 2 (saves): allowed as built. The readings tool's full list: allowed.

### Measured: today's ships

- **A2's harness** (270 runs) on this tree: byte for byte as at b3c68af4.
- **The wind-shift runs** (`n46/windshift.py`, 108): byte for byte as at b3c68af4.
- Every changed road is read only on a hull that carries a whole lateen, or only by the work a
  belay hands on, which only a whole lateen's change makes.

### The test sets run, with counts, and the base comparison

**The tiered hash is 2f3285c**, this pass's commit itself. The commit after it, which writes these
results, touches this report alone.

All from the tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`,
each junit kept in the session's scratch. **The base, b3c68af4**, ran here the same way on its own
worktree, and 2f3285c on its own. Compared test by test by the test's id, with the xdist group's
`@...` stripped.

| Run | b3c68af4 (the base) | 2f3285c | Against the base |
|---|---|---|---|
| **Fast tier whole**, `--junitxml` | 8,793: 8,784 passed, 8 skipped, 1 xfailed, 0 failed (1 h 22 min, the lens and the harness running beside it) | 8,815: 8,806 passed, 8 skipped, 1 xfailed, 0 failed (58 min 39 s) | **Every one of the base's 8,793 the same outcome**, none gone; **22 new, all passed**, every one in `tests/test_lateen_whole.py` |
| **Slow tier whole**, `--slow -m "slow and not pace"` (the runner, the scripts and the words touched, so the tier whole) | 569: 558 passed, 11 xfailed, 0 failed (1 h 6 min) | 569: 558 passed, 11 xfailed, 0 failed (1 h 8 min) | **Every one of the 569 the same outcome**, none gone, none new |

**The guard set of §10.2**, tallied from the fast tier's junit, every case the same outcome as at
the base: the byte test and the golden classing table 96 passed; `tests/test_schooner_mast.py` 74;
`tests/test_probes_90.py` 89; `tests/test_check_viewer_guns.py` 21; the lugger's set 58; the
settee's 75; the going-about set 261; `test_grammar_book` and truth 7-606 74; all passed.
`tests/test_lateen_whole.py`: 183 at the base, 205 now, all passed.

**The lens of the touched files**, `-n 2`, run on the working tree beside the commit: 2,305 passed,
1 skipped, 1 xfailed, 0 failed (18 min); the fast tier above holds each of its files on the exact
hash. It ran over `test_lateen_whole`, `test_settee`, `test_bilander`, `test_lug`,
`test_hull_lugger`, `test_standing`, `test_orders`, `test_held_work`, `test_evolutions`,
`test_catalogue`, `test_probes_90`, `test_grammar_book`, `test_practice_orders`, `test_mends_75`,
`test_lateen`, `test_agents`, `test_practice`, `test_knowledge`, `test_agent_api`, `test_readings`,
`test_checkpoint`, `test_hands`, `test_captains`, `test_crews`, `test_helm_kind`, `test_lying_to`,
`test_tackle_orders`, `test_found_on_the_way_85`, `test_mends_109`, `test_held_hulls`, `test_driver`
and `test_replay`.

**The coordinating session's tiers on 5e42ed2f**, quoted only as a cross-check. 5e42ed2f is
b3c68af4's first parent, and differs from it only in `docs/dev/M7-WorkPackages.md` and
`docs/dev/ShipsNudge.md`. Its fast tier: 8,793 (8,779 passed, 13 skipped, 1 xfailed, 0 failed), the
same count of cases as the base here. Its slow tier: 534 passed, 14 skipped, 11 xfailed, 10 failed,
the ten known to fail on that machine. Its pace tier: 11 passed, 4 under truth 51's floor. The
cloud's base above is the comparison.

**On 2f3285c's tree:** `python tools/gen_ships.py <scratch>`, 18 of 18 byte for byte with
`data/ships/`; **`ruff check`** and **`ruff format --check`**, clean.

### Unsure, and for the lead

1. **"belay that" just after a manoeuvre is belayed** now finds what was given after it, before
   the work handed on, because the work keeps the manoeuvre's place. With nothing given after,
   it finds the work handed on, as before.
2. **The belay of the work handed on** names every yard it still shifts, so its line says them
   twice. On the xebec, 120 s after the tack is belayed with the mizen shifted: "Belayed shifting
   the mainsail and the foresail; the mainsail and the foresail in their gear, their yards not yet
   shifted round their masts." (old, "Belayed shifting the mainsail; ..."). It is true, and the
   work's one name, but long.

**Next:** `…/pkg-90-a1c` merged into `…/pkg-90-engine`, as before.

## A1d on A1c's hash (nudges 50 and 51): `…/pkg-90` merged, the lines resolved by hand (2026-11-22)

**The branch:** `…/pkg-90-a1d`, cut from A1d's hash **e2d6b926** (A1d's code, 8dce6372, and its
report, on A1c as first built, be2c90fd), with no A5-A6 and no A4. Allowed by the owner, who has
since given a standing allowance to push my own branches as needed.

**The merges:**
- **4fcd224**, parents e2d6b92 and **ee66c4a** (`…/pkg-90` then: A1c's hash with the five, A3's
  lists, the three A1a-A1b passes and the trunk to 7a1bd65e). Git finds one merge base, be2c90fd.
  It brings 96 commits. The code and data take 35 files, 1,477 lines in and 204 out, and the tests
  take 8, 2,755 in and 67 out. Five files conflicted; every other merged clean,
  `freesail/evolutions/runner.py` among them.
- **cde50e7**, parents 4fcd224 and **a13fb0f** (`…/pkg-90` now: ee66c4a with the trunk at
  25ccf840 merged in). It touches `docs/dev/M7-WorkPackages.md` and `docs/dev/ShipsNudge.md`
  alone, and merged clean.

**Which lines were resolved by hand** (4fcd224; both rules):
1. **`freesail/evolutions/scripts.py`, the tack's haul** (`TackScript`, at "let go and haul"):
   - Taken from the package: `draw = " Draw jib; trim aft the head sheets." if self._jibs() else
     ""`, `if self.heads and not draw:`, its comment `# the fore lateen alone drawn on the new
     board (package 90, nudge 48)` and `draw = f" Draw the {self._boom_names(self.heads)}; trim
     aft its sheet."`.
   - Dropped from A1d: its `draw = " Draw jib; trim aft the head sheets." if self.heads else ""`.
   - Kept from A1d, after them: `if left:`, `on = lateens_drawn_words(self.ship, left)` and `draw
     = f"{draw[:-1]}; {on}." if draw else f" {on[0].upper()}{on[1:]}."`.
   - Taken from the package, after those: its five comment lines from `# her head yards hauled in
     words only where she works her braces; ...`, then `hauled = braces_worked(self.ship)` and
     `if self.head and hauled:`.
   - Dropped from A1d: its `if self.head:`.

   So the fore lateen's own line comes first and A1d's lateens drawn over are joined to it, as the
   engine's merge at 0d639a6 has them, line for line.
2. **`freesail/evolutions/scripts.py`, the wear's "Wind aft."** (`WearScript`):
   - Taken from the package: its comment's line `# A2: "hauled out and braced up" before it,
     whatever she had); and where she` and the six after it (A2's second pass, `braces_worked` and
     the yards' class word), then `worked = braces_worked(self.ship)`, `swung =
     told_of(self.ship, self.head)`, `yards = f"{class_word(self.ship, swung)}yards"`, `squared =
     f"Squared the {yards}; shifted" if swung and worked else "Shifted"` and `braced = "; hauled
     out and braced up" if worked else ""`.
   - Dropped from A1d: `# A2: "hauled out and braced up" before it, whatever she had)`, `squared =
     "Squared the head yards; shifted" if self.head else "Shifted"`, and the three lines of
     `braced = (` ... `has_braced_yards(self.head, self.after)` ... `)`. `has_braced_yards` is gone
     since A2's second pass.
   - Kept from A1d: `over = self._lateens_over(new_lee, wind)  # package 90, A1d` and its note,
     `self.note(f"Wind aft. {squared} over the sheets{over}{braced}." + dipped)`.
   - Dropped from the package: its note without `{over}`.

   The engine's merge has the same lines.
3. **`tests/test_known_truths.py`**, one hunk at the file's end: A1d's section (truths 7-670 to
   7-672, 145 lines) against the package's (package 121's truths 7-710 to 7-716, 302 lines). Both
   kept whole, A1d's first, with two blank lines between. The file is byte for byte the
   engine's.
4. **`tests/test_lateen_whole.py`**, two hunks:
   - The import block: A1d's `from freesail.physics import sails as P` and the package's `from
     freesail.physics.sails import against_the_mast, compute_sail_forces`, both.
   - A1d's section ("Taken aback, and the bad hand, in a breeze (A1d)", 166 lines) against the
     package's three ("The second pass", "The third pass", "The five that ride A1c's hash", 1,171
     lines). Both kept whole, A1d's first, with two blank lines and the rule line between.

   The file is byte for byte the engine's (95a58e9's).
5. **`docs/dev/TuningNotes.md`**, one hunk: A1d's section (64 lines) against the package's three
   (the second pass, the third pass, the five; 114 lines). Both kept whole, A1d's first, with a
   blank line between. The lead's nudge-43 paragraph merged clean, once, in A1b's section. That
   makes 171 sections: the engine's file less its A5-A6 and A4 sections.
6. **This report**, three hunks. Git set A1d's section against the second pass's, the two sharing
   lines ("### The test sets run, with counts, and the base comparison", the guard set's
   sentence), so its hunks cut across both. The file is built from both sides whole: the common
   head (A2, A1a-A1b and A1c, 469 lines), then A1d's section as at e2d6b926, a blank, then the
   package's three sections as at ee66c4a. Every line of each side is kept in its order, and
   every line git merged clean is in it (both checked).

**Checked on 4fcd224, before the five:**
- No conflict marker anywhere. `ruff check` and `ruff format --check` are clean, 428 files.
- `python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte.
- The tree differs from the engine's (95a58e9) only in A5-A6's and A4's files: the pole's two
  files and its lines in the vocabulary and the runner, the towed boat's two files, `trim.py`,
  `verbs.py`, `integrate.py`, `sails.py`, `graph.py`, `boats.py`, `dealings.py`, `ports.py`,
  `scripts.py`'s A5-A6 and A4 lines, `test_agents.py`, and `test_boat_towed.py`,
  `test_pole_mast.py` and `test_yard_level.py`.
- The merge's own lens was cut at 48% by the machine's restart, with no failure to then. The
  lens below is run on the five's tree.

## A1d's hash (nudge 51): the five that ride it, the manoeuvre behind the work handed on, who has the work, her head, missed stays and the captain's road (2026-11-22)

**On `…/pkg-90-a1d` at cde50e7** (above). Every changed line is this pass's own, in the files
below. "Old" in the words below is cde50e7 (A1d on A1c's hash, before the five). **The base** of
the tiers' comparison is `…/pkg-90` at **a13fb0f**, its two tiers run here on its own worktree.

**Commits:** this pass is one commit, which carries this section with its code and the merge's
section above. **The fast and the slow tier run on that exact commit**, whose hash is the one
sent. Their results follow in a commit after it that touches this report alone.

**Files** (my row's; none widened):
- `freesail/evolutions/scripts.py`:
  - `ChangeLateenScript.holds`: the work handed on holds the ship;
  - `Script.lateen_way` and its three overrides (the tack, the wear, the box-haul), passed at the
    hand-on as `way`, read by `ChangeLateenScript._handed_awa` as each yard is set;
  - `TackScript.words`: her head where the line says she lies otherwise;
  - the tack's end: missed stays read there on a hull with a whole lateen, and
    `TackScript._miss_stays` saying her lateens where they lie.
- `freesail/evolutions/runner.py`: `start`, the waiting line said where work handed on keeps a
  whole-ship order waiting; `HANDED_ON` imported again.
- `freesail/orders/crew.py`: `all_hands_work` reads the work's own request.
- `tests/test_lateen_whole.py`: "The five that ride A1d's hash", 14 cases; no pin of before
  moved.
- `docs/dev/TuningNotes.md`: "Package 90, the five that ride A1d's hash".

**Form:** no class and no field is added: a method on `Script` with three overrides, a key in the
work handed on's params (read only where present, so that a save from before keeps the deck's
reading), and a parameter. So truth 7-606 and the checkpoint's list are not touched, and a save from
before loads. No ship file and no committed book moves (`python tools/gen_ships.py <scratch>`: 18 of
18 byte for byte). LF; `ruff check` and `ruff format --check` clean; no Python line over 100.
Nothing under `docs/agents/consent/`.

### The five, each with its proof

Each proof is in `tests/test_lateen_whole.py`, "The five that ride A1d's hash". Each fails when its
mend is undone: the session's scratch `n51/mutate51.py`, fourteen mutations, each failing its pins.

1. **No manoeuvre begins while a lateen of hers is in its gear in work handed on.** The work a
   belay hands on holds the ship, as the manoeuvre it stands for held her
   (`ChangeLateenScript.holds`). A manoeuvre ordered then waits behind it, and the runner says so
   at the order ("'Fill away' will follow 'shift the foresail', which the hands are still at.").
   A whole-ship order's line is the runner's started line, and this one would go unsaid
   (`Runner.start`, the lines for the lead below). It begins when the yard is set.

   The ground came from a second cause, found by the pin: the work handed on drew each yard's
   sheet for the wind on deck as it was set. The manoeuvre draws it close-hauled on the way it
   reckons with (`full_and_by_apparent`: the tack's way at "helm's a-lee", the wear's and the
   box-haul's before the helm, the fill away's her way as she has it). The manoeuvre now hands
   on that way (`Script.lateen_way`), and the work draws each yard as the manoeuvre would.

   Measured, seed 7, from hove to, the fore lateen on her weather side, `fill away`, `belay that`
   a second into the change, `fill away` again (`n51/r1e.py`), old and new:

   | | Plain: "Filled away", to windward in 30 min | Given again, old | Given again, new |
   |---|---|---|---|
   | The polacre | 187 s, 650.9 m | 190 s, 1,194.5 m (+543.6) | 190 s, 624.8 m (−26.1) |
   | The xebec | 185 s, 1,333.7 m | 187 s, 1,388.7 m (+55.0) | 186 s, 1,333.2 m (−0.5) |

   (The table's times are the yard's, drawing on the new side. "Filled away" itself is said at
   254 s plain and 265 s given again on the polacre, and at 196 and 198 s on the xebec; old, 49
   and 14 s.)

   Each yard handed on is now set with its sheet as the plain manoeuvre sets it, to the fourth
   place, in all six of nudge 48's cases. Old, the xebec's tack belayed set her three lateens'
   sheets at 0.0, 0.0 and 0.11 against 0.81, 0.80 and 0.83, and the fill away's at 0.997 against
   0.58. The ground, belayed as the change begins against plain, in half an hour: the xebec's tack
   −1,538.9 m old, −0.8 m new; the tartane's −108.2 and −0.8; the polacre's −88.8 and 0.0; her
   box-haul −95.1 and −35.9; the xebec's wear −832.3 and −1.4. The time until her lateens draw on
   the new side is nudge 48's in every case, to the second, but the xebec's wear belayed, 260 s
   against 259 (plain 258).

   Proofs: `test_a_fill_away_belayed_and_given_again_waits_behind_the_work_handed_on_and_gains_nothing`
   (the polacre and the xebec: "Filled away" no sooner, no more ground in half an hour, the
   waiting line said, the second begun after the yard is set), and
   `test_each_yard_handed_on_is_set_with_its_sheet_as_the_manoeuvre_sets_it` (the six).
2. **Who has the work, at `pipe down`.** `all_hands_work` (`orders/crew.py`) read the work's file
   (`change_lateen.yaml`'s `hands: all`) beside its own state. It now reads the work's own request
   wherever it has one, and the file only for work that has none (no company, a save from before
   it). With a crew a request is always made from the file's line (an all-hands line stays all
   hands whatever selector is given: `Runner._crew_line`), so no other work's answer moves. The
   work handed on carries the manoeuvre's request.
   - A fill away by twelve of the starboard watch, belayed: old "All hands are still at work
     (shifting the foresail); pipe down when it is done.", no hand called; new "Nobody is turned
     up; the starboard watch has the deck.", the line any ship gives while her watch has work in
     hand. The yard is shifted by them in its time.
   - A tack by all hands, belayed: refused as before, truly.

   Proof: `test_pipe_down_after_the_watchs_work_is_belayed_says_who_has_it`.
3. **Her head where she has not paid off to the course** (`TackScript.words`). Wherever the line
   says she lies otherwise than it claims (`not_paid_off`, said only on a hull with a whole
   lateen), the heading in it is her head and not the course. No probe end in play reaches it:
   the sweep of the three probes over eight courses each (`n51/r3.py`, 48 ends) has none, and the
   helm alone pays her off when her head sails are taken from her. So it is pinned at the tack's
   own door: a tack for E by N ended on its last trim lying 44° off the wind with a knot of
   sternway. Old "heading E by N (79°), but she has not paid off to it: she lies 44° off the
   wind ..."; new her head, NE (44°).

   Proof: `test_where_she_has_not_paid_off_to_the_course_the_line_gives_her_head`.
4. **Missed stays, not "Tacked".** On a hull with a whole lateen, a tack that ends with the wind
   on her old side by more than two points has not come round. It has missed stays, read as the
   hung tack's miss reads it ("she fell off on the old tack"), and is told so in the game's own
   words. The urgent line says her lateens where they lie as she misses. It is read where the
   tack ends, so that a tack fallen back that comes round before its end is a tack, as it was.
   The polacre probe, her foresail taken in, tacked, her mizen shifted in stays:
   - old "Tacked; braced up on the starboard tack, heading SW by S (217°), the mizen on the mast,
     but she has not paid off: she lies 143° off the wind with no way on her.";
   - new "Missed stays: she fell off on the old tack, the mizen on the mast. Up helm; square the
     yards; flatten in the head sheets; ease off the mizen sheet.", then "Squared the yards; she
     fell off on the starboard tack, to try again or to wear.".

   Over the polacre's 25 tacks of `n51/r4.py` (five winds, five sail plans), that end alone moves.
   Read at the moment she fell back instead, eight tacks at 20 and 24 knots that come round by
   their end were called missed (the mutation "read as she falls back").

   Proofs: `test_a_tack_that_falls_back_on_her_old_tack_has_missed_stays` and
   `test_a_tack_fallen_back_that_comes_round_before_its_end_is_a_tack` (the polacre at 20 knots:
   her head through, back on her old side 84° with two knots of sternway, round on the new tack by
   the end, "Tacked; braced up on the larboard tack, heading ENE (68°).", old and new).
5. **The captain's wiring, through his own road.** His work (`_work`) calls the lateens' work and
   reads the bow's line. Two tests drive `_work` itself, a sailing state set and his orders
   recorded:
   - the practice set as the wind falls under his book's 12 knots, and each yard shifted after a
     board of 30 minutes on the bad hand;
   - each lateen the bow's line named shifted.

   With either call taken out of `_work`, its test fails.

   Proofs: `test_the_rules_captains_own_work_sets_the_practice_and_shifts_the_yards_on_the_bad_hand`
   and `test_the_rules_captains_own_work_shifts_the_lateens_the_bow_left_on_their_masts`.

### Ruled, nothing to build

- Unsure 1 (`belay that` twice finds the newest order first) and unsure 2 (the long belay line of
  the work handed on) of A1c's hash: allowed as built.
- Listed, not asked: the places' "the tiller is" credited to Falconer's QUARTER-DECK, to be worded
  when that file is next touched (not in my row); "full and by" at 66° with sternway by the angle's
  rule, the trunk's.

### Measured: today's ships

- **A2's harness** (270 runs) on this tree: byte for byte as at a13fb0f (the base) and as at
  cde50e7 (old).
- **The wind-shift runs** (`n46/windshift.py`, 108): byte for byte as at a13fb0f and at cde50e7.
- Every changed road is read only on a hull that carries a whole lateen, or only by the work a
  belay hands on, which only a whole lateen's change makes, but one: `all_hands_work`, which reads
  for every other work the same flag as before (item 2).

### The test sets run, with counts, and the base comparison

**The tiered hash is 71febde**, this pass's commit itself. The commit after it, which writes these
results, touches this report alone.

All from the tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`,
each junit kept in the session's scratch. **The base, a13fb0f**, ran here the same way on its own
worktree, and 71febde on its own, after it. Compared test by test by the test's id, with the xdist
group's `@...` stripped.

| Run | a13fb0f (the base) | 71febde | Against the base |
|---|---|---|---|
| **Fast tier whole**, `--junitxml` | 8,815: 8,806 passed, 8 skipped, 1 xfailed, 0 failed (1 h 37 min, the lens and the harness running beside it) | 8,840: 8,830 passed, 8 skipped, 1 xfailed, **1 failed** (57 min) | **Every one of the base's 8,815 the same outcome but one**, none gone; **25 new, all passed**: 22 in `tests/test_lateen_whole.py` (A1d's own 8 and the five's 14) and A1d's truths 7-670 to 7-672 in `tests/test_known_truths.py`. **The one**: `tests/test_harbour.py::test_in_the_browser_the_stations_are_one_table_and_a_planned_door_is_offered`, passed at the base, failed here: a race in the harbour's start, the base's code, below |
| **Slow tier whole**, `--slow -m "slow and not pace"` (a rule of force and the runner touched, so the tier whole) | 569: 558 passed, 11 xfailed, 0 failed (1 h 6 min) | 569: 558 passed, 11 xfailed, 0 failed (1 h 6 min) | **Every one of the 569 the same outcome**, none gone, none new |

**The one failure, read to its cause; not this hash's.** The stations table's first row for the
officer read `''` where the scenario gives the station to a model (`'a model'`). In
`freesail/ui/harbour.py` the game's start sets `self.started = True` under the harbour's lock, and
then reads and parses the scenario file for its plan (`self.plan(scenario)`) while it builds
`self.game`. `game_state` reads both under the driver's lock, not the harbour's. So a page's poll
that falls between them sees a game started with no plan, and the table is drawn without it;
under the tier's load the test read that first drawing. None of the files the test runs is
touched: `freesail/ui/`, `client/` and `tests/test_harbour.py` are a13fb0f's byte for byte.
- In the session's scratch, the window widened (a sleep of 1.5 s at `plan`'s head): the test
  fails twice in two, with the tier's very assertion. With the plan read before the lock and
  `self.started` set after `self.game`, the sleep still in place: passes twice in two. Restored.
- The test alone on 71febde: three passes in three; on a13fb0f: three in three.
  `tests/test_harbour.py` whole on 71febde: 42 passed (2 min 31 s).
- In the twelve fast tiers' junits kept in this session's scratch, this is its one failure.

Not mended: `freesail/ui/harbour.py` is in no row of mine. It is for the lead, below.

**The guard set of §10.2**, tallied from the two fast tiers' junits, every case the same outcome
at both: the byte test and the golden classing table 96 passed; `tests/test_schooner_mast.py` 74;
`tests/test_probes_90.py` 89; `tests/test_check_viewer_guns.py` 21; the lugger's set 58; the
settee's 75; the going-about set 261; `test_grammar_book` and truth 7-606 74; all passed.
`tests/test_lateen_whole.py`: 205 at the base, 227 now (A1d's own 8 and the five's 14), all
passed.

**The lens of the touched files**, `-n 2`, on the working tree as committed (only this report and
the notes changed after it began): 3,603 passed, 1 skipped, 1 xfailed, 0 failed (1 h 5 min); the
fast tier above holds each of its files on the exact hash. Its 52 files (the session's scratch,
`n51/lens_files.txt`): `test_agent_api`, `test_agents`, `test_bellerophon`, `test_bilander`,
`test_captain`, `test_captain_rules`, `test_captain_trials`, `test_captains`, `test_catalogue`,
`test_checkpoint`, `test_company_moved`, `test_crew_orders`, `test_crews`, `test_damage_control`,
`test_driver`, `test_evolutions`, `test_found_on_the_way_85`, `test_gale`, `test_grammar_book`,
`test_hands`, `test_held_hulls`, `test_held_work`, `test_helm_kind`, `test_hull_lugger`,
`test_indefatigable`, `test_knowledge`, `test_known_truths`, `test_lateen`, `test_lateen_whole`,
`test_lug`, `test_lying_to`, `test_mends_109`, `test_mends_75`, `test_neufchatel`, `test_officer`,
`test_orders`, `test_practice`, `test_practice_orders`, `test_probes_90`, `test_readings`,
`test_replay`, `test_rig_geometry`, `test_rig_words`, `test_sails`, `test_schooner_mast`,
`test_settee`, `test_ships`, `test_standing`, `test_staying`, `test_strain`, `test_studding` and
`test_tackle_orders`.

**On 71febde's tree:** `python tools/gen_ships.py <scratch>`, 18 of 18 byte for byte with
`data/ships/`; **`ruff check`** and **`ruff format --check`**, clean.

### For the lead

1. **A whole-ship order made to wait is said by no line, on any ship.** `_ship_evolution`
   (`orders/verbs.py`) returns the runner's "'Tack ship' will follow '...', which the hands are
   still at." as `evolution.started`, and the world drops that kind's text, since the runner writes
   its own started line. So a manoeuvre ordered behind work that holds the ship (another
   manoeuvre, sending down the topgallant masts, furling all, the anchor's work) waits unsaid.
   `orders/fight.py` and `orders/damage.py` name theirs `evolution.queued`. Mended at its cause it
   would move today's ships' lines, so it is not built: a stop. The work handed on's wait is said
   by the runner itself (item 1), as A1d's take-in wait is.
2. **A tack missed on a hull with no whole lateen** is read as before: package 75's B3.4b names
   the tack she lies on ("Tacked; braced up on the starboard tack ..." of a ship fallen back), and
   no other ship's end moves.
3. **A race in the harbour's start** (`freesail/ui/harbour.py`, `start` and `game_state`; in no
   row of mine). `self.started` is set before `self.game` is built, and the scenario's plan is
   read between the two, while `game_state` reads both under the driver's lock and not the
   harbour's. A page's poll that falls between them draws the stations table with no plan. It
   failed `test_harbour`'s stations test once, in the fast tier on 71febde (above, with its proof).
   The mend, tried in scratch only: read the plan before the lock, and set `self.started` after
   `self.game`. As the lead's nudge 32 asked, said: a harbour test of the base failing once on a
   tree with my files.

**Next:** `…/pkg-90-a1d` merged into `…/pkg-90-engine`, as before; then A5 and A6 as their own
hash, on the lead's word.

## A5 and A6 as their own hash (nudge 52): `…/pkg-90` merged at 32c9448, the lines resolved by hand (2026-11-23)

**The merge:** **b40ffa3** on `…/pkg-90-a56`, parents **4ebd88a** (A5 and A6 as ruled, nudge 39,
on A1a-A1b as first built, no A4) and **32c9448** (`…/pkg-90`'s tip: A1d's hash and its tiers, on
A1c, the three A1a-A1b passes, A3's lists, A2 and the trunk), as the lead's nudge 52 asks. It
brings 104 commits; one merge base, e2d6b92. Over 4ebd88a the code, data and tests take 47 files,
4,650 lines in and 299 out, all the trunk's.

**What the merge adds over `…/pkg-90`** (non-docs, against 32c9448): A5 and A6's own lines and no
other, twelve files, 922 lines in and 50 out. Each file's added and removed lines are those of A5
and A6's own commits (e2d6b92 to 4ebd88a), line for line: `data/evolutions/furl_pole.yaml`,
`data/evolutions/take_in_pole.yaml`, `data/vocabulary.yaml`, `freesail/evolutions/runner.py`,
`freesail/evolutions/scripts.py`, `freesail/evolutions/trim.py`, `freesail/orders/verbs.py`,
`freesail/physics/sails.py`, `freesail/ship/graph.py`, `tests/test_agents.py`,
`tests/test_pole_mast.py` and `tests/test_yard_level.py`. The code merged clean, `runner.py`,
`scripts.py` and `vocabulary.yaml` among it. And the merged tree is the engine branch's
(`…/pkg-90-engine` at 64efd89, the same trunk with A5 and A6 and A4) less A4's own commit, 99d164c,
line for line in each of its eight files: no line of A4 here, and no other.

**Which lines were resolved by hand** (two files conflicted, both docs):
1. **This report.** Git matched the two sides' like sub-headings ("### The test sets run, with
   counts, and the base comparison", the guard set's lines) across different sections, and split
   them into three hunks, each side's sections interleaved. Resolved by section, against the
   merge base e2d6b92:
   - The four sections both sides have (A2, A1a and A1b, A1c and A1d, as first built): the same
     on each side, kept.
   - This branch's three, whole, in their order after A1d's: "Step A4: the boat in tow, stopped
     by the stop rule" (57 lines), "Steps A5 and A6" (213) and "Steps A5 and A6 as ruled (nudge
     39)" (197).
   - `…/pkg-90`'s five, whole, in their order after them: the second pass (223 lines), the third
     pass (188), A1c's hash (202), A1d on A1c's hash (82) and A1d's hash (228).
   - **One line added by hand:** a blank line between the last line of "Steps A5 and A6 as
     ruled" and the second pass's heading, which stood next to no section of this branch's.

   12 sections before this one. Against 4ebd88a the file loses no line; against 32c9448 none.
2. **`docs/dev/TuningNotes.md`**, one hunk. Git set this branch's A5 and A6 section, less its last
   two lines, against `…/pkg-90`'s four newest sections, matching the section's closing "Built by
   the engine track's builder; ..." with the same line closing A1d's five. Resolved by section:
   - "Package 90, A5 and A6: a yard's level from its order on its mast, and the pole mast's quick
     handing" (53 lines), whole, after A1d's section, where it stood.
   - Then `…/pkg-90`'s four, whole, in their order: the second pass (35 lines), the third pass
     (46), the five that ride A1c's hash (34) and the five that ride A1d's (30).
   - **One line added by hand:** a blank line before the second pass's heading.
   - Every other section as git merged it, clean: the trunk's edits to four sections of before
     (A0, A3, A2 and A1b, four lines out and their lines in), and its packages 120, 121 and
     121's follow-up, in their places.

   173 sections. Against 4ebd88a the file loses only the trunk's own four lines; against
   32c9448 none. Set beside git's own resolution of the hunk (ours, then theirs), the file
   differs only in A5 and A6's two closing lines kept with their section, and the blank.

**Checked on the merged tree:** no conflict marker is left anywhere; `ruff check` and `ruff
format --check` are clean, 430 files; no carriage return in the merge's diff; `python
tools/gen_ships.py <scratch>`, 18 of 18 byte for byte.

**The tiers are held until A1d's verdict**, as the lead asks. If A1d passes as it stands, the fast
and the slow tier whole run on b40ffa3, the merge's exact hash; the commits after it touch this
report alone. If it comes back with a list, its mend comes onto `…/pkg-90` first, it is merged in
here, and the mended hash is tiered.

### The smack, old beside new, against the trunk as it will stand

Measured as at nudge 39, each order from one settled world (`a5/play.py` in the session's
scratch: seed 7, 15 kn from 0°, her head 292.5° at 5 kn, plain sail and then the topsail set,
trimmed every two minutes after five, 1,320 s; in Carrick Road, 12 kn from 225°). **Old is the
trunk as it will stand**, `…/pkg-90` at 32c9448; **new is b40ffa3**. Times from the order.

| Order, her topsail set over plain sail | The trunk (32c9448) | A5 and A6 (b40ffa3) |
|---|---|---|
| `heave to` | "Hauled up the courses."; "Hauled flat aft the mainsail sheet; the foresail sheet to windward; helm a-lee."; "Hands to the sheets; heave to."; "Hove to on the starboard tack, under her fore-and-aft canvas, foresail sheet to windward, helm a-lee." at +214 s; at +600 s 47.3° off at 2.61 kn, the topsail hanging in the gear | no course hauled up; "...; braced the topsail aback; helm a-lee."; "Hands to the braces; heave to."; "Hove to on the starboard tack, topsail to the mast, helm a-lee." at +202 s; at +600 s 50.5° off at 2.87 kn, the topsail set and to the mast. In 30 kn the same two lines, at +386 s |
| `lie a-try` | refused: "Could not bring her to: She has no topsail to lie a-try under." (in 30 kn at +386 s) | "All hands! Shorten sail and bring her to under the topsail."; the jib taken in; "Lying a-try under the topsail and the foresail, helm a-lee." at +348 s; at +600 s 43.3° off at 1.06 kn. In 30 kn: lying a-try at +808 s, 49.3° off at 3.64 kn by +1,800 s |
| `back and fill` | "Hauled up the topsail."; "Backed the square sail; her way checked." and "Filled the square sail; she forereaches." at +50, +223, +401 and +574 s; at +600 s her head 297.3° at 4.14 kn | the topsail kept: "Backed the topsail; her way checked." and "Filled the topsail; she forereaches." at +50, +224, +400 and +573 s; at +600 s her head 229.0° at 3.27 kn |
| `take in the topsail`, `clew up the topsail` | "Hands to the topsail clewlines and buntlines."; "Clewed up the topsail." at +138 s; "Took in the topsail; hanging in the gear." at +204 s: 154 s from the start line | "Let go the topsail halyards; hands to the clewlines and buntlines."; "Lowered the topsail down onto the yard below and clewed it up there." and "Took in the topsail; lowered on the yard below, hanging in the gear." at +138 s: 88 s. **JUDGEMENT**, as ruled |
| `lower the topsail` | refused: "A course is hauled up, not lowered; say 'haul up the topsail' or 'take in the topsail'." | obeyed, as take in |
| `haul up the topsail` | obeyed, as take in | refused: "A topsail or light sail on a pole mast is lowered, not hauled up; say 'lower the topsail' or 'take in the topsail'." |
| `furl the topsail` | "Lay aloft and furl the topsail."; "Clewed up the topsail." at +150 s; "Furled the topsail." at +400 s: 350 s | "Lay out on the yard below and furl the topsail."; "Lowered the topsail down onto the yard below and clewed it up there." at +150 s; "Furled the topsail on the yard below." at +350 s: 300 s. **JUDGEMENT**, as ruled |
| `take in all sail` | the topsail as take in; the jib, last, hauled down at +412 s | the topsail as take in now; the jib at +350 s |
| `strike the topmasts` (and `send down the topgallant masts`, `fid the topmast`) | "She has no topmasts to strike; her masts are the main mast." | "... her masts are the main mast (a pole, the mast and topmast in one stick)." |
| **Every refusal that lists her masts** (`mast_inventory`; written out at the lead's nudge 56, ruled allowed): 62 phrases of the vocabulary, each given to her at sea. The twenty catharpin orders (`swifter in`, `ease`, `cast off` and `catharpin in`, eight of the fore mast and twelve of the mizzen); crossing the topgallant and royal yards (7) and sending them down (6); sending down or striking the topgallant masts (9) and swaying them up or fidding them (9); fidding or swaying up the topmasts (6) and striking or housing them (5) | "She has no fore mast; her masts are the main mast.", "She has no topgallant and royal yards to cross; her masts are the main mast." and their kin | every one the same but the note: "... her masts are the main mast (a pole, the mast and topmast in one stick)." |
| `heave to` in 30 kn, held 1,800 s (nudge 56, ruled allowed) | "Could not heave to: she would not lie to on the starboard tack; the helm amidships." at +986 s; 59.4° off at 7.48 kn at +1,200 s | "Could not heave to: she would not lie to on the starboard tack, the wind on the starboard bow; the topsail left aback and the helm amidships." at +986 s; "Jib taken aback." at +1,178 s; she pays off before the wind with it aback, 149.7° off at 6.02 kn at +1,200 s |
| `heave to`, then `tack ship` at +600 s with the topsail to the mast (nudge 56, ruled allowed) | tacked at +116 s of the order (+120 s after 300 s hove to) | "Missed stays: she hung in stays and would not come round. ..." at +541 s of the order (the same after 300 s and 900 s hove to). The cutter hove to with her topsail to the mast refuses that tack on both sides: "She has not way enough on her to stay: 2.0 kn through the water." |
| `back and fill`, held 1,800 s (nudge 56, ruled allowed) | "Backed and filled; lying to with the square sail to the mast." at +836 s; "She has filled and gathers way, the wind on the starboard bow: hove to no longer." at +948 s | "Backed and filled; lying to with the topsail to the mast." at +833 s; "She has fallen off, the wind on the starboard quarter, abaft the beam, and the helm and the sheets will not bring her to: hove to no longer." at +1,125 s |
| `get under way` (Carrick Road, her topsail furled by `come to an anchor`) | | **the trunk's, line for line and tick for tick**: her topsail furled through the cast; at +1,500 s her head 125.3° at 4.19 kn |
| `tack ship`, `wear ship`, `box haul`, `scud`, `shorten sail`, `set the topsail`, `trim sails`, `square the yards`, `brace sharp up on the larboard tack`, `come to an anchor` | | the trunk's, line for line and tick for tick |

**Set beside nudge 39's table** (A1d, 8dce637, beside A5 and A6 as ruled, e83f9e7; its two runs
kept in the scratch), A5 and A6's change to each order is the same, line for line and figure for
figure, **but one line, in both `heave to` runs: its start.** Then, at A1d and as ruled alike,
"Hands to the head braces; heave to.". Since then the trunk's words of a rig with no yards (A2's
re-mend) say "Hands to the sheets; heave to." of her read with no braced yard to back, and with
A5 and A6, her topsail read as a topsail and braced aback in the line before, "Hands to the
braces; heave to.": the trunk's cutter's line in the same harness, word for word. The rest moves
with the trunk alike on both sides (the box-haul's, the wear's and the get-under-way's words).

With her topsail never set, a player meets two changes: `lie a-try`'s refusal in other words, and
the topmasts' orders naming the pole.

**The three harness runs**, and the harness whole (A2's, `a2/harness.py` in the session's scratch:
each start settled once and each run from a copy of it, every event and a trace every 10 s), on
b40ffa3 beside the trunk's (its run on 71febde's tree for nudge 51, whose code is 32c9448's, file
for file): **270 runs, 269 the same in every tick, kind, trace and line.**

| Run | Seed and start | b40ffa3 against the trunk |
|---|---|---|
| `lie_a_try` | seed 7; at sea, 15 kn from 0°, her head 292.5° at 5 kn, plain sail braced sharp up on the starboard tack and trimmed every two minutes after five, 2,400 s; then `lie a-try`, 600 s | **a word**: the refusal alone, "Order not carried out ('lie a-try'): She has no topsail to lie a-try under." -> "Order not carried out ('lie a-try'): The topsail is not set; set it to lie a-try under it."; her trace the same, 60 rows |
| `anchor` | seed 7; Carrick Road, 10:00 on 10 June 1805, 12 kn from 225°, her head 335° at 3 kn, plain sail, 240 s; then `come to an anchor`, 2,400 s, and `get under way`, 1,500 s | **the same**, line for line and tick for tick: 34 events, 390 trace rows |
| `shoal_anchor` | seed 7; off Falmouth in three fathoms and a half, the same hour, 8 kn from 225°, her head 335° at 2 kn, plain sail and `set the lug`, 60 s; then `come to an anchor`, 2,400 s, and `get under way`, 1,500 s | **the same**, line for line and tick for tick: 33 events, 390 trace rows; "Under way on the starboard tack, under the mainsail and the jib; the best bower catted and fished; full and by." at +3,434 s |

The smack's twelve other runs, the cutter's fifteen and every other file's: the same in every
tick, kind, trace and line. The runs' files are kept in the scratch (`n52/`).

**For the coordinating session:** A5 and A6's hash is **b40ffa3** on `…/pkg-90-a56`, pushed, its
tiers held. The engine track's merge of A1d's hash (64efd89) is tiered meanwhile on its own
branch, as before.

## A5 and A6's hash tiered (nudges 53 and 54): `…/pkg-90` merged at efc5d779 and at 40561a76, the tiers on 3d4a468 (2026-11-23)

**The first merge (nudge 53):** **50bb169** on `…/pkg-90-a56`, parents **695331e** (A5 and A6's
hash, b40ffa3, and its section above) and **efc5d779** (`…/pkg-90`'s tip: 32c9448 with the trunk at
e3026cdb merged in, A1d merged there at 793adc04 by 71febde6), as nudge 53 and the coordinating
session ask. It brings four commits, the trunk's 71b89f8, 793adc0 and e3026cd and `…/pkg-90`'s
efc5d77, and two files, both docs: `docs/dev/M7-WorkPackages.md` (41 lines in, 1 out) and
`docs/dev/ShipsNudge.md` (1 in, 1 out), as the trunk has them. It merged clean: **no line resolved
by hand.** Its code, data, tests and tools are b40ffa3's byte for byte; and efc5d779's are 32c9448's
and 71febde's (`freesail/`, `data/`, `tests/` and `tools/` the same trees), so the base's tiers are
71febde's.

**Checked on the merged tree:** no conflict marker; `ruff check` and `ruff format --check` clean;
no carriage return in the merge's diff; `python tools/gen_ships.py <scratch>`, 18 of 18 byte for
byte.

**The second merge (nudge 54):** **3d4a468** on `…/pkg-90-a56`, parents **50bb169** and
**40561a76** (`…/pkg-90`'s tip: efc5d779 with the trunk at 8f9a4b45 merged in, the harbour's start
race mended there by the lead at ecfacf09), as the lead asks before the next hash is sent. It brings
three commits, the trunk's ecfacf0 and 8f9a4b4 and `…/pkg-90`'s 40561a7, and four files:
`freesail/ui/harbour.py` (13 lines in, 6 out), `tests/test_harbour.py` (72 in), and two docs,
`docs/dev/M7-WorkPackages.md` and `docs/dev/ShipsNudge.md`, as the trunk has them. It merged clean:
**no line resolved by hand.** Its code over 40561a76 is A5 and A6's own lines, the twelve files of
the section above, line for line as over efc5d779. Checked as the first: no conflict marker; ruff
clean; no carriage return; the generator 18 of 18 byte for byte.

**The tiered hash is 3d4a468**; the commit after it, which writes these results, touches this
report alone. The tiers of 50bb169, run before nudge 54 came, are kept below as measured: that
hash is not to be sent, but its run is the record of A5 and A6 beside efc5d779.

**The tiers of 50bb169** (nudge 53's merge; begun before nudge 54, and finished). All from the
tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`, on a
worktree of its own, each junit kept in the session's scratch, compared test by test by the
test's id (the xdist group's `@...` stripped) beside `…/pkg-90` at efc5d779: its tiers are those
of 71febde, the same code tree (in `…/pkg-90-a1d`'s section).

| Run | 50bb169 | Against efc5d779 (71febde's tiers) |
|---|---|---|
| **Fast tier whole**, `--junitxml` | 8,902: 8,892 passed, 8 skipped, 1 xfailed, 1 failed (58 min 45 s) | efc5d779's 8,840 (8,830 passed, 8 skipped, 1 xfailed, 1 failed): **every one the same outcome**, none gone; **62 new, all passed**, A5 and A6's own: `tests/test_yard_level.py` 34 and `tests/test_pole_mast.py` 28. **The one failed, at both:** `tests/test_harbour.py::test_in_the_browser_the_stations_are_one_table_and_a_planned_door_is_offered`, with the same message at both ("At index 3 diff: '' != 'a model'": the planned door's cell empty), the harbour's race in its start (the lead's to mend, nudge 52), `freesail/ui/` and `client/` the same at both. Run alone on 50bb169 three times, in its own worktree: passed three times |
| **Slow tier whole**, `--slow -m "slow and not pace"` | 569: 558 passed, 11 xfailed, 0 failed (1 h 9 min 17 s) | efc5d779's 569 (558 passed, 11 xfailed): **every one the same outcome**, none gone, none new |

**The guard set of §10.2**, tallied from the fast tier's junit, every case the same outcome as at
efc5d779: the byte test and the golden classing table 96 passed; `tests/test_schooner_mast.py` 74;
`tests/test_probes_90.py` 89; `tests/test_check_viewer_guns.py` 21; the lugger's set 58; the
settee's 75; the going-about set 261; `test_grammar_book` and truth 7-606 74;
`tests/test_lateen_whole.py` 227; all passed.

### The smack, and the three harness runs, against efc5d779

Run again on 50bb169 and on efc5d779 (each from its own worktree; `a5/play.py` and `a2/harness.py`
in the session's scratch, as in the section above):
- **The smack's table:** each side's run is byte for byte nudge 52's (32c9448's and b40ffa3's), so
  the table above stands as it is, old (efc5d779) beside new (50bb169), line for line and figure
  for figure.
- **The harness whole:** 270 runs, **269 the same in every tick, kind, trace and line**. The one:
  the smack's `lie_a_try`, in its refusal's words alone ("Order not carried out ('lie a-try'): She
  has no topsail to lie a-try under." -> "Order not carried out ('lie a-try'): The topsail is not
  set; set it to lie a-try under it."), her trace the same, 60 rows. Her `anchor` (34 events, 390
  trace rows) and `shoal_anchor` (33 events, 390 rows) the same, line for line and tick for tick.
  Each side's file is byte for byte its run for nudge 52 (new) and for nudge 51 (old: 71febde's).

### The tiers of 3d4a468 (nudge 54), test by test

Run as the first, on a worktree of its own, then `…/pkg-90` at 40561a76 tiered whole on another
(none of its tiers was to hand, and the harbour's file is reached through `freesail/ui/server.py`
by every page's test), each case set beside its outcome there and at 50bb169.

| Run | 3d4a468 | Against 40561a76 | Against 50bb169 |
|---|---|---|---|
| **Fast tier whole**, `--junitxml` | 8,903: 8,894 passed, 8 skipped, 1 xfailed, 0 failed (54 min 27 s) | 40561a76's 8,841 (8,832 passed, 8 skipped, 1 xfailed, 0 failed; 59 min 42 s): **every one the same outcome**, none gone; **62 new, all passed**, A5 and A6's own: `tests/test_yard_level.py` 34 and `tests/test_pole_mast.py` 28. The harbour's browser test and the trunk's new one passed at both | 50bb169's 8,902 (8,892 passed, 8 skipped, 1 xfailed, 1 failed): **every one the same outcome but one**, none gone; **1 new, passed**, the trunk's: `tests/test_harbour.py::test_a_page_that_asks_while_a_game_starts_finds_one_whole_game`. **The one:** `tests/test_harbour.py::test_in_the_browser_the_stations_are_one_table_and_a_planned_door_is_offered`, failed at 50bb169, passed here: the harbour's start, as mended on the trunk at ecfacf09 |
| **Slow tier whole**, `--slow -m "slow and not pace"` | 569: 558 passed, 11 xfailed, 0 failed (1 h 5 min 51 s) | 40561a76's 569 (558 passed, 11 xfailed, 0 failed; 1 h 12 min 1 s): **every one the same outcome**, none gone, none new | 50bb169's 569 (558 passed, 11 xfailed): **every one the same outcome**, none gone, none new |

**The guard set of §10.2**, tallied from the fast tier's junit, every case the same outcome as at
40561a76 and at 50bb169: the byte test and the golden classing table 96 passed;
`tests/test_schooner_mast.py` 74; `tests/test_probes_90.py` 89; `tests/test_check_viewer_guns.py`
21; the lugger's set 58; the settee's 75; the going-about set 261; `test_grammar_book` and truth
7-606 74; `tests/test_lateen_whole.py` 227; all passed.

**The smack's table and the three harness runs** are not run again: nudge 54's merge brings no
file they read (the harbour's two and two docs alone), and they are measured above against
efc5d779, whose code is 40561a76's but for `freesail/ui/harbour.py`. The coordinating session
allows it.

**For the coordinating session:** A5 and A6's hash is **3d4a468** on `…/pkg-90-a56`, pushed and
tiered; the commit after it touches this report alone. The lateen hulls' list rides A4's hash, as
the lead confirms: five of its seven are built on `…/pkg-90-lateen` (b3cd1eb, cut from 50bb169;
its section there), items 1 and 3's strain line stopped on `physics/strain.py` (the row's "not
touched", the mend proposed), item 7 asked. That branch takes the trunk before A4's hash is
reported, as nudge 54 asks, and its tiers run on that hash. **Next:** A4, on the lead's word.

## The lateen hulls' list (nudge 53): five built on their own branch, two for the lead (2026-11-23)

**The branch:** `…/pkg-90-lateen`, a branch of its own, as the coordinating session asked (its
name is mine; it was given none). Cut from **50bb169**, A5 and A6's hash, since the lead's "with
the engine's next hash" reads, to the coordinating session, as the hash after A5 and A6's (the
lead to confirm). Its code: **f0914df** (items 2, 3's bow line, 4 and 6) and **1767018** (item 5),
four files: `freesail/evolutions/runner.py`, `freesail/evolutions/scripts.py`,
`freesail/orders/navigation.py` and `tests/test_lateen_whole.py`, all in the plan's §7.1 row.

**Each item, old (50bb169) beside new**, the measures in `docs/dev/TuningNotes.md` ("Package 90, the
lateen hulls' list"):
1. **The dire warning missed: not built, a stop.** `physics/strain.py`'s rule; the row says
   "`physics/strain.py` is not touched". The mend proposed at its cause is in the notes.
2. **The take-in's wait: built.** Said at the order whatever work is before it, and when its turn
   comes if its lateen came aback meanwhile; once.
3. **The warnings that point the wrong way: the bow's line built**, "...; let fly its sheet, shift
   it or box her off" (JUDGEMENT on the words; why not "bear away", in the notes). **"If sail is
   not shortened" is `physics/strain.py`'s: a stop**, with item 1.
4. **Clearing for action: built.** It begins at once beside the work handed on, short ("Only 102
   hands to clear for action; the rest are shifting the foresail and the mizen."), the yards
   keeping their parties; `let go the anchor` there is answered as on the trunk. A manoeuvre still
   waits behind the yards.
5. **The aftermost lateen in stays: put back.** The reasoning for A1d's ease was its own judgement
   (that a whole lateen cannot be hauled over its mast as a boom is), with no source. Measured over
   1,536 probe tacks, the 22 that hang in stays, all the polacre's, all miss eased and all come
   round hauled, the yard well under its rating either way: it cost her stays for nothing.
   Hauled to windward again, and said as the mizen course and the settee are, with no boom.
   `docs/design/Design-Package90-Engine.md` §2.4.3a still says "eased": the design is not this
   row's to edit, and the notes and the code's comment say why it moved.
6. **Said twice: both built**, the polacre's foresail at "let go and haul" and the bow's two
   "when you will".
7. **Ratings: asked.** The probe files are stage 0's (`tests/rig_fixtures.py`); a hull's own file
   is the generator's and carries its ratings, and her gate is her builder's. What is the engine's
   part?

**The proofs** (`tests/test_lateen_whole.py`, "The lateen hulls' list (the lead's nudge 53)"):
eight new cases and two pins moved, each failing with its mend undone (run so, the code put back to
50bb169's or to A1d's ease, the tests as they are now):
- new: the take-in at the order, and when its turn comes; clearing for action; the anchor; the
  foresail named once; the bow's two lines; the polacre's hung tacks, seeds 24 in 12 kn and 36 in
  20 kn, coming round;
- moved, old beside new: the bow watch's line ("shift them when you will" -> "let fly their
  sheets, shift them or box her off"); the hang's (`..._eased_and_not_hauled_over` ->
  `..._hauled_to_windward_with_the_booms`, "the mizen sheet eased" -> "the mizen hauled over to
  windward").

**Checked on 1767018:** `ruff check` and `ruff format --check` clean; no carriage return in the
branch's diff; `python tools/gen_ships.py <scratch>`, 18 of 18 byte for byte (no ship file
touched); `tests/test_lateen_whole.py`, `test_probes_90.py`, `test_lateen.py` and
`test_rig_words.py`, 431 passed (the fast tier's set; `test_lateen_whole` 235 of them); and the
harness whole (A2's, every ship, 270 runs, `a2/harness.py` in the session's scratch) **byte for byte
50bb169's**: no committed ship's line, tick or trace moves.

**Not run:** the tiers of this branch, held until the lead says where these ride, A5 and A6's
taking the machine first.

## A4's hash (nudge 55): A4 brought onto `…/pkg-90` at d83a9b26 with the lateen hulls' list, items 1 and 3's strain line; the tiers held (2026-11-23)

**The branch:** `…/pkg-90-a4`, cut from **99d164c** (A4 alone on effbaed), as the lead's nudge 55 asks.

**The first merge:** **b288bb4**, parents 99d164c and **d83a9b26**. d83a9b26 is `…/pkg-90`'s tip: A5 and A6's hash 3d4a468 and its tiers (2447e57), on A1d, A1c, A1a-A1b, A2, A3 and the trunk at 8f9a4b45, with the design's §2.4.3a corrected to the build by the coordinating session. One merge base, effbaed.

Over d83a9b26 the merge adds A4's own lines and no other: nine files, 581 lines in and 40 out, each file's lines those of 99d164c over effbaed, line for line. They are `data/evolutions/lay_out_kedge.yaml`, `data/evolutions/send_boat.yaml`, `freesail/evolutions/scripts.py`, `freesail/physics/integrate.py`, `freesail/world/boats.py`, `freesail/world/dealings.py`, `freesail/world/ports.py`, `tests/test_boat_towed.py` and A4's section of `docs/dev/TuningNotes.md`. `scripts.py` merged clean.

**Which lines were resolved by hand** (one file conflicted): `docs/dev/TuningNotes.md`, one hunk.
- Git set A4's section ("Package 90, A4: the boat in tow", 49 lines, the end of 99d164c's file) against `…/pkg-90`'s four sections after A5 and A6's: the second pass (35 lines), the third pass (46), the five that ride A1c's hash (34) and the five that ride A1d's (30).
- Resolved by section: A4's section whole after A5 and A6's, where it stood (as on `…/pkg-90-engine`), then the four whole, in their order.
- **One line added by hand:** a blank line after A4's section, which closed its file and now stands before the second pass's heading.
- Against d83a9b26 the file loses no line. Against 99d164c it loses only the lines that the trunk and `…/pkg-90` changed in sections both sides had: A5 and A6's, as ruled, and the trunk's edits to A0, A3, A2 and A1b.

**The second merge:** **2853b46**, parents b288bb4 and **b3cd1eb** (`…/pkg-90-lateen`: the five of the lateen hulls' list, its notes and its section in this report, cut from 50bb169). One merge base, 50bb169. Over b288bb4 it adds that branch's own lines and no other, line for line: `freesail/evolutions/runner.py`, `freesail/evolutions/scripts.py`, `freesail/orders/navigation.py`, `tests/test_lateen_whole.py` and its notes' section. `scripts.py` and the notes merged clean.

**Which lines were resolved by hand:** this report, one hunk.
- Git set "A5 and A6's hash tiered (nudges 53 and 54)" (89 lines, `…/pkg-90`'s) against "The lateen hulls' list (nudge 53)" (55 lines, `…/pkg-90-lateen`'s).
- Resolved: each whole, the first then the second.
- **One line added by hand:** a blank line before the second's heading.
- Against either side the file loses no line.

**Checked on each merged tree:**
- no conflict marker;
- `ruff check` and `ruff format --check` clean;
- no carriage return in the merge's diff;
- `python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte.

The lens on 2853b46 passed, 394 tests: `test_lateen_whole`, `test_boat_towed`, `test_yard_level`, `test_pole_mast`, `test_strain`, `test_gale` and `test_tow`.

### Items 1 and 3: the strain's line, within the widening

**2df9bcc**, on the lead's widening: the warning's words and what the ten minutes' rate is counted against. No figure of load, strain or damage moves, and nothing of the rule moves on a ship with no whole lateen. Untouched:
- `LATEEN_ABACK_LOAD` and `LATEEN_BAD_HAND_LOAD`;
- every ratio, the wear, the chance and the certain failure;
- `WARNING_INTERVAL_S`;
- the plain words.

The change has three parts:
- **The cause is marked where A1d's factor is applied.** `physics/sails.py`, `lateen_pressed`, says what presses a whole lateen on its mast: aback, or the bad hand. `lateen_load_factor` reads its factor from it, the same figures. `_apply_loads` marks each spar of the lateen's chain under `strain.LATEEN_PRESSED`, beside its load, and `_reset_loads` clears the mark with the loads each substep. `physics/sails.py` is A1d's file. This is a mark, no figure; the notes I proposed at b3cd1eb put it there.
- **The rate is counted against the part and its cause.** In `physics/strain.py`, `_warn` keys a pressed part as `"<cause>:<part>"`, as the anchor keys its cable `"cable:<id>"`. A lateen coming aback or onto the bad hand is warned for as it comes, whatever was said before. Within a cause it is still one warning a part in ten minutes, and that warning stamps the part's own key too.
- **The words name the cause and the relief** (`_pressed_words`; JUDGEMENT on the words, in the anchor's form, the reliefs the lead's):
  - aback: "the mainsail aback against the mast: let fly its sheet, shift it or box her off";
  - on the bad hand: "the mainsail lying on the mast; she will carry it away: let fly its sheet or shift it", with no "box her off", since paying off leaves the yard on the bad hand.

The proofs are in `tests/test_lateen_whole.py`, "The strain's line", and each of the first two fails with the mend undone:
- **Item 1:** the xebec probe generator-rated in 57 kn, put on the bad hand. Each yard is warned "bending like a whip" at once, with its cause and relief, before any of them carries away.
- **Item 3:** the xebec in 25 kn, aback. "Main lateen yard working under the press of sail, the mainsail aback against the mast: let fly its sheet, shift it or box her off.", once in ten minutes.
- **The guard:** all eighteen files, plain sail struck by 50 kn. No part is ever marked, and every warning key is a part or a cable.

The file holds 255 cases.

| Item 1, the xebec probe in 57 kn, the lateens put on the bad hand at 600 s | Old (d83a9b26) | New (2df9bcc) |
|---|---|---|
| On the good hand | the mizzen mast and yard, the fore yard and the main yard "working under the press of sail." at 252, 442 and 451 s | the same |
| On the bad hand, before a loss | nothing | at 601 s, each "bending like a whip(s), the ... lying on the mast; she will carry it (them) away: let fly its sheet or shift it." (1.63 to 1.88) |
| The losses | the mizzen lateen yard at 756 s, the fore at 805 and the main at 1,156; the main's "bending like a whip; she will carry it away if sail is not shortened." at 1,051 | the same three at the same seconds; no other line |

**For the lead: within a cause, the older rule still stands.** A yard first warned "working" in its cause that rises past one and a half within the ten minutes is warned "bending like a whip" only when they are out, as any spar of a committed ship is in a rising wind. Measured: the xebec generator-rated on the bad hand in 52 kn, the main yard at 1.31 at +1 s and "bending like a whip" at +601, nothing lost between. In the bands nothing carried away unwarned, aback in 33, 35 and 37 kn or on the bad hand in 45, 49 and 52. Counting the rate against the dire step too, for pressed parts alone, would be inside the widening's words. It is not built, since the lead named the cause as the mend.

### The eighteen in gales, old beside new

Every committed ship file was run through 35 and 50 kn gusting (`n55/gales.py` in the session's scratch). Each is settled once:
- seed 7, 15 kn from the north with the scenario's gusts and shifts (0.3 and 0.3);
- her head 292.5 degrees at 5 kn;
- `set plain sail` and `brace sharp up on the starboard tack`, trimmed every two minutes after five, 900 s.

Each of ten runs is made from a copy of that world. The gale strikes (the mean raised at a stroke), the order is given, and the run lasts 900 s:
- `trim sails` close-hauled;
- `steer 270`, a reach;
- `steer 180`, running;
- `tack ship`;
- `wear ship`;
- `heave to`;
- caught aback, the wind eight points through her bow;
- `shorten sail`;
- `take in all sail`;
- `scud`.

Each run records:
- every event, with its second, kind, severity, subject, text and data;
- every part's load, condition, state and wreck each five seconds;
- her heading, speed and place each ten seconds.

**Old is `…/pkg-90` at d83a9b26** (the trunk as it will stand with A5 and A6); **new is 2df9bcc**, whose code is this hash's.

| | Old beside new |
|---|---|
| Runs | **360, the same in every event, tick, part sample and trace**; the two files byte for byte |
| Events | 6,101, every strain warning line and its tick among them |
| Strain warnings | 1,766 |
| Sails blown out | 417 |
| Spars carried away | 49 |
| Lines parted | 4 |
| Part samples | 64,800 |

**The harness catches a warning moved:** with `WARNING_INTERVAL_S` cut from 600 to 540 in a scratch tree, the cutter's, the brig's, the frigate's and the lugger's 80 runs gave 53 runs and 254 event rows different.

**Against the trunk itself**, beeb4149 (A5 and A6 staged at the gate, not yet on it), the same 360 runs are byte for byte the same file. The smack's topsail, A5 and A6's one mover, is not of her plain sail and is never set in these runs.

### Item 7: which truths re-rate the probes' yards, and why

Truths 7-670, 7-671 and 7-672 (`tests/test_known_truths.py`, `_a1d_probe`) re-rate the probes' lateen yards and masts by the generator's rule before they measure: a lower yard for its own sail, a lower mast for every sail on it (`tools/gen_ships.py`, `design_kn` in `DESIGN_WIND_KN["lower"]`). This hash's item 1 proof does the same (`_rated_by_the_generator`).

**Why:** the bands the lead ruled are figures for spars rated as every committed hull's are, by the generator: aback from about 28 and 35 kn, the bad hand from about 40 and 49. The probes were filed by hand at stage 0, for other ends. Filed against the generator's rule:
- below it: the tartane probe's great yard (44.1 kN against 59.5), the xebec's main yard (56.0 against 77.3), and the polacre's and the xebec's fore yards (56.0 against 61.1). So as filed the tartane's great yard strains aback from about 23 kn and risks it from about 29, as the lead's reader found.
- about it: the tartane's mizzen yard, 11.0 against 11.2.
- above it: the polacre's and the xebec's mizzen yards (56.0 against 21.7) and every lateen mast, the generator's rating 0.27 to 0.63 of the filed.

The probes stay as stage 0 wrote them. A hull's own file carries the generator's ratings, and her builder measures her own yards against A1d's bands at her gate.

### The five, read with this hash

As built on `…/pkg-90-lateen` and set out in its section above: items 2, 3's bow line, 4, 5 (put back) and 6. They come through both merges line for line, and their proofs pass on this hash. Items 1 and 3's strain line are above, and item 7 is said.

**The tiers are held until A5 and A6's verdict.** If A5 and A6 pass as they stand, the fast and the slow tier whole run on this hash, the commit that adds this section. Its code is 2df9bcc's; it adds this section and the notes' alone. If the verdict comes back with a list, its mend comes onto `…/pkg-90` first, is merged in here, and the mended hash is tiered.

**For the coordinating session:** A4's hash is this section's commit on `…/pkg-90-a4`, pushed, its tiers held. A4's own part is inert (no committed file tows a boat), and the eighteen's warnings in gales are the trunk's, as set out above.

## A5 and A6 held for two pins (nudge 56): the yard levels in a table and the smack's `lie a-try`, tests alone; what moves on her written out (2026-11-23)

**The commit:** on `…/pkg-90-a56` at 2447e57 (A5 and A6's hash 3d4a468 and its tiers), as the lead asks: one commit of tests alone, with this report and the notes. It touches no code, data or tools, only `tests/test_yard_level.py` and these two records. There is no merge, so no line was resolved by hand.

**Pin 1: every committed yard's level in a table.** `COMMITTED_YARD_LEVELS` in `tests/test_yard_level.py` lists the eighteen files' 91 braced yards, each at its level as the files stand. Files with no braced yard (the five boats and the lugger) have empty rows. It is held both ways, as stage 0's `KEY_CARRIERS` is:
- `test_the_table_of_yard_levels_has_a_row_for_every_committed_file_and_no_other`: a row for every file and no other, 91 yards.
- `test_each_committed_files_yards_are_the_yards_of_its_row_at_their_levels`, file by file: a yard in the file and not in its row fails, a row's yard the file does not have fails, and a level moved fails.

Measured, as the lead asks, with a change to a ship's file where both sides move together: the cutter's topgallant mast filed as a royal mast. The guard working the old formula again passes it, and the table fails it. (Her topgallant yard filed on the topmast is caught by both.)

**Pin 2: the smack's `lie a-try`** (ruling 3: she follows the cutter, no further). `test_the_smacks_lie_a_try_is_refused_furled_in_her_topsails_words_and_set_she_lies_a_try`:
- with her topsail furled, "Order not carried out ('lie a-try'): The topsail is not set; set it to lie a-try under it." at the order;
- with it set, "Lying a-try under the topsail and the foresail, helm a-lee." at +348 s, the table's figure.

Both start from `_smack_with_her_topsail` with 300 s more, the trims done. On the settle alone the order waits behind the trims: furled, it is refused at +65 s in the same words; set, she lies a-try at +648 s. The trunk's words put back in `LieATryScript.check` ("set it, close-reefed, to lie a-try under it.") fail it. The file holds 54 cases, all passed.

**What moves on her, written into the table** (the section "A5 and A6 as their own hash (nudge 52)", "The smack, old beside new", and the notes' A6 table). Each was measured, old `…/pkg-90` at 40561a76, whose code is the trunk's, against 3d4a468:
- **Every refusal that lists her masts** (`mast_inventory`). Every phrase of the vocabulary, 1,949, was given to her at sea: 62 answers list her masts, on both sides, and every one differs by the pole's note alone. Of the 62:
  - 20 are the catharpin orders, 8 of the fore mast and 12 of the mizzen;
  - 7 cross the topgallant and royal yards, and 6 send them down;
  - 9 send down or strike the topgallant masts, and 9 sway them up or fid them;
  - 6 fid or sway up the topmasts, and 5 strike or house them.
- **Heaving to in 30 kn, held 1,800 s.** It fails at +986 s on both sides. Now: "...; the topsail left aback and the helm amidships." She pays off before the wind with it aback, 149.7° off at 6.02 kn at +1,200 s, where the trunk's smack lay 59.4° off at 7.48 kn.
- **A tack ordered from hove to,** 600 s after `heave to`, the topsail to the mast. She misses stays at +541 s of the order (the same after 300 s and 900 s hove to), where the trunk's tacked at +116 s. The cutter, hove to so, refuses it on both sides: "She has not way enough on her to stay: 2.0 kn through the water."
- **Backing and filling, held 1,800 s.** She falls off to the quarter, "hove to no longer", at +1,125 s, where the trunk's filled at +948 s. The lead's reader gave +1,237 and +1,061 s: 112 and 113 s later, from a settle of their own.

**The tiers:** the fast tier whole runs on this commit's hash, test by test against 3d4a468's. The slow tier is the same code, since this commit adds tests and records alone, and is not run again. The results follow in a section of their own.

**For the coordinating session:** the pins' commit is this section's, on `…/pkg-90-a56`, pushed, its fast tier running. Next, A4's: the pole's marks glossed in the catalogue, this commit merged into `…/pkg-90-a4`, and A4's tiers on that exact hash.

## A4's hash at nudge 56: A5 and A6's pins merged, the pole's marks glossed; the tiers on this hash (2026-11-23)

**The lead's choice: A4 is left as built.** Within one cause the ten minutes' rule stands for a lateen's parts, as for every spar of every ship. Whether the dire step should be counted apart goes to the owner with the other older things. Nothing of the strain's line changes.

**The pole's marks, glossed** (**4e7ebe1**). The catalogue glosses `{sail}` alone, and `take_in_pole` and `furl_pole` (A6's) serve marks of their own, `{pole_lowered}`, `{pole_hanging}`, `{pole_furl_from}` and `{pole_furled_on}`.
- Each file's served notes now end with a paragraph that glosses them in the words the game fills them with (`scripts.pole_words`), the yard below's and the hounds': "In its words the game fills {pole_lowered} with "down onto the yard below" and {pole_hanging} with "lowered on the yard below"; where no square yard is crossed below it, with "down to the hounds" and "lowered to the hounds"." (`take_in_pole`; `furl_pole` the like for its three).
- The gloss is in the files' comments alone, A6's own files. No line of code moves, and nothing she does or says.
- `tests/test_pole_mast.py`, `test_the_pole_evolutions_marks_are_glossed_where_they_are_served`, ties each gloss to `POLE_WORDS_ON_THE_YARD_BELOW` and `POLE_WORDS_AT_THE_HOUNDS`. It fails with the gloss undone.
- The catalogue's readers (`test_agents`, `test_in_world`, `test_held_work`, `test_evolutions`): 331 passed, 1 xfailed.

**The merge:** **0e66d03**, parents 4e7ebe1 and **6dcfe40** (`…/pkg-90-a56`'s two pins on 2447e57, as the lead asks). One merge base, 2447e57. Over 4e7ebe1 it adds the pins' lines and no other, line for line:
- `tests/test_yard_level.py`;
- `docs/dev/TuningNotes.md`: the A6 table's rows and the pins' paragraph, in A5 and A6's section;
- this report's table rows (the section "A5 and A6 as their own hash (nudge 52)").

**Which lines were resolved by hand:** this report, one hunk.
- Git set this branch's two sections ("The lateen hulls' list (nudge 53)", 56 lines; "A4's hash (nudge 55)", 118) against `…/pkg-90-a56`'s "A5 and A6 held for two pins (nudge 56)" (29 lines).
- Resolved: each whole, this branch's first.
- **One line added by hand:** a blank line before the pins' heading.
- Against either side the file loses no line.

**Checked on the merged tree:**
- no conflict marker;
- `ruff check` and `ruff format --check` clean;
- no carriage return;
- `python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte.

The pinned files on it, `tests/test_yard_level.py` and `tests/test_pole_mast.py`: 83 passed.

**The tiers:** the fast and the slow tier whole run on this hash, the commit that adds this section, test by test against 3d4a468's (A5 and A6's hash, the code A4 stands on) and against the pins' 6dcfe40. As the lead says, they need not wait for the merge of A5 and A6. The results follow in a section of their own.

**For the coordinating session:** A4's hash is now this section's commit on `…/pkg-90-a4`, pushed; its tiers run after the pins' fast tier, so that the two do not share the machine.

## The pins' fast tier (nudge 56): 6dcfe40 test by test against 3d4a468 (2026-11-23)

**The tiered hash is 6dcfe40**, the pins' commit in the section above. The commit after it, which writes these results, touches this report alone. Run as before: from the tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`, on a worktree of its own, with the junit kept in the session's scratch and compared test by test by the test's id (the xdist group's `@...` stripped).

| Run | 6dcfe40 | Against 3d4a468 |
|---|---|---|
| **Fast tier whole**, `--junitxml` | 8,923: 8,914 passed, 8 skipped, 1 xfailed, 0 failed (1 h 36 min 8 s) | 3d4a468's 8,903 (8,894 passed, 8 skipped, 1 xfailed, 0 failed; 54 min 27 s): **every one the same outcome**, none gone, the 8 skipped and the 1 xfailed the same cases at both. **20 new, all passed**, the pins' own, all in `tests/test_yard_level.py` (34 cases to 54): the table's row test 1, its file-by-file test 18 (one for each committed file), the smack's `lie a-try` 1 |
| **Slow tier** | not run again | The same code: this commit adds `tests/test_yard_level.py`'s cases, none marked slow, and two records alone. 3d4a468's slow tier stands as measured above (569: 558 passed, 11 xfailed, 0 failed) |

**The time:** the 20 new cases took 7.6 s between them. The 8,903 cases at both took 1.77 times as long summed (12,881 s at 3d4a468, 22,774 s here), and every group of cases over 20 s at 3d4a468 ran 1.16 to 3.34 times as long (median 1.74). The slowing is the machine's across the run, not this commit's: the session's machine restarted at 12:35 UTC, before this run began at 12:48.

**The guard set of §10.2**, tallied from the fast tier's junit, every case the same outcome as at 3d4a468: the byte test and the golden classing table 96 passed; `tests/test_schooner_mast.py` 74; `tests/test_probes_90.py` 89; `tests/test_check_viewer_guns.py` 21; the lugger's set 58; the settee's 75; the going-about set 261; `test_grammar_book` and truth 7-606 74; `tests/test_lateen_whole.py` 227; all passed.

**For the coordinating session:** the pins' commit is **6dcfe40** on `…/pkg-90-a56`, pushed and tiered; the commit after it touches this report alone. It is merged into `…/pkg-90-a4` at 0e66d03 (A4's hash ee1b856, its section there), and A4's fast and slow tiers run on ee1b856 now.

## A4's hash at nudge 57: the trunk merged through `…/pkg-90` at 7405febf, the lines resolved by hand; the tiers on ee1b856 stopped, restarted on this hash (2026-11-23)

**The merge:** **40a532e** on `…/pkg-90-a4`, parents **ee1b856** (A4's hash at nudge 56) and **7405febf** (`…/pkg-90`'s tip: b6c7b5b2 with the trunk at 9c95644b merged in, A5 and A6 merged there at 214e70db by 6dcfe408), as the lead asks before A4's hash. Two merge bases, 6dcfe40 and d83a9b26; the merge took 6dcfe40. Over ee1b856 it brings three docs and no other file:
- `docs/dev/M7-WorkPackages.md` (53 lines in, 1 out) and `docs/dev/ShipsNudge.md` (1 in, 1 out), as the trunk has them;
- this report's section "The pins' fast tier (nudge 56)" (07e5411's, 14 lines).

No code, data, test or tool moves: `freesail/`, `data/`, `tests/` and `tools/` are ee1b856's trees. And 7405febf's are d83a9b26's and the trunk 9c95644b's, the same trees, so the trunk's code is the old side of every measure below, as it was at nudge 55.

**Which lines were resolved by hand:** this report, one hunk.
- Git set this branch's "A4's hash at nudge 56" (32 lines) against `…/pkg-90`'s "The pins' fast tier (nudge 56)" (14 lines).
- Resolved by section, each whole: this branch's first, then the pins' tier.
- **One line added by hand:** a blank line before the pins' tier's heading.
- Against either side the file loses no line.

**Checked on the merged tree:**
- no conflict marker;
- `ruff check` and `ruff format --check` clean;
- no carriage return in the merge's diff;
- `python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte.

**The tiers on ee1b856, stopped.** They began at 14:25, after the pins' fast tier, and were stopped at 16:06 when nudge 57 came: the hash sent is the hash tiered. Kept as measured, not as the hash's record:
- **The fast tier finished:** 8,981, of which 8,971 passed, 8 skipped, 1 xfailed and **1 failed** (1 h 34 min 51 s).
  - Against 6dcfe40, every other case had the same outcome, and none was gone but the one renamed at nudge 53 (`..._eased_and_not_hauled_over` -> `..._hauled_to_windward_with_the_booms`, in the lateen hulls' list above).
  - There were 59 new cases, all passed: `tests/test_boat_towed.py` 29, `tests/test_lateen_whole.py` 29 and `tests/test_pole_mast.py` 1.
- **The one failed:** `tests/test_known_truths.py::test_truth_7_284_the_blend_adds_a_membership_and_not_a_gauge`, package 89's measure of the tide's pace. A fresh cell's work with the blocks must stay within a quarter of the eleven gauges' alone, the best of five timed runs each. It gave 0.0226 s against 0.0116. It passed at 3d4a468 and at 6dcfe40.
  - The modules it loads are `freesail/world/tide.py`, `geo.py`, `units.py` and `core/moon.py`. None of them moves between 6dcfe40 and ee1b856, nor does the data they read.
  - Run alone six times on each hash, alternating, while the slow tier held the machine: it **failed once on ee1b856** (0.0145 against 0.0116) and **three times on 6dcfe40** (0.0200 against 0.0125, 0.0149 against 0.0119, and 0.0174 against 0.0118).
  - It is a measure of time on a loaded machine. The machine has run 1.77 times slower since its restart at 12:35 (the pins' tier, above). The test is not touched.
- **The slow tier** was stopped six minutes in; no result is kept.

**The tiers on this hash** (40a532e), running from 16:08 on a worktree of their own, one after the other:
1. the fast tier whole, test by test against 3d4a468, 6dcfe40 and ee1b856;
2. the slow tier whole, against 3d4a468 (6dcfe40's slow tier is 3d4a468's, the same code);
3. the eighteen in gales on this hash, against the trunk's code (d83a9b26's run at nudge 55) and against beeb4149's;
4. truth 7-284 alone on the idle machine, ten times on this hash and ten on 6dcfe40, alternating.

The results follow in a section of their own, with the seven of the lateen hulls' list read item by item. The commits after 40a532e touch this report alone.

**For the coordinating session:** A4's hash is **40a532e** on `…/pkg-90-a4`, pushed, its tiers running.

## A4's hash tiered (nudge 57): 40a532e test by test against 3d4a468, 6dcfe40 and ee1b856; the eighteen in gales; the seven read item by item (2026-11-23)

**The tiered hash is 40a532e**, the merge in the section above. The commits after it, d2e2f0f and this one, touch this report alone. All runs are from the tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`, on a worktree of its own, one after the other. Each junit is kept in the session's scratch and compared test by test by the test's id (the xdist group's `@...` stripped).

| Run | 40a532e | Against 3d4a468 | Against 6dcfe40 | Against ee1b856 |
|---|---|---|---|---|
| **Fast tier whole**, `--junitxml` | 8,981: 8,972 passed, 8 skipped, 1 xfailed, **0 failed** (1 h 30 min 23 s) | 8,903 (8,894 passed, 8 skipped, 1 xfailed): **every one the same outcome**; gone only the one renamed at nudge 53 (`..._eased_and_not_hauled_over`, now `..._hauled_to_windward_with_the_booms`); **79 new, all passed**: `tests/test_boat_towed.py` 29, `tests/test_lateen_whole.py` 29, `tests/test_yard_level.py` 20 (the pins), `tests/test_pole_mast.py` 1 | 8,923 (8,914 passed, 8 skipped, 1 xfailed): **every one the same outcome**; gone only the renamed one; **59 new, all passed**, the same less the pins | 8,981 (its run above, stopped before the slow): **every one the same outcome but one**, none gone, none new. **The one:** truth 7-284, failed there, passed here, the same code |
| **Slow tier whole**, `--slow -m "slow and not pace"` | 569: 558 passed, 11 xfailed, **0 failed** (1 h 36 min 18 s) | 569 (558 passed, 11 xfailed): **every one the same outcome**, none gone, none new | 6dcfe40's slow tier is 3d4a468's, the same code (the pins' section) | not run to its end |

The 8 skipped and the 1 xfailed of the fast tier, and the 11 xfailed of the slow, are the same cases at every hash.

**The guard set of §10.2**, tallied from the fast tier's junit, every case the same outcome as at 3d4a468 and 6dcfe40: the byte test and the golden classing table 96 passed; `tests/test_schooner_mast.py` 74; `tests/test_probes_90.py` 89; `tests/test_check_viewer_guns.py` 21; the lugger's set 58; the settee's 75; the going-about set 261; `test_grammar_book` and truth 7-606 74; `tests/test_lateen_whole.py` 255; all passed.

**Truth 7-284 alone, on the idle machine** after the tiers, ten times on this hash and ten on 6dcfe40, alternating (`pytest -q` on the one case, from each worktree):
- **40a532e: 10 of 10 passed.**
- **6dcfe40: 9 of 10 passed**, one failed: 0.0226 s against 0.0121 s.

It fails at times on the hash whose tier it passed, the same code. It is a measure of time on this machine, not of A4, and stands as package 89 wrote it.

### The eighteen in gales on this hash, old beside new

`n55/gales.py` in the session's scratch, run from this hash's tree, as set out in "A4's hash (nudge 55)": every committed ship file, 35 and 50 kn gusting, the ten orders, 900 s each.

The old side is **the trunk's code**. `freesail/`, `data/` and `tools/` are the same trees at d83a9b26, at `…/pkg-90`'s 7405febf and at the trunk's 9c95644b, so d83a9b26's run at nudge 55 is theirs.

| | Old beside new (40a532e) |
|---|---|
| Against the trunk's code (d83a9b26's run) | **360 runs, the same in every event, tick, part sample and trace; the two files byte for byte** |
| Against beeb4149's run (the trunk at nudge 55) | 360 the same |
| Against 2df9bcc's run (the strain's line, at nudge 55) | 360 the same |
| Events | 6,101, of 39 kinds, every strain warning line and its tick among them |
| Strain warnings | 1,766 |
| Sails blown out | 417 |
| Spars carried away | 49 |
| Lines parted | 4 |
| Part samples | 64,800 |

So on the eighteen files, every warning line and its tick is the trunk's. The strain's line moves only what a whole lateen presses, and no committed file carries one. The guard in `tests/test_lateen_whole.py` holds it for all eighteen, 18 passed on this hash.

### The seven of the lateen hulls' list, read item by item on this hash

Each item's proofs are in `tests/test_lateen_whole.py`, and every one passed in this hash's fast tier.

1. **The dire warning missed: mended** (2df9bcc, `physics/strain.py` within the lead's widening). A lateen coming aback or onto the bad hand is warned for as it comes, keyed by its cause.
   - Proof: `test_a_lateen_come_onto_the_bad_hand_in_a_gale_is_warned_for_at_once_before_it_goes`. The xebec, generator-rated, in 57 kn: each yard warned "bending like a whip" at once, before any carries away. It fails with the mend undone.
   - The guard: `test_no_part_of_a_committed_ship_is_pressed_by_a_lateen_and_her_warnings_keep_their_rule`, 18 passed; and the gales above.
   - Left as built, the lead's choice at nudge 56: within one cause the ten minutes' rule stands, as for every spar.
2. **The take-in's wait: built** (f0914df). It is said at the order whatever work is before it, and again when its turn comes if its lateen came aback meanwhile; once.
   - Proofs: `test_a_take_in_behind_other_work_says_the_lateens_wait_at_the_order` and `test_a_take_in_whose_lateen_comes_aback_behind_other_work_says_so_when_its_turn_comes`.
3. **The warnings that point the wrong way: both mended.**
   - The bow's line (f0914df): "...; let fly its sheet, shift it or box her off". Proof: `test_the_bows_line_names_what_eases_a_lateen_aback_and_says_when_you_will_once`.
   - The strain's words (2df9bcc): the cause and what eases it, in place of "if sail is not shortened" for a pressed lateen. Proof: `test_a_lateen_held_aback_is_warned_for_with_its_cause_and_what_eases_it`, the xebec in 25 kn, once in ten minutes.
4. **Clearing for action: built** (f0914df). It begins at once beside the work handed on, short of hands and said so, the yards keeping their parties; `let go the anchor` there is answered as on the trunk.
   - Proofs: `test_clearing_for_action_begins_at_once_beside_the_work_handed_on` and `test_letting_go_the_anchor_beside_the_work_handed_on_is_answered_as_on_the_trunk`.
5. **The aftermost lateen in stays: put back** (1767018), hauled to windward with the booms. The design's §2.4.3a was corrected to it on `…/pkg-90` at d83a9b26.
   - Proofs: `test_hung_in_stays_the_aftermost_lateen_is_hauled_to_windward_with_the_booms` (the pin moved, old beside new, at nudge 53) and `test_the_polacre_hung_in_stays_comes_round_with_her_mizen_hauled_to_windward`, seeds 24 and 36, 2 passed.
6. **Said twice: both mended** (f0914df). The polacre's foresail is named once at "let go and haul", and the bow's "when you will" is said once.
   - Proofs: `test_with_jibs_or_none_the_foresail_drawn_with_the_head_sheets_is_named_once` and the bow's line in 3.
7. **Ratings: said, no line moves** ("A4's hash (nudge 55)", item 7). Truths 7-670, 7-671 and 7-672 re-rate the probes' lateen spars by the generator's rule before they measure, since the lead's bands are for spars rated as every committed hull's are. The probes stay as stage 0 filed them, and a hull's builder measures her own yards against A1d's bands at her gate.
   - The three truths: 3 passed.

**For the coordinating session:** A4's hash is **40a532e** on `…/pkg-90-a4`, pushed and tiered whole: the fast tier and the slow, 0 failed. The commits after it touch this report alone. Every warning line and tick of the eighteen in gales is the trunk's, and the seven are read above. **Next:** the Diana, then the tartane, whose gate begins with the lateen hulls' list, on the lead's word.

## A4's one commit (nudge 60): the boat entries' marks glossed where they are served, pinned against the game's words; what is served, old beside new (2026-11-23)

**The commit:** on `…/pkg-90-a4` at 329648e (A4's hash 40a532e and its two report commits), as the lead asks, and nothing else in it: two entries' served notes, one test, and this section. No line of code moves, and nothing she does or says. There is no merge, so no line was resolved by hand.

**The gloss.** `send_boat` and `lay_out_kedge` serve `{boat_out}`, and `send_boat` also `{boat_back}`, where the trunk's served the words. Each entry's served notes now end with a line as the two pole entries carry, in the words the game fills them with:
- `send_boat`: "In its words the game fills {boat_out} with "Hoist out {boat}" and {boat_back} with "hoisted in"; for a boat towed astern, with "Haul {boat} up alongside" and "veered astern on her painter again"."
- `lay_out_kedge`: "In its words the game fills {boat_out} with "Hoist out {boat}"; for a boat towed astern, with "Haul {boat} up alongside"." It serves `{boat_out}` alone; its line when done names the boat by `{boat}`, as on the trunk.

**Where the game takes the words:** `freesail/evolutions/scripts.py`, `_boat_out_words` for both entries' `{boat_out}`, and `SendBoatScript.words` for `{boat_back}`. These are the words `world/boats.py` and `world/dealings.py` (`_back_aboard`) give the boat's own lines. `{boat}` and `{boat_cap}`, the boat's name, were served on the trunk and are as they were.

**The pin:** `tests/test_boat_towed.py`, `test_the_boats_evolutions_marks_are_glossed_in_the_words_the_game_fills_them_with`, one case for each entry.
- Every mark of the entry's logged lines but the boat's name is glossed, of a boat on deck and of one towed astern.
- On the tartane probe, with her boat on deck and with it towed, at anchor in Carrick Road, the order is given, and the running script's own words are the gloss's.
- The line logged at the start is the entry's, filled with them.

It was tried against six faults, and each fails it:
- the gloss's "hoisted in" changed;
- the kedge's towed words in the gloss changed;
- the gloss taken out of `send_boat`;
- the game's "Haul {boat} up alongside" changed (both cases fail);
- the game's "veered astern on her painter again" changed;
- the kedge's start line put back to the trunk's "Hoist out {boat}".

The catalogue's readers (`test_agents`, `test_in_world`, `test_held_work`, `test_evolutions`), with `test_boat_towed`, `test_pole_mast` and `test_ports`: 441 passed, 1 xfailed.

**What is served, old beside new: every entry of the catalogue.** The trunk at 27e97e4 (its code 9c95644b's) beside this commit, each of the 113 entries' served text (`agents/tools._evolution_text`) compared whole: **109 the same, word for word. Four differ**, all of A4's hash:

| Entry | The trunk serves | This hash serves |
|---|---|---|
| `take_in_pole` (A6's) | `{pole_lowered}` and `{pole_hanging}`, not glossed | the same, and the gloss line (4e7ebe1, nudge 56): "...fills {pole_lowered} with "down onto the yard below" and {pole_hanging} with "lowered on the yard below"; where no square yard is crossed below it, with "down to the hounds" and "lowered to the hounds"." |
| `furl_pole` (A6's) | `{pole_lowered}`, `{pole_furl_from}` and `{pole_furled_on}`, not glossed | the same, and the gloss line (4e7ebe1), the yard below's three and the hounds' three |
| `send_boat` | at the start "Away {boat}'s crew! Hoist out {boat}."; when done "{boat_cap} hoisted in."; timing `hoist_out_s` 300, `hoist_in_s` 300, `boat_pace_kn` 4 | at the start "Away {boat}'s crew! {boat_out}."; when done "{boat_cap} {boat_back}."; the towed boat's paragraph; timing with `haul_alongside_s` 60 and `veer_astern_s` 60 beside the rest; and the gloss line (this commit) |
| `lay_out_kedge` | at the start "Hoist out {boat}; the kedge and a hawser into her."; timing `hoist_out_s`, `sling_s`, `boat_pace_kn`, `hoist_in_s`, `hawser_fraction` | at the start "{boat_out}; the kedge and a hawser into her."; the towed boat's paragraph; timing with `haul_alongside_s` 60 and `veer_astern_s` 60; and the gloss line (this commit) |

On every committed ship no boat is towed, so the game fills `{boat_out}` with "Hoist out {boat}" and `{boat_back}` with "hoisted in". Her logged lines are the trunk's word for word, as the lead's reader found in 130 runs of the boats' work. The gloss tells a seat so where it is served.

**Checked on this commit:**
- `ruff check` and `ruff format --check` clean;
- no line over 100 characters;
- no carriage return;
- `python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte (no ship file touched).

**The tiers:** the fast tier whole runs on this commit's hash, test by test against 40a532e's. The results follow in a section of their own; the commit after this one touches the report alone.

**For the coordinating session:** A4's one commit is this section's, on `…/pkg-90-a4`, pushed, its fast tier running. Next, the lateen hulls' list as it stands (nudge 60's eight), on `…/pkg-90-lateen` once A4 is on `…/pkg-90`.

## A4's one commit tiered (nudge 60): 0040fda's fast tier whole, test by test against 40a532e (2026-11-23)

**The tiered hash is 0040fda**, the one commit in the section above. The commit after it, which writes these results, touches this report alone. Run as before: from the tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`, on a worktree of its own, with the junit kept in the session's scratch and compared test by test by the test's id (the xdist group's `@...` stripped).

| Run | 0040fda | Against 40a532e |
|---|---|---|
| **Fast tier whole**, `--junitxml` | 8,983: 8,974 passed, 8 skipped, 1 xfailed, **0 failed** (1 h 13 min 35 s) | 40a532e's 8,981 (8,972 passed, 8 skipped, 1 xfailed): **every one the same outcome**, none gone; **2 new, both passed**, the pin's two cases in `tests/test_boat_towed.py` (`send_boat` and `lay_out_kedge`). The 8 skipped and the 1 xfailed are the same cases at both |

**The guard set of §10.2**, tallied from the fast tier's junit, every case the same outcome as at 40a532e: the byte test and the golden classing table 96 passed; `tests/test_schooner_mast.py` 74; `tests/test_probes_90.py` 89; `tests/test_check_viewer_guns.py` 21; the lugger's set 58; the settee's 75; the going-about set 261; `test_grammar_book` and truth 7-606 74; `tests/test_lateen_whole.py` 255; all passed.

The slow tier is not asked for this commit and was not run. It is 40a532e's code with two entries' comments and one test added, and 40a532e's slow tier stands (569: 558 passed, 11 xfailed, 0 failed).

**For the coordinating session:** A4's one commit is **0040fda** on `…/pkg-90-a4`, pushed, and its fast tier is whole with 0 failed. The commit after it touches this report alone. **Next:** the lateen hulls' list as it stands (nudge 60's eight), on `…/pkg-90-lateen` once A4 is on `…/pkg-90`.

## The lateen hulls' list as it stands (nudge 60): the eight on `…/pkg-90-lateen`, each with its proof; nothing moves on today's ships (2026-11-24)

**The branch:** `…/pkg-90-lateen`, brought to `…/pkg-90` at **3d3841f2** (A4 merged there) first, as the coordinating session asks. b3cd1eb, the branch's tip, is in 3d3841f2's history, so it came as a fast-forward: **no merge commit and no line resolved by hand.** The work is four commits of code and tests and this one of the notes and report:
- **cd4c76b**, item 7;
- **002fb54**, items 1 and 3;
- **13330c7**, items 2 and 6;
- **ac7ed13**, item 8.

They touch:
- `freesail/physics/strain.py` and `sails.py` (the strain's line, the widened words and what the rate is counted against);
- `freesail/orders/navigation.py`;
- `freesail/evolutions/runner.py` and `scripts.py`;
- `freesail/world/boats.py`, `dealings.py` and `ports.py`, and `freesail/physics/integrate.py` (a comment only);
- `tests/test_lateen_whole.py`, `tests/test_boat_towed.py` and `tests/test_known_truths.py` (7-672).

**The equations are read, not changed:** no load, ratio, factor, rate, timing or drag figure moves. The measures, old beside new, are in `docs/dev/TuningNotes.md`, "Package 90, the lateen hulls' list as it stands: the eight of nudge 60".

Each item and its proof (every pin fails with its mend undone, run so):
1. **The dire warning missed: mended for a cause that ends and comes again.** A part pressed by a cause it was not pressed by at the last tick has that cause's ten minutes begun afresh (`strain._causes_come`).
   - Proof: `test_a_cause_that_ends_and_comes_again_within_ten_minutes_is_warned_for_as_it_comes`, the xebec in 40 kn. She is aback and warned at 601 s, the cause ends, and she is aback again at 701. Old was silent at 701 at 1.15; new warns at 701.
   - **The mast's key with two lateens: mended.** It is marked for the lateen that pulls hardest, not the last in the ship's order of sails. Proof: `test_a_spar_two_lateens_press_is_warned_for_the_one_that_pulls_it_hardest`.
   - **Seen and left, as the lead chose at nudge 56:** within one cause the ten minutes' rule stands. The reader's run, reproduced as nearly as written, kept the xebec's mizzen yard on the bad hand from 613 s to its loss at 1,081 s. It was warned "working" at 1.05 and carried away at 1.86 with no second line, on both sides alike.
2. **The three waits: said.**
   - A furl of a set lateen held aback now waits as a take-in does, since it brails it up first (`LATEEN_BRAILED_FIRST_VERBS`), and says so at the order.
   - A furl behind `trim sails` says it there too.
   - An order to a whole lateen waiting behind other work says what it follows, at the order.
   - Proofs: `test_a_furl_of_a_lateen_held_aback_waits_as_a_take_in_does_and_says_so`, `test_a_furl_behind_trim_sails_of_a_lateen_held_aback_says_its_wait_at_the_order` and `test_an_order_to_a_lateen_waiting_behind_other_work_says_so_at_the_order`.
   - One pin moved, old beside new: nudge 53's take-in behind `trim sails` now says the "will follow" line at the order as well.
3. **The advice: only orders she will take that are measured to bring the load down** (`strain.pressed_reliefs`, said by the strain's line and by the bow's). The three probes were generator-rated, held aback in 30 and 40 kn and on the bad hand in 40 and 50, and each order was set against the same run with no order.
   - **Named:**
     - shift it, both causes: under half the load within a second;
     - box her off, held aback, where she has head yards to brace abox and is not hove to: the polacre and the tartane, under half within a second;
     - take it in, on the bad hand: under half 152 to 170 s on, where with no order it never falls.
   - **Not named:**
     - let fly its sheet: it raises the load on the bad hand (the xebec in 40 kn, her main yard 0.93 to 1.11), and held aback it eases it no more than doing nothing;
     - box her off on the bad hand: the polacre's yards then rise past their load at the order, to 1.28 to 2.10;
     - a take-in held aback;
     - ease off, and the helm's orders.
   - The words, old beside new: aback "let fly its sheet, shift it or box her off" became "shift it" (the xebec, which refuses the box) or "shift it or box her off"; on the bad hand "let fly its sheet or shift it" became "shift it or take it in".
   - Proofs: `test_held_aback_a_lateen_is_eased_by_each_order_its_warning_names` (four cases), `test_on_the_bad_hand_a_lateen_is_eased_by_each_order_its_warning_names` (two) and `test_on_the_bad_hand_the_sheet_let_fly_raises_the_load_and_is_not_named`. Each gives the order and reads the load falling, or rising.
   - Four pins of the old words moved, old beside new.
   - **"0.86 to 0.08"** is nudge 53's own figure ("my reader measured the yard from 0.86 of its rating to 0.08 at once"), which the bow's line's comment quoted. This report never gave a case for it. The nearest measured here is the xebec in 30 kn aback, her fore yard at 0.86: its sheet let fly, 0.52 at 30 s and 0.41 at a minute, as with no order by then; shifted, under half within the second. The comment now gives the measured reliefs.
4. **Clearing for action:** as mended at nudge 53, untouched.
5. **The aftermost lateen in stays, owed in measurement:** 300 tacks a side close-hauled, old the trunk's tip b49ed33d (A1d's ease), new this branch.
   - The polacre in 20 kn: 4 hang, old all miss stays, new all come round.
   - The polacre in 25 kn: 116 hang, old all miss, new all come round.
   - The xebec and the tartane in 12, 16, 20 and 25 kn: never hang, 2,400 tacks the same tick for tick.
   - **None lost against the trunk at any wind**, and the greatest lateen loads are the same both sides.
6. **The haul line names every sail hauled or left, once.** The polacre with her jibs set, `tack ship and leave the lateens`: "Draw jib; trim aft the head sheets and the foresail sheet; draw the mizen on the mast.", where before the foresail was drawn and not named. The pin that held it so moved, old beside new. The lugger's line is as it was.
7. **Truth 7-672's upper band:** under 0.15 of the rating. Measured at the bad-hand factor 2.5, 3.0 and 4.0, the tartane's great yard reaches 0.121, 0.145 and 0.193, so 4.0 now fails where a fifth alone passed it.
8. **The boat in tow:**
   - A boat towed past her own hull speed is said to sheer and ship water, once as she passes it, and her reading says so: "The boat towing too fast for her, sheering about astern on her painter and shipping water; shorten sail to ease her." (JUDGEMENT on the words).
   - The drag figure past hull speed is marked as having no ground, and not changed.
   - Now held by cases: no drag making sternway, and the two timings against `ports.BOAT_HAUL_ALONGSIDE_S` and `BOAT_VEER_ASTERN_S`.
   - Run: clearing for action and anchoring with her boat towed, each as with it on deck.
   - Proofs: `test_a_boat_towed_faster_than_her_hull_speed_is_said_to_sheer_and_ship_water`, `test_making_sternway_her_boat_in_tow_drags_nothing` (two) and `test_a_towed_boats_two_timings_are_the_ports_figures` (two).

**Nothing moves on today's ships:** no committed file has a whole lateen or a towed boat, and every change is keyed to one or the other. Measured before this commit, on 002fb54 to ac7ed13's code:
- the eighteen in gales on items 1 and 3, byte for byte the trunk's run (360 runs, 6,101 events, 1,766 strain warnings);
- A2's harness, 270 runs over every committed ship, byte for byte 0040fda's (3d3841f2's code).

Both run again on this commit's hash with its tiers.

**For the lead:**
- Within one cause, the dire step is still not counted apart (item 1). It is the lead's choice of nudge 56, and is seen again in the reader's run.
- `docs/design/Design-Package90-Engine.md` still quotes the strain's old words ("let fly its sheet or shift it", "let fly its sheet, shift it or box her off"). The design is not this row's to edit.
- Two older things on the trunk:
  - the clear-for-action line says "The boats are out and towing astern" of a boat at the booms, nothing moving her;
  - an order to any other sail waiting behind work is said in its reply alone, never in the log. It is mended here for whole lateens only, so that no committed ship's line moves.

**Checked on this commit:**
- `ruff check` and `ruff format --check` clean;
- no carriage return;
- no new line over 100 characters;
- `python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte.

**The tiers:** the fast and the slow tier whole run on this commit's hash, test by test against 3d3841f2. Its code is 0040fda's: the fast tier is 0040fda's run, and the slow is 40a532e's, which runs the same slow tests on the same code but two entries' comments. The eighteen in gales and A2's harness run again on this hash. The results follow in a section of their own; the commit after this one touches this report alone.

**For the coordinating session:** the eight are this section's commit on `…/pkg-90-lateen`, pushed, its tiers running.

## The lateen hulls' list, its second pass (nudge 76): on `…/pkg-90-lateen2`, items 1 to 4 built and pinned, item 5 waiting for package 127 (2026-11-24)

**The branch:** `…/pkg-90-lateen2`, cut from `…/pkg-90` at **b35aaaba** (the list of eight merged on the trunk at da356b76, by 111b1b5), as the coordinating session asks.
- `…/pkg-90` is still at b35aaaba, and the trunk at 41d1d1bc. Packages 125 to 127 have not landed, so there is nothing more to merge before this hash, and **no line was resolved by hand.**
- The work is one commit of code and tests, **5a467fe**, and this one of the notes and report.
- Its files:
  - `freesail/physics/strain.py` (the widened words);
  - `freesail/orders/navigation.py` (the bow's line);
  - `freesail/combat/hits.py` (the engine track's file, A3's);
  - `freesail/world/boats.py` and `dealings.py`;
  - `tests/test_lateen_whole.py` and `tests/test_boat_towed.py`.

**The equations are read, not changed:** no load, ratio, factor, rate, timing or draw moves. The measures, old beside new, are in `docs/dev/TuningNotes.md`, "Package 90, the lateen hulls' list, its second pass".

1. **"Take it in" is not named on the bad hand:** it eases nothing for two minutes and more (the xebec in 50 kn, her main yard at 1.57 to 1.60 for 169 s). The dire line names only what eases at once.
   - Old "shift it or take it in"; new "shift the mainsail".
   - Proof: `test_on_the_bad_hand_a_lateen_is_eased_at_once_only_by_the_order_its_warning_names`. The shift eases at once and is named; the take-in holds the yard over 1.5 for two minutes and is not named. It is the old pin moved, old beside new.
2. **The reliefs are orders she takes word for word.** They were "shift it" and "shift them", which she refused ("There is no such part as the them"). Now they are "shift the mainsail", "shift the mizen or box her off", and in the bow's line "shift the foresail and the mizen and the mainsail".
   - **A lateen warned while its own shift waits for hands** is told so, and what the hands are at: "...: its shift waits its turn, the hands shifting the mainsail.", the xebec's mizen at 1.65 behind her foresail's and mainsail's shifts. Before, "shift it or take it in".
   - Proof: `test_a_lateen_whose_shift_waits_for_hands_is_told_so_not_to_shift_it`. The old words' pins moved, old beside new: five tests, eight cases (the bow watch's line, the bow's line, the gale's bad hand, the breeze's aback, and the four reliefs aback).
3. **A boat towed astern stove by a shot is cut adrift,** in tow no longer, her drag gone, and her reading says so: "The boat is stove by a shot as she tows astern; she fills, and her painter is cut.". The draw is as it was, and a boat on the booms is stove there as before.
   - Proof: `test_a_boat_towed_astern_stove_by_a_shot_is_cut_adrift_not_on_the_booms`, through `hits._deck_hit` itself.
4. **The three pins:**
   - the hunt scenario (aback to the bad hand to aback, never without a cause between: warned at 601, 611 and 641 s), `test_a_cause_that_turns_to_another_and_back_is_warned_for_each_time_it_comes`;
   - boxing off not offered hove to, `test_hove_to_she_is_not_offered_boxing_off`;
   - the towed boat's line at its two figures and her hull speed, `test_a_boat_towed_too_fast_is_said_at_her_hull_speed_and_again_only_under_nine_tenths`.
5. **The dire step within one cause waits for package 127's rule,** as the lead asks; not built here. It does not hold items 1 to 4.

**Each pin fails with its mend undone**, run so, seven faults:
- the reset only from no cause;
- the box offered hove to;
- the re-arming at eight tenths;
- the stove words as before;
- the stove boat kept in tow;
- the waiting shift unsaid;
- the take-in named again.

The lens (`test_lateen_whole`, `test_boat_towed`, `test_knowledge`, `test_strain`, the combat and action files, `test_probes_90`, `test_rig_words`, `test_settee`, `test_evolutions`, `test_lateen`): 727 passed.

**For the lead, beyond this row:**
- "shift the lateens" wants a `lateens` group in a lateen hull's own file, as "the jibs" is (`groups:`, the generator's).
- A list with commas is the order parser's, for every order on every ship.
- The runner's in-turn line, "Shifting the fore lateen, main lateen and mizzen lateen: not hands enough for all at once; the watch takes the sails in turn.", names the parts where the warnings name the sails, and is every ship's line. It is left as it is.

**Checked on this commit:**
- `ruff check` and `ruff format --check` clean;
- no carriage return;
- `python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte.

**The tiers:** the fast and the slow tier whole run on this commit's hash, test by test against b35aaaba's code, which is 111b1b5's: its fast tier is the l72t run of 111b1b5 and its slow likewise. The eighteen in gales and A2's harness run on it too, since `strain.py` moves. The results follow in a section of their own; the commit after this one touches this report alone.

**For the coordinating session:** the branch to watch is **`…/pkg-90-lateen2`**, this section's commit, pushed, its tiers running.

## The lateen hulls' list, its third pass (nudge 77): on `…/pkg-90-lateen3`, items 1, 3, 4 and 5 built and pinned; item 2 waiting for package 127 (2026-11-24)

**The branch:** **`…/pkg-90-lateen3`**, cut from `…/pkg-90` at its tip **86fa56d3** (the trunk at 86fa56d3, the second pass merged there at 474eff8b), as the coordinating session asks.
- `…/pkg-90` is still at 86fa56d3, and the trunk at b547cf88 by one record of docs. **Packages 125 to 127 have not landed**, so there is nothing to merge before this hash, and **no line was resolved by hand.**
- The work is one commit of code and tests, **64d45bf**, and this one of the notes and report.
- Its files:
  - `freesail/world/boats.py` and `dealings.py`;
  - `freesail/evolutions/scripts.py`, `runner.py` and `action_scripts.py` (the engine track's);
  - `freesail/physics/strain.py` (the widened words);
  - `freesail/orders/navigation.py` and `orders/grammar.py` (the shift of a whole lateen hull, the engine track's lateen rows);
  - `tests/test_lateen_whole.py` and `tests/test_boat_towed.py`.

**The equations are read, not changed.** The measures, old beside new, are in `docs/dev/TuningNotes.md`, "Package 90, the lateen hulls' list, its third pass".

1. **A towed boat stove and cut adrift is lost by the lost road** (`boats.stove_in_tow`, `lose_boat`): sent, laid out and gone to by nobody till the yard replaces her, and said so.
   - **The kedge refused no lost boat at all** (`LayOutKedgeScript.check`), on any ship: mended at the cause.
   - `clear for action` no longer says a lost boat is out and towing astern.
   - Proofs: `test_a_boat_towed_astern_stove_by_a_shot_is_cut_adrift_not_on_the_booms` (now with the three orders refused and the line of her loss) and `test_clearing_for_action_her_boat_lost_says_no_boat_out`.
2. **A spar lost while its shift waits:** the dire step, by package 127's rule when it lands, as the lead asks. **Not built; 127 has not landed.** Items 1, 3, 4 and 5 do not wait for it: the lead to say whether they go alone.
3. **A relief that waits behind work in hand is said to wait:** "...: shift the mainsail or box her off when the hands are done trimming the mainsail." (the tartane: her shift begun 182 s and her box 82 s after the order).
   - **Coming to, the box is neither offered nor taken:** "She is heaving to; she will not box off while she comes to.". It was taken, and did nothing. **The refusal is every ship's,** the box having done nothing so on any.
   - Proofs: `test_a_relief_that_waits_behind_work_on_its_sail_is_said_to_wait` and `test_coming_to_she_is_neither_offered_nor_given_boxing_off`.
4. **Pins:**
   - "waits its turn" not said while her own shift runs, and the hands named shifting, not waiting: `test_waits_its_turn_is_said_only_while_her_own_shift_waits_and_names_the_hands_shifting`;
   - the `towed` key, in the stove case above;
   - two towed boats: `test_of_two_boats_towed_each_is_in_tow_and_one_stove_leaves_the_other`.
5. **The bow's line in her sails' order, a seaman's list, and the order taken as said:** "the foresail, the mainsail and the mizen are aback against their masts; shift the foresail, the mainsail and the mizen.", and "shift the foresail, the mainsail and the mizen" taken (a whole lateen hull's `shift` alone reads a comma list).
   - "shift it when you will" names its sail.
   - Proof: `test_the_bows_list_in_her_sails_order_is_taken_as_said`.
   - Three pins of the old words moved, old beside new: the stern's line, the bow's, and the bow's with the mizen on its mast.

**Each pin fails with its mend undone**, run so, eight faults:
- the stove boat not lost;
- the kedge with a lost boat;
- the box taken coming to;
- the box offered coming to;
- the list out of order;
- the comma list refused;
- the held sail unsaid;
- the boats said out though lost.

The lens (the lateen, boat, knowledge, strain, combat, action, grammar, orders, ports, evolutions, probes and rig-words files): 1,589 passed.

**For the lead:**
- Two of these reach past a lateen hull, each mended at its cause:
  - the kedge's refusal of a lost boat;
  - the box refused while a heave-to or a lie a-try is in hand.
- No committed file has a whole lateen or a towed boat, and the gales and the harness below are run to show their lines unmoved.

**Checked on this commit:**
- `ruff check` and `ruff format --check` clean;
- no carriage return;
- `python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte.

**The tiers:** the fast and the slow tier whole run on this commit's hash, test by test against 86fa56d3's code, which is b88f3bc's: its tiers are the l76t runs of b88f3bc. The eighteen in gales and A2's harness run on it too. The results follow in a section of their own; the commit after this one touches this report alone.

**For the coordinating session:** the branch is **`…/pkg-90-lateen3`**, this section's commit, pushed, its tiers running. Item 2 waits for package 127.

## The third pass's changes on ships in the game, declared (nudge 79): old beside new on every committed ship, by a player's orders (2026-11-24)

**The lead's word (nudge 79):** the third pass comes whole, after package 127, as one hash. Until 127 lands, this declaration is the work.
- Two of its mends reach today's ships: the kedge refused with her boat lost, and the box refused while she comes to.
- A third follows from the first: `clear for action` with her boat lost.

Each is declared here as a change on ships in the game, with every other difference a player or a seat is served.

**Mended while measuring, before any hash:** the commit after 5b122eb (its tiers run, and kept as the record of 5b122eb).
- **The box's refusal now counts only a heave-to or lie a-try already begun.** One given and still waiting may fail its own check, and a box behind it is wanted then. Measured on the merchant brig, whose `lie a-try` waits behind her sail and fails 114 s on with her main topsail not set: her box was carried out on the old side, and was refused at the order by 5b122eb. It is carried out again now.
- **Where she has no head yards, the refusal gives that reason**, as the box itself would. The lugger: "She has no head yards to brace abox.", not "She is heaving to".
- **The boat lost is named as her file names her**, as the orders refused say it: "the launch lost", not "the boat lost".

**How measured** (`n77/declare.py` in the session's scratch). Every committed ship file was run, old the trunk's code at 86fa56d3, new this branch. Each case:
- **kedge:** at anchor in Carrick Road (the ports' tests' start), `cut the boat adrift`, then `lay out a kedge`, 900 s;
- **box:** at sea in 15 kn, plain sail set and settled 600 s, `heave to`, then at once `box her off`, 900 s;
- **try:** the same with `lie a-try` first;
- **clear:** at sea as above, `cut the boat adrift`, then `clear for action`, 1,200 s.

Every reply and every line after the first order is compared.

**1. A lost boat lays out no kedge.** 13 ships moved, every one with a boat. The five boats' own files carry no boat to lose and cannot anchor there, the same both sides.

| A player's orders | Before | Now |
|---|---|---|
| `cut the boat adrift`, then `lay out a kedge` (the frigate) | "Order: lay out a kedge."; "Hoist out the launch; the kedge and a hawser into her."; 695 s, "The launch away with the kedge over her stern, paying out the hawser toward SW by S."; 775 s, "The kedge let go from the launch ninety fathoms to the SW by S.": the boat cut adrift laid it out | "Order not carried out ('lay out a kedge'): the launch is lost: cut adrift on the 10th" |
| the same, the other twelve | each as the frigate's, by her own boat's name (the bilander's and the hermaphrodite brig's long-boat, the cutter's boat, ...) | each refused so, by her boat's name |

**2. A box given while she comes to is refused at the order.**
- `heave to` then `box her off` moved on 9 ships: the brig, the cutter, the frigate, the hermaphrodite brig, the lugger, the razee, the 74, the 64 and the smack.
- `lie a-try` then `box her off` moved on 4: the hermaphrodite brig, the razee, the 74 and the 64.
- On the rest (9 for the heave-to, 14 for the lie a-try) the two sides are the same: her heave-to or lie a-try is refused, or waits to begin, and the box behind it is taken and carried out, or refused, as before.

| A player's orders | Before | Now |
|---|---|---|
| `heave to`, then `box her off` (the frigate) | "Order: box her off."; 172 s, "Could not box her off: She is hove to; fill away first, or wear." | "Order not carried out ('box her off'): She is heaving to; she will not box off while she comes to." |
| the same, the lugger | "Order: box her off."; 82 s, "Could not box her off: She has no head yards to brace abox." | "Order not carried out ('box her off'): She has no head yards to brace abox." |
| `lie a-try`, then `box her off` (the 74) | "Order: box her off."; 280 s, "Could not box her off: She is hove to; fill away first, or wear." | refused at the order as above; and **one line more:** "Piped down; the starboard watch has the deck." at 280 s, as she lies a-try with no box waiting on her hands |

Of the box cases that moved, the box did nothing on any of them on the old side: each was taken and failed later. Nothing she does moves but that.

**3. `clear for action` with her boat lost.** 13 ships moved, on the one line of the boats:

| | Before | Now |
|---|---|---|
| the bilander (one boat) | "The boats are out and towing astern; the ship is clear." | "The ship is clear; the long-boat is lost." |
| the brig (her launch lost, others left) | the same | "The rest of her boats are out and towing astern, the launch lost; the ship is clear." |
| the other eleven | the same | each as the brig's, by her boat's name |

Every tick is the same; the line alone moves. That the line says the boats towing astern of boats left on the booms is the trunk's, older, and the lead's.

**Every other difference a player or a seat is served:** none on a committed ship.
- The catalogue of evolutions a seat is served (`agents/tools._evolution_text`): all 113 entries byte for byte.
- No data file moves.
- The rest of the third pass is keyed to a whole lateen or a towed boat, which no committed file has:
  - the strain's words;
  - the bow's and the stern's lines;
  - a `shift` order reading a list with commas, on a hull with a whole lateen alone;
  - a towed boat stove and lost.
- The eighteen in gales and A2's harness run on the hash with its tiers, as on every hash.

**Pinned** (each run against its fault):
- `test_on_a_committed_ship_a_lost_boat_lays_out_no_kedge` (the frigate);
- `test_on_a_committed_ship_clearing_for_action_with_her_boat_lost` (the brig);
- `test_on_a_committed_ship_boxing_off_while_she_comes_to_is_refused_at_the_order` (the frigate, the lugger and the 74);
- `test_a_box_behind_a_lie_a_try_that_fails_its_own_check_is_still_carried_out` (the merchant brig).

**The tiers of 5b122eb** run now and are kept as its record. The hash sent comes after 127, merged through `…/pkg-90`, with item 2 by 127's rule, and is tiered whole on its own exact hash.

**For the coordinating session:** the declaration is this section's commit on `…/pkg-90-lateen3`, pushed. Item 2 waits for 127, which I am told of when it is on `…/pkg-90`.

## The record of 5b122eb (nudges 77 and 79): its tiers, kept; not the hash to send (2026-11-24)

5b122eb (the third pass as first reported) was tiered whole before the lead's word that the pass comes as one hash after package 127. Its tiers are kept here as its record. The hash sent comes after 127 and is tiered on its own.

The runs are against 86fa56d3, whose code is b88f3bc's, so its runs are b88f3bc's:
- **Fast tier whole:** 9,011: 9,002 passed, 8 skipped, 1 xfailed, **0 failed** (1 h 17 min, the declaration's runs beside it).
  - Every one the same outcome, none gone.
  - **6 new, all passed**, the third pass's own: `tests/test_lateen_whole.py` 4 and `tests/test_boat_towed.py` 2.
- **Slow tier whole:** 569: 558 passed, 11 xfailed, **0 failed** (1 h 20 min 48 s), every one the same outcome.
- **The eighteen in gales:** 360 runs, byte for byte.
- **A2's harness:** 270 runs, byte for byte.

4ec821b, after it (the declaration and its three mends), is not tiered: its code moves again with 127's merge, and the tiers run on that hash.

## The third pass whole, with package 127 (nudge 83): `…/pkg-90` merged at e87714d7, item 2 by 127's rule; the hash 801c309, tiered whole against e87714d7 (2026-11-27)

**The hash to send: 801c309** on **`…/pkg-90-lateen3`**, pushed. **The commit after it touches this report alone.** It is two commits on fed9e3a (the record of 5b122eb):
- **d73a4bd**, the merge of `…/pkg-90` at **e87714d7** (package 127 on the trunk at 572133ac); its parents fed9e3a and e87714d7.
- **801c309**, item 2 by 127's rule: its pin, two pins moved, and the notes (`docs/dev/TuningNotes.md`, "Package 90, the lateen hulls' list, its third pass with package 127").

Old, everywhere below, is **e87714d7**, the merged trunk's code.

**The lines resolved by hand in the merge:**
- **`docs/dev/TuningNotes.md`**, the one conflict git found: both sides added sections at the end. Each is kept whole, the third pass's first and 127's after it, with one blank line before "## Package 127: words and waits on today's ships".
- **`freesail/evolutions/action_scripts.py`**, merged by git with no conflict, but holding two `_boats_cleared_words`: 127's, and the third pass's own at the end of the file.
  - The third pass's is removed. Her lost boat is folded into 127's one function: left out of the boats griped or towing, and said lost by her file's name.
  - `_lost_boat` is added beside it. It is guarded for a ship with no World about her, which 127's truth 7-786 passes.
- **`freesail/evolutions/runner.py`**: `heave_to_in_hand` imported beside 127's names.
- **`tests/test_boat_towed.py`**: the two clearing pins moved to 127's words, old beside new in each pin's comment.
  - `test_clearing_for_action_her_boat_lost_says_no_boat_out`
  - `test_on_a_committed_ship_clearing_for_action_with_her_boat_lost`

**Taken by git from 127's side, not by hand:** the list's branch for an order to a whole lateen waiting its turn (nudge 60's item 2, said at the order and notable) is gone in the merge. 127 had replaced it on the trunk with its `TURN_WAIT` line, said for every order and routine. The notes at 801c309 call it "the third pass's own branch". It is the list's first pass's, and is corrected here.

**The equations are read, not changed.**

**What 127 brings, item by item:**

1. **A wait is said once, routine, and marked (`TURN_WAIT`).** Item 3's "when the hands are done trimming the mainsail" is a clause of the strain's warning. The strain's count rules it (`warning_due`), as every strain warning is notable. It is not a wait note: it is not marked, and neither signals nor ground tackle take it back. The order then given says its own wait by 127's road. The tartane in 40 kn, her lateens put on the bad hand while her watch is at her trims:
   - **Unordered:** at 726 s, 1.51, "Main lateen yard bending like a whip, the mainsail aback against the mast; she will carry it away: shift the mainsail or box her off when the hands are done trimming the mainsail." (old: "... shift the mainsail or box her off.").
   - **The shift and the box ordered at 640 s and 641 s:** each wait is said once, routine and marked:
     - "'Shift the mainsail' will follow 'trim the mainsail', which the hands are still at."
     - "'Box off' will follow 'trim the mainsail', which the hands are still at."
   - **The warning at 726 s** then says "...: its shift waits its turn.", and the shift begins at 812 s.
2. **A take-in or a furl countermanding a setting in hand is said notable.** This is 127's own code (`verbs._countermand_the_set`), and the third pass touches no line of `orders/verbs.py`. It was measured on the lateen probes, old beside new, the same line for line:
   - **The xebec, `take in the mainsail` with her mainsail half set:** "Belayed setting the mainsail; the mainsail left loosed and hanging from the yard." (notable). It is then brailed in from where it is: "Took in the mainsail; brailed up to its yard."
   - **The xebec, `furl the foresail`, and the tartane, `take in the mainsail`, with the setting waiting:** "Belayed setting the foresail; the foresail left furled." and "Belayed setting the mainsail; the mainsail left furled.", each the order's own reply and notable.
   - **Inside `shorten sail`:** no lateen hull's shorten sail takes in a lateen, so it has nothing of the lateen's to countermand. The polacre's group is the studdingsails and the flying jib taken in, and the main topsail reefed. It is the same both sides.
3. **Item 2, a spar lost while its shift waits: the dire step by 127's rule.** A whole lateen's cause is counted by `strain.warning_due`, as every part is: one warning a part and its cause in ten minutes, and the dire one said whatever lesser one came within them (`last_dire_s`). A cause that comes again begins its dire count afresh (`_causes_come`). At e87714d7 the cause kept its own old rule (the lead's choice at nudge 56), and 127 left it so.
   - **The xebec in 40 kn,** the wind through her bow, her sheets let fly onto the bad hand, the wind then to 56 kn: her mizzen yard is warned "working" at 1.05 at 613 s.
     - Old: nothing more, and carried away at 1,080 s.
     - New: "The mizzen mast and lateen yard bending like whips, the mizen lying on the mast; she will carry them away: shift the mizen." at 1.77 at 701 s, then carried away at 1,080 s as before. **No load moves.**
   - **The pin:** `test_within_one_cause_a_yard_risen_to_dire_is_warned_before_it_goes`.
   - **One pin moved, its two cases,** old beside new in its docstring: `test_on_the_bad_hand_a_lateen_is_eased_at_once_only_by_the_order_its_warning_names`. The xebec's main yard, warned at once at 1.28, is now warned dire as it passes 1.5 within the same cause. Before, nothing was said till the ten minutes were out.
   - **Run against its fault** (the cause's old rule put back in `_warn`): all three fail.
   - **Not pinned: the dire count begun afresh when a cause comes again** (`_causes_come`'s one added line). With it removed, `tests/test_lateen_whole.py` passes whole, 279. It matters where a cause said dire gives way to another and comes back within the ten minutes. Measured on the probe after the tiers began, on the hash and with the line removed (`n83/seqsev.py` in the session's scratch):
     - **The case:** the xebec in 50 kn, her lateens on the bad hand at 600 s, the wind eight points through her bow at 620 s and back at 660 s.
     - **Where both agree:** every yard is warned dire "lying on the mast" at 601 s to 604 s, then dire "aback against the mast" at 621 s, then "working ... lying on the mast" again at 688 s to 690 s.
     - **On the hash:** at 715 s the three yards are warned "bending like a whip ... lying on the mast; she will carry it away" at 1.51.
     - **Without the line:** nothing more, the yards at 1.57 to 1.60 to the run's end at 900 s.
     - No spar is lost in either, and no load moves.

     **For the lead:** a pin of this case in the next hash, if wanted. It is not added here, so that the hash tiered is the hash sent.
4. **The boats' line of `clear for action`, in 127's words.** "The boats griped fast on the booms; the ship is clear." for a ship, and "The boat is clear." for a boat. The lost boat's clause follows them.
   - **A ship with boats on the booms and one lost** (the brig, her launch cut adrift): **"The boats griped fast on the booms; the launch lost; the ship is clear."**
   - Her one boat lost (the bilander): "The long-boat lost; the ship is clear."
   - The tartane probe, her towed boat stove, her punt on the booms: "The punt griped fast on the booms; the boat lost; the ship is clear."
5. **The convoy of six's privateer, a cable nearer:** no run of mine uses the convoy of six (the gales, the harness, the declaration, the probes). In the tiers, `test_known_truths` and `test_the_ship_herself` use her, the same both sides, the base carrying her where 127 put her.

**The declaration's table 3, restated on the merged tree.** The case: `cut the boat adrift`, then `clear for action`, at sea in 15 kn. Old is e87714d7, new 801c309. 13 ships moved, every one with a boat, on the one line of the boats and at the same second:

| Ship | Old (the merged trunk) | New |
|---|---|---|
| the brig, the frigate, the razee, the 74, the 64 | "The boats griped fast on the booms; the ship is clear." | "The boats griped fast on the booms; the launch lost; the ship is clear." |
| the hermaphrodite brig, the privateer schooner, the topsail schooner | the same | "The yawl griped fast on the booms; the long-boat lost; the ship is clear." |
| the merchant brig | the same | "The jolly boat griped fast on the booms; the long-boat lost; the ship is clear." |
| the cutter | the same | "The punt griped fast on the booms; the boat lost; the ship is clear." |
| the bilander (one boat) | "The long-boat griped fast on the booms; the ship is clear." | "The long-boat lost; the ship is clear." |
| the lugger, the smack (one boat) | "The boat griped fast on the booms; the ship is clear." | "The boat lost; the ship is clear." |

On the old side, a boat cut adrift is still said to be griped fast on the booms, though she is gone. Every tick is the same; the line alone moves.

**Checked on 801c309:**
- `ruff check` and `ruff format --check` clean;
- no carriage return in the diff from e87714d7;
- no line of the diff's Python over 100 characters;
- `python tools/gen_ships.py <scratch>`: 18 of 18 byte for byte.

**The tiers, whole on 801c309, test by test against e87714d7** (each run in a worktree of its own exact hash):
- **Fast tier:** 9,051: 9,042 passed, 8 skipped, 1 xfailed, **0 failed** (59 min 36 s). The base: 9,038: 9,029 passed, 8 skipped, 1 xfailed (1 h 0 min 27 s).
  - Every test of the base is there with the same outcome, and none is gone.
  - **13 new, all passed**, the third pass's own: `tests/test_lateen_whole.py` 9 and `tests/test_boat_towed.py` 4. They are the third pass's first pins (6), the declaration's (4 tests, the box's in 3 cases), and item 2's.
- **Slow tier:** 571: 560 passed, 11 xfailed, **0 failed** (1 h 6 min 45 s), and the base the same (1 h 7 min 33 s). Every one has the same outcome; none is new or gone.
- **The eighteen in gales:** 360 runs, **byte for byte**. That is 6,532 events and 64,800 part samples: 1,973 strain warnings, 412 sails blown out, 47 spars carried away and 4 lines parted, each the same.
- **A2's harness:** 270 runs, **byte for byte**.

**The declaration's three changes, measured again: old e87714d7 (the merged trunk) beside new 801c309** (`n77/declare.py`, every committed ship in each case, as at 86fa56d3). Of 72 cases, 33 are the same and **39 moved, the same ships as at 86fa56d3**: the kedge 13, the box 9, the lie a-try 4, and the clearing 13. Each moved case was read line by line, and each moved only as follows.
1. **A lost boat lays out no kedge** (13 ships, every one with a boat). Old: "Order: lay out a kedge.", then the boat cut adrift hoisted out with the kedge. On ten she laid it out within the 900 s, "The kedge let go from the launch ninety fathoms to the SW by S." (the frigate); on three she was still at it. New: "Order not carried out ('lay out a kedge'): the launch is lost: cut adrift on the 10th", by her boat's name.
2. **A box given while she comes to is refused at the order:**
   - `heave to` then `box her off`: 9 ships, the same nine as at 86fa56d3.
     - Old: "Order: box her off.", then 127's "'Box off' will follow 'heave to', which the hands are still at." at 2 s, then "Could not box her off: She is hove to; fill away first, or wear." (the frigate, 172 s; the lugger "She has no head yards to brace abox.", 82 s).
     - New: refused at the order, "She is heaving to; she will not box off while she comes to." (the lugger: "She has no head yards to brace abox.").
     - **127's wait line goes with the box:** the old side says one line more than it did at 86fa56d3, where that wait was not said.
   - `lie a-try` then `box her off`: 4 ships, the same four.
     - The same as above.
     - On each of the four, one line more: "Piped down; the starboard watch has the deck.", as she lies a-try with no box waiting on her hands (the 74, at 280 s).
3. **`clear for action` with her boat lost:** table 3 above.

Nothing else moved in any case: every other reply and line is the same.

**For the coordinating session:** the hash to send is **801c309** on **`…/pkg-90-lateen3`**, tiered whole above. The commit after it, this section's, touches this report alone. One thing waits on the lead's word: a pin for the dire count begun afresh (item 3 above), in the next hash if wanted.

## After the staged third pass (nudge 84): the dire count's pin and carried fault 24, built above 5cffbfe; the hash held for the reader's report (2026-11-27)

**The staged hash is untouched:** 801c309, with its report at 5cffbfe. The work below is above them on **`…/pkg-90-lateen3`**, pushed. **It is not a hash to send:** it is held until the reader's report on 801c309 comes back, so that its list and these go together, `…/pkg-90` merged again before the hash.

**The commits:**
- **8dd313b**, the merge of `…/pkg-90` at **939de7d6** (the Diana). The one line resolved by hand is the notes', `docs/dev/TuningNotes.md`: each side added sections at the end, and each is kept whole, the Diana's beside the third pass's (every line of both sides in it).
  - **Its message is wrong in one word:** it names package 126's second part, which 939de7d6 does not hold.
  - The Diana's, the lateen work's and the rig words' tests run on the merge: 544 passed.
- **becaedb**, carried fault 24, the ships' class words: the mend, and three pins.
- **ab809fe**, the pin of the dire count begun afresh, and the notes for both (`docs/dev/TuningNotes.md`, "Package 90, after the staged third pass").

**1. The dire count begun afresh when a cause comes again** (`strain._causes_come`, 801c309's line; the lead's yes at nudge 84): `test_a_cause_given_way_and_come_again_is_warned_dire_again_within_the_ten_minutes`.
- **The case:** the xebec in 50 kn, her lateens on the bad hand, the wind eight points through her bow 20 s on, and back 40 s after.
- **On 801c309:** the main yard is warned dire "lying on the mast; she will carry it away" as it passes 1.5 again.
- **With the line removed:** the test fails, the yard warned "working" alone.

**2. Carried fault 24, the ships' class words** (`readings.ship_class_words`), mended at the cause for every file. **Words alone:** nothing a ship does moves. It is the reading's few lines: in `readings.py`, 25 in and 9 out with the docstring and comments, about 15 of them code, in `ship_class_words` and `ship_words`.
- **Her name is taken out with the "HMS" that goes with it.** Before, only her name went, and "HMS" was left at the head.
- **Only a leading article is made small**, where any leading capital was ("hMS"). A class that opens with a word of its own keeps it and is given its article: "a Spanish xebec ..." (no committed file has one).
- **A first clause naming her and her state, and no class, is read past to her class:**
  - the class after its comma: "HMS Indefatigable as built, a 64-gun ship ..." gives "a 64-gun ship ...";
  - or else the next clause's, after its colon: "HMS Indefatigable as razeed, 1795: the Ardent-class 64 of 1784 cut down to a frigate ...".
- **"the" before a possessive is kept**, where it was made "a" ("a Navy's smack"). An "a" made from "the" before a vowel is "an".
- **"the Navy's" goes where she is not a King's ship, as "H.M." does** (`readings.ship_words`). The smack out of Falmouth is a merchantman.

| Ship | Old (939de7d6) | New |
|---|---|---|
| the razee | "hMS as razeed, 1795, ship-rigged" | "an Ardent-class 64 of 1784 cut down to a frigate by the Navy Office's draught of September 1794, ship-rigged" |
| the 64 | "hMS as built, a 64-gun ship of the Ardent class" | "a 64-gun ship of the Ardent class" |
| the 74 | "hMS a 74-gun ship of the Arrogant class" | "a 74-gun ship of the Arrogant class" |
| the smack | "a Navy's smack" | "the Navy's smack" |
| the smack out of Falmouth (`smack-falmouth`), the ship reading | "The ship: Culloden, a Navy's smack; a merchantman of Britain." | "The ship: Culloden, a smack; a merchantman of Britain." |

- **The other ten committed ships' class words are the same, byte for byte**, the Diana's among them. Of the 49 committed scenarios' ship sentences, only the smack's moves.
- **For the lead, what the razee's words now say:** a class, but long, the clause after her note's colon whole to its parenthesis. A shorter one ("an Ardent-class 64 cut down to a frigate") needs her note's first clause written so, at her generator (`tools/ships/indefatigable.py`), or a rule I would rather not guess. It is the lead's to say.
- **The pins:**
  - `test_every_committed_ships_class_words_read_as_her_class`, over every committed ship file, after the Diana's doubled-article test: an article or "H.M." at the head, no word made small at it, no article before a possessive, none doubled; and the four by their words.
  - `test_a_class_opening_with_a_name_of_its_own_keeps_its_capital_and_takes_an_article`.
  - `test_the_navys_smack_under_a_merchants_papers_is_a_smack`.
  - **Each of the mend's eight parts, undone, fails one of them.**
- The files that read the ship's words run on becaedb: `test_the_ship_herself`, `test_diana`, `test_neufchatel`, `test_bilander`, `test_subtypes`, `test_company_moved`, `test_boat_director`, `test_in_world`, `test_readings`, `test_indefatigable` and `test_bellerophon`, 704 passed.

**Checked on ab809fe:** `ruff check` and `ruff format --check` clean.

**Next:** the reader's list, when it comes, then `…/pkg-90` merged again, then the hash, tiered whole against a base on the merged tree, with the eighteen (now nineteen, the Diana's file among them) in gales, A2's harness and the declaration measured again.

**For the coordinating session:** nothing here is the hash; the hash is held as asked.

## Where the fourth pass stands (nudge 95): its hash 4e32dec, its tiers running (2026-11-28, 09:10 UTC)

**The hash to send will be 4e32dec** on **`…/pkg-90-lateen3`**, pushed. **This commit, and each after it until the full report, touches this report alone.**

**What 4e32dec holds:**
- **e2a7f62**: nudge 86's list (the box that saves her where it did, the "Piped down" declared truly, the kedge's "; a new one is the yard's", and my word on the one-boat model, which I mean to stay), with all before it: the `_causes_come` pin (ab809fe), fault 24 (becaedb), the razee's note at her generator (fd2722a), and the merges 8dd313b and 5bf87b9. Nothing more.
- **`…/pkg-90` at a174cca2 merged**, as nudge 95 asks (the trunk at 962c5569: A9 and the viewer's V1 and V2). Only `docs/dev/TuningNotes.md` was resolved by hand, each side's sections kept whole: the fourth pass's four and the viewer's one. Ruff is clean on the merged tree, and the generator writes 19 of 19 byte for byte. The branch's tip past a174cca2, 8a95cb6, adds a playtest preview's README alone and is not merged.

**Why no report since e2a7f62.** Its tiers against 93cf624c were begun, and these finished:
- both fast tiers: 9,219 tests beside 9,198, outcome changed 0, the 21 new all passed;
- the base's slow tier: 593 passed, 11 xfailed;
- `tests/test_mends_126.py --slow` on e2a7f62 itself: 45 passed, truth 7-779-b's 28 cells among them, so its 19 declared exceptions held exactly.

But the container was reclaimed while the session sat idle, and the hash's slow tier was lost each time. Then nudge 95 moved the base. Those results are informative now, not the tier.

**Now running** (each step resumable):
- the fast and the slow tier whole on a174cca2 and on 4e32dec, test by test;
- the hash's slow tier with the reach tracer watching. It observes and changes nothing, and names the slow files the change reaches, file by file. `tests/test_mends_126.py --slow` runs among it;
- the nineteen in gales, A2's harness, and the declaration measured again with the corvette among the files.

The full report comes when they end, under its own heading.

**Then the served step** (nudges 88 and 90), its own hash on `…/pkg-90-served`. It is built (162bb5f, f977ad6, 764cf7c, abcb50a): the towed boat served, the lateen's change in a manoeuvre served, `_square_foot_m` at one datum, and the tréou and the great lateen taking each other in. Its proof on 6c29d1d: today's nineteen files' graph and snapshot are byte for byte the same through rest, a tack, a wear and a box off, 6,916 readings. It will be merged with `…/pkg-90` and tiered after this.

**Found since, on e2a7f62 and not carried in it:** a towed boat cut adrift at home is kept in tow, her drag on the ship. It is A4's fault, it reaches no committed file, and it is mended in the served step (162bb5f).

## The engine track taken over (2026-11-28, 10:25 UTC): both branches read in and checked; what runs now

**A new builder has the engine track**, on a fresh machine, the owner's start of 2026-11-28. The last machine ran out; everything of it was pushed. Lost with it: its unfinished test runs, and its scratch scripts outside the tree (A2's harness, the eighteen-in-gales run, `n77/declare.py`). **The three scripts are rebuilt from this report's own descriptions**, as faithfully as I can, and each result below says it is from the rebuilt script.

**Both branches checked:**
- **`…/pkg-90-lateen3`** at **050f8114** (this report alone), its parent **4e32dece**: the fourth pass, the hash to send. Its parents are e2a7f62 and a174cca2.
- **`…/pkg-90-served`** at **db499555**, the served step merged with `…/pkg-90` at a174cca2.
- **`…/pkg-90`** is at **8a95cb6**, one commit past a174cca2: the preview's README alone. **It is not merged into the fourth pass**, so the hash tiered stays the hash sent. It is merged into the served step when that step comes.

**The coordinating session's news of nudge 96 is received:** the fourth pass is staged on the trunk at 962c5569, and the cloud's run 189 is on it. Nothing in this section moves 4e32dece's code.

**Running now, in this order** (each in its own worktree of its exact hash, in shards with their own junits, results written to files as they go):
1. **The fast tier whole** on 4e32dece and on a174cca2, compared test by test.
2. **`tests/test_mends_126.py --slow`** on 4e32dece (truth 7-779-b and its declared exceptions).
3. **The three rebuilt proofs, old a174cca2 beside new 4e32dece:** the nineteen committed files in gales, A2's harness, and the declaration's cases (nudge 79's four, and nudge 86's failing heave-to with the corvette among the files).
4. **The slow tier whole** on both, and the slow files the change can reach, named file by file.
5. **The checks:** ruff and `ruff format --check` (ruff 0.15.8, the project's pin), LF only, no Python line over 100 characters, `python tools/gen_ships.py <scratch>` 19 of 19.

**Then** the full report of 4e32dece under its own heading, and after it the served step to its own hash.

## The fourth pass's three proofs (nudge 96): the nineteen in gales, A2's harness and the declaration, old a174cca2 beside new 4e32dec; `test_mends_126.py --slow` passed; the tiers running (2026-11-28, 11:40 UTC)

**The hash is 4e32dec** (4e32dece36ff) on **`…/pkg-90-lateen3`**, pushed. Its code is as the last builder left it: nothing in it is changed. **The commits after it touch this report alone** (050f811, d7c2906 and this one). **The hash is reported with its tiers, in the next section**, as the coordinating session's nudge 96 asks. This section gives the three proofs now, so that they need not wait on the tiers. It is **e2a7f62** with **`…/pkg-90` at a174cca2** merged (the trunk at 962c5569: A9, and the viewer's V1 and V2):
- e2a7f62: nudge 86's list (the box that saves her where it did, the "Piped down" declared truly, the kedge's "; a new one is the yard's", and the one-boat model, which stays);
- with all before it: the `_causes_come` pin (ab809fe), fault 24, the ships' class words (becaedb), the razee's note at her generator (fd2722a), and the merges 8dd313b and 5bf87b9.

**Old, everywhere below, is a174cca2**, the merged trunk's code. Each run is from a worktree of its own exact hash. `…/pkg-90` at 8a95cb6 (the preview's README alone) is not merged here, so the hash tiered is the hash sent.

**Three scripts are rebuilt**, from this report's own descriptions, since the last machine's scratch was lost with it. Each is said below with what it does, and where my rebuilding had to choose. **They are rebuilt, not the same files**, so their counts are not the old runs' counts. Every comparison is old beside new by the same script, from the two worktrees.
- **The gales** (`n55/gales.py`): as "A4's hash (nudge 55)" describes it, word for word. The parts' samples are kept as one digest a sample, of every part's load, condition, state and wreck.
- **A2's harness** (`a2/harness_v2.py`): its five starts and fifteen runs a file, as Step A2 and A5 and A6's table give them. **My choices:** the "off the wind" start is her head 225 (the wind on her starboard quarter), plain sail trimmed; the scud and a course across the stern (`steer SE`) run from it. The course across the eye is `steer ENE`, and the fill away for a course is `fill away and steer W`. Each run lasts 600 s after its order, the anchor runs as described.
- **The declaration** (`n77/declare.py`): nudge 79's four cases as described, every committed file. To them I add **nudge 86's**, on every file and not only the reader's five:
  - the heave-to failing (the wind four points onto her bow 20 s on), the box given when she is first said aback or 60 s on, in 12 and 25 kn;
  - the corvette's case in 30 kn with no shift, the box at 0, 60 and 300 s;
  - and the same with `lie a-try`.
  - It also keeps what a seat is served: each file's class words, her ship reading, each committed scenario's ship reading, and every evolution's text of the catalogue.

**The gales' script sees what the old one saw:** with `WARNING_INTERVAL_S` cut from 600 to 540 in process (nothing of the tree edited), the cutter's, the brig's, the frigate's and the lugger's 80 runs give **53 runs different**, the count the old script gave at nudge 55.

### The nineteen in gales, old beside new

The rebuilt `n55/gales.py`, every committed file, the Diana's among them: 35 and 50 kn gusting, the ten orders, 900 s each.

| | Old (a174cca2) beside new (4e32dec) |
|---|---|
| Runs | **380, the same in every event, tick, part sample and trace; the two files byte for byte** |
| Events | 9,373, of 41 kinds, every strain warning line and its tick among them |
| Strain warnings | 2,240 |
| Sails blown out | 474 |
| Spars carried away | 52 |
| Lines parted | 4 |
| Part samples | 68,400 (every part, each five seconds) |
| Trace rows | 34,200 |

No committed file carries a whole lateen or tows a boat, and no gale run boxes her off while she comes to, so none of the pass's lines is met here.

### A2's harness, old beside new

The rebuilt `a2/harness_v2.py`, every committed file, fifteen runs each: **285 runs, byte for byte**, the two files the same. That is 4,494 events and 31,920 trace rows, every tick, kind, line and trace row the same.

### The declaration measured again: old a174cca2 beside new 4e32dec

The rebuilt `n77/declare.py`, every committed file, the corvette among them, 14 cases each. **Of 266 cases, 148 are the same and 118 moved.** Every moved case was read line by line, with her trace beside it, and each moved only as follows.

**1. A lost boat lays out no kedge** (at anchor in Carrick Road, `cut the boat adrift`, then `lay out a kedge`, 900 s). **14 ships moved, every one with a boat**: the thirteen of nudge 79 and the corvette. The five boats cannot anchor there and carry no boat; they are the same both sides.
- Old: "Order: lay out a kedge.", then the boat cut adrift hoisted out with the kedge. On ten she laid it out within the 900 s, between 721 and 845 s ("The kedge let go from the launch ninety fathoms to the SW by S.", the frigate, 775 s). These are the brig, the corvette, the frigate, the hermaphrodite brig, the lugger, the privateer schooner, the razee, the 74, the 64 and the topsail schooner. On four she was still at it: the bilander, the cutter, the merchant brig and the smack.
- New: "Order not carried out ('lay out a kedge'): the launch is lost: cut adrift on the 10th; a new one is the yard's", by her boat's name.
- **What she does moves** where the old side's kedge was let go: there she rode to it after, and now she rides to her bower alone. Her trace parts on five ships, from the second the old side's kedge was let go. On the corvette her place is within 0.04 m and her head within 0.15 degrees by the run's end. On the frigate, the razee and the two schooners she is within 0.01 m and 0.005 degrees.

**2. A box given while she comes to waits, as on the trunk, and is belayed truly where she comes to** (nudge 86's ruling).
- **At sea in 15 kn, `heave to` then at once `box her off`:** 12 ships moved.
  - **On eleven, by one line at the same second:** "Could not box her off: She is hove to; fill away first, or wear." is now "Belayed boxing off: she is hove to." (notable). These are the brig, the corvette, the cutter, the frigate, the hermaphrodite brig, the privateer schooner, the razee, the 74, the 64, the smack and the topsail schooner.
  - **The lugger** is refused at the order: "Order not carried out ('box her off'): She has no head yards to brace abox.". Old: taken, "'Box off' will follow 'heave to', which the hands are still at.", and failed 82 s on with those words.
  - The bilander, the merchant brig and the five boats are the same both sides.
- **The same with `lie a-try`:** 9 ships moved, by one line becoming two at the same second: "Belayed boxing off: she is hove to." and **"Piped down; the starboard watch has the deck."**. These are the brig, the corvette, the frigate, the hermaphrodite brig, the privateer schooner, the razee, the 74, the 64 and the topsail schooner. Her trace is the same to 900 s on each of the nine.
- **Nudge 86's cases, every file** (the heave-to failing, the wind four points onto her bow 20 s on, the box when she is first said aback or 60 s on, in 12 and 25 kn; in 30 kn with no shift, the box at 0, 60 and 300 s; and the same with `lie a-try`). 69 cases moved:
  - each by the belayed line at the same second where she came to;
  - the piped-down line with it where she lay a-try;
  - the lugger's refusal at the order, in four of them.
- **Where her coming to failed on the trunk, the box saves her as it did.** These are 18 cases: the brig in 12 and 25 kn (both timings); the corvette in 25 kn (both) and in 30 kn (all six); the frigate in 12 kn (both); the merchant brig lying a-try in 15 kn; and the smack lying a-try in 30 kn (all three). In each, her heave-to or lie a-try failed and the waiting box began then and boxed her off, **byte for byte the same both sides**. **No case ends worse than on the trunk.**
- **Said truly:** in every moved case but the kedge's, her trace is the same to the run's end, 104 cases of 900 s to 1,500 s. "Piped down" sends the watch below, and what she does after may move by it: the lead's reader found her spanker set 16 s and her main topgallant 1 s sooner on the brig lying a-try in 30 kn. None of my runs met such a case within its time.

**3. `clear for action` with her boat lost** (at sea, `cut the boat adrift`, then `clear for action`, 1,200 s). 14 ships moved, on the one line of the boats and at the same second, her trace the same:

| Ship | Old (a174cca2) | New |
|---|---|---|
| the brig, the corvette, the frigate, the razee, the 74, the 64 | "The boats griped fast on the booms; the ship is clear." | "The boats griped fast on the booms; the launch lost; the ship is clear." |
| the hermaphrodite brig, the privateer schooner, the topsail schooner | the same | "The yawl griped fast on the booms; the long-boat lost; the ship is clear." |
| the merchant brig | the same | "The jolly boat griped fast on the booms; the long-boat lost; the ship is clear." |
| the cutter | the same | "The punt griped fast on the booms; the boat lost; the ship is clear." |
| the bilander (one boat) | "The long-boat griped fast on the booms; the ship is clear." | "The long-boat lost; the ship is clear." |
| the lugger, the smack (one boat) | "The boat griped fast on the booms; the ship is clear." | "The boat lost; the ship is clear." |

**4. What a seat or a player is served** (carried fault 24 and the razee's note, words alone):
- **The ship reading** (`readings.ship_words`, the player's `the ship` and every station's brief), each file at sea: 4 of 19 moved.
  - the razee: "The ship: Indefatigable, hMS as razeed, 1795, ship-rigged; a King's ship of Britain. ..." -> "The ship: Indefatigable, a razee of 44 guns, cut down from a 64-gun ship of the Ardent class; a King's ship of Britain. ...";
  - the 64: "..., hMS as built, a 64-gun ship of the Ardent class; ..." -> "..., a 64-gun ship of the Ardent class; ...";
  - the 74: "..., hMS a 74-gun ship of the Arrogant class; ..." -> "..., a 74-gun ship of the Arrogant class; ...";
  - the smack: "The ship: Culloden, a Navy's smack; a merchantman of Britain. ..." -> "The ship: Culloden, a smack; a merchantman of Britain. ...".
- **The 49 committed scenarios' ship readings:** 1 moved, `smack-falmouth`'s, as the smack's above.
- **The class words** (`readings.ship_class_words`), each file: 8 of 19 moved.
  - Four are the ships above (the smack's own: "a Navy's smack" -> "the Navy's smack", which her reading as a merchantman then drops).
  - **Four more, not declared before: the boats'.** "a brig's cutter, a six-oared boat with a lug" -> "the brig's cutter, ...", and so of the frigate's first cutter, the brig's launch and the frigate's launch. This is the rule keeping "the" before a possessive: their notes open "The brig's cutter, ...".
  - **No reading serves them.** `ship_words` is their only caller, and it reads a boat by `_boat_words`, which says none of them ("The boat: a ship's boat, ..."). The fault-24 section counted the ships alone.
- **The catalogue of evolutions** a seat is served (`agents/tools._evolution_text`): all 113 entries byte for byte.

Nothing else moved in any case: every other reply and line is the same.

### Checked on 4e32dec

- `ruff check` and `ruff format --check` clean, with ruff 0.15.8, the project's pin (429 files formatted).
- No carriage return in the diff from a174cca2.
- No line over 100 characters in the 13 Python files of that diff.
- `python tools/gen_ships.py <scratch>`: 19 of 19 byte for byte.

### `tests/test_mends_126.py --slow` on 4e32dec (the lead's nudge 87)

**45 passed** (36 min 59 s). Truth 7-779-b's 29 cases passed: its 28 cells of 140 cell-seeds, and the trunk's stand-in. Each cell asserts that the cell-seeds outside its rule are exactly those declared (`PASSAGE_DECLARED`, 19), **so the declared exceptions hold exactly**. The file is the same at both hashes.

### Running now

Each runs in shards with their own junits:
- **The fast tier whole**, on 4e32dec and on a174cca2. Of 8 shards, the first is done both ways: 1,189 tests on the hash against 1,185, outcome changed 0, gone 0, and **4 new, all passed** (`tests/test_boat_towed.py`).
- **Then the slow tier whole** on both. The hash's runs with a reach tracer watching, which observes and changes nothing; it names the slow files the change reaches, file by file.

**For the coordinating session:** the three proofs, the checks and truth 7-779-b are above, on the exact hash. The tiers' section comes next, and in it the hash is reported. One thing is new in the declaration: **the four boats' class words** move ("a brig's cutter" -> "the brig's cutter"), and no reading serves them.

## The fourth pass's hash reported (nudge 99): 4e32dec, its fast tier whole test by test against a174cca2 (2026-11-28, 13:30 UTC)

**The hash to send: 4e32dec** (4e32dece36ff) on **`…/pkg-90-lateen3`**, pushed. Its code is unchanged since the last builder pushed it. **The commits after it touch this report alone:** 050f811, d7c2906, d3b3e9b and this one. Its three proofs, its checks and `tests/test_mends_126.py --slow` are in the section above ("The fourth pass's three proofs (nudge 96)"). The nudge 99 the coordinating session relayed is received: the cloud's run 189 green and the lead's reader's pass.

### The fast tier whole, on 4e32dec and on a174cca2, test by test

From the tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`, each side in a worktree of its own exact hash. Each tier ran as eight shards of the test files, the same files both ways, each with its own `--junitxml` and each under 25 minutes. The junits were compared test by test by the test's id, with the xdist group's `@...` stripped.

| | 4e32dec | a174cca2 |
|---|---|---|
| **Fast tier whole** | 9,340: 9,331 passed, 8 skipped, 1 xfailed, **0 failed** (69 min 42 s, the shards' sum) | 9,319: 9,310 passed, 8 skipped, 1 xfailed, 0 failed (68 min 30 s) |

- **Every test of the base is there with the same outcome; none is gone.**
- **21 new, all passed**, the pass's own: `tests/test_lateen_whole.py` 12, `tests/test_the_ship_herself.py` 5 and `tests/test_boat_towed.py` 4.They are:
  - the box's six: belayed where she comes to (the frigate heaving to, the 74 lying a-try), behind a heave-to still waiting, the lugger refused, behind a lie a-try that fails its own check, and begun where her heave-to fails;
  - the strain's: the dire step within one cause, and a cause come again;
  - the polacre coming to, not offered the box;
  - the relief that waits;
  - "waits its turn";
  - the bow's list taken as said;
  - the boats': the kedge and the clearing on a committed ship, two boats towed, and the clearing with no boat out;
  - the class words: every committed ship's, a class with a name of its own, the Navy's smack under a merchant's papers, and two cases of a class read past her state.
- The 8 skipped and the 1 xfailed are the same cases both sides.
- No harbour or browser test failed on either side.

**The guard set of §10.2**, tallied from the junits: every case has the same outcome on both sides.Each set passed whole:
  - the byte test and the golden classing table (`tests/test_ship_particulars.py`, `tests/test_rig_classing.py`): 95;
  - `tests/test_schooner_mast.py` 76, `tests/test_probes_90.py` 90, `tests/test_check_viewer_guns.py` 22;
  - `tests/test_lug.py` 5 and the settee's `tests/test_settee.py` 75;
  - the going-about set (`test_gale`, `test_rig_geometry`, `test_staying`, `test_lying_to`, `test_evolutions`, `test_captain_trials`, `test_catalogue`) 261, and `tests/test_grammar_book.py` 9;
  - the pass's own files: `tests/test_lateen_whole.py` 287 (275 at the base), `tests/test_boat_towed.py` 43 (39) and `tests/test_the_ship_herself.py` 19 (14).

### The slow tier

**The slow tier whole runs next** on both, after the served step's fast tier: the hash's with the reach tracer watching, then the base's. Its result follows in a section of its own, with the slow files the change reaches, named file by file. **By the coordinating session's word, it does not hold the hash:** the cloud's run 189 ran both tiers whole on it. Already run on the hash: `tests/test_mends_126.py --slow`, 45 passed, truth 7-779-b's declared exceptions held exactly (above).

**For the coordinating session:** **the hash is 4e32dec**, reported with its fast tier whole: outcome changed 0, gone 0, and the 21 new all passed. **The served step's hash follows on `…/pkg-90-served`**, after this one, with the reader's question answered there. Its proofs are run already: graph and snapshot byte for byte on the nineteen files; the gales, A2's harness and every sail's `set` byte for byte. Its fast tier whole runs now, before the slow tiers.

## The served step merged with the trunk's fourth pass (nudge 100): `…/pkg-90` at 8a27d9b1 into `…/pkg-90-served`, e2ae515; its tiers and proofs running (2026-11-28, 13:55 UTC)

**The merge: e2ae515** on **`…/pkg-90-served`**, pushed. Its parents are ba7d1cb (the served step with `…/pkg-90` at 8a95cb6) and **8a27d9b1** (`…/pkg-90`, carrying the trunk at 00706af7 with the fourth pass merged at d8031973). The commit after it touches this report alone.

**The lines resolved by hand:** four files, each where both sides added at one place. Each side is kept whole, and each file is now the merge base with both sides' changes and nothing else, checked line by line against both parents.
- **`freesail/evolutions/runner.py`:** the fourth pass's `COMING_TO` and `BOX_BEHIND_COMING_TO`, then the served step's `TAKEN_IN_FIRST`, after `TURN_WAIT`.
- **`tests/test_boat_towed.py`** and **`tests/test_lateen_whole.py`:** the package's file whole (the fourth pass's tests, and its changes to the stove test above them), then the served step's one import (`from freesail.api import queries`) and its tests at the end, as they were.
- **`docs/dev/TuningNotes.md`:** the fourth pass's last section whole, a blank line, then the served step's section whole.

Git merged `freesail/evolutions/scripts.py`, `world/boats.py` and `world/dealings.py` clean. On e2ae515, `ruff check` and `ruff format --check` are clean, and `python tools/gen_ships.py <scratch>` writes 19 of 19 byte for byte.

**The base of every comparison is 8a27d9b1.** Its code, data, tools, client and tests are 4e32dece's to the byte; only its docs differ. So the base's fast tier is 4e32dece's, whole, from the fourth pass's report (9,340 tests).

**Running now on e2ae515:** the fast tier whole, then `tests/test_mends_126.py --slow`, then the slow tier whole with the reach tracer on the served step's own lines. The proofs run old (4e32dece's tree) beside new: the graph and the snapshot, the yards' levels, every sail's `set`, the nineteen in gales, A2's harness and the declaration. **The hash is reported when the fast tier and the proofs are in**, with the reader's question of nudge 99 answered.

## The served step's hash (nudges 88, 90 and 100): 7a9ce75, on `…/pkg-90` at 8a27d9b1, its fault found by its tier mended; tiered whole against 8a27d9b1 (2026-11-28, 16:00 UTC)

**The hash to send: 7a9ce75** on **`…/pkg-90-served`**, pushed. **The commit after it touches this report alone.** It is two commits on the served step as the last builder pushed it (ba7d1cb), with this report's section of 13:55 (5c32e6b) between them:
- **e2ae515**, the merge of `…/pkg-90` at **8a27d9b1** (the trunk at 00706af7, the fourth pass merged at d8031973), set out in that section;
- **7a9ce75**, the one mend its fast tier found (below).

**What it holds**, the last builder's work, its code unchanged by me but for the one mend below:
- **162bb5f**: a towed boat cut adrift at home is in tow no longer. Her `BoatState` named no boat, so `keep_in_tow` kept her in tow, her drag on the ship. A state that names none now stands for her errands' boat (`boats.errands_boat`).
- **f977ad6**: what the client is served (nudge 88).
  - The ship graph's `boats` gives each boat her file tows astern, with her id, name, `towed` and length; the snapshot's `boats` gives each one's `in_tow`.
  - A whole lateen's sail on the snapshot carries `shifting: true` only while its change round the mast is in hand (`scripts.lateens_shifting`).
  - `ship/graph._square_foot_m` is taken at one datum, the deck.
- **764cf7c** and **abcb50a**: the tréou and the great lateen never stand together (nudge 90). Each `set` takes the other sail in first and says so (`scripts.stands_apart`, `orders.verbs._taken_in_first`); the pin of one order naming both is made true.
- **db499555**: `…/pkg-90` merged at a174cca2 (the trunk at 962c5569).
- **ba7d1cb**: `…/pkg-90` merged again at **8a95cb6**, the preview's README alone. Git merged it with no conflict and nothing was resolved by hand. ba7d1cb's code is db499555's.

**Old, everywhere below, is 8a27d9b1**, the package's tip. Its code, data, tools, client and tests are 4e32dece's to the byte, so its runs are 4e32dece's: the fast tier whole of the fourth pass's report, and the proofs run on 4e32dece's tree.

### The fault its tier found, mended: a sail order refused by a runner of the old form

**The served step as pushed was never tiered.** On the merged tree, its fast tier's first shard failed two tests, and the served step as the last builder left it (ba7d1cb) fails the same two:
- `tests/test_complete.py::test_every_suggestion_is_understood_by_the_parser`;
- `tests/test_crew_orders.py::test_close_reef_after_one_reef_takes_the_rest`.

Both say "FakeRunner.start() got an unexpected keyword argument 'say_wait'", at `orders/verbs.py`'s sail-evolution call.

**The cause:** the tréou's road (764cf7c) passed `say_wait` to `runner.start` on every sail order, though only an order taking a sail in first says its wait in its own words. Every runner of the old form refused every sail order: `start(ship, evolution, subject, params)`, as the six fakes of the tests are. **With the mend undone**, the seven files that use such fakes fail **198 tests**: `tests/test_orders.py` 148, `tests/test_primer.py` 48 (the primer's order blocks among them), `tests/test_complete.py` 1 and `tests/test_crew_orders.py` 1.

**The mend, at the cause** (`orders/verbs.py`, my row's): `say_wait` is passed only where a sail is taken in first. Every other sail order begins its work by the call it always made. **With the game's runner, nothing moves:** `say_wait` defaults to True, and `not first_words` was True wherever nothing is taken in first. Looked for elsewhere: it is the step's one new argument on a call every ship's orders make. Its other new calls (`_taken_in_first`, `lateens_shifting`) read the runner by `getattr` with a default. The six fakes are in files outside my row and are not touched. With the mend, those seven files and the step's own three pass: 2,369.

### The proofs on 7a9ce75, old (4e32dece's tree, 8a27d9b1's code) beside new: today's nineteen files served the same

**The graph and the snapshot** (nudge 88's proof; the script rebuilt, `served/proof.py` in the session's scratch). Each committed file is settled once: seed 7, 15 kn from the north, steady, her head 292.5 degrees at 5 kn, plain sail trimmed every two minutes after five, 900 s.
- At rest: her graph (`queries.ship_graph`) and her snapshot (`queries.snapshot`).
- Then from a copy of that world, each of `tack ship`, `wear ship` and `box her off`, 600 s: her snapshot every 5 s and her graph every 60 s.
- Each reading is kept whole as a digest of its JSON.

**All nineteen files byte for byte, old beside new: 7,448 readings.** The readings are live, each snapshot unlike the last (the bilander's 360 through her three manoeuvres all differ). No committed file tows a boat or carries a whole lateen, so neither key is served.

**What the step's other lines reach, on today's ships, old beside new:**
- **Every yard's level** (`Ship.yard_level`, which `_square_foot_m` now feeds at one datum): 103 yards of the nineteen files, every level the same.
- **No sail of a committed file stands apart from another** (`scripts.stands_apart`).
- **Every sail set by its own order, and `make all sail`** (the `set` road, `orders.verbs._taken_in_first`). Each file at sea under plain sail, settled 600 s; from a copy, `set the <sail>` for each sail of hers not set (300 s), and `make all sail` (600 s). **275 runs, byte for byte**, in every reply, line and trace row. That is 256 sails (121 taken, 135 refused in the same words both sides) and the 19 `make all sail`.
- **The nineteen in gales:** 380 runs, the two files byte for byte (the rebuilt `n55/gales.py`, as in the fourth pass's section).
- **A2's harness:** 285 runs, the two files byte for byte (the rebuilt `a2/harness_v2.py`).
- **The declaration's 266 cases** (the rebuilt `n77/declare.py`, as in the fourth pass's section), and what a seat is served (every file's class words and ship reading, the 49 scenarios' readings and the 113 evolutions' texts): **byte for byte**. The served step moves none of the fourth pass's cases.

**Before the merge** the same proofs were run on ba7d1cb against a174cca2: the graph and snapshot, the levels, the sets, the gales and A2's harness. Each was byte for byte as well.

### The fast tier whole, on 7a9ce75 and on 8a27d9b1, test by test

From the tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`, in eight shards with their own junits, each under 25 minutes. The base's is 4e32dece's run (its code 8a27d9b1's, to the byte), from the fourth pass's report.

| | 7a9ce75 | 8a27d9b1 (4e32dece's run) |
|---|---|---|
| **Fast tier whole** | 9,371: 9,362 passed, 8 skipped, 1 xfailed, **0 failed** (72 min 12 s, the shards' sum) | 9,340: 9,331 passed, 8 skipped, 1 xfailed, 0 failed |

- **Every test of the base is there with the same outcome; none is gone.** The 198 tests that the fault failed are among them, each passing as at the base.
- **31 new, all passed**, the served step's own:
  - `tests/test_boat_towed.py` 21: the towed boat served with her length and whether she is in tow; cut adrift before she was ever sent, in tow no longer; and the guard over every committed file, 19, that none is served a towed boat or a lateen shifting.
  - `tests/test_yard_level.py` 7: the tréou and the great lateen standing apart, and no sail of today's files doing so (two cases: the tréou set flying, and crossed); `set the treou` taking the lateen in first; a tréou going up belayed by `set the mainsail`; the way out where the lateen cannot be taken in; and one order naming both (two cases).
  - `tests/test_lateen_whole.py` 3: a lateen served shifting through a tack, never shifting when brailed up, and served by itself or handed on by a belay.
- The 8 skipped and the 1 xfailed are the same cases both sides. No harbour or browser test failed.
- **The guard set of §10.2, every case the same outcome both sides:** the byte test and the golden classing table 95, `test_probes_90` 90, the settee's 75, the going-about set 261 and `test_grammar_book` 9.

### `tests/test_mends_126.py --slow` on 7a9ce75 (the lead's nudge 87: the step touches the runner)

**45 passed** (26 min 39 s). Truth 7-779-b's 29 cases passed (its 28 cells and the trunk's stand-in), **so its 19 declared exceptions hold exactly**.

### Checked on 7a9ce75

- `ruff check` and `ruff format --check` clean, with ruff 0.15.8 (429 files formatted).
- No carriage return in the diff from 8a27d9b1.
- No line over 100 characters in its 10 Python files.
- `python tools/gen_ships.py <scratch>`: 19 of 19 byte for byte.

**The merge with the fourth pass** is e2ae515, and its lines resolved by hand are set out in this report's section of 13:55 above. The trial merge I made earlier, in scratch and not pushed, found the same four files.

### The reader's question at nudge 99: a whole lateen's warning offers no box while she comes to, though a box given then is taken and waits

**Yes, as meant.** It is the fourth pass's (e2a7f62), now on the trunk and in this tree by the merge; the served step adds nothing to it. The warning's reliefs are what eases the yard at once (`strain.pressed_reliefs`). While she comes to, the shift does that and the box does not. A box given then waits behind her heave-to, by nudge 86's ruling: it begins only if the heave-to fails, and is belayed where she comes to. Naming it as a relief would send the player to an order that does nothing for the yard until then. Measured on the polacre probe, as the pin builds her (`test_coming_to_she_is_not_offered_boxing_off_and_a_box_given_waits_its_turn`): in 40 kn, the wind eight points through her bow, `heave to`, then the order given 2 s later, 600 s, on 4e32dec.
- **`shift the mizen`** begins at once: "Only 58 hands to the mizen; the rest are heaving to." at +1 s, and "Shifted the mizen; it stands to leeward of the mast." at +301 s.
- **`box her off`** waits: "'Box off' will follow 'heave to', which the hands are still at." at +1 s. Her heave-to fails at +598 s ("Could not heave to: she would not lie to on the larboard tack; the helm amidships."), and the box begins at that second ("Box her off! Stand by the head braces.").
- With neither order, the heave-to fails at the same second.

So the box is still her way out where the heave-to fails, as on the trunk, and the warning names only what acts now. **If the lead would have the warning say the box too**, as a relief once her coming to fails, that is one clause of `pressed_reliefs` in a later hash. It is not built here.

### The slow tier

**The slow tier whole runs now:** first on 7a9ce75, with the reach tracer on the served step's own engaged lines, then on 4e32dece (the base's code). It observes and changes nothing. The engaged lines are where a towed boat or a lateen shifting is served, where a sail stands apart or is taken in first, and where the foot is set against a lateen's yard. The 4e32dece run is the fourth pass's slow tier too, run now that its gate is passed, with the tracer on its own lines. Their results follow in a section of their own, with the slow files each change reaches, named file by file.

**For the coordinating session:** **the hash to send is 7a9ce75** on **`…/pkg-90-served`**, reported with its fast tier whole: outcome changed 0, gone 0, the 31 new passed. `test_mends_126 --slow` passed, and every proof is byte for byte its base's.
- **One code change from the step as the last builder pushed it**, its own commit: the sail order's call mended at its cause in `orders/verbs.py`. Unmended, it failed 198 fast tests in files outside my row; nothing moves with the game's runner.
- **The reader's question of nudge 99 is answered above:** as meant, measured.

## The served step merged with package 125 and the viewer's three rules (nudges 102 and 103): d719009, its tree against the lead's staged 69e0f18c; its tiers running (2026-11-28, 17:05 UTC)

**The hash: d719009** on **`…/pkg-90-served`**, pushed. The commit after it touches this report alone. It is two merges on the served step's reported hash 7a9ce75 (with its report commits f5867f4 and b8217c8):
- **636fc67**, the merge of `…/pkg-90` at **185a16d9**: package 125, on the trunk at 6790dd87.
- **d719009**, the merge of `…/pkg-90` at **9640ded0**: the trunk at cf6636ee, with the viewer's three rules.

**No line was resolved by hand in either.** Package 125 touches two of the served step's files, `freesail/evolutions/runner.py` and `freesail/evolutions/scripts.py`, and git merged both clean. Each is the merge base with both sides' changes and nothing else, checked against both parents, and so are the notes.
- **In `runner.py`:** 125 adds the tick's forgetting of a jib that `shorten sail` kept on (`storm.forget_kept_jibs`). The served step adds a set's hold on the sail it waits to see taken in (`TAKEN_IN_FIRST`).
- **In `scripts.py`:** 125 moves the tack's haul (`TackScript._time_to_haul`, on the `slack_in_stays` key, which no committed file sets) and a failed tack's words. The served step adds `stands_apart` and `lateens_shifting`.
- **Neither reads the other's lines.** 125's other files (`orders/storm.py`, `physics/strain.py`, `ship/schema.py`, `world/captains.py`, `api/readings.py`, `core/world.py`, `orders/__init__.py`) come whole from its side; the served step touches none of them. 125 moves no data, tool or client file.

**The tree against the lead's staged 69e0f18c** (`git diff 69e0f18c <hash> -- . ':!docs'`):
- **636fc67: empty.** My merge with 125 is the lead's staged tree, outside docs, to the byte.
- **d719009: the viewer's three rules alone:** `client/projection.js` and `tests/test_view_geometry.py`, 298 lines in and 13 out. It is the very diff 9640ded0 brings over 185a16d9 (the same to its hash). Nothing else differs.

On d719009, `ruff check` and `ruff format --check` are clean, and `python tools/gen_ships.py <scratch>` writes 19 of 19 byte for byte.

**Running now:**
- the fast tier whole on d719009 and on its base 9640ded0, shard by shard, test by test;
- then `tests/test_mends_126.py --slow` on d719009;
- the proofs old (9640ded0) beside new: the graph and snapshot, the yards' levels, the sets, the nineteen in gales, A2's harness and the declaration.

The runs begun on 636fc67 are stopped and kept as information: its first fast shard, 1,216 passed and 1 xfailed; its graph and snapshot, sets, gales and A2's harness. **The hash is reported when the fast tier whole is in.**

## The served step's hash reported (nudges 102 to 104): d719009, its fast tier whole test by test against 9640ded0; its proofs old beside new (2026-11-28, 19:45 UTC)

**The hash to send: d719009** on **`…/pkg-90-served`**, pushed. **The commits after it touch this report alone** (bd37b4a and this one). It is set out in the section of 17:05 above:
- 7a9ce75 (reported at 16:00) with `…/pkg-90` merged at 185a16d9 (package 125) and at 9640ded0 (the viewer's three rules);
- no line resolved by hand;
- its tree the lead's staged 69e0f18c, outside docs, but for the viewer's three rules, which are exactly 9640ded0's.

**Old, everywhere below, is 9640ded0**, `…/pkg-90`'s tip, run fresh on its own worktree.

### The fast tier whole, on d719009 and on 9640ded0, test by test

From the tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`. Each side ran in the same eight shards, alternating, each with its own junit.

| | d719009 | 9640ded0 |
|---|---|---|
| **Fast tier whole** | 9,581: 9,572 passed, 8 skipped, 1 xfailed, **0 failed** (83 min 12 s, the shards' sum) | 9,550: 9,541 passed, 8 skipped, 1 xfailed, 0 failed (79 min 36 s) |

- **Every test of the base is there with the same outcome; none is gone.**
- **31 new, all passed:** the served step's own, as at 7a9ce75: `tests/test_boat_towed.py` 21, `tests/test_yard_level.py` 7 and `tests/test_lateen_whole.py` 3.
- The 8 skipped and the 1 xfailed are the same cases both sides. No harbour or browser test failed.
- **The guard set of §10.2, every case the same outcome both sides:** the byte test and the golden classing table 95, `test_schooner_mast` 76, `test_probes_90` 90, `test_check_viewer_guns` 22, the settee's 75, the going-about set 265 and `test_grammar_book` 9.
- Each shard ran under 25 minutes (the longest, the known truths', 24 min 4 s).

### `tests/test_mends_126.py --slow` on d719009

**Running now, begun as the fast tier ended.** Its result follows in this report. On the served step's code it passed at 7a9ce75 (45 passed, truth 7-779-b exact), and the cloud's run 194 ran the slow tier on the staged tree.

### The proofs, old (9640ded0) beside new (d719009)

Each is the rebuilt script of the sections above, run from each hash's own worktree: **every one byte for byte.**
- the graph and the snapshot of the nineteen files through rest, a tack, a wear and a box off: 7,448 readings;
- every yard's level: 103 yards; and no committed sail stands apart from another;
- every sail set by its own order, and `make all sail`: 275 runs;
- the nineteen in gales: 380 runs;
- A2's harness: 285 runs;
- the declaration: 266 cases, and every reading, scenario and catalogue entry a seat is served.

**For the coordinating session:** **the hash to send is d719009** on **`…/pkg-90-served`**, reported with its fast tier whole: outcome changed 0, gone 0, the 31 new passed, and every proof byte for byte. `test_mends_126 --slow` follows in this report when it ends.

**The next hash is built and its tiers wait on this one** (nudges 104 and 105). It is the fill-away's cast for a whole-lateen hull without steerage way, the tow's belay words, and the tréou and the great lateen through a belay, mended with its truth. It also holds the served mark read only from work in hand, and `set the mainsail` during the brailing countermanding it. It will ride as a successor hash on this branch, after this report.

## The successor hash reported (nudges 104 to 106): 4cf7c8b, the fill-away's cast, the tow's words and the tréou through a belay; its fast tier whole against 202e3e57 (2026-11-28, 21:25 UTC)

**The hash to send: 4cf7c8b** on **`…/pkg-90-served`**, pushed. **The commit after it touches this report alone.** It is two commits on d719009's report (8b99069):
- **808cc55**, the step itself, set out below;
- **4cf7c8b**, `…/pkg-90` merged at **202e3e57** (the trunk with the served step merged at 78964d85), as the lead's nudge 106 asks. Git merged every file, and no line was resolved by hand. Only the gate's records come in: `docs/dev/CarriedForward-M7.md`, `docs/dev/M7-WorkPackages.md` and `docs/dev/ShipsNudge.md`. The merged tree's code, data, tools, client and tests are 808cc55's to the byte.

**Old, everywhere below, is 202e3e57.** Its code, data, tools, client and tests are d719009's to the byte, so its runs are d719009's, from the section above.

**Its files** (each in my row): `freesail/evolutions/scripts.py`, `freesail/evolutions/runner.py`, `freesail/orders/verbs.py`, `tests/test_lateen_whole.py`, `tests/test_boat_towed.py`, `tests/test_yard_level.py` and `docs/dev/TuningNotes.md` ("Package 90, a lateen hull casts her head as she fills away, and the tow's words at a belay", items 1 to 4). No data file moves. `data/evolutions/fill_away.yaml` is untouched, since its notes are served in the catalogue; the cast's two figures are code defaults.

### 1. Filled away with no steerage way, a whole-lateen hull casts her head as her rig allows

**The cause** (the tartane's report §18.4): braced full and drawn at the little way she lies at hove to, her lateens brought her head up and her helm could not bear her away. She was under way in one road of four. Her builder's measure (her §19.2) found it the evolution and not her balance, and that both halves of the cast are wanted. My runs agree.

**The mend, in `FillAwayScript`** (JUDGEMENT on every figure and word):
- **Where it applies:** a whole lateen set, and less than steerage way on her at the fall-off (`cast_way_kn`, 1.0 kn).
- **The cast:** her head sails' sheets held to windward; her aftermost whole lateen's eased right off, where a sail is set before it; the helm tended, a-lee while she makes sternway and up once she has headway.
- **The line:** "Cast her head: the jib sheet to windward and ease off the mizen sheet; the helm a-lee to let her fall off."
- **Its end:**
  - with her head her close-hauled angle off the wind and way on her (the game's half knot), or four points past it: "She has cast; draw the jib.";
  - with steerage way: "She has way on her; trim the mizen.", or both together in one line;
  - each sail given back the trim the fill away gave it before (the jib as drawn at the fall-off, the lateen as it stood);
  - **only then is she filled away**, or paid off to her course. At 420 s, "She will not cast further; ...".
- **A hull with steerage way is filled away as before:** the polacre and xebec probes hove to forereach at 1.3 and 2.9 knots. No committed file sets a whole lateen.
- **Each step of it was measured:** the notes' section sets out what each first-built form did on her roads.

**Proven on her file**, read from her branch (93476710; her files are the same at 82108a18) into scratch, never committed: truth 7-695's four roads by night (all hands, plain sail, `steer 202`, `trim sails`, pipe down, heave to, fill away), 900 s after filling away. Old is d719009.

| Her watch, the road | Old | New |
|---|---|---|
| the starboard, by order | 41.8 degrees off, 0.65 kn of sternway | 67.5, **4.06 kn** |
| the starboard, by the standing order (the wind fallen to 6 kn) | 67.5, 1.72 kn | 67.5, 1.72 kn |
| the larboard, by order | 40.2, 1.04 kn of sternway | 67.5, **3.67 kn** |
| the larboard, by the standing order | 38.5, 0.40 kn of sternway | 60.0, **1.22 kn** |

**Under way in all four, against one; on her course in three.** The fourth, in six knots of wind, stands 7.5 degrees nearer the wind than her course at 1.22 knots, her speed by the wind there being 1.26. **Said, not mended:** the helm does not bear her the last 7.5 degrees there.

**From rest by the eight points, in steady wind and in the game's gusts** (her §17.4's form: `set plain sail` and `steer`, the primer's trim at 900 s, then `wear ship` and `tack ship`). It is the same on the base and on this hash, to the second: her course taken on all eight points in both winds (2.57 to 4.37 kn); a wear from all eight (472 to 538 s); a tack from the five by the wind or abeam (577 to 587 s), and from the three abaft the beam the refusal that tells a player to bring her by the wind. The cast touches only the fill-away. **From an anchor** (A2's harness's two anchor runs on her file), she casts as a fore-and-after does, her jib's sheet to windward, and is got under way.

**The probe at her balance:** the tartane probe with her file's `clr_x_m` of 2.0 fails one road by order old and new: her great lateen holds her head up whatever the cast. The probe's other balances fill away old and new alike. It is a probe, not her, and is said for the lead.

### 2. The tow's words at a belay

`send the boat ashore`, belayed as her towed boat is hauled up alongside, said "Belayed sending the boat; the helm and the yards left as they stand at hoist out.": the runner names the script's phase, and she is never hoisted out. Now it says "...; the helm and the yards left as they stand, the boat hauling up alongside." (`SendBoatScript.left_words`). A boat on the booms is said as before. Coming back she is away on her errand, and no work of the deck's to belay, till she is veered astern. `lay out a kedge` had words of its own and said it truly.


### 3. The tréou and the great lateen through a belay (nudge 105, item 1, and its truth)

**The reader's finding is reproduced** on the tréou probe at her file's heights: `set the treou`, then 20 s on the taking-in belayed in any of its three forms. The tréou went up beside the lateen left set, and both stood 513 s to the run's end with nothing said; the other way round, 584 s.

**My choice: the check made again when the waiting set's turn comes** (`Runner._standing_still`, `_set_not_wanted`), rather than belaying the set with the taking-in.
- **Why:** one check meets every end of the taking-in: belayed, failed with its yard carried away, or never begun. Each is said in a line.
- Where the sail it waits for still stands, or is going up, or is gone with its yard and hanging, the set is belayed: "Belayed setting the main treou: the mainsail stands, and the main treou does not stand with it on her mast."
- With the wreck hanging, it is said with the order's own way out ("..., and the mainsail cannot be taken in: it went with the main lateen yard when it carried away; cut away the wreck, then shift the main lateen yard for a spare.").
- The same mend holds for the lateen waiting behind the tréou's taking-in, and for `all sail`.

**What a player gets for `set the mainsail` given as the mainsail is brailed up for the tréou** (item 4), and `set the treou` the other way: the taking-in is countermanded, as package 127's take-in countermands a setting (`verbs._countermand_the_taking_in`). **The tréou that waited behind it is belayed too, and said so.** In plain words, the player is told at the order "Belayed taking in the mainsail; the mainsail left set." and at the next second "Belayed setting the main treou: the mainsail stands, and the main treou does not stand with it on her mast.". The mainsail stands, and the tréou is not set.
- It was refused with "The main lateen is already set.", naming the sail otherwise than the line before it, untrue while she was in the gear, and the brails went on.
- A set given during any other taking-in is refused as it always was, so no committed ship meets it.

**The truth** (`tests/test_yard_level.py`): through each form both ways round she never stands under both for one second. That is eight cases: the three belays and the countermanding set, each way round, against 513 and 584 s before. With it:
- the great yard carried away 20 s into its taking-in: the tréou's set is belayed with the way out;
- `make all sail` with the tréou set (her file's group listing it), its taking-in belayed: the lateen's set is belayed in its turn, and unbelayed it is set when the tréou is in.
- **Against their faults:** with the check removed, the ten fail; with the countermand removed, the two countermanding cases fail.
- **Not run, said:** a crew made short on purpose, which the reader did not run either. By the runner's road, work too few for its hands waits for them (`_take_hands`), and the set waits behind it, so she stands under the one sail. If a taking-in were refused for them and dropped, the set's turn would read the sail still standing and belay it.

### 4. The changed copy that lived: `shifting` read from waiting or idle work (nudge 105, item 3)

`scripts.lateens_shifting` serves a lateen shifting only from work in hand.
- **Found by the same question:** work lying held (`Runner._hold`'s `paused`, its hands let go) was read as in hand, and served shifting. It is left out now.
- **Pinned:** `tests/test_lateen_whole.py::test_a_lateen_is_served_shifting_only_from_work_in_hand_not_waiting_held_or_ended`, the xebec's shift by itself in hand, then the same work waiting, held, and ended.
- It fails with `waiting` not read (the reader's copy) and with `paused` not read.
- No player's order I tried reaches a held or waiting shift with its yard in the gear, so the pin holds the function's own contract.

### The pins

- **Moved, old beside new** (its docstring and the notes): `tests/test_lateen_whole.py::test_at_fill_away_a_lateen_on_her_weather_side_is_shifted_first_as_she_lies`. The polacre probe, shifted first, has sternway at the fall-off and casts. Its third line is "Cast her head: ..." where it was "Hauled aft the head sheets; kept the helm a-lee to let her fall off.". She is filled away at the same second, at 3.8 kn at 900 s, as before.
- **New:**
  - `test_filled_away_with_no_steerage_way_a_lateen_hull_casts_her_head_till_she_has_cast`: the lines in order, the sheets held and eased, and each given back its trim;
  - `test_filled_away_with_steerage_way_on_her_a_lateen_hull_is_filled_away_as_before`, the guard;
  - `tests/test_boat_towed.py::test_a_towed_boat_belayed_as_she_is_hauled_alongside_is_said_in_the_tows_words`;
  - the tréou's ten and the served mark's one, as above.
- **With the mend undone,** the first, the moved pin and the tow's fail; the guard passes both ways.

### Today's nineteen files unmoved: old (202e3e57, d719009's code) beside new (4cf7c8b)

Each is the rebuilt script of the sections above, run from 4cf7c8b's own worktree. **Every one is byte for byte:**
- A2's harness: 285 runs, the heave-to-and-fill-away pairs of all nineteen among them;
- the declaration: 266 cases, and every reading, scenario and catalogue entry a seat is served;
- the nineteen in gales: 380 runs;
- the graph and the snapshot through rest, a tack, a wear and a box off: 7,448 readings;
- every yard's level (103), with no committed sail standing apart;
- every sail set by its own order, and `make all sail`: 275 runs.

Her four roads by night and her proof from rest, run again on 4cf7c8b, are as above to the second.

### The fast tier whole, on 4cf7c8b and on 202e3e57, test by test

From the tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`, in the same eight shards, each with its own junit and each under 25 minutes. The base's is d719009's run, whose code and tests are 202e3e57's to the byte.

| | 4cf7c8b | 202e3e57 (d719009's run) |
|---|---|---|
| **Fast tier whole** | 9,595: 9,586 passed, 8 skipped, 1 xfailed, **0 failed** (63 min 18 s, the shards' sum) | 9,581: 9,572 passed, 8 skipped, 1 xfailed, 0 failed |

- **Every test of the base is there with the same outcome; none is gone.** The moved pin passes on both sides, its line moved.
- **14 new, all passed**, the step's own:
  - `tests/test_yard_level.py` 10: the eight cases of the truth through a belay, the yard carried away, and `all sail`;
  - `tests/test_lateen_whole.py` 3: the cast, the guard of steerage way, and the served mark's work in hand;
  - `tests/test_boat_towed.py` 1: the tow's words.
- The 8 skipped and the 1 xfailed are the same cases both sides. No harbour or browser test failed.
- **The guard set of §10.2, every case the same outcome both sides:** the byte test and the golden classing table 95, `test_schooner_mast` 76, `test_probes_90` 90, `test_check_viewer_guns` 22, the settee's 75, the going-about set 265 and `test_grammar_book` 9.

**Checked on 4cf7c8b:**
- `ruff check` and `ruff format --check` clean, with ruff 0.15.8;
- no carriage return in its diff;
- no Python line over 100 characters in its six Python files;
- no name of any model or its maker in its diff or its messages;
- `python tools/gen_ships.py <scratch>`: 19 of 19 byte for byte.

**`tests/test_mends_126.py --slow` runs now on 4cf7c8b** (the step touches the runner), and its result follows in this report.

**d719009's, as its section promised:** 46 passed (33 min 21 s), truth 7-779-b's 30 cases among them, so its 18 declared exceptions held exactly (package 125 moved the file's count).

### Found, for the lead

- **Her casting from an anchor is in a fore-and-after's words of a boom she has not:** "Hoist away the topsail, the main boom steadied over to larboard" and "haul aft the main sheet". It is `GetUnderWayScript`'s fore-and-aft road, older than this step, and reaches any lateen hull got under way from her anchor. It is not built here.

**For the coordinating session:** **the hash to send is 4cf7c8b** on **`…/pkg-90-served`**, reported with its fast tier whole: outcome changed 0, gone 0, the 14 new passed. Today's nineteen are unmoved in every proof, and its tree's code is 808cc55's on the trunk's 202e3e57.
- **`set the mainsail` during the brailing:** the taking-in is belayed, and the tréou that waited is belayed too, each said in its line.
- **Not done here, and said:** the slow tier whole. `test_mends_126 --slow` follows.

## The successor hash's `test_mends_126 --slow`, and what of the brief is not done (2026-11-28, 21:50 UTC)

**`tests/test_mends_126.py --slow` on 4cf7c8b: 46 passed** (26 min 36 s). Truth 7-779-b's 30 cases passed, so its 18 declared exceptions hold exactly. **The hash to send is still 4cf7c8b**, as reported above; this commit touches this report alone.

**Not done, said plainly:**
- **The slow tier whole on each hash.** The brief asked for it test by test against each base. The gate overtook it: the cloud's runs 189 and 194 ran both tiers whole on the staged trees of 4e32dec and d719009, and the lead merged both on them. Its first shard on 7a9ce75 is kept as information: 103 passed, 1 xfailed, none reaching the served step's lines. The rest was stopped each time a merge made a new hash.
- **The slow files a change reaches, named file by file.** The reach tracer is built and observes alone. It was run on that one shard and nowhere whole, so no list is given.
- **For 4cf7c8b,** the slow tier whole is the cloud's to run at the gate, if the lead wants it, or mine on the next word.

**The rebuilt scripts** live in this session's scratch, not in the tree, as the last builder's did:
- the gales, A2's harness and the declaration;
- the served step's graph-and-snapshot proof, the yard levels and every sail's `set`;
- her four roads by night and her proof from rest;
- the reach tracer.

If this machine is lost, they are rebuilt from the descriptions in these sections.

## Nudge 107's list received: the successor hash's next form, in hand (2026-11-28, 22:00 UTC)

**4cf7c8b is not to be sent.** Its next form is being built on `…/pkg-90-served`, on `…/pkg-90` merged at **f775e0aa** (e483f93, records alone). Its hash is reported with its fast tier whole when the list is built.

**In hand, in this order:**
1. **The cast, a help and never a hindrance.** She is to cast only where she is not paying off by herself, the rule said with why. It will be proven on the three probes in 2, 3, 4, 6, 12 and 20 kn, both tacks, by night, with and without sternway at the start, trunk beside hash, the margin stated. Also owed with it:
   - her own failing roads, shown on the trunk's code by the orders;
   - the give-up's line made true;
   - the casting loops bounded, and the give-up and the countermanded set's done state pinned.
2. **A truth on every committed file:** filled away with no way on her, no ship without a whole lateen casts.
3. **The yard carried away during the taking-in:** one true line, both ways round.
4. **A whole-lateen hull got under way from her anchor:** words true of what she carries and has set, today's nineteen unmoved from an anchor.
5. **The four small ones,** each answered in a line.

## Nudge 108 received: carried in the same successor hash as nudge 107's list (2026-11-28, 23:30 UTC)

**Both of nudge 108's items are carried in the hash in hand for nudge 107's list.** One hash, one fast tier whole, since her file waits on both. That hash is still being built on `…/pkg-90-served`. It is to be merged with `…/pkg-90` at **31a9fa3b** (package 130, nothing of mine) before its tier.

**In hand, after nudge 107's five:**
6. **A whole lateen's set calls all hands when the watch is too few,** as the settee's does. The rule is kept to a whole lateen alone. The 74's, the 64's and the bilander's lateen mizzens are proven unmoved, every `set` short-handed and not, old beside new.
7. **`trim sails` on the bad hand never sheets a whole lateen onto its mast,** from her branch's case at 7156722f, §22.4.

**Where nudge 107's first item stands:** the cast now begins only where she is not paying off by herself. That means up in the wind under steerage way, two minutes without bettering her way. It is left off where her head will not fall off a point in two minutes of casting. On the three probes' 72 runs it is byte for byte the trunk's. The proof, with her file and the probe at her balance added, is running.

## The successor hash reported (nudges 107 and 108): 06b65dd, its fast tier whole against 0f0fdf3 (2026-11-29, 03:11 UTC)

**The hash to send: 06b65dd** on **`…/pkg-90-served`**, pushed. **The commit after it touches docs alone:** this report, and one paragraph of my notes' section, the balance scan's counts, corrected as below (it said six helped and ten in irons, counting three runs of the probe at 2.0). It is two commits on this report's section of 23:13 (f8a203b):
- **612bed9**, nudges 107 and 108, set out below;
- **06b65dd**, `…/pkg-90` merged at **0f0fdf3**, the trunk at 5cf9d3a5. That is the tip `…/pkg-90` stood at when I merged, past nudge 108's 31a9fa3b. It brings package 130 (`__main__.py`, `agents/consent.py`, `settings.py`, two lines of `ui/console.py`, `tools/bundle*`, `tests/test_downloads.py`) and the viewer's V3 and V4 (`client/`, `tests/test_view_geometry.py`), with their records and notes. Git merged every file, and no line was resolved by hand. Both sides' sections of `docs/dev/TuningNotes.md` are whole. The merged tree is 0f0fdf3's but for my eight files.

**Old, everywhere below, is 0f0fdf3**, run fresh on its own worktree. Its engine is d719009's but for package 130's four files.

**Nudge 108's two items are carried in this hash**, as said at 23:13.

**Its files** (each in my row): `freesail/evolutions/scripts.py`, `runner.py`, `freesail/orders/verbs.py`, `tests/test_lateen_whole.py`, `tests/test_yard_level.py`, `tests/test_boat_towed.py` and `docs/dev/TuningNotes.md`. The notes' section is rewritten whole, items 1 to 7, for a reader who did not move them. No data file moves.

### Nudge 107, item 2: the cast a help, never a hindrance

**The rule (JUDGEMENT, said with why).** She is cast only where she is not paying off by herself:
- **when:** watched after she is filled away, she has come up a point from the furthest off she has fallen, nearer the wind than her close-hauled angle, under a knot;
- **the grace:** then she is watched two minutes. Each time she betters her way by a twentieth of a knot she is gathering way and is watched afresh. Only when she has not is she cast.
- **Why:** the probe at her file's balance, cast as soon as she came up, was held aback while she was gathering way by herself, and was worse off than without the cast (below).

**The fill away is the trunk's again,** every ship's, its lines at their own seconds. The cast is the watch's, after it (`scripts._cast_if_she_luffs`, `tend_lateen_cast`).

**Her failing roads on the trunk's code, by the orders** (truth 7-695's, her file read from her branch into scratch). By night: `call all hands`, `set plain sail`, `steer 202`, 600 s; `trim sails`, 300 s; `pipe down`, 300 s; `heave to` (or the standing order "lie to"), 600 s; `fill away` (or the standing order "fill", the wind fallen to six knots). Her heading and way after, every 30 s, and her lines:
- **starboard watch, by order:** filled away at 91 s with no headway, aback at 100. From 210 s on she lies 40 to 44 degrees off with 0.6 to 0.9 kn of sternway, her helm at 25 degrees a-lee, steady to 900 s: "Braced full ten minutes, she has gathered no headway and makes sternway, under a knot, the wind 44° on the starboard bow." (690 s).
- **larboard watch, by order:** filled away at 63 s, aback at 72. From 90 s on she lies 40 degrees off at 1.04 kn of sternway, the helm 27 degrees.
- **larboard watch, by the standing order:** filled away at 55 s. She comes up through 21 degrees off, aback at 151, and lies 38 to 40 degrees off at 0.40 kn of sternway.
- **starboard watch, by the standing order:** filled away at once and on her course, at 1.72 kn.

So in three roads of four she lies in irons with steady sternway, and never pays off by herself.

**Her four roads, on this hash beside 0f0fdf3** (900 s after filling away; her proof from rest by the eight points, steady and in gusts, byte for byte the base's):

| Her watch, the road | Old | New |
|---|---|---|
| the starboard, by order | 41.8 degrees off, 0.65 kn of sternway | 67.5, 4.06 kn (cast at 317 s, under way at 362) |
| the starboard, by the standing order | 67.5, 1.72 kn | the same, never cast |
| the larboard, by order | 40.2, 1.04 kn of sternway | 67.5, 3.67 kn (cast at 183 s, under way at 242) |
| the larboard, by the standing order | 38.5, 0.40 kn of sternway | 59.9, 1.22 kn (cast at 217 s, under way at 441) |

**Proven on the three probes**, as the list asks: the xebec, the polacre and the tartane probes, their whole lateens dipping, by night (02:00), seed 7, the wind from the north at 2, 3, 4, 6, 12 and 20 kn, both tacks. Each sailed plain sail close-hauled and trimmed, hove to 1,500 s, then `fill away` as she lies and, from a copy, with 0.8 kn of sternway put on her: 900 s. **All 72 runs are byte for byte the trunk's on this hash: the cast never comes.** The xebec probe and the tartane probe up to 12 kn heave to and fill away by themselves. The polacre probe is not hove to in this matrix in any wind, nor the tartane probe in 20 kn; their `fill away` is given as they lie all the same, and moves nothing either.

**With the tartane probe at her file's balance (`clr_x_m` 2.0) and her file added** (120 runs): 110 byte for byte. The ten moved are each where the trunk was not under way at 900 s:
- **the probe at her balance in 4 kn** (four runs): cast, and given up 159 and 175 s on ("She will not cast"). Over the last two minutes she is 45.7 degrees off at 0.19 kn, and 41.1 at -0.01 with sternway at the start, where the trunk lay 34.7 at -0.18 and 23.5 at -0.29. Run to 1,800 s, she is under way at 1,347 and 1,450 s, where the trunk never was;
- **the probe at her balance in 20 kn** (four runs): given up 131 s on. Then she is in the trunk's own hunting cycle in irons, 27.4 degrees off at -1.46 kn on the last two minutes' mean, against 27.5 at -1.47;
- **her file in 3 kn, with sternway at the start** (two runs): under way at 818 s, and on her course from 1,020 s at 0.72 kn. The trunk lay in irons, 19.0 degrees off at -0.34 kn.

**The probe's balance scanned** (0.5, 1.0, 1.5, 2.5 and 3.0 m, the same winds, the starboard tack, as she lies and with sternway; 60 runs): 44 byte for byte. The sixteen moved were run to 1,800 s:
- **four helped:** three are under way or making headway where the trunk lay in irons with sternway, and one is under way 441 s sooner;
- **twelve lie in irons on both:** the same hunting cycle, her head within 1.1 degrees of the trunk's distance from her close-hauled angle and her way within 0.02 kn, on the mean of 900 to 1,800 s.

**The margin, stated:**
- **Never full later:** the fill away's line is at the same second in every run, and every run with headway on her course on the trunk has it on this hash, no later.
- **Where both lie in irons:** never more than 2 degrees further from her close-hauled angle, nor 0.05 kn slower, on a quarter hour's mean (measured 1.1 degrees and 0.02 kn).
- **Where she is cast and gets under way:** she may fall off past her course before she comes to it (her file in 3 kn, 123 degrees at 735 s), and is on it within five minutes. That is the one sense in which she is "further off the wind" than the trunk, which lies in irons.

**Not mended, said:** in some light airs the probe at her balance will not cast by her rig's means. Its great lateen holds her head up whatever the jib does. The cast gives it up in two minutes, and she is left as the trunk leaves her.

**The give-up's line is true of why she stops,** and leaves her as a seaman would: each sail given back the trim it had as she was cast, her helm her course, and the cast never begun again in that fill away.
- "She will not cast; draw the jib and trim the mizen as she lies." is said where her head has not fallen off a further point in two minutes with her jib held, or her jib is held at seven minutes.
- "She has not gathered steerage way; trim the mizen as she lies." is said where only the lateen is eased at seven minutes (light airs: the probe at a balance of a metre in 3.5 kn, gathering way still).
- **Every casting loop is bounded:** in the engine by the two minutes of a point and the seven minutes, and in the tests by `for` loops alone.

**Pinned** (`tests/test_lateen_whole.py`), each failing with its mend undone:
- the cast's whole road, on the probe at a balance of a metre in 3.5 kn: cast at 292 s, the jibs drawn at 601, the mizen at 711, on her course at 1.5 kn;
- **the give-up fires:** the probe at a balance of 1.25 m in 3 kn, cast at 316 s, "She will not cast" at 573, each sheet given back and her helm her course, and no second cast;
- she is let be where she gathers way by herself: the probe at her balance in 6 kn, watched from 232 s and watched afresh ten times and more, never cast;
- orders given in a cast (item 5);
- the guard: a hull with steerage way filled away as before.

The moved pin of 4cf7c8b (`test_at_fill_away_a_lateen_on_her_weather_side_is_shifted_first_as_she_lies`) is the trunk's again, its line "Hauled aft the head sheets; ..." back.

### Nudge 107, item 1: a truth on every committed file

`test_truth_filled_away_with_no_way_on_her_no_ship_without_a_whole_lateen_casts`, all nineteen files.
- **The scene:** each in six knots, plain sail, `heave to` 600 s, sternway put on her (0.8 kn), `fill away`, 900 s.
- **Held:** never cast, never said, and her watch's mark has no key of the cast's in it.
- **With the whole-lateen guards dropped** (any set sail cast by), 12 of the 19 fail.

### Nudge 107, item 3: the yard carried away during the taking-in, one true line

**The cause:** `Runner._set_not_wanted`'s wreck branch counted a sail in its gear, its wreck hanging, as standing.
- **Now** a sail in its gear, wreck or none, does not stand, as the order reads it (`verbs._taken_in_first`). One standing with its wreck hanging still cannot be taken in, and is said with the way out.
- **The great yard carried away 20 s into its brailing for the tréou:** the mainsail is brailed up ("Took in the mainsail; brailed up to its yard."), and the tréou is set (270 s). Nothing says the mainsail cannot be taken in.
- **The other way round,** the tréou's yard carried away as it is lowered: "Let go the main treou sheet and lowered the yard." and "Could not take in the main treou: the main treou's yard or mast is wrecked or sent down." (`take_in_flying.yaml`'s own words: lowered, it cannot be sent down). Then the mainsail is set. Before, a belay said in the same second that the tréou could not be taken in.
- **The wreck standing:** the yard carried away and the taking-in belayed with the mainsail still set. The tréou's set is belayed with the way out: "..., and the mainsail cannot be taken in: it went with the main lateen yard when it carried away; cut away the wreck, then shift the main lateen yard for a spare.". `set the treou` given then is refused in the same words.
- **Pinned:** both ways round, and the wreck standing. She never stands under both. With the old branch back, they fail.

### Nudge 107, item 4: under way from an anchor, words true of what she carries and has set

The cast from an anchor hoists her topsail and her jib and sets no lateen (`GetUnderWayScript`'s fore-and-aft road).
- **The boom:** "the main boom steadied over" is said only where she has a boom mainsail. The polacre and the tartane now hear "Let fall! Sheet home! Hoist away the topsail. Man the bars; heave round!".
- **The main sheet:** "haul aft the main sheet" is said where she has a boom mainsail set, on a hull carrying a whole lateen. The three probes now hear "She has paid off; right the helm, draw the jib[, brace round the topsail yard]."
- **Today's nineteen are unmoved from an anchor:** A2's two anchor runs on all nineteen, byte for byte (below).
- **Found, not mended:** the five boats are under way under the jib and are also told "haul aft the main sheet". Mended at the cause, their words would move, and the list asks that the nineteen stay unmoved. It is one condition, for the lead.
- **Pinned:** the three probes from an anchor (`test_got_under_way_from_her_anchor_a_whole_lateen_hull_is_told_only_of_what_she_has`).

### Nudge 107, item 5: the four small ones

- **`set the treou` given twice:** the second waits behind the first, as any order given twice follows the same work. Belayed, both sets are now said in one line ("Belayed setting the main treou: ..."; before, twice in one second). Pinned.
- **A belay during a cast:** the cast is now the watch's handling after the fill away, not work. A `belay` finds no work ("There is no work in hand or waiting to belay."), and the cast runs to its end, its sheets given back then. **So the jibs are never left held to windward**, and no sheet is let draw by the belay. Work given on a cast sail (`trim sails`), a whole-ship manoeuvre or `heave to` leaves the cast off before its first step, each sheet given back and her helm her course (`leave_off_lateen_cast`, read in `Runner._begin`). Left off after it, a `heave to` had its foresail backed and then given back drawn, and a `trim sails` left her helm hard over. Pinned with `heave to`.
- **`tack ship` and a second `fill away` during a cast:** `tack ship` is refused at the order, as at any time, "She has not way enough on her to stay: 0.3 kn through the water.", and `wear ship` likewise; the cast goes on. `fill away` again is refused: "She is not hove to.". Neither waits. Pinned.
- **The tow:** she is left in tow, veered astern on her painter, as the snapshot reads her once her dealings stand the errand down. The words now say so: "Belayed sending the boat; the helm and the yards left as they stand, the boat veered astern again on her painter.". Pinned with her in tow 120 s on. **Found, not in my row:** 55 s after the belay her dealings say "... she is at the booms. Send her again when you please." of a boat in tow (`world/dealings.py`), and for those 55 s she is served neither alongside nor in tow.

### Nudge 108, item 1: a whole lateen's set calls all hands where the watch is too few

- **Built as a condition, the settee's form:** `too_few: all hands` read by the sail (`Runner._crew_line_of`, `WHOLE_LATEEN_TOO_FEW`). It is not written in `set_lateen.yaml`, which sets the 74's and the 64's mizen course and driver too.
- **Too few is the settee's:** fewer than half the hands asked, after the company's clamp. The probe with a company of seven gives five to the work. By night her watch of two calls "All hands! (to set the mainsail)" and they are piped down after. By day her watch of three begins it short-handed, as a settee's three begin its six. Pinned.
- **The tartane's file is not reached by it, said plainly.** Her company of ten gives eight to the work, her master and mate hauling on no rope. Half is four, and her watches by night and day are four, five, five and six. She sets her great sail short-handed as before ("Only five hands to the mainsail; ..."), and truth 7-687 still waits. Two ways would reach her, each the lead's word:
  - a whole lateen's set called too few below its whole party (a figure of its own, JUDGEMENT);
  - her file's own number for `set_lateen` (her builder's).
- **Today's nineteen, old beside new:** every set of the 74's and the 64's mizen course and driver, 80 runs, byte for byte (below). They were run by night and by day, each watch, by the watch and with all hands, and with the company made short in process to fourteen and to six fit hands; 24 of the runs are short-handed. **The bilander carries no lateen:** her settee is class lug and `set_settee`'s.

### Nudge 108, item 2: `trim sails` on the bad hand never sheets a whole lateen onto its mast

- **The cause:** `TrimSheetScript.begin` (package 32e, older than A1d) cleared a single sheet's side, and so did easing one at the pin (`verbs._work_sheet`). A whole lateen's cloth was then read on its yard's side, to windward of its mast on the bad hand: held aback.
- **The mend:** a whole lateen's sheet is trimmed and eased on the side it is drawn to, and keeps it. That is A1d's rule, as `trim.set_sheet_angle` already keeps it.
- **Her file** (scratch), after `tack ship and leave the lateens` in 15 kn, trimmed every two minutes for fifteen minutes:
  - before, she was taken aback four times and came across the wind;
  - **now never**, on her course at 3.57 kn;
  - untrimmed, 3.96 kn.
- **The difference is her topsail yard:** the trim braces it from the tack's 64 degrees to 56, as on the good hand, where it costs her nothing (3.99 kn trimmed and untrimmed). Each lateen's own trim gains her speed (her mainsail's alone 4.03 kn). That is the yard trim's, said and not mended.
- **The probes**, the same road: the tartane probe was held to windward the whole fifteen minutes and fell from 5.72 to 2.08 kn, and now is never held and makes 5.80; the polacre probe fell from 4.59 to 2.64, and now makes 4.40 (her square main braced in by the trim). The xebec probe's trim moves nothing, old or new.
- **`ease the mainsail sheet` on the bad hand** said "...; aback." and left her at 2.93 kn five minutes on; it is not aback, and she makes 5.56 kn.
- **Pinned:** both. Each fails with its mend undone.
- **A pin moved, old beside new** (the notes): `test_a_relief_that_waits_behind_work_on_its_sail_is_said_to_wait` (nudge 77, item 3).
  - Its scene put the tartane probe's lateens on the bad hand in 40 kn. A trim of the mainsail begun after it cleared the sheet's side and held the lateen aback, which made the warning ("... the mainsail aback against the mast; ... shift the mainsail or box her off when the hands are done trimming the mainsail.").
  - On the bad hand alone the yard warns only from 45 kn (A1d).
  - Now its lateens are held aback 120 s on. Its asserted line is the same, and it passes on the trunk and on this hash.
- **Found, not in my row:** in 45 and 50 kn on the bad hand the trims stack, and the warning reads "... when the hands are done trimming the mainsail and trimming the mainsail" (`physics/strain.py`'s `_shift_held`).

### Today's nineteen files unmoved: old (0f0fdf3) beside new (06b65dd)

Each is the rebuilt script of the sections above, run on 06b65dd's worktree and on 0f0fdf3's. **Every one is byte for byte, and 0f0fdf3's are d719009's to the byte:**
- A2's harness: 285 runs. The two anchor runs of all nineteen are among them, so today's nineteen are unmoved from an anchor; so are the heave-to-and-fill-away pairs;
- the declaration's 266 cases, and every reading, scenario and catalogue entry a seat is served;
- the nineteen in gales: 380 runs;
- the graph and the snapshot through rest, a tack, a wear and a box off: 19 files;
- every yard's level: 103 yards;
- every sail set by its own order, and `make all sail`: 275 runs;
- every set of the 74's and the 64's lateen mizen course and driver: 80 runs, 24 of them short-handed.

### The fast tier whole, on 06b65dd and on 0f0fdf3, test by test

From the tree's root, `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"`. Each side ran in the same eight shards, alternating, each with its own junit, each under 22 minutes.

| | 06b65dd | 0f0fdf3 |
|---|---|---|
| **Fast tier whole** | 9,713: 9,704 passed, 8 skipped, 1 xfailed, **0 failed** (74.6 min, the shards' sum) | 9,664: 9,655 passed, 8 skipped, 1 xfailed, 0 failed (71.0 min) |

- **Every test of the base is there with the same outcome; none is gone.** The moved pin, the relief that waits behind work on its sail, passes on both.
- **49 new, all passed,** the step's own: `tests/test_lateen_whole.py` 33 (the cast's five, the nineteen files' truth, the three probes from an anchor, the bad hand's three, the set's two), `tests/test_yard_level.py` 15 and `tests/test_boat_towed.py` 1. Some were 4cf7c8b's already; that hash was never merged into `…/pkg-90`, so they are new against it.
- **The lead's nudge 112, truth 7-800** (`tests/test_downloads.py::test_truth_7_800_everything_the_game_opens_lies_in_what_the_downloads_ship`): it passed on both sides, in shard 8 (7.5 s and 9.5 s). It did not draw the fault here.
- The 8 skipped and the 1 xfailed are the same cases both sides. No harbour or browser test failed.

### `tests/test_mends_126.py --slow` on 06b65dd

**46 passed** (24 min 43 s), as on 4cf7c8b and d719009. Truth 7-779-b's cases passed, so its declared exceptions hold exactly.

### Checked on 06b65dd

- `ruff check` and `ruff format --check` clean, with ruff 0.15.8.
- No carriage return in the diff from 0f0fdf3. No line over 100 characters in its six Python files.
- No model or maker's name in any added line, and no attribution in either commit.
- `python tools/gen_ships.py <scratch>`: 19 of 19 byte for byte.
- **A correction on my shard lists, which lost nothing:** three test files have no shard, and never had one in this session's runs: `tests/test_boat_names.py`, `test_door_follows.py` and `test_ships_hierarchy.py`. All of their tests are slow, so no fast tier reported whole here left a fast test out. The new `tests/test_downloads.py` (19 fast tests) is in shard 8.

### For the lead

- **Her great sail's all-hands call (truth 7-687)** is not reached by the settee's rule, as built. Her watches of four to six are half or more of the eight her company gives. Two ways would reach her:
  - a whole lateen's set called too few below its whole party, a figure of its own (in my row; one line, on your word);
  - her file's own number for `set_lateen` (her builder's).
- **The five boats got under way from a grapnel** are told "haul aft the main sheet" under the jib alone. That is one condition, which moves their words; left as it is, since today's nineteen stay unmoved.
- **`world/dealings.py`, not in my row:** a towed boat's errand stood down says "she is at the booms" of a boat in tow. For the 55 s before that she is served neither alongside nor in tow.
- **`physics/strain.py`, not in my row:** "... when the hands are done trimming the mainsail and trimming the mainsail", where trims of one sail stack (`_shift_held`).
- **The yard trim on the bad hand:** `trim sails` braces her topsail from the tack's 64 degrees to 56. It costs her 0.39 kn there and nothing on the good hand. Said, not mended.
- **A slip in this report:** the heading of the section committed at 23:13 says "23:30 UTC".

**Not run, said:** the slow tier whole, which the lead's nudge 107 leaves to the cloud's run at the gate.

## Nudge 113 received: 06b65dd left as it stands; the small hash after it, in hand (2026-11-29, 03:16 UTC)

**06b65dd is not changed.** The commits on `…/pkg-90-served` after it touch this report and my notes' paragraph alone (dcacbbb and this one).

**The small hash** is cut when 06b65dd has joined or been sent back, on `…/pkg-90` as it then stands. It carries:
1. **Truth 7-687 (the lead's answer 1):** a whole lateen's set is all hands' work where the watch on deck cannot man the whole party it asks, after the company's clamp. That is a figure of its own for a whole lateen, not the settee's half. It is the engine's line, lateen hulls alone, with the 74's and the 64's mizzens proven unmoved as before.
2. **`world/dealings.py`, a towed boat whose errand is stood down (answer 3):**
   - the words made true of a boat in tow;
   - served as the one or the other throughout, never neither.
   - **The file is not in my §7.1 row.** I count it widened to me for this alone, on the lead's ruling of nudge 113, and will say so with the hash.
3. **`physics/strain.py`'s "... trimming the mainsail and trimming the mainsail"** (answer 4), if the lead rules it into the small hash.

**Answer 4's question, for the reader and the lead: it can be heard on a lateen hull alone, never on a ship of today's.**
- `_shift_held` is read only by `_pressed_words`.
- That is reached only where a spar is marked pressed, `ship.extra[LATEEN_PRESSED]` (`strain.py:220`, `:451`).
- The mark is set in `physics/sails.py` (`:1580` on) only where `lateen_pressed` is not None. That needs `trim.keeps_its_side`: a whole lateen, class `lateen` with `dipping`, not cut at the mast.
- No committed file carries one: the 74's and the 64's mizen course and driver are cut at the mast, and the bilander's settee is class lug.
- So by the lead's rule, it is owed in the small hash. `physics/strain.py` is not in my row either, so it needs the same widening, on the lead's word.

**Answers 2 and 5** are taken as ruled: the boats' words are left, as fault 34; and the bad hand's yard trim stands for now. The reader's figures for it are in the section above, under nudge 108, item 2. Untrimmed on a steady course she makes 3.96 kn, and trimmed every two minutes 3.57.

**Meanwhile** I build and measure the small hash's items in scratch, off 06b65dd, unpushed, so that it can be cut quickly.

## Nudges 115 and 116: `tack ship`'s close-hauled check, the nineteen's table and the measure (2026-11-29, 04:24 UTC)

Measured on 0f0fdf3, `…/pkg-90`'s tip as merged into 06b65dd, the trunk's behaviour here. The check is `tack.yaml`:37, `close_hauled() or params.course_deg != none`. `close_hauled()` is her apparent wind within 10° of `close_hauled_apparent_angle`, which is `ship.extra["luff_angle"]` + 5°. `luff_angle` (`physics/sails.py`) is the smallest apparent wind at which her sails, **as they are trimmed now**, draw. Nothing here is built, and nothing rides in 06b65dd.

### The nineteen kept `full and by` in 22 to 30 kn (nudge 115)

The scene: plain sail, the primer's `full and by`, the wind steady from the north at each knot from 22 to 30, seed 7, the starboard tack, 900 s; then `tack ship`.

**The check refuses none of today's nineteen that `full and by` holds by the wind.** The full-and-by helm keeps her luff angle and its own margin, so she lies 4° to 6° outside the target, inside the ten.

| | What `tack ship` gets |
|---|---|
| the brig, the 74, the 64, the cutter, the lugger, the smack | taken in every wind; tacked (the brig missed stays once, in 26 kn) |
| the corvette | taken in every wind; missed stays in every wind |
| the hermaphrodite brig | taken in every wind; tacked in 22 to 24 kn, missed stays in 25 to 30 |
| the frigate | taken in 22 to 27 kn; **refused "not close-hauled" in 28 and 29**, where full and by had broken down: 29° to 30° off with 2.4 to 3.7 kn of sternway; in 30, refused for way |
| the razee | taken in 22 to 24 and in 26; **refused "not close-hauled" in 28** (28° off, sternway); refused for want of way in 25, 27, 29 and 30 |
| the privateer and the topsail schooner | taken in 22 to 25 and in 27; in 26 and 28 to 30, full and by broken down, she failed or was refused for want of way |
| the bilander, the merchant brig | their watches were still setting plain sail and its braces 1,200 s in, so the tack waited behind that work. All hands called and given time, they tack in every wind (outside the target by 4.5° to 4.9°) |
| the five boats | refused for want of way (0.8 to 1.3 kn) in every wind; they lie 96° to 100° off under plain sail, not by the wind |

**By a course, the check does refuse ships of today's.** Steered 67.5° to 70° off (`steer 292`, `brace sharp up`, 600 s):
- refused "She is not close-hauled": the cutter (15 kn), the hermaphrodite brig (15 and 22), the lugger (15 and 22), and both schooners (22);
- their targets were 59° to 87°, since their sheets stood as plain sail left them. Every square-rigger passed, her braced yards keeping it at 48° to 56°.
- `trim sails` twice drops the fore-and-afters' targets to 37° to 41°, and they pass. **But then the smack is refused at 68° off as too far from the wind** (47.5° against 37.3; 49.4 against 38.7).

**So the check reads her sheets, not her head.** It reaches today's fore-and-afters as it reaches a lateen hull: by the lead's sorting, a fault of today's, for every ship.

**A tack ordered with a course** is not refused, but `tack ship and steer NE` is refused by the grammar: `tack ship` takes no course (`fill away` alone does). The `course_deg` branch is reached by `steer` to a course across the wind (`navigation`'s judged course), and it already brings her by the wind first: "Helm ordered: steer NE (45°); NE (45°) lies too near the wind to be laid; she is put about ... Luff up: she is brought by the wind to go about." Then "Ready about ..." follows 58 to 70 s on, and she tacks.

### The measure (nudge 116), in scratch, never committed

A scratch worktree of 0f0fdf3, with `tack.yaml`:37's check removed. The subjects: the brig, the frigate, the cutter, the lugger, the hermaphrodite brig, the privateer schooner, the smack, and the tartane, polacre and xebec probes. Each in 15 and 22 kn, under plain sail with all hands, from four starts: `full and by`; steered 67.5° off and trimmed; a point free (78.75°); and abeam. **80 starts**, each run three ways: the check as it stands, the check lifted, and luffed first (`full and by` until the check holds, at most 180 s, then `tack ship`).

- **Trimmed, the check passed in 66 of the 80 starts**, abeam among them (the frigate abeam: 62° of apparent wind against 59°). It refused 12 for want of way, and 8 as not close-hauled: the brig abeam in 15 kn, the privateer schooner abeam in 22, and the smack in all six of her steered, point-free and abeam starts.
- **(a) and (b), the check lifted: each of the 8 tacked, and none missed stays.**
  - the brig abeam in 15 kn: tacked at 458 s, 171 m to windward in 600 s, her least way -0.03 kn;
  - the schooner abeam in 22 kn: 137 s, 803 m;
  - the smack: 79 to 92 s, 551 to 694 m, never losing way (her least 1.05 to 1.73 kn).

  So in the model, a ship reaching with her way on tacks and stays. The refusal guards nothing the model's tack fails at.
- **Where she misses stays:** in 6 starts, each one the check passed. That is from full and by (the hermaphrodite brig in 15 and 22 kn, the privateer schooner and the polacre probe in 15), or pinched (the cutter in 22 kn, the polacre probe steered in 15).
- **Luffed first by hand:** the brig abeam was within the check in 12 s, tacked at 466 s, 120 m; the schooner in 5 s, 135 s, 803 m; the smack in 7 to 20 s, tacked at 91 to 103 s, 549 to 701 m. Luffing cost a few seconds, and against the lifted check from nothing to 51 m of ground; the smack in 22 kn gained up to 14 m.
- **(c), the third road, sketched and measured, not built.** `steer`'s road already does it:
  - the smack from 68° off in 15 kn tacked at 137 s, 569 m;
  - the smack from abeam in 22 kn, 154 s, 717 m;
  - the brig from abeam in 15 kn, 496 s, 217 m.

  For `tack ship`: where the check fails and the wind is no further aft than a stated bearing (a point abaft the beam, JUDGEMENT, for the ruling), the order takes `steer`'s road. It luffs her up full and by, says "Luff up: she is brought by the wind to go about.", and goes about once the check holds. Beyond the bearing it is refused in words. It would change every ship's `tack ship`, so it is the owner's.

### Where the small hash stands (nudges 113 and 114), unpushed, as ruled

Built and pinned in a scratch worktree off 06b65dd: the five items (7-687's whole party; the towed boat's stand-down, `world/dealings.py` widened; the doubled words, `physics/strain.py` widened for words alone; the bad-hand trap). Each mutant fails its pin.
- **The trap's rule (JUDGEMENT):** by the wind (within a point of her close-hauled angle), a hull with a whole lateen set has her square yards braced as sharp as their rigging allows, as `brace sharp up` does, not to the lift's peak nor in by level.
  - Over a quarter hour, her file and the three probes, both hands, in 8, 15 and 22 kn (36 starts): trimmed is never slower than untrimmed. The hash had her 0.39 kn slower and the polacre 0.26.
  - Today's nineteen under `trim sails` on both tacks and both beam reaches: 76 runs, byte for byte.
- **Found in 06b65dd's cast, mended in the small hash:** the watch ended when she gathered half a knot, so a lateen hull that then lost it and luffed was never cast. Her file by night in 20 kn, its plain sail set by all hands, so lay in irons. The watch now runs its ten minutes for a whole lateen hull; she is cast and is under way at 5.35 kn.
- **It moves figures of hers and of the polacre probe's, to be set out old beside new at the cut:**
  - her four roads by night are all on her course (3.64, 1.62, 3.78 and 1.65 kn);
  - over 160 tacks, the polacre misses stays 2 times where she missed 7, and hangs 4 where she hung 14;
  - three pins move with it.

## Nudges 117 and 118 received; the small hash ready to cut (2026-11-29, 04:39 UTC)

**06b65dd is unchanged,** and nothing of the small hash is pushed. It is cut when 06b65dd joins or is sent back, as ruled, on `…/pkg-90` as it then stands (106308c5 now, with truth 7-800's mend). So its fast tier is read with no leave for 7-800.

**The tack check is not in it** (nudge 117): it is the owner's choice, for every ship.

**Its five, as accepted, are built and pinned in scratch:**
1. 7-687's whole party;
2. the towed boat's stand-down (`world/dealings.py` widened for it);
3. the doubled words (`physics/strain.py` widened for the words alone);
4. the bad-hand trap (a whole lateen hull's square yards as sharp as they go, by the wind);
5. the cast's watch running its ten minutes on a whole lateen hull.

Each pin fails with its mend undone. The touched files and their neighbours pass, 2,939 tests, and lint is clean. Its notes' section is drafted, the three moved pins old beside new; its moved figures go in at the cut.

**At the cut, besides its tier whole:**
- the proofs of today's nineteen, old beside new;
- the reader's matrix and her roads again;
- `test_mends_126 --slow`;
- whatever the reader sends back on 06b65dd.

## The small hash cut: c36e000 (nudge 119; 2026-11-29, 06:05 UTC)

**The hash is `c36e000`**, on `…/pkg-90-served`. It was cut from `…/pkg-90` at eeef8a52 (the trunk at 14770a6c), merged into the served branch by fast-forward, then the small hash's one commit. Its fast tier is running whole now, with the proofs of today's nineteen old (eeef8a5) beside new. Both are reported under the next heading when done.

**What it holds,** each set out in `docs/dev/TuningNotes.md`, "Package 90, the small hash after 06b65dd":
1. **The reader's finding** (notes item 6): an order given in a cast is obeyed, the cast left off first and said, or refused in its words; never taken and then undone.
   - It is mended in `verbs.execute`, through which every helm, sheet, brace and halyard order passes.
   - The truth tries 148 orders by name 20 s into the cast. With the mend undone, 28 fail.
   - The small ones:
     - (a) `ease the jib sheet` with the jib held aback now eases the sheet that holds it (item 7).
     - (b) The margin is restated as measured (item 9): of 154 runs she is full later in 2, the reader's case by 21 s and another by 69 s, and never not full where the trunk is.
     - (c) The countermand's done state is pinned in an order of two sails, both ways; five mutants each fail it (item 8).
     - (d) The trap is proven at 10, 15 and 25 kn on both tacks (item 4). Her file and the three probes are never slower trimmed, where 06b65dd had her file at -0.54 kn and the polacre at -0.27. **The reader's xebec case is not reproduced:** in this scene the xebec is never slower on 06b65dd either. I need the reader's scene to prove it.
2. Truth 7-687's whole party (item 1).
3. The towed boat's errand stood down (item 2).
4. The doubled words (item 3).
5. The yard trim (item 4).
6. **The cast's watch** (item 5), its figures old beside new:
   - It moves her file in 20 kn alone, four runs. With the watch as 06b65dd's, she lies in irons there; with it, she is cast and under way at 5.35 kn.
   - **A correction to my 04:39 section:** the watch moves no pin. The three pins moved old beside new are the trap's (item 4). The watch now has a pin of its own, on her state, since no committed file or probe shows its case.

**Found on both trees, for the lead** (item 4): the polacre probe's heave-to in 20 kn by night does not hold. She fills, "hove to no longer", with her main yards left aback under the full-and-by helm. The trap moves only when that plays out. It is the trunk's, and not mended here.

## The small hash c36e000 reported: its fast tier whole, the reader's scene, and the heave-to in a fresh breeze (nudges 120 and 122; 2026-11-29, 07:30 UTC)

**The hash is `c36e000`**, on `…/pkg-90-served`, cut from `…/pkg-90` at eeef8a52 (the trunk at 14770a6c). `…/pkg-90` has not moved since, so nothing else is merged in. The *Concepción*'s file is not in it. My tests glob `data/ships`, so a twentieth file is counted with no edit if she joins first. Since that hash, only this report has been pushed (25680ba and this one).

**Its fast tier whole:** **9,873 tests: 9,872 passed, 1 xfailed, none failed, none skipped.** It ran in eight shards on four cores, 06:04 to 07:24 UTC, beside the proofs and the scratch runs.
- Test by test against 06b65dd's tier (9,713: 9,704 passed, 8 skipped, 1 xfailed), **no test that passed there fails here.**
- **164 are new, all passing:**
  - 161 in `tests/test_lateen_whole.py`: the 148 orders' truth and its guard, the reader's two orders, the eased sheet and the watch's pin, and the small hash's earlier pins;
  - 2 in `tests/test_yard_level.py`: the countermand's done state, both ways;
  - 1 of the trunk's, truth 7-800's `test_truth_7_800_holds_whatever_ran_before_it_in_its_process`.
- **4 are gone,** renamed or moved and set out old beside new in the notes: the polacre's hung-in-stays seeds (24 in 12 kn and 36 in 20 kn, now 13 and 36 in 25 kn), and the all-hands set's two cases, now `..._where_the_watch_cannot_man_its_whole_party`.
- **8 changed, each skipped there and passing here:** the hulls' diffs against git, the cutter's, the lugger's, the smack's, the frigate's, both brigs' and both schooners'. That container had no git history for f5be9110 ("the base commit f5be9110 cannot be read here"). This one has it.
- Truth 7-800 passed in its shard.
- `test_mends_126 --slow` is running on the hash now, and follows under its own heading.

**The proofs of today's nineteen,** old (eeef8a5) beside new: all seven byte for byte: the graphs and snapshots (19), the levels (193 lines), the sets (275), the gales (380), A2's harness (285), the declared words (267), and the 74's and the 64's mizzens (80 runs).

### The reader's scene for the yard trim (nudge 120)

Run as given: each probe settled as the lateen tests settle; the wind set and 300 s; `tack ship and leave the lateens` and 300 s; `trim sails` or nothing; 900 ticks, the mean of the last ten readings. **On 06b65dd it gives his figures to the hundredth.** On this hash, trimmed against untrimmed, in knots:

| Probe | 10 kn | 15 kn | 25 kn |
|---|---|---|---|
| xebec | 2.87 / 3.04 (-0.17, as on 06b65dd) | 4.51 / 4.51 | 7.07 / 7.07 |
| polacre | 3.08 / 3.08 (06b65dd: -0.20) | 4.60 / 4.60 (-0.21) | 7.34 / 7.31 (-0.27) |
| tartane probe | 3.99 / 3.96 | 5.79 / 5.69 | 8.28 / 8.16 |

Nothing is aback in any.
- **The polacre's loss is closed** by the trap's rule, her topsail yard trimmed to 64° where 60°.
- **The xebec's loss in 10 kn is not closed, and is not the yard trim's.** She carries no square yard, so the rule never reaches her. Her loss is her sheets, trimmed once to the wind she feels while she gathers way. 300 s after the tack she has 2.53 kn and the apparent wind at 58.6°, so every sheet is eased to 28° to 32°. As she gathers way the wind draws ahead to 51°, and nothing hauls them again.
  - The same trim given 600 or 900 s after the tack, her way on, ends at 3.04 kn, exactly as left alone.
- **Today's ships do the same in his scene, and more so.** On eeef8a5, `tack ship` in place of the lateens' tack, one `trim sails` 300 s after:
  - the brig is 0.23, 0.38 and 0.43 kn slower than left alone in 10, 15 and 25 kn;
  - the frigate 0.25, 0.34 and 0.47 slower;
  - the hermaphrodite brig 0.02 to 0.10 slower;
  - the cutter within 0.04, and the lugger 0.07 slower in 25 kn;
  - the two schooners and the smack faster (up to 0.39 kn), and the lugger in 10 and 15 kn.
- **So one trim given while she gathers way is slower than none on today's square-riggers** (the brig, the frigate, the hermaphrodite brig). The schooners' square topsails do not show it. The xebec's is the same kind of thing, in her sheets. A mend would change every ship's `trim sails`: the trim waiting for her way, or the sheets and yards tended again as the wind draws ahead. That is the lead's to rule, and I have not built it.
  - One road tried in scratch and dropped: a lateen hull's sheets held, by the wind, to her close-hauled apparent angle. It reached her tack's own trims too, and slowed her untrimmed (the xebec's 3.04 kn became 2.62).
- **On my own scene** (trimmed every two minutes, both tacks, 10, 15 and 25 kn, her file and the three probes): never slower, as reported at 06:05.
- **The hash's notes** (item 4) say the reader's xebec scene is not reproduced. That line is superseded by these figures, which go into the notes with your ruling.

### The heave-to in a fresh breeze (nudge 120)

Surveyed on this hash: her two files (her branch's tip, b6c7dac1, run in scratch) and the three probes, in 10, 15, 20, 25 and 30 kn, 1,500 s from `heave to`. Two scenes:
- **by day:** truth 7-685's, all hands, plain sail, braced sharp up;
- **by night:** the reader's matrix, 02:00, the watch alone, plain sail, `trim sails`.

**The polacre's own fault** (she fills, "hove to no longer", her main yards left aback under the full-and-by helm) is seen in no other hull. It comes by night alone, in 10, 20 and 30 kn; in 15 she is never hove to. By day she heaves to and holds in every wind, though outside truth 12's band (49° to 73° off in 10 kn, 1.7 to 3.2 kn in 15 to 30). I have not shown that it is her balance that does it.

**A fault that does reach whole lateen hulls in a fresh breeze:** the heave-to fails, "Could not heave to: she would not lie to on the starboard tack, the wind on the starboard bow; the topsail left aback and the helm amidships." Her lateens drive her at about 5 kn with the topsail aback. Left so, she falls off and runs before it.
- **The tartane and xebec probes do it in 20 to 30 kn,** by day and by night. They run off to 173° to 179° at 3.6 to 6.5 kn.
- **Her files do it by night alone, short-handed** ("Only four hands to heave to"): the trader in 25 kn, the guarda-costa in 30, each then taken aback.
- **By day, all hands, her files never do.** So it reaches the tartane's file only with her watch alone. Whether that makes it owed before her file is the lead's to say.

**In what winds her truth 7-685 holds** (hove to, under 1.6 kn, 45° to 65° off, steady within 30°, never aback):
- **by day, as the truth is written:** both her files in 10, 15 and 20 kn: 58.6° to 60.1° off at 0.79, 1.16 and 1.51 kn. In 25 and 30 kn she lies hove to, steady at 59° off and never aback, but at 1.85 and 2.19 kn: over its 1.6, the band's speed alone.
- **by night, her watch alone:**
  - the guarda-costa in 10 and 15 kn; outside it in 20 (75° off) and 25 (65.9°), and in 30 she would not lie to;
  - the trader in 20 kn; in 10 kn outside it by the band's edge (65.0°); in 15 and 30 kn lying abeam; in 25 she would not lie to.
  - In 15 kn by night, the trader's watch had left her nearly in irons before the order (38.7° off at 0.68 kn).

Each of these is the trunk's heave-to, not the small hash's. Nothing in it is built.

### For the lead
- **Stage `c36e000`,** as nudge 120 says, on its tier above. The xebec's 10 kn is open for your ruling on every ship's trim, and not in it.
- **The heave-to findings** are for the lead's sorting: the polacre's fill by night, and a whole lateen hull that will not lie to in a fresh breeze.

## `test_mends_126 --slow` on c36e000 (nudge 123; 2026-11-29, 07:55 UTC)

**46 passed, none failed,** in 25 min 55 s on four cores, on the hash as staged (`c36e000`, untouched since). 06b65dd's run was the same 46, in 24 min 44 s.

Nudge 123's sorting is received, and nothing is built from it:
- the trim given while she gathers way is fault 37's;
- the polacre's fill by night is owed before her file;
- the whole lateen hull that will not lie to is held until the lead asks;
- truth 7-685 in 25 and 30 kn is the tartane's band.

I wait for the lead's list.

## Fault 38 surveyed on today's code, before the cut: two things the berth cannot answer, put to the lead (nudges 125 and 127; 2026-11-29, 11:15 UTC)

**Nothing is cut.** c36e000 has not yet joined: the trunk is at 3f8cf6f9, and `…/pkg-90` at eeef8a52. Its `freesail/` and `data/` are the same as eeef8a5's, so this survey on eeef8a5 reads today's game. Nudge 127's comment (`freesail/ship/schema.py`, at `slack_in_stays`) is noted for the hash.

The survey:
- **Ports:** the 23 of the four regions where the world lays ships up:
  - channel-west: Brest, Dartmouth, Falmouth, Morlaix, Plymouth, Roscoff, St Mary's, Torbay;
  - biscay-north: La Rochelle, Le Palais, Lorient, Paimboeuf, Rochefort;
  - biscay-south: Corunna, Ferrol, Royan, Santander, Vigo;
  - portugal: Cadiz, Lagos, Lisbon, Oporto, Setúbal.
- **Each run:** each hull is laid in ordinary by the world order, and at the anchorage by the far order with her far captain taken off, as the old test lays her. She is taken up by `command.take_up` and followed minute by minute for 13 h.
- **State:** 126 of the 690 runs are in: Brest and Ferrol whole, Falmouth and Rochefort but two each, Plymouth and Lorient begun. What follows is from those and from the chart.
- **Today's grounding, as the lead measured it:** at Falmouth the razee, the 64, the 74 and the three-decker take the ground aft 2 to 3 minutes after the take-up, as they drop back toward the bank. They lie aground 155 to 453 minutes of the 13 h, in ordinary and at the anchorage alike. At Rochefort the three-decker grounds. No other hull has grounded so far.

### 1. The proof's "under 0.1 m/s at every minute" fails on hulls that are afloat and brought up

- **At Brest and Falmouth, every hull that stays afloat has way over the ground of 0.1 m/s and more after she has settled:**
  - all 30 of Brest's runs, 50 to 127 minutes each, at up to 0.94 m/s;
  - all 20 of Falmouth's runs afloat, 81 to 255 minutes each, at up to 0.97 m/s;
  - Plymouth's first 9 runs, each.
  - Each had one anchor down and brought up throughout, and has no line of dragging in her log.
  - At Ferrol no run of 30 has any minute over 0.1. At Rochefort 6 of 28 have, 22 minutes in all, at up to 0.51 m/s.
- **What she does** (the brig in ordinary at Falmouth, through four hours of the ebb):
  - The wind is SW and the ebb sets S at 0.3 to 0.48 m/s.
  - Her cable falls slack: her hawse comes in to 48 to 62 m from the ground, on 72.9 m of scope.
  - She runs up across her circle at up to 0.87 m/s through the water, comes to her cable's end, and is spun round: her head goes through 360° in about 20 minutes, again and again.
- **The cause is the cable, not the berth.** `freesail/physics/anchor.py`'s `cable_forces` pulls only once the cable is straight beyond its scope, and there is no weight in it. So inside her circle nothing holds her head to wind or tide. A hemp cable's weight in the water would pull her back well before it came straight.
- **Not the take-up's.** The old test's own world sheers the same way: the player's cutter, brought to her best bower in Carrick Road by the let-go evolution and followed 12 h, has 138 minutes of 0.1 m/s and more after she settles, up to 1.03 m/s. So it is every ship riding at a single anchor in a tideway.
- **Not the helm.** At the take-up the helm goes on steering her to the course the waking gave it, and the rudder hunts to ±35°. (`laid_at_her_anchor` leaves the helm's mode as it was; the come-to-anchor evolution puts the helm amidships when she is brought up.) With the helm put amidships the sheer is the same. Minutes of 0.1 m/s and more, helm amidships against as taken up today:
  - the brig at Falmouth, 244 against 251;
  - the bilander at Falmouth, 262 against 81;
  - the brig at Brest, 66 against 89;
  - the bilander at Brest, 40 against 62.
- **I stop on it.** The mend wants `freesail/physics/anchor.py`, and neither my §7.1 row nor the card names it. For the lead:
  - **(a)** open `anchor.py` to the engine to give the cable its weight in the water. That would move every ship riding at an anchor in every scene, with every recorded passage and pin that rides at one, each to be declared;
  - **(b)** or read the proof's way as what the berth answers: never aground; one anchor down, its ground fixed once it has bitten (no drag); her hawse within her scope of it. The sheer would then be carried as a fault of its own.
- **Also asked:** I read "once she has dropped back" as from the minute her way has been under 0.1 m/s ten minutes together. As she first comes to her cable's end she surges, at up to 0.93 m/s. At Brest, Falmouth, Ferrol and Rochefort she settles within 9 minutes; at Plymouth one run does not settle for 161.

### 2. The seaman's berth moves smaller hulls at eight ports

I read "the berth chosen by her draught" with the game's own anchoring rules: a fathom under her keel where she lies at the lowest of the tide (`UNDER_KEEL_AT_LOW_M`), and afloat at the lowest of the tide over her swinging circle (`_scope_warning`'s circle, her cable along the ground plus her length, the scope veered at the highest tide). A charted danger in the circle fails it; the nearest such point to the anchorage point is taken. On the chart alone:

- **The razee, the 64 and the 74 stay at the anchorage point at 12 ports:** Brest, Plymouth, St Mary's, Torbay, Le Palais, Corunna, Ferrol, Royan, Vigo, Cadiz, Lagos and Setúbal.
  - They move at nine: Dartmouth 861 to 1,503 m; Falmouth 176 to 181; Morlaix 105; Roscoff 345; La Rochelle 87 to 134; Lorient 81 to 101; Rochefort 235 to 1,040; Lisbon 135 to 138; Oporto 659 to 715.
  - At Paimboeuf and Santander there is no berth for them within a mile.
  - The three-decker goes with them, and moves at Corunna too (30 m).
- **Smaller hulls move too, at eight ports:**
  - **Falmouth:** the corvette 21 m and the frigate 134 m.
  - **Lorient:** the frigate 42 m. This is the frigate France's business lays up there, so it moves every world with France's business.
  - **Morlaix:** seven hulls, 15 to 60 m.
  - **Dartmouth:** eight hulls, 45 to 819 m.
  - **Paimboeuf:** nine hulls, 30 to 825 m.
  - **Santander:** eight hulls, 30 to 351 m.
  - **Oporto:** eleven hulls, 425 to 618 m. Its anchorage point is in 2.2 m at the chart's datum.
  - **Lisbon:** every hull, the boats with them, 30 to 150 m. Its point, in 13.2 m, has the chart's land 15 m to the north of it; written to a tenth of a minute it is on the land, and the world order refuses it.
- **Your "every smaller hull byte for byte"** can hold only where the point serves them. At these eight ports it does not, by the chart. To rule:
  - **(a)** the seaman's rule as above, each hull it moves declared old beside new;
  - **(b)** or a rule that moves only the razee, the 64, the 74 and the three-decker. That would leave smaller hulls on ground the chart says will not float them at low water (Oporto, Paimboeuf, Santander), so I do not offer it as mine.
- **The anchorage has no extent in the files** (the anchorage features carry none, and the port's file only its point). The search radius is judgement:
  - within a mile: the razee, the 64, the 74 and the three-decker have no berth at Paimboeuf and Santander;
  - within half a mile: none either for the 74 and the three-decker at Dartmouth, nor for the 64, the 74 and the three-decker at Rochefort.
  - There the order would be refused in words. Which radius, or another?

### 3. The hulls and the harness

- **The proof is of fifteen hulls, not twenty:** the fourteen ships of today's and the *Concepción*. The five boats cannot be laid up or taken up: `command.take_up` refuses a boat ("… is a boat; go aboard the ship you take command of"), and no world order puts a boat on the sea as a ship (`DESCRIPTIONS` names none). The old test also runs over these fourteen (fifteen once she joins). Is a proof of a boat at her own grapnel wanted, or is fifteen the lead's twenty?
- **The harness's first run was wrong, and is not used.** I had given each hull "bound for" the anchorage's coordinates. A passage to a point, unlike one to a port, is sailed again when the tide serves (`captains.py`, the in-port business). So every hull weighed about six hours after the take-up. The runs now give her "bound for" the port, as the old test does.
  - At Lorient and Vigo the port's own plan from the anchorage crosses the land ("Lark's plan crosses the land on the leg to 47 38.8 N 3 23.3 W"). There the survey ends her voyage itself after the take-up, and the record says so.
  - Positions are written to a thousandth of a minute.

### For the lead
- **Rule on the way at single anchor (1):** open `freesail/physics/anchor.py` for the cable's weight, or the proof's way read as no drag and within scope.
- **Rule on the berth (2):** the seaman's rule and its smaller hulls, and the radius of "the port's anchorage".
- **Say on the boats (3).**
- **And the helm at the take-up:** say whether it should be left amidships, as the evolution leaves it brought up. That moves every hull's minutes after a take-up, and the berth does not need it.
- The whole survey (690 runs) is in by about 14:45 UTC and follows under its own heading. I cut when c36e000 has joined or been sent back, as the nudge says.

## Fault 38: the list of what nudge 128's rule moves or refuses, before the cut (nudge 128; 2026-11-29, 11:55 UTC)

**Nothing is cut**: c36e000 has not joined (the trunk at 32910aa4). Nudge 128 is received: (1) (b), the sheer is fault 40; (2) as ruled; (3) fifteen; (4) the helm as it is. This is the list it asks for first. It comes from the rule as I will build it, run in scratch over every port and every shipped world, on today's code.

**The rule as built:**
- **Her swinging circle:** about her anchor, her cable along the ground and her own length, as `scripts._scope_warning` reckons it. The cable is the scope the take-up veers (five times the depth, at most her anchor's whole cable) at the highest of the tide, along the ground at the lowest: the widest circle she swings.
- **The ground:** the chart's depth every 15 m over the circle against her draught at the lowest of the tide (`Chart.aground`'s test, a place with no depth on the chart not touching, as there), and each charted danger within its reach (`Chart.danger_under`'s).
- **The tide:** the lowest is the place's mean level less every constituent's amplitude, and the highest the level plus them (`Tide.constants_at`; the nodal factors taken as one).
- **Moved** if she would touch anywhere on that circle; then laid at the nearest place within a mile of the anchorage point where she has a fathom under her keel over her whole circle (`UNDER_KEEL_AT_LOW_M`). **Refused** where there is none.
- **Where it acts:**
  - the world order `in ordinary`, the scenario's `regime: in ordinary` and the business's lay-ups, which all lay her at the anchorage point today;
  - the take-up and boarding of a hull asleep at her anchor (`laid_at_her_anchor`). A hull moved there is laid dropped back to her scope from her berth, head to the stream.
  - A hull laid up where she lies (the player's old ship, `_settle`; a transfer) is not touched.
- **Cost:** the test is about 0.01 s a hull. A search, where one is wanted, is about 0.5 s, kept for the process.

### The shipped worlds and the regions' business
- **Every shipped world was made, begun and run a minute** (54 scenarios), and every far hull at an anchor or in ordinary in it was read:
  - **blockade's *Hortense*** (the frigate in ordinary at Brest) floats at Brest's mark and stays;
  - **the business's frigate in ordinary at Brest**, in each of the eight shipped worlds with the business on that lay one up (*Vigilante*, *Brave*, *Bayonnaise*, *Sans-Souci*), floats and stays;
  - **lugger-roscoff's two traders at Morlaix's mark** (the merchant brig *Anna Maria* and the topsail schooner *Commerce*) would touch on their circles. They would be moved 60 m and 47 m if taken up or boarded at their anchor; asleep, their far place is unchanged. Every other anchored far hull of the shipped worlds floats.
- **No shipped world lays up, or anchors, a razee, a 64, a 74 or a three-decker at any port.** So none depends on a large hull at a port with no water for her, and I do not stop.
- **The regions' business lays up five frigates.** Those at Brest, Rochefort, Ferrol and Cadiz float and stay. **The one at Lorient moves 95 m.** Her circle at Lorient's mark reaches 4.07 m at the lowest of the tide 101 m to the ESE, against her 4.6 m. No shipped world draws her (the shipped worlds with the business are in the Channel).
- **The traders and fishermen the business draws into an anchorage** (merchant brig, topsail schooner, lugger, smack) are moved only if taken up or boarded there; asleep their far place is unchanged. In the four regions:
  - the merchant brig at Dartmouth 651 m, Morlaix 60, Paimboeuf 330, Lisbon 120 and Oporto 620;
  - the schooner at Dartmouth 638, Morlaix 47, Lisbon 120 and Oporto 607;
  - the lugger and the smack at Lisbon alone (105 and 101 m).

### The four regions' 23 ports: the world order and the take-up
**Eleven ports float every hull:** Brest, Plymouth, St Mary's, Torbay, Le Palais, Ferrol, Royan, Vigo, Cadiz, Lagos and Setúbal.

| Port | Moved (metres from the mark) | No berth within a mile: refused |
|---|---|---|
| Falmouth | corvette 154, frigate 171, razee 186, 64 190, 74 195, three-decker 295 | — |
| Dartmouth | bilander, brig, merchant brig and hermaphrodite brig 651, both schooners 638, corvette and frigate 854, razee and 64 1,544, 74 1,565 | three-decker |
| Morlaix | bilander 45, both schooners 47, brig, merchant brig and corvette 60, frigate 90, razee 136, 64 188, 74 295 | three-decker |
| Roscoff | three-decker 631 | — |
| La Rochelle | 64 242, 74 256, three-decker 378 | — |
| Lorient | frigate 95, razee 134, 64 and 74 148, three-decker 183 | — |
| Paimboeuf | brig and merchant brig 330, corvette 435, frigate 1,068 | razee, 64, 74, three-decker |
| Rochefort | razee 1,039, 64 1,039, 74 1,040, three-decker 1,050 | — |
| Corunna | three-decker 134 | — |
| Santander | corvette 192, frigate 720 | razee, 64, 74, three-decker |
| Lisbon | all fifteen, 101 to 150 | — |
| Oporto | all but the lugger and the smack, 573 to 869 | — |

- **The frigate and the corvette at Falmouth move: they do touch,** by the rule's own test without margin.
  - The frigate's circle at Carrick Road's mark (135 m) reaches 3.73 m at the lowest of the tide 134 m to the ENE, the St Mawes side, against her 4.6 m.
  - The corvette's (127 m) reaches 3.74 m 121 m to the east, against her 3.78 m.
  - Neither took the ground in the 13 h survey's tide and weather.
- **The small hulls at Oporto, Paimboeuf and Santander touch by the chart.**
  - At Oporto the schooner's circle (54 m) reaches 2.14 m at low water against her 3.3 m. Its mark lies in 2.2 m at the datum, the port's data, not mended here.
  - At Paimboeuf the brig's reaches 3.48 m against her 3.5 m.
  - At Santander the corvette's reaches 3.44 m against her 3.78 m, and the frigate's 3.25 m against her 4.6 m.
  - The survey's 13 h at those ports is not yet in. It will say which of them took the ground in its tide.
- **Lisbon moves every hull** because its mark has the land 15 m to the north (the port's data): the rule floats them, and the mark stays as it is.

### The other 104 ports (for a world order or a scenario that lays a hull up there)
- **58 float every hull.**
- **46 move or refuse one or more**; at 30 of them a smaller hull moves too. These include deep roads where five times the depth swings the circle onto the shore: Santa Cruz de Tenerife in 55.6 m (every hull 234 to 516 m), Milazzo in 36 m, Messina in 39 m (the frigate).
- **No berth within a mile:** Alfaques (the 64, the 74 and the three-decker); Le Havre and Poole (the three-decker).
- No shipped world lays a hull up at any of them. The whole list, port by port and hull by hull, goes into the notes with the hash.

### Next
- The 13 h survey on today's code is 192 runs in, and finishes about 14:45 UTC.
- I cut when c36e000 has joined or been sent back. The proof will be run on the hash with nudge 128's reading, and the old test for the fifteen.

## Fault 38 cut as its own hash: d99cf538 (nudges 129 and 132; 2026-11-29, 12:20 UTC)

**Fault 38 stands as its own hash, not in c36e000's successor.**
- **The hash is `d99cf538`, on `claude/pkg-90-lateen3`.** That branch was wholly inside `…/pkg-90`. I merged `…/pkg-90` at `c77b7cf5` (the trunk at bb3b68b8 with truth 7-778's mend) into it, which fast-forwarded, and committed fault 38 alone on top. The trunk's code is the same as `c77b7cf5`'s; only docs have moved since.
- **Why its own:** it is ready now, the *Concepción* waits on it, and it touches no file of the successor's list. The successor (nudge 132's three items) follows on `…/pkg-90-served` with its own report.

**In it:**
- the berth rule as nudges 128 and 129 have it (`freesail/world/regimes.py`), laid at the world order, the scenario's ship, the business's lay-ups, and the take-up and boarding (`command.laid_at_her_anchor`);
- `tests/test_laid_afloat.py`: 13 fast tests and the slow truth, the fourteen hulls of the far descriptions (fifteen once the *Concepción* joins) × the five ports where the world lays ships up (Brest, Cadiz, Ferrol, Lorient, Rochefort) × in ordinary and at the anchorage, through 13 h;
- nudge 127's comment at `freesail/ship/schema.py` (see below);
- the notes' section in `docs/dev/TuningNotes.md`: what moves, every port and hull, old beside new; the every-hull test's frigate and corvette laid elsewhere than before and passing unmodified.

**The words of refusal** (nudge 129) are one form: the port, her draught in feet and the anchorage's name. The place goes at the end, so an anchorage's name with a comma in it (Dartmouth's) reads cleanly:
- "Lark is not laid up at Paimboeuf: no water floats a ship of her draught, 21 feet, at low water with a fathom under her keel over her swing within a mile of the mark of the road of Paimboeuf."
- **The razee, the 64, the 74 and the three-decker** (19, 21, 21 and 26 feet) at Paimboeuf ("the road of Paimboeuf") and Santander ("the road before Santander").
- **The three-decker** at Dartmouth ("Dartmouth harbour, abreast of Kingswear"), Morlaix ("the river of Morlaix"), the Havre ("the Little Road of Havre") and Poole ("Brownsea road").
- **The 64, the 74 and the three-decker** at the Alfaques ("the haven of the Alfaques").
- **A scenario's ship** is refused with the same words after "'Lark' in ordinary at Paimboeuf:". The business draws none of her there.
- **At a take-up** of a hull the far order anchored at such a mark, she is laid where she lies, with her log's line: "She is laid where she lies, and will take the ground as the tide falls: no berth floats her at low water as she swings within a mile of the mark of the road of Paimboeuf."
- **A hull laid at her berth** is said so in her log ("She is laid at her berth, where she floats at low water as she swings: a cable WSW of the mark of Carrick Road."). The world order's reply names it too ("… a hull at the anchorage, in her berth a cable W by S of its mark, no company and no intent"). Every hull laid at the mark has her reply as before.

**Nudge 127's comment:** at `c77b7cf5` no ship file sets `slack_in_stays`, the *Diana*'s hash (c7456bfb) not having joined. The comment now says, as hers do, that "of today's ship files the corvette's alone sets it". So it is true once she joins and not before. If she is sent back, that sentence wants putting back.

**Found and not mended:** the world order's refusal of a place on the land (`orders._on_the_land`, outside what nudge 125 opens) names the nearest water's point by the first word of `units.format_heading`. So "SE by E" reads "SE" and "W by S" reads "W". My berth's words use `units.point_name` whole. For the lead.

**Running on `d99cf538`:**
- the fast tier whole on Python 3.11.18 (eight shards drawn from the hash's own 199 test files);
- then the proof (nudge 128's reading: 15 hulls × 23 ports × 2 places × 13 h);
- the old test for the fifteen, with her file from her branch for the proof only;
- the slow tier whole, which holds every slow test over every hull, on Python 3.11.
- The survey of today's code (690 runs) finishes about 14:00 UTC.
- All follow under one heading.

**Two times corrected:** this report's sections "Fault 38 surveyed on today's code, before the cut" and "the list …" are headed 11:15 and 11:55 UTC. They were pushed at 11:06 and 11:27 UTC (3470033a and dffd01a7).

## Fault 38: the truth's reading of the bite fails on today's anchor, at hulls the rule leaves as they were (nudge 128; 2026-11-29, 15:42 UTC)

**Where the hash stands:** `2a35cd93` on `claude/pkg-90-lateen3`. That is d99cf538, b6f1ae43 (nudge 133's three things), the merge of `…/pkg-90` at `cb5ac42b` (the *Diana*; clean, by nudge 134), and one mend its own tier found: a far hull's ship file is read from the game's folder (truth 7-611). Not yet reported whole, because of what follows.

**What fails.** The truth on `2a35cd93` reads the old test's own reading, carried over thirteen hours. The old test is `tests/test_take_up_at_anchor.py`, and it reads one hour in Carrick Road:
- the anchor comes home under `BITES_WITHIN_M` as it bites, by the half hour (the old test's 25 m, "measured 2 to 12 m on the thirteen hulls in Carrick Road");
- after that its ground does not move at all, and it is never dragging.

The truth's first whole run is under way. So far that reading fails in two of its cases. Both are hulls the rule leaves at the mark, laid byte for byte as the trunk lays them:
- **Brest, the 74 in ordinary.** After the bite her anchor came home 3.9 m in six minutes, in two snubs (minutes 397 to 402, and 622 to 629). At most it was 3.2 m from where it bit. The game never judged it dragging; she was afloat, brought up and within her scope throughout.
- **Cadiz, the smack in ordinary.** Her anchor came home 33.5 m as it bit, against the old test's 25 m, and the game said dragging for five minutes of that half hour. After the bite it came home 0.06 m.

**The trunk does exactly the same.** I ran `cb5ac42b`'s own code with the proof's harness. Those two, and the Brest cutter, match the hash minute for minute and to the millimetre:
- the 74: 13.63 m as it bit, and moves at minutes 397, 398, 402, 622, 623 and 629;
- the smack: 33.5 m as it bit;
- the cutter: 20.47 m as it bit, and 0.546 m at minute 615.

**The proof** on `2a35cd93`, with the same reading, ran 39 runs before I stopped it:
- 24 held;
- 15 did not, every one only because the ground moved after the bite: at Brest the corvette, the cutter and the frigate; at Falmouth the bilander, the brig, the corvette, the cutter and the frigate;
- none of the 15 was aground, none was dragging, and every one stayed within her scope.

**The cause** is the anchor's physics. At a snub (`physics/anchor.py`, `cable_forces`), the cable's pull passes what the anchor holds, and the anchor comes home along the cable until they are equal. Nudge 128 shuts that file, so this is not fault 38's laying, and the hash does not touch it. Whether it is fault 40's sheer I have not shown.

**What I am doing unless you say otherwise.** The truth and the proof read your words of nudge 128, "bitten and not dragging", by the game's own judgement (`Anchor.dragging`, `judge_cables`):
- each minute through the tide: never aground; one anchor down and brought up; her hawse within her scope;
- from the half hour on: never dragging.

The metres the anchor comes home as it bites, and at any snub after, are recorded in every run and given in the report beside the verdict. They are not judged. The old test stands as it is: its hour in Carrick Road passes. The notes will put the old reading beside the new.

**If you want the old test's band and fixed ground read over the tide**, that is the anchor's to mend, not this hash's: say so, and I stop the hash there.

**The cloud's checks on `2a35cd93`** (run 46274535219, started 14:45) are still going. They hold the truth with the old reading, so I expect a failure in the shards that hold those two cases. I will name what fails. No code goes to `lateen3` until the run ends.

**A time corrected:** the section "fault 38 cut as its own hash d99cf538" is headed 12:20 UTC. It was pushed at 12:46 UTC (27a3f794).

## Fault 38: the proof through with nudge 135's reading, and the hash its tiers run on (nudges 135 and 136; 2026-11-29, 19:15 UTC)

**The hash is `be7f738b`** on `claude/pkg-90-lateen3`. It is 2a35cd93, then:
- c20afd64, nudge 135's reading of the bite, the walk's ceiling and the proof's every run in the notes;
- be7f738b, the merge of `…/pkg-90` at `34a2569a` (package 129, by nudge 136). Only the notes conflicted; both sides' sections are kept whole.

Its fast tier on Python 3.11, the old test for the fifteen, and the slow tier whole are running on it now. They follow under their own heading with the full report.

**The cloud's checks on 2a35cd93** (run 46274535219) passed on Linux and Windows. There is no failure to name. My 15:42 section expected one where the run holds the truth's two cases. It does not hold them: the cloud's `checks` run the fast tier alone, and the truth is slow.

### The proof, whole (15 hulls × 23 ports × 2 places × 13 h; run on 2a35cd93 with this reading)
**690 runs: 654 hold, 10 refused, 10 laid where they lie with no berth (said), 16 do not hold.** The reading is nudge 135's:
- each minute: never aground; one anchor down and brought up; her hawse within her scope;
- from the half hour on: never dragging by the game's account, and come home less than the ceiling in all.

**What the anchors did:**
- **As she bit:** 0 to 130.6 m (the middle 5.9 m); said dragging as she bit in 28 runs.
- **After the bite,** it came home in 297 runs. Of the 654 that hold: 112.5 m at most (Paimboeuf's frigate at her berth, in 25 snubs), 72.3 m (Dartmouth's frigate at hers), 43.2 m (Oporto's three-decker), and 38.0 m at Falmouth (the 64 at her berth). None of these was ever judged dragging.

**Refused, 10, and laid where she lies, 10:**
- In ordinary, the hull is refused in the words where no berth floats her: the three-decker at Dartmouth, Morlaix, Paimboeuf and Santander, and the razee, the 64 and the 74 at Paimboeuf and Santander.
- At the anchorage, where the far order anchored those same hulls at the mark, each is laid where she lies and takes the ground, as her log says she will.

**Do not hold, 16, and not mended here:**
- **Lisbon (the road of Belém), at both places:** the smack, the cutter, the bilander, the razee, the 64, the 74 and the three-decker.
  - Each is laid at her berth, half a cable to a cable S of the mark, where her circle floats her with a fathom at low water.
  - Each anchor comes home after the bite: 30 to 38 m for the razee, the 64 and the 74; 92 m for the three-decker; 2,706 m and 3,100 m for the cutter and the bilander.
  - Each takes the ground, for 25 to 566 minutes. Five of the seven are judged dragging; the razee and the 74 never are.
  - **Traced, the razee:** her berth's circle floats her as laid. By her first grounding, at minute 543, her anchor had come home 27.4 m, and her circle about its new ground floats her no longer, with the fathom or without.
  - The mark has the chart's land 15 m to its north (fault 41, the port's data, by nudge 128). The anchor's coming home is today's (fault 40).
- **Setúbal's three-decker, at both places:** her file, laid at the mark as the trunk lays her. Her anchor comes home 44 m as she bites (five minutes of it judged dragging), and she is judged dragging for 15 minutes after the half hour. Today's anchor (fault 40).
- If you want the berth to leave room for the anchor's coming home (her circle widened by the walk's ceiling, say), that is a new rule and yours to give.

**The walk's ceiling is 250 m, read as I read your words; say if not.**
- Twice the greatest over every run is 6.2 km, set by Lisbon's bilander's 3,100 m. She drags and takes the ground, and fails on that already, so that ceiling would guard against nothing.
- So I set it at twice and more the greatest over the runs the reading otherwise holds: 112.5 m, Paimboeuf's frigate at her berth.
- It moves no case of the truth, whose greatest is Brest's 74 at 3.9 m.
- If you want another figure, it is one constant in the truth and the tool. The fast tier does not read it, and the truth's file runs again in minutes.

**The truth's 24 cases with this reading:** all hold, run with the proof's harness on 2a35cd93 (the slow tier holds the truth itself).

**The merge of package 129, shown not to move the proof:** its chart change keeps more tiles loaded and changes no answer. Its far ships' weighing does not reach a hull taken up, who has no far captain. To show it, the truth's 24 cases and every run at Falmouth, Brest and Lisbon (90) are being run again on `be7f738b`, and compared with 2a35cd93's record for record.

**The notes** (fault 38's section) hold all of this beside the old reading, with the table of every run's metres and verdict.

### For the successor (nudge 132, item 3): one question on its words
**Where it stands.** On `…/pkg-90-served`:
- e48d6802 merges `…/pkg-90` at `cb5ac42b`;
- 7cecaf54 is item 3, after items 1 and 2 (e2b25624);
- a7e12e52 merges `…/pkg-90` at `34a2569a` (package 129, by nudge 136).

Both merges were clean, with the notes whole. It is not reported yet: its truths, today's nineteen byte for byte, the tiers and its notes follow.

**Her tests under the successor** (`tests/test_tartane.py` with `--slow`, from her branch's tip f0e82e2a):
- On her tip alone, 56 pass.
- On her tip with 7cecaf54 merged (a scratch tree, never committed or pushed), 55 pass and 1 moves: `test_set_the_treou_takes_her_great_lateen_in_first_and_she_never_stands_under_both[tartane.yaml]`.
  - Her pin has the trader's great lateen still going up at 600 s, so that "set the treou" countermands its setting.
  - Under the successor it is set by then. "Set the treou" brails it up (139 s) and sets the tréou at 277 s; "set the mainsail" takes the tréou in at 92 s and sets the mainsail at 149 (her pin: 232). She never stands under both.
  - The cause is c36e0002's whole party setting a whole lateen, not items 1 to 3: the same test moves with c36e0002 alone merged. It is hers to re-pin when she meets the successor.

**A slip of mine:** making the first scratch merge for that run, I made a local commit with an author I set myself, against the rule. I reset it at once. No branch holds it, and it was never pushed; the merges were then made without a commit.

**The key is an all-lateen hull** (`scripts.all_lateen`): a whole lateen set, and no square course in her plain sail (`Ship.yard_level` 0).
- Her two files and the tartane and xebec probes are all-lateen.
- The polacre is not, because of her square main course, and heaves to as before.
- Keyed on any whole lateen set, the polacre forereached 1.9 kn in 15 kn and was told so, against 1.4 to 1.5 kn on the trunk. Her belayed fill away then had no honest scene: in her air (6 kn) the comparison is a few seconds and metres either way.

**The question: the way out's words.** A failure says "'Trim sails' fills her, and she stands on." I measured each failure 900 s after the order:
- **Her files' two failures** (the trader by night in 30 and 35 kn; fallen off, her topsail and jib aback): **true.** "Trim sails" fills her: 61 and 78 degrees off, at 5.3 and 6.6 kn.
- **The xebec probe** (forereaching 57 to 59 degrees off at 1.6 to 4.6 kn when told, in 6 to 25 kn): **untrue.** "Trim sails" runs her off before the wind, 145 to 173 degrees off. "Full and by" keeps her on her course: 65 to 69 degrees off, at 1.9 to 7.3 kn.
- **The tartane probe at her file's balance (2.0 m)** in 6, 15 and 25 kn (in irons: 25 to 42 degrees off, with 0.7 to 1.3 kn of sternway): **untrue**, and none of the thirteen orders I tried gets her out in 900 s.
  - "Fill away" is refused today, since she is not hove to. Were it taken (I tried it in a harness), it gets her out in 6 kn and not in 15 or 25, where its cast does not answer.
  - At a balance of 1.0 m, "let draw the jib" gets her out.

**What I would do unless you say otherwise:** let the words follow how she lies when she is told.
- Fallen off or aback: "'Trim sails' fills her, and she stands on."
- Forereaching, her head by the wind: "'Full and by' keeps her on her course."
- In irons: "fill away" is taken after a failed heave-to of an all-lateen hull, and the words say so ("'Fill away' casts her head"). Where the cast then does not answer, its own give-up says so, as it does from hove to.

If you would rather have the third case said without an order, as a hull no order gets out, say so.

## Fault 38's hash 48f52093 reported (nudges 125, 127 to 129, and 133 to 137; 2026-11-29, 23:57 UTC)

**The hash is `48f52093`**, on `claude/pkg-90-lateen3`. It is its own hash, not part of c36e000's successor. It is `…/pkg-90` at `c77b7cf5` (fast-forwarded), then:
- d99cf538, the mend;
- b6f1ae43, nudge 133's three things;
- 9a06a3e6, the merge of `…/pkg-90` at `cb5ac42b` (the *Diana*, as merged), clean;
- 2a35cd93, a far hull's ship file read from the game's folder (truth 7-611, found by the hash's own tier);
- c20afd64, nudge 135's reading of the bite, and the proof's every run in the notes;
- be7f738b, the merge of `…/pkg-90` at `34a2569a` (package 129, by nudge 136). Only the notes conflicted, and both sides are kept whole;
- 48f52093, nudge 137's two ceilings, and the sixteen declared beside the trunk's own.

`…/pkg-90` is still at `34a2569a`. The schema's comment ("of today's ship files the corvette's alone sets it") is true on this tree.

### What nudge 137 asked, as built
1. **No berth rule for a walking anchor.** The sixteen runs that do not hold are declared and carried, by cause, in the notes and below. No shipped world lays a hull up at Lisbon or Setúbal.
2. **None of the sixteen holds on the trunk.** Each of Lisbon's seven is aground there from the first minute, so none is a finding of this hash (below). Setúbal's three-decker is the trunk's laying by construction, and her record on the trunk is the same to the metre.
3. **The two ceilings, each said:**
   - in the truth, 25 m (`WALKS_NO_FURTHER_M`, your figure). The truth's 24 cases come home 3.9 m at most (Brest's 74), which is under a third of it, so none comes near;
   - in the proof's tool, 250 m.
4. **To fault 40, as measures:**
   - Paimboeuf's frigate at her berth: 112.5 m in 25 snubs, never judged dragging;
   - Lisbon's cutter and bilander: 2.7 km and 3.1 km.

### The cloud's checks
- On 2a35cd93 (run 46274535219) they passed on Linux and Windows. My 15:42 section expected a failure where the run holds the truth's two cases. It does not hold them: the cloud's checks run the fast tier alone.
- On 48f52093 (run 46301266915) they passed on Linux (19:31 to 21:17 UTC) and on Windows (to 22:33), truth 7-284 among them.

### The proof (15 hulls × 23 ports × 2 places × 13 h; nudge 135's reading)
**690 runs: 654 hold, 10 refused, 10 laid where they lie with no berth (said), and 16 do not hold**, declared and carried.
- **As she bit,** the anchor came home 0 to 130.6 m (the middle 5.9 m), and was said dragging in 28 runs.
- **After the bite,** it came home in 297 runs. Of the 654 that hold, the most is 112.5 m (Paimboeuf's frigate at her berth), then 72.3 m (Dartmouth's frigate), 43.2 m (Oporto's three-decker), and 38.0 m at Falmouth (the 64).
- **Refused, 10:** in ordinary, in the words, where no berth floats her: the three-decker at Dartmouth, Morlaix, Paimboeuf and Santander; the razee, the 64 and the 74 at Paimboeuf and Santander.
- **Laid where she lies, 10:** the same hulls at the anchorage, laid where the far order anchored them, told so, and taking the ground as their logs say they will.
- **Its time:** the 690 runs took 12.6 hours of one worker. On four workers, beside other runs, that was 15:43 to 19:09 UTC: the truth's 24 cases first, then the rest.
- **On the merged hash:** the truth's 24 cases and every run at Falmouth, Brest and Lisbon (90 more) were run again on `be7f738b`, whose code is 48f52093's. All 112 distinct runs (two of the truth's cases are Brest's own) are the same as 2a35cd93's, record for record, every metre and minute. Package 129 moves no run of the proof.

**Do not hold, 16, set beside the trunk's own code** (`34a2569a`, the same harness, each laid at the mark; figures in ordinary / at the anchorage):

| Hull | The trunk | This hash (her berth) |
|---|---|---|
| Lisbon's smack | aground from the first minute, 665 / 664 min; dragging 21 / 21 min | aground 566 min, dragging 23 min |
| Lisbon's cutter | aground from the first minute, 682 / 677 min; dragging 10 / 11 min; come home 58 / 61 m | aground 295 min, but dragging 170 min, come home 2,706 m before she grounds |
| Lisbon's bilander | aground from the first minute, 527 / 522 min; dragging 136 / 156 min; 3,070 / 3,293 m | aground 402 min, dragging 94 min, 3,100 m |
| Lisbon's razee | aground the whole 780 min at both | aground 109 min, never dragging |
| Lisbon's 64 | aground the whole 780 min | aground 25 min, dragging 7 min |
| Lisbon's 74 | aground the whole 780 min | aground 106 min, never dragging |
| Lisbon's three-decker | aground the whole 780 min | aground 89 min, dragging 22 min |
| Setúbal's three-decker | dragging 15 min; 44.1 m as she bit, 74.0 m after | the same to the metre |

- None holds on the trunk, so none is a finding of this hash. The cutter is the one to read twice: she lies aground for less than half the time the trunk has her aground, and drags far further afloat first.
- **Lisbon:** each hull is laid at her berth, half a cable to a cable S of the mark of the road of Belém, where her circle floats her with a fathom at low water. Her anchor then comes home after the bite, 30 m to 3,100 m, and she takes the ground. Traced, the razee: by her first grounding, at minute 543, her anchor had come home 27.4 m, and her circle about it floats her no longer, with the fathom or without. The mark has the chart's land 15 m to its north (fault 41); the anchor's coming home is fault 40's.
- **Setúbal:** the three-decker is laid at the mark, as the trunk lays her; the anchor is fault 40's.

### Nudge 133's three things
1. **The berth by the chart alone** at every port of the four regions: `test_the_berth_by_the_chart_alone_at_each_port_of_the_four_regions` (23 cases, no tick) and `test_the_berth_counts_over_the_four_regions` (today's fourteen 249 at the mark, 67 moved, 6 refused; the three-decker's 11, 8 and 4, where her file is). **Their cost:** 24 tests, 69 s of the workers' time in all on the loaded machine (the berth search for a port is paid once and kept for the process).
2. **The truth's cost**, pared by the lead's rule (`TRUTH_CASES`, 24 cases; 28 with her). **Its own time on one worker:** 2,238 s in all (37 minutes) in the slow tier, four workers on four cores, at 40 to 118 s a case. A cloud shard holds at most five cases, some 8 minutes. With her file there are 28 cases. The cloud's six shards (`FREESAIL_SHARD`) hold 4, 4, 5, 5, 3 and 3 of its cases.
3. **The proof can be run again:** `tools/fault38_proof.py` (`run`, which resumes where it stopped, then `summary`).

### The old every-hull test, for the fifteen
`tests/test_take_up_at_anchor.py`, unmodified, with `--slow` and the three-decker's file from her branch (for the proof only): **42 passed** in 71 s. Among them is the every-hull test for all fifteen at both places, 30 cases. In ordinary in Carrick Road the frigate, the corvette, the razee, the 64, the 74 and the three-decker are laid at their berths and pass for the right reason: afloat and brought up when the test reads.

### The tiers on 48f52093, Python 3.11.18
**The fast tier whole:** 9,759 tests in 199 files. The shards were drawn from 2a35cd93's tree, so package 129's new test file (`tests/test_weigh_signals_checkpoint.py`, 5 fast and 7 slow) was put into the last fast and slow shards before they ran. The result: 9,757 passed, 1 xfailed, and 1 failed.
- **The one failure is truth 7-284,** the tide's blend's pace: a fresh cell's work at 1.29 times the eleven gauges' alone, against its 1.25, with four workers and two of the proof's runs beside it.
- Run alone it passes three times out of three on this hash, and three out of three on the trunk (`34a2569a`). The cloud's checks pass it. The tide is not fault 38's.

**The truth's file with her file** (`tests/test_laid_afloat.py` with `--slow`, her file from her branch for the proof only): 66 passed, among them the 28 cases of the truth, seven of them hers.
- My first run of it failed 14 tests. My harness had given her file as `three-decker-tip.yaml`, and the test keys her rows by her branch's name for it, `three-decker`.
- The same file under her branch's name passes whole.

**The slow tier whole** (without the pace tests): **713 tests in 79 files: 702 passed, 11 xfailed, none failed**, in 143 minutes on four workers. The 11 xfails are the trunk's own marks (the owner's rulings and known faults); this hash adds none.
- It holds every slow test over every hull.
- Its files are exactly the ones the hash's own tree collects for the slow tier.
- Files and counts: `test_agent_api` 6; `test_agents` 15; `test_bellerophon` 21; `test_bilander` 2; `test_boat_names` 2; `test_browser_probe` 12; `test_business` 9; `test_canvas` 3; `test_captain_trials` 5; `test_captains` 8; `test_captive` 2; `test_catalogue` 10; `test_chart` 4; `test_chart_audit` 1; `test_checkpoint` 9; `test_company_moved` 1; `test_court` 4; `test_crew_orders` 2; `test_crews` 3; `test_director` 2; `test_door_follows` 3; `test_evolutions` 3; `test_far_action` 12; `test_far_hail` 2; `test_far_last_list` 1; `test_fishing` 2; `test_flags` 4; `test_hands` 9; `test_harbour` 4; `test_held_hulls` 2; `test_knowledge` 18; `test_known_truths` 273; `test_laid_afloat` 24; `test_local_runner` 1; `test_log_lines` 1; `test_longitude` 4; `test_lying_to` 6; `test_mcp_server` 6; `test_mends_126` 32; `test_neufchatel` 1; `test_observer` 1; `test_orders_m4a` 2; `test_orders_places` 2; `test_parity` 1; `test_ports` 7; `test_prize_court` 1; `test_prize_scenarios` 2; `test_prizes` 3; `test_python_api` 5; `test_range_audit` 11; `test_readings` 7; `test_reckoning` 9; `test_regatta` 4; `test_replay` 2; `test_rig_geometry` 3; `test_rig_words` 1; `test_rollup` 4; `test_routine` 6; `test_sail_by_name` 1; `test_sea` 7; `test_server` 2; `test_ships_hierarchy` 10; `test_sights` 1; `test_signals` 4; `test_standing` 6; `test_staying` 12; `test_strain` 4; `test_studding` 9; `test_subtypes` 2; `test_sun` 3; `test_tackle_orders` 1; `test_take_up_at_anchor` 28; `test_tell` 3; `test_trim_order` 3; `test_via` 1; `test_visitor_name` 1; `test_weather` 4; `test_weather_script` 4; `test_weigh_signals_checkpoint` 7.

### For the lead
- **Gate `48f52093`.**
- Faults 40 and 41 have what they need from it, above and in the notes.
- Fault 43 (`_on_the_land`'s point names) is noted, and not in this hash.
- The successor (nudge 132's three items, with nudge 137's rulings) follows under its own heading when its tiers are done. Its hash is `b830cb46` on `…/pkg-90-served`.

## c36e000's successor b830cb46 reported (nudges 132 and 136 to 139; 2026-11-30, 03:24 UTC)

**The hash is `b830cb46`**, on `claude/pkg-90-served`. The commits after it on that branch are this report file alone.

It carries c36e0002 as it stood, and then:
- 08252b86, the merge of `…/pkg-90` at `c77b7cf5`;
- e2b25624, items 1 and 2;
- e48d6802, the merge of `…/pkg-90` at `cb5ac42b` (the *Diana*);
- 7cecaf54, item 3;
- a7e12e52, the merge of `…/pkg-90` at `34a2569a` (package 129, by nudge 136);
- 2cba061c, item 3's way out said by how she lies, `fill away` taken from irons, and the truths (nudge 137);
- b830cb46, the notes.

All three merges were clean, with the notes kept whole on both sides. `…/pkg-90` is still at `34a2569a`, and the trunk has only documents since it (`804b2f70`, nudge 139). Fault 38 rides apart, as item 4 of nudge 132 allows: 48f52093 was not passed (nudge 139), and its successor follows under its own heading on `…/pkg-90-lateen3`.

### Item 1: the belayed sheet picked only on a sail the cast holds
- `orders/verbs.py` `_pick_sheets`: `ease` and `check`, given on a pair named without a side, take the one belayed sheet only where her cast holds the sail (`scripts.cast_holds`). On every other sail they take the lee sheet, as on the trunk. The general case is fault 42's.
- **The cutter hove to**, "ease the foresail sheet" and "check the foresail sheet":
  - old (c36e0002): "Eased the larboard fore staysail sheet; the fore staysail now 47° off the centreline; aback."
  - new, as the trunk answers: "Order not carried out ('ease the foresail sheet'): The starboard fore staysail sheet is already eased right off."
  - Both are pinned. Her jib and mainsail sheets answer as before.

### Item 2: a sail the cast held, left aback by an order, said so
- `scripts.leave_off_for_an_order`: an order given in a cast that works a sail the cast had aback leaves it aback, and the words say so, with the order that draws it: "Left off casting her head; the jib is left aback, and 'let draw the jib' lets it draw."
- **Tried by name:** every halyard and sheet order on each sail the probe's cast holds (58, `CAST_HELD_ORDERS`). The sail is said aback exactly when it is, and the order named draws it.

### Item 3: an all-lateen hull's heave-to
- **The key** (`scripts.all_lateen`, your "right"): a whole lateen set, and no square course in her plain sail. Her two files and the tartane and xebec probes are all-lateen; the polacre heaves to as before; today's ships carry no whole lateen.
- **Her sheets tended:** her lateens are trimmed to the wind as she is brought to, and the line says so.
- **Hove to only lying to:** her head between the near and far points (4 and 7), and her way under a knot and a half, ahead or astern. That is my measure, said: her files lie to at 1.07 to 1.47 kn.
- **Kept hove to:** past the beam for 120 s, or with more way than that for 60 s, she is hove to no longer, and the line says so.
- **The way out, by how she lies when she is told** (nudge 137). Each is pinned by a case that puts her in that state, the order then given and seen doing what the words say:
  - **Fallen off or aback: "'Wear ship' fills her on the other tack, and she stands on."** This is not your wording ("'Trim sails' fills her …"), and the change is mine, by measure. Her files' nine failures in the road, by night and by day, 20 to 35 kn, each watch:
    - `wear ship` had every one close-hauled on the other tack within 300 s, 66 to 68 degrees off at 4.8 to 6.8 kn;
    - `trim sails` alone left three rounded up or stalled, the heave-to's failure leaving her helm amidships;
    - `box her off` left three, and `trim sails` then `full and by` left one.
    - Its pin is the tartane probe at a balance of -3 m in 10 kn: told 139 degrees off, and worn, she is close-hauled on the other tack at 3.6 kn.
  - **Forereaching: "'Full and by' keeps her on her course."** Its pin is the xebec in 6 kn: 65 degrees off at 1.9 kn. `trim sails` there runs her off before the wind.
  - **In irons: `fill away` is taken from where she lies** (`scripts.lateen_in_irons`, while she has no way ahead), and the words are "'Fill away' fills her, and casts her head if she will not pay off." That is your sketch, with when it casts: in 6 and 10 kn she pays off with no cast. Its pin is the tartane probe at her file's balance in 6 kn: on her course at 2.6 kn.
  - **In irons where the cast does not answer:** the same probe in 15 kn by night. Its give-up says so, "She will not cast; draw the foresail and the jib and trim the mizen as she lies.", and names no order. That probe, left so in 15 and 25 kn, is carried for whoever builds the xebec and the polacre.
  - A watch's line that she is hove to no longer names the way out where she has fallen off or drifts astern. Forereaching, the watch's own helm keeps her full and by, and nothing is named beside it.
- **The truth** (`test_truth_an_all_lateen_hull_is_said_hove_to_only_lying_to`): 36 cases, the tartane probe at 2.0 and 1.0 m and the xebec, 2 to 25 kn, by day and by night.
  - She is said hove to only lying to.
  - Kept hove to, she is never past the watch's grace.
  - Told by 600 s, she is given one of the three ways out.
- **Today's nineteen answer byte for byte**, with `fill away` refused to them as today (`test_fill_away_is_refused_to_every_ship_of_today_not_hove_to_as_before`). On every one of the nineteen files, by day and by night, in 8, 15 and 25 kn, `heave to` and then `fill away` was run. All 114 scenes are the same as the trunk at `34a2569a` byte for byte: her snapshot every 5 s and her graph every 60 s, every reply and line. In 66 of them she is hove to and filled away.
- **Her two files across the winds** (the road of her truth 7-695, by night and by day, 10 to 35 kn, each watch): **she is never left in irons.**
  - By night, 22 of 24 roads are hove to and kept an hour. The other 2 are told, fallen off, and `wear ship` has each close-hauled on the other tack at 6.1 and 6.7 kn.
  - By day, 17 of 24 are kept. The other 7 are told, fallen off or aback 83 to 122 degrees off, and `wear ship` has each close-hauled at 4.8 to 6.8 kn.
- **Her own tests** (`tests/test_tartane.py` with `--slow`, her tip f0e82e2a with b830cb46's code merged in a scratch tree, never committed): 55 of 56 pass. The tréou's pin on the trader moves, from c36e0002's whole party; it is hers to re-pin, as you said.
- **Pins moved, old beside new**, in the notes:
  - the xebec's two scenes hove to in her air (2 kn);
  - the tartane probe's cast at 287 s (292), its jibs drawn at 582 (601) and its mizen at 706 (711), 67.5 degrees off (67.3);
  - the give-up at 323 and 580 s (316 and 573);
  - the let-be scene at a balance of 1.5 m (her file's 2.0 m forereaches in 6 kn);
  - the heave-to in a cast trimming her lateens itself (the mizen's sheet 0.165 rad, old 0.346).

### The cloud's checks
On 2cba061c (run 46303026426) they passed on Linux and Windows, 19:49 to 22:45 UTC. b830cb46 adds the notes alone to that code, and a push of documents alone starts no run.

### The tiers on b830cb46, Python 3.11.18 (shards drawn from its own tree)
**The fast tier whole:** 9,981 tests in 196 files: **9,980 passed, 1 xfailed, none failed**, in 69 minutes on four workers (23:56 to 01:05 UTC). The xfail is the trunk's own mark. The tree's other three test files (`test_boat_names`, `test_door_follows`, `test_ships_hierarchy`) hold slow tests alone. Truth 7-284 passed in it.

**The slow tier whole** (without the 15 pace tests): **689 tests in 78 files: 677 passed, 11 xfailed, and 1 failed**, in 137 minutes on four workers (01:05 to 03:22 UTC). Its files are exactly the ones the hash's own tree collects for the slow tier, and it holds every slow test over every hull.
- **The one failure is `test_mcp_server.py::test_a_held_call_sends_progress_until_the_turn_opens`,** on timing. Its first progress line said "a second so far" where the test wants "Waiting for the next turn: 0 seconds so far".
  - Run alone, beside the next slow shard, it failed once in three on b830cb46, and once in three on the trunk (`34a2569a`). It passed in 48f52093's slow tier.
  - The successor touches no code of the MCP server's.
  - It is neither a harbour test nor a browser test, but it is a test of the base that failed once on a tree with my files, so I say so.
- **The 11 xfails** are the trunk's own marks (the owner's rulings and known faults); this hash adds none.
- **Files and counts:** `test_agent_api` 6; `test_agents` 15; `test_bellerophon` 21; `test_bilander` 2; `test_boat_names` 2; `test_browser_probe` 12; `test_business` 9; `test_canvas` 3; `test_captain_trials` 5; `test_captains` 8; `test_captive` 2; `test_catalogue` 10; `test_chart` 4; `test_chart_audit` 1; `test_checkpoint` 9; `test_company_moved` 1; `test_court` 4; `test_crew_orders` 2; `test_crews` 3; `test_director` 2; `test_door_follows` 3; `test_evolutions` 3; `test_far_action` 12; `test_far_hail` 2; `test_far_last_list` 1; `test_fishing` 2; `test_flags` 4; `test_hands` 9; `test_harbour` 4; `test_held_hulls` 2; `test_knowledge` 18; `test_known_truths` 273; `test_local_runner` 1; `test_log_lines` 1; `test_longitude` 4; `test_lying_to` 6; `test_mcp_server` 6; `test_mends_126` 32; `test_neufchatel` 1; `test_observer` 1; `test_orders_m4a` 2; `test_orders_places` 2; `test_parity` 1; `test_ports` 7; `test_prize_court` 1; `test_prize_scenarios` 2; `test_prizes` 3; `test_python_api` 5; `test_range_audit` 11; `test_readings` 7; `test_reckoning` 9; `test_regatta` 4; `test_replay` 2; `test_rig_geometry` 3; `test_rig_words` 1; `test_rollup` 4; `test_routine` 6; `test_sail_by_name` 1; `test_sea` 7; `test_server` 2; `test_ships_hierarchy` 10; `test_sights` 1; `test_signals` 4; `test_standing` 6; `test_staying` 12; `test_strain` 4; `test_studding` 9; `test_subtypes` 2; `test_sun` 3; `test_tackle_orders` 1; `test_take_up_at_anchor` 28; `test_tell` 3; `test_trim_order` 3; `test_via` 1; `test_visitor_name` 1; `test_weather` 4; `test_weather_script` 4; `test_weigh_signals_checkpoint` 7.

### For the lead
- **Gate `b830cb46`.** It is reported before fault 38's successor, so by nudge 139's order of joining it is staged first.
- Carried: the probe at 2.0 m left in irons in 15 and 25 kn (for the xebec's and the polacre's builders); the tréou pin (the tartane's).

## Fault 38's successor a8d6291f reported (nudges 139 to 142; 2026-11-30, 12:08 UTC)

**The hash is `a8d6291f`**, on `claude/pkg-90-lateen3`, two commits on 48f52093:
- cc79902e carries nudge 139's list of six and nothing else of my own choosing. It touches three files: `freesail/world/regimes.py`, `tests/test_laid_afloat.py` and `docs/dev/TuningNotes.md`.
- a8d6291f merges `…/pkg-90` at `90934a0c` (the trunk at 75945ffa: b830cb46 as merged, by nudge 141). It merged clean. The two sides share only the notes, and both sections are kept whole.

### Nudge 139's six, as built
1. **The circle read whole, rim and all** (`regimes.least_over_circle`; one reading, `on_her_circle`, for both questions: whether she would take the ground at the mark, her draught and no margin, and whether a berth keeps the fathom).
   - **The step, and why:** there is no step inside the circle. The chart's surface is bilinear between the centres of each level's cells (15.4 m at the finest), so over any cell its least lies on the cell's edges, which run along the rows and columns of centres, or on the rim.
   - Every row and column of centres of every level that crosses the circle is read whole, each along its own parallel or meridian, by the chart's own reader of a line, the true least along it (`Chart.least_depth_along`). The rim is read as chords of 3 m (`RIM_CHORD_M`), which lie at most 2 cm inside the arc on a circle of 50 m or more.
   - So no shoal of the chart's grain passes between two readings.
   - The cost: a circle of 150 m is about 80 ms.
   - **Found on the way:** each column was first read by a step east from the centre (`Position.advanced`), which takes the longitude's scale at the step's mean latitude. That put it up to 2 cm off its meridian at the rim of a circle of 500 m. Each column is now read on its meridian itself. The 127 ports' table is the same with it, entry for entry.
2. **The tests read by their own reading, and search by their own search** (`tests/test_laid_afloat.py`).
   - **The 23 ports' test** reads each circle by bearing and distance from its centre: rings every 3 m out to the radius and the radius itself, a depth every 3 m of arc on each, and the charted dangers read for themselves. It holds each berth to that reading and her cable reaching it, and reads the rule's place of touching at the mark short by its own distance and depth.
   - **The counts test** calls the rule (`laid_up_berth`) over every hull and port: 247 at the mark, 69 moved, 6 refused (old 249, 67, 6), and the three-decker's 11, 8 and 4 where her file is.
   - **The nearness test** is slow-marked (`test_no_berth_is_nearer_than_the_rule_s_by_the_tests_own_search`), with its figures and cost below.
   - **The tables** are re-pinned as they now fall, old beside new in the notes.
   - **What the tests' own search found, and the mend for it.** With the circle read whole and the one grid every 15 m, the search found berths nearer than the rule's by up to 38 m: Dartmouth's brig at 660 m against 698, and Morlaix's 74 at 427.5 m against 450.
     - So the rule's search has a second grid (`BERTH_FINE_M`, 5 m). It tries the places nearer than the first grid's berth (within the mile where that grid found none), by the same sieve and the same whole reading, and takes the nearer berth it finds.
     - A place whose circle reaches past the grid read so far now has the grid read wider before it is judged. Old: it was passed over.
   - **The nearness test.** At the 12 ports where the rule moves or refuses a hull, its own search tries places by bearing and distance from the mark, rings every 7.5 m and a place every 7.5 m of arc, out to her berth (a mile where she is refused). It finds no berth nearer than the rule's by more than 11.0 m (`NEARER_BY_M`: its own step and the second grid's half diagonal).
     - A place is her berth by the tests' own reading, keeping the fathom with 10 cm to spare (`OWN_GRAIN_M`), with her cable reaching it.
     - The grain is measured. Over the 391 circles of every hull at the 23 ports' marks and berths, the tests' reading reads 0 to 5.9 cm above the whole reading (the middle 0.2 mm), and never below it.
     - Paimboeuf's corvette asked for it. At 450 m from the mark her circle is 1.2 mm short of the fathom read whole, at its rim, and 2.7 mm over it by the tests' reading.
     - **Measured:** over the 69 hulls moved, the search's nearest berth lies from 2.5 m nearer than the rule's (Dartmouth's 74) to 26.7 m further (Santander's corvette). Six have none within 30 m beyond the rule's at the grain. The six refused have none within the mile.
     - **It fails without the second grid.** A search on the first grid alone fails it at Dartmouth (the topsail schooner at 664.4 m against the tests' 652.5 m) and at Morlaix (the 74 at 450.2 m against 427.5 m).
     - **Its cost:** about five minutes of one worker in all, so it is slow-marked. Its cases are not grouped, and spread over the workers and the cloud's shards. Its time in the slow tier is below.
3. **The sixteen attributed again** (the proof run again; the summary whole below).
   - Every hull and port whose berth or class the mend changes at the 23 ports, 68 pairs, was run again at both places: 136 runs.
   - The other 277 pairs are laid by the table as before in ordinary. At the anchorage each was taken up again and followed a minute, and each is laid as on 48f52093, line for line. So their runs stand.
   - **Now 14 do not hold** (old 16). Lisbon's razee holds now, at both places, as your reader found.
   - **Each by its cause:**
     - **Lisbon's smack, cutter and bilander: the anchor in the Tagus's stream (fault 40).** Each drags 95 to 170 minutes, comes home 2.7 to 3.1 km after the bite, and takes the ground. The cutter and the smack drag the same on the trunk's code at the same berths (item 4).
     - **Lisbon's 64 and 74: the anchor (fault 40).** Neither takes the ground now (old: 25 and 106 minutes aground). Each is judged dragging 7 minutes, her anchor come home 37.2 m and 35.0 m after the bite.
     - **Lisbon's three-decker: the anchor (fault 40), into the mark's land (fault 41).** She is aground 118 minutes from minute 532, and dragging 17 minutes (old: 89 and 22).
       - Traced: her circle about her anchor where it was laid keeps the fathom.
       - By her first grounding the anchor had come home 74.7 m, and her circle about it floats her no longer, with the fathom or without.
     - **Setúbal's three-decker: the anchor (fault 40).** She is laid at the mark as the trunk lays her, and her record is the trunk's to the metre.
   - **None is worse than the trunk.** On the trunk's own code each of Lisbon's seven is aground from the first minute (given on 48f52093), and Setúbal's is the same.
4. **Lisbon's cutter on the trunk's code** (`34a2569a`), brought to an anchor by her own people at her berth (105 m S of the mark, 15.9 m at the datum; `let go the best bower` at the let-go's own scope, 88.9 m in 18.9 m), and ridden the same thirteen hours: **she drags there too.**
   - Said dragging from minute 31; dragging 132 minutes in all; her anchor came home 938 m as it bit and 2,595 m after; aground 444 minutes from minute 337; she ends 3,028 m from where she began.
   - On this hash, taken up at the same berth, she drags 170 minutes and comes home 2,706 m, and lies aground 295 minutes. Her berth and her laying are the same as on 48f52093, so her record there stands.
   - So it is the anchor in the Tagus's stream, fault 40's, the same for any ship that anchors in that road: **declared and carried.** The lay-up is not the worse for it.
   - **The smack with her,** the same on the trunk at her berth on this hash (100 m S, 15.7 m): said dragging from minute 31, dragging 117 minutes, come home 1,300 m as it bit and 2,910 m after, aground 462 minutes from minute 319, ending 3,749 m off. She drags there too.
5. **The charted dangers pinned** (`test_the_charted_dangers_keep_a_berth_off_them`): at Oporto the razee, the 64 and the 74, the hulls the rule moves there whose berths are where they are for a danger.
   - Their circles there reach none whose head leaves less than a fathom under her keel. With the dangers taken from the chart, the rule lays each nearer, where her circle reaches the Filgueira: 2.3, 2.4 and 5.3 m nearer, and 11, 27 and 34 m off her berth.
   - **A copy of the rule that leaves them out** (`on_her_circle` and the search without them) fails all three, at their first assertion.
   - Your reader's copy moved the 64, the 74 and the corvette on 48f52093. On this rule the corvette's nearest berth is the same with the dangers or without them, so no case of hers could fail.
6. **A berth too deep for her cable is no berth** (`regimes._too_deep_for_her_cable`, `scripts.cannot_anchor`'s rule: her anchor's whole cable three times the depth at the highest of the tide).
   - The search passes over such a place. Where none is left, she is laid where she lies, with the take-up's line that no berth floats her.
   - The take-up's own check of the berth (`cannot_anchor`, in `command._her_berth`) stays as it was; for depth it is now never met.
   - **Made cases:**
     - the razee at Falmouth with a cable of 90 m is laid at a shallower berth than with her own, where her circle keeps the fathom, and with 10 m at none (`test_a_berth_too_deep_for_her_cable_is_passed_over`);
     - taken up where every place is made too deep for her cable, she is laid where she lies and told (`test_taken_up_with_no_berth_her_cable_reaches_she_is_laid_where_she_lies_and_told`). Old: she was laid where she lay, with nothing said.

### The tables, old beside new (all in the notes)
- **Over the 127 ports:** at the mark 1,409, moved 481, refused 15 (on 48f52093: 1,417, 473 and 15).
  - 445 entries change. Eight hulls are moved that were at the mark: Ceuta's corvette, Collo's lugger, Dover's corvette, Leghorn's three-decker, Morlaix's hermaphrodite brig, Paimboeuf's bilander, Palma's smack and San Sebastián de la Gomera's bilander. None is refused that was not.
  - Of the moved hulls that stay moved, 295 are laid further off than on 48f52093, 106 nearer, and 36 as far off at another place.
  - The notes' table of the 59 ports with moves or refusals is made again, with every change old beside new. The 68 ports where every hull floats at the mark are as before.
- **The 23 ports' pins:**
  - `REGION_PORTS`: Morlaix's hermaphrodite brig and Paimboeuf's bilander are moved now.
  - `BERTH_COUNTS`: 247, 69 and 6 (old 249, 67, 6). The three-decker's 11, 8 and 4 are as before.
  - Carrick Road's berths: the frigate 172 m, the corvette 158 m, the 74 194 m, the razee 187 m (old 171, 154, 195 and 186 m). The three-decker is laid 302 m WNW (old 295 m).
  - The dangers case (item 5) is new, as are the cable cases (item 6) and the nearness test (item 2).
- **The truth's cases** are the same 24 (28 with her file): `test_the_truth_s_cases_are_the_rule_s` holds them to the rule, and no class changes at the five ports where the world lays ships up.
- **The search's cost:** the 23 ports' 345 hulls, both grids, take 111 s of one worker on a quiet machine (69 s with the first grid alone). Each grid, circle and berth is kept for the process.

### The proof (the summary whole, over 690 runs; `tools/fault38_proof.py summary`)
**656 hold, 10 refused, 10 laid where they lie with no berth (said), and 14 do not hold** (on 48f52093: 654, 10, 10 and 16).
- **As she bit,** the anchor came home 0 to 129.3 m (the middle 5.9 m), and was said dragging in 28 runs.
- **After the bite,** it came home in 295 runs. Of the 656 that hold, the most is 113.1 m, Paimboeuf's frigate at her berth, never judged dragging. Next come 77.9 m (Dartmouth's corvette) and 42.9 m (Oporto's three-decker), and at Falmouth 38.5 m (the 64). The tool's ceiling stays 250 m, more than twice 113.1 m.
- **Refused, 10:** the three-decker at Dartmouth, Morlaix, Paimboeuf and Santander; the razee, the 64 and the 74 at Paimboeuf and Santander.
- **Laid where she lies, and said, 10:** the same hulls at the anchorage.
- **Do not hold, 14:** Lisbon's smack, cutter, bilander, 64, 74 and three-decker, and Setúbal's three-decker, each at both places, by cause as in item 3.
- **The time:** the 136 runs took 3.2 hours of one worker beside other work, and the 277 one-minute take-ups 7 minutes.
- **To fault 40, as measures:**
  - Paimboeuf's frigate, 113.1 m in 23 snubs;
  - Lisbon's cutter, smack and bilander, 2.7, 2.8 and 3.1 km, and the trunk's cutter and smack at the same berths, 2.6 and 2.9 km;
  - Lisbon's 64 and 74, judged dragging seven minutes each with no grounding.

### The cloud's checks
- On a8d6291f (run 46373427486) they passed: lint and the fast tier on Linux, 07:24 to 08:57 UTC, and the fast tier on Windows to 09:37.
- On cc79902e (run 46351698486), the six alone, they passed: on Linux 04:12 to 06:12, and on Windows to 07:05.


### The tiers on a8d6291f, Python 3.11.18 (shards drawn from the tree's own files, checked to cover it)
**The fast tier whole:** 10,024 tests in 197 files: **10,023 passed, 1 xfailed, none failed**, in 80 minutes on four workers (07:59 to 09:19 UTC). The xfail is the trunk's own mark. The tree's other three test files hold slow tests alone. Truth 7-284 passed in it.

**The old every-hull test for the fifteen** (`tests/test_take_up_at_anchor.py`, unmodified, with `--slow` and the three-decker's file from her branch, for the proof only): 42 passed in 111 s.

**The berth tests with her file** (`tests/test_laid_afloat.py` with `--slow`, her file under her branch's name): 83 passed in 18 minutes on four workers.
- **The truth's cases as they now fall:** the same 24, 28 with her file. Their cost is 3,019 s of the workers' time in all, the longest case 130 s (on cc79902e alone: 2,643 s).
- **The nearness test:** 12 ports, 411 s in all (Dartmouth 151 s).
- **The 23 ports' test and the counts test,** sharing a worker: 156 s and 54 s, with the three-decker's file.

**The slow tier whole** (without the pace tests): **725 tests in 79 files: 714 passed, 11 xfailed, none failed**, in 148 minutes on four workers (09:39 to 12:07 UTC).
- Its files are exactly the ones the hash's own tree collects for the slow tier, and it holds every slow test over every hull.
- The 11 xfails are the trunk's own marks (the owner's rulings and known faults); this hash adds none.
- The berth file's 36 slow tests are among them: the truth's 24 cases, 2,550 s of the workers' time in all (the longest 132 s), and the nearness test's 12 ports, 321 s in all (the longest 135 s, Dartmouth).
- **Files and counts:** `test_agent_api` 6; `test_agents` 15; `test_bellerophon` 21; `test_bilander` 2; `test_boat_names` 2; `test_browser_probe` 12; `test_business` 9; `test_canvas` 3; `test_captain_trials` 5; `test_captains` 8; `test_captive` 2; `test_catalogue` 10; `test_chart` 4; `test_chart_audit` 1; `test_checkpoint` 9; `test_company_moved` 1; `test_court` 4; `test_crew_orders` 2; `test_crews` 3; `test_director` 2; `test_door_follows` 3; `test_evolutions` 3; `test_far_action` 12; `test_far_hail` 2; `test_far_last_list` 1; `test_fishing` 2; `test_flags` 4; `test_hands` 9; `test_harbour` 4; `test_held_hulls` 2; `test_knowledge` 18; `test_known_truths` 273; `test_laid_afloat` 36; `test_local_runner` 1; `test_log_lines` 1; `test_longitude` 4; `test_lying_to` 6; `test_mcp_server` 6; `test_mends_126` 32; `test_neufchatel` 1; `test_observer` 1; `test_orders_m4a` 2; `test_orders_places` 2; `test_parity` 1; `test_ports` 7; `test_prize_court` 1; `test_prize_scenarios` 2; `test_prizes` 3; `test_python_api` 5; `test_range_audit` 11; `test_readings` 7; `test_reckoning` 9; `test_regatta` 4; `test_replay` 2; `test_rig_geometry` 3; `test_rig_words` 1; `test_rollup` 4; `test_routine` 6; `test_sail_by_name` 1; `test_sea` 7; `test_server` 2; `test_ships_hierarchy` 10; `test_sights` 1; `test_signals` 4; `test_standing` 6; `test_staying` 12; `test_strain` 4; `test_studding` 9; `test_subtypes` 2; `test_sun` 3; `test_tackle_orders` 1; `test_take_up_at_anchor` 28; `test_tell` 3; `test_trim_order` 3; `test_via` 1; `test_visitor_name` 1; `test_weather` 4; `test_weather_script` 4; `test_weigh_signals_checkpoint` 7.

**On cc79902e, the six alone**, before the merge:
- the fast tier whole: 9,764 tests in 197 files, 9,763 passed and 1 xfailed;
- the old test, 42 passed; the berth tests with her file, 83 passed;
- the slow tier whole: 725 tests in 79 files, 714 passed and 11 xfailed, none failed.

**A miscount of mine, corrected.** My report on 48f52093 said its fast tier held "9,759 tests in 199 files". The tree has 200 test files: 197 hold fast tests, and three hold slow tests alone (`test_boat_names`, `test_door_follows`, `test_ships_hierarchy`). So it was 9,759 tests in 197 files.

### For the lead
- **Gate `a8d6291f`.** It is ready before the lateen list's hash, so by nudges 139 and 142 it is staged first. The two share only the notes.
- Faults 40 and 41 have the fourteen's measures, above and in the notes.
- The *Concepción* reports after it joins.

## b830cb46's list of five, the hash 08cd478a reported (nudges 141 to 144; 2026-12-03, 20:36 UTC)

**The hash is `08cd478a`**, on `claude/pkg-90-served`. On the branch's 498d602a, in order:
- `…/pkg-90` at `90934a0c` (the trunk at 75945ffa, b830cb46 as merged), taken as a fast-forward;
- 1d1eb2b2, nudge 141's four, pushed before nudge 142 came;
- 39b6b308, item 5;
- b63fcf57, fault 38's successor's report, the report file alone;
- 08cd478a, the merge of `…/pkg-90` at `a0aafeb2` (the trunk at 2ade28fe, package 128's census, by nudge 143). It merged clean: the census adds documents and one tool, and no test, game line or workflow.

The five touch `freesail/evolutions/scripts.py`, `tests/test_lateen_whole.py` and `docs/dev/TuningNotes.md`, and nothing else of my own choosing.

**`…/pkg-90` at `23706757`, with fault 38's mend in, is not merged** (nudge 144: "if you want it merged before your hash"). A trial merge of it into 08cd478a, never committed, is clean: the five and the mend share only the notes, and they merge on their own. Merged, the tree would carry the mend's tests, and the tiers below would be another tree's.

### Item 1: the way out by her lie and her way, together
- **The rule** (`scripts.lateen_way_out`):
  - with headway (a knot and a half) and her head before the beam: "'Full and by' keeps her on her course";
  - with no headway and her head inside the heave-to's far point (7 points): "'Fill away' fills her, and casts her head if she will not pay off", taken from there;
  - else: "'Wear ship' fills her on the other tack, and she stands on."
  - Old: in irons only inside the near point, so a hull drifting astern four or five points off was told to wear.
- **Measured** on the probes' 61 failure states (the tartane probe at 1.0, 1.5 and 2.0 m and the xebec; 6 to 30 kn; by day and by night; 16 with the wind shifted) and her files' nine. Each order was followed 900 s from where she was told:
  - **With headway, before the beam:** 18 states. `full and by` serves every one.
  - **With headway, past the beam:** the lee-helmed probe (balance -3 m). `full and by` leaves her 133° off; `wear ship` serves. That is why the beam stays in the rule, and her old pin stands.
  - **No headway, inside the far point:** 42 states. `fill away` serves 33 and `wear ship` 7. The other 9 are item 2's, where nothing tried serves.
  - **No headway, past the far point:** her files' nine, 83° to 122° off, are each worn round. The probe at 2.0 m in 30 kn by day is the one where nothing serves.
- **Your reader's four, old beside new** (pinned, each with the order seen to serve):
  - the probe at 1.5 m, 30 kn by day, told 48.6° off with 1.4 kn of sternway: old `wear ship`, 17.5° off still drifting astern; new `fill away`, close-hauled at 8.9 kn;
  - at 1.5 m, 15 kn by night, the wind shifted ten points, told 46.3° off: old 41.8° off, astern; new close-hauled at 6.2 kn;
  - at 1.5 m, 20 kn by night, shifted six points back, told 49.1° off: old 36.5° off, astern; new close-hauled at 7.3 kn;
  - at 2.0 m, 30 kn by day, told 116.4° off with 1.3 kn of sternway: told `wear ship` as before. The wear will not answer, and its give-up now says so truly: "Could not wear: she would not come round, nor pay off; nothing she sets fills her in this wind, and she lies as she is." From where it leaves her, `fill away`, `full and by`, `trim sails`, `box her off`, `let draw the jib` and `wear ship` again each left her so through 900 s.
- A wear given up by any of today's ships says what it said.

### Item 2: left in irons with no order named, carried wider
- Where nothing tried serves, the cast's own give-up names no order, in its true words.
- Measured, those states are:
  - the probe at 2.0 m in 15, 20 and 25 kn by day and by night, and in 30 kn both;
  - the probe at 1.5 m and at 1.0 m in 30 kn by night.
- They are probes and no ship of the game. They are carried for the xebec's and the polacre's builders, now 15 to 30 kn.
- Her files are the tartane's builder's to show. On b830cb46 her two files, in the road by night and by day in 10 to 35 kn on each watch, were never left in irons.

### Item 3: the line that she is hove to no longer for her way, reached and pinned
- **Her files reach it in 35 kn, and item 5's case pins it there** (below), on a hull of her rig.
- **The case:** the xebec probe hove to in her air (2 kn), and the wind risen to 6 kn. She is told "She forereaches at two knots, the wind on the starboard bow: hove to no longer. The helm keeps her full and by.", and is 54° off at 2.7 kn 300 s after.
- A copy without the line tells her nothing in those 300 s and fails the pin.
- In 10 and 15 kn the same line comes with her head past the beam, names `wear ship`, and her watch's helm has her close-hauled by 300 s.

### Item 4: the window for staying hove to, beside the window for being called so
- **Called hove to:** between the near and far points (4 and 7) under a knot and a half.
- **Kept hove to:** from a point through the wind to the beam (8 points, 120 s past it at most), under the same way (60 s over it at most).
  - It is wider on purpose: by a point past the far point, as for every ship.
  - Inside the near point it is open to a point through the wind, as the watch has been since package 37f. I keep it so, by measure.
- **Measured:** every probe said hove to that then comes up inside the near point falls off again by herself and lies to 37° to 45° off with up to half a knot of sternway. Her spells under 3 points last up to 235 s and reach 3.9° off. None stays in irons. A limit there would only call out a hull lying to.
- **Your reader's case, pinned:** said hove to at 322 s at 45.9° off, then kept the rest of the hour at 36.6° to 42.3° with 0.40 to 0.53 kn of sternway, with nothing said.

### Item 5: hove to no longer with her topsail still to the mast
- **The mend:**
  - Her line of hove to no longer, with a square sail still to the mast from her heave-to, now says so and names the order that serves: "…: hove to no longer, the topsail still to the mast. 'Fill away' braces it full and fills her."
  - `fill away` is taken from there while the sail is so.
  - It fills her as it fills a ship hove to: head sheets aft, "Braced the topsail full.", and close-hauled on her tack.
- **On her own files** (her road, read from her branch at b5393c7e for the measure alone; 35 kn, each watch and tack, by night and by day):
  - the trader is said so in 6 runs of 8 and the guarda-costa in 4 (her report: 3). In 30 kn the guarda-costa once, by night with the larboard watch, as her report has it.
  - `fill away` now has each close-hauled at 8.0 to 8.5 kn within 300 s.
- **A hull of her rig on this tree: the tests' tartane probe set as her file is.** I matched it by steps on her road in 35 kn (8 runs each):
  - her balance alone: none said so;
  - with her plain sail's areas and her hull's figures: none;
  - her whole rig on the probe's hull: 1;
  - **her figures on the probe's own sails and spars of the same place, and her hull's figures: 7 of 8.** Its staysail, none of hers, is left out of plain sail. With her hull's drawn profile as well, the same to the hundredth.
  - The probe keeps its own names, gear, groups, company and lines (`_probe_as_her_file`, the figures quoted from her file in the test).
- **Pinned** by night and by day in 35 kn: hove to, said hove to no longer with the topsail to the mast and `fill away` named, `fill away` taken, the topsail braced full, close-hauled at 8.6 and 8.9 kn.
- **Today's nineteen:** `fill away` is refused to them as today when they are not hove to.
- **The tartane's builder runs her ten on her files against this hash**, as you ask.

### Today's nineteen
Byte for byte against `…/pkg-90` at `90934a0c`, measured on 39b6b308 (the census merged after it adds no game line): on every one of the nineteen files, by day and by night, in 8, 15 and 25 kn, `heave to` and then `fill away`. That is 114 scenes, her snapshot every 5 s and her graph every 60 s, every reply and line.

### The cloud's checks
- On 08cd478a (run 46416909237) they passed: lint and the fast tier on Linux, 12:16 to 14:18 UTC on 30 November, and the fast tier on Windows to 14:26.
- On 39b6b308, the five before the census: Linux passed at 11:04; its Windows job was cancelled by the push of 08cd478a.

### The tiers on 08cd478a, Python 3.11.18 (shards drawn from the tree's own files, checked to cover it)
**The fast tier whole:** 9,990 tests in 196 files: **9,989 passed, 1 xfailed, none failed**, in 79 minutes on four workers (12:15 to 13:34 UTC on 30 November). The xfail is the trunk's own mark. The tree's other three test files hold slow tests alone. That is every fast test the tree collects (10,694 in all, 704 of them slow).

**The slow tier whole** (without the pace tests): **689 tests in 78 files: 678 passed, 11 xfailed, none failed**, in 139 minutes of shards on four workers. The MCP server's held-call test, which failed once on b830cb46, passed.
- Shards 1 to 4 ran on 30 November (13:34 to 15:20 UTC). My session was then paused, which stopped shard 5 and left shard 6 unrun; both ran again today on the same tree (20:02 to 20:35 UTC).
- Its files are exactly the ones the hash's own tree collects for the slow tier, and it holds every slow test over every hull.
- The 11 xfails are the trunk's own marks (the owner's rulings and known faults); this hash adds none.
- **Files and counts:** `test_agent_api` 6; `test_agents` 15; `test_bellerophon` 21; `test_bilander` 2; `test_boat_names` 2; `test_browser_probe` 12; `test_business` 9; `test_canvas` 3; `test_captain_trials` 5; `test_captains` 8; `test_captive` 2; `test_catalogue` 10; `test_chart` 4; `test_chart_audit` 1; `test_checkpoint` 9; `test_company_moved` 1; `test_court` 4; `test_crew_orders` 2; `test_crews` 3; `test_director` 2; `test_door_follows` 3; `test_evolutions` 3; `test_far_action` 12; `test_far_hail` 2; `test_far_last_list` 1; `test_fishing` 2; `test_flags` 4; `test_hands` 9; `test_harbour` 4; `test_held_hulls` 2; `test_knowledge` 18; `test_known_truths` 273; `test_local_runner` 1; `test_log_lines` 1; `test_longitude` 4; `test_lying_to` 6; `test_mcp_server` 6; `test_mends_126` 32; `test_neufchatel` 1; `test_observer` 1; `test_orders_m4a` 2; `test_orders_places` 2; `test_parity` 1; `test_ports` 7; `test_prize_court` 1; `test_prize_scenarios` 2; `test_prizes` 3; `test_python_api` 5; `test_range_audit` 11; `test_readings` 7; `test_reckoning` 9; `test_regatta` 4; `test_replay` 2; `test_rig_geometry` 3; `test_rig_words` 1; `test_rollup` 4; `test_routine` 6; `test_sail_by_name` 1; `test_sea` 7; `test_server` 2; `test_ships_hierarchy` 10; `test_sights` 1; `test_signals` 4; `test_standing` 6; `test_staying` 12; `test_strain` 4; `test_studding` 9; `test_subtypes` 2; `test_sun` 3; `test_tackle_orders` 1; `test_take_up_at_anchor` 28; `test_tell` 3; `test_trim_order` 3; `test_via` 1; `test_visitor_name` 1; `test_weather` 4; `test_weather_script` 4; `test_weigh_signals_checkpoint` 7.

### For the lead
- **Gate `08cd478a`** after the *Concepción*, by nudge 143's order.

## The seven where a wear served, under the rule as built (nudge 145; 2026-12-03, 20:43 UTC)

**None of the seven is told an order that fails her.** In each, `fill away` serves as well as `wear ship`, and sooner.

Of the 42 states with no headway and her head inside the far point, `fill away` served 33 and `wear ship` 7. The seven are all the tartane probe at a metre's balance by night or by day, 39° to 41° off with 0.6 to 0.7 kn of sternway:
- in 10 kn by day;
- in 10 and 15 kn by night;
- in 10 kn by night with the wind shifted 4 or 8 points either way 100 s after `heave to`.

**In my scans** (grid and shifts, the in-irons mark set by hand on the code before the rule), `fill away` served in each of the seven too. So the seven are inside the 33, and the states where only a wear served are none.

**Run again tonight on 08cd478a's own code**, each from her heave-to's failure at 600 s, with the order typed as the told line names it, and followed 900 s:
- **Told:** each is told "'Fill away' fills her, and casts her head if she will not pay off.", and the mark is set by the rule.
- **`fill away`** is taken in each. She is close-hauled on the tack she was on within 2 to 3 minutes, 67.5° off at 4.3 to 6.1 kn by 900 s.
- **`wear ship`** serves each as well, more slowly: close-hauled on the other tack at 2.8 to 4.2 kn, reached in 3 to 11 minutes.

**The other 35 of the 42:** `fill away` alone served 26. The 9 carried states (item 2) are where nothing tried serves.

So no state measured is told `fill away` where only a wear would serve. I push no mend, as you say.

## Nudge 148's list of four and nudge 150's fifth, the hash b6a1e93a reported (nudges 146, 148 and 150; 2026-12-04, 13:24 UTC)

**The hash is `b6a1e93a`**, on `claude/pkg-90-served`. On the branch's a884044f, in order:
- `…/pkg-90` at `c876139e` (the trunk at 51857d2d), taken as a fast-forward;
- 60790482, nudge 146's three, pushed and held unreported by nudge 148;
- 63d432b5, nudge 148's fourth, held unreported by nudge 150;
- bf1f0401, **the merge of `…/pkg-90` at `a9e75eef`** (the trunk at f63046c0, the *Purísima Concepción* as merged), by nudge 150. Only `docs/dev/TuningNotes.md` met: her section and mine, each kept whole, hers first. No generated file was touched. The merged tree is `a9e75eef` with my three files;
- 61d6bf98, nudge 150's fifth;
- b6a1e93a, one line of my notes mended: the guarda-costa's helmsman boxed her off "of himself", now "unbidden", by the form's rule of they/them for persons. Notes only: its code, data and tests are 61d6bf98's.

The four's measures below were taken on 63d432b5's tree. The merge brings into the engine only the gun decks' words (`crew/quarters.py`, `orders/gunnery.py`) and her words for the tops and the glass (`world/ships.py`), which none of them reaches. The four's pins pass on 61d6bf98 (the tiers below).

Against `…/pkg-90` at `a9e75eef` it touches five files and nothing else:
- `freesail/evolutions/scripts.py`: the heave-to's start and its failure, the line that she is hove to no longer, and the wear's give-up, each behind `all_lateen`;
- `tests/test_lateen_whole.py`: three tests for the three and four for item 4, twelve cases, all new. One pin moves, by item 4 (c), and the notes set it old beside new;
- `tests/test_laid_afloat.py` and `tests/test_yard_level.py`: the fifth;
- `docs/dev/TuningNotes.md`: my section at the end, after hers, now the four and the fifth.

**One rule, by measure.** A lateen hull left with a sail to the mast is told:
- **inside the heave-to's far point (7 points), `fill away`**, which braces it full: her heave-to failed with headway (item 1), hove to no longer (item 5), or her wear given up ((c));
- **past it, `wear ship`**: her heave-to failed there (nudge 141's way out), or hove to no longer there ((b));
- **where the wear itself has given up past it, or nothing is to the mast, `box her off`.**

Item 1 and (b) are not one order. Past the far point with the topsail aback, measured at the told moment, `wear ship` served 130 of 131 and `fill away` 108. They are one rule, parted by the far point as nudge 141's way out is.

### Item 4 (a): why she failed seven times in ten from a broad reach, and the mend
- **Why.** `heave to` laid her to at once: the topsail aback, the helm a-lee, the jib sheet to windward, and her lateens' sheets trimmed to the wind she had.
  - From a broad reach that wind is on her quarter, so their sheets were eased right off.
  - She came up fast, carrying her way. The trader in 20 kn by day was 65 degrees off at 50 s.
  - The topsail aback took her way off, and her lateens, trimmed for the quarter, did not hold her head up. She fell off again, 87 degrees off at 80 s with no way, past the far point (78.75 degrees).
  - With no way the helm does nothing. She lay 80 to 85 degrees off with up to 1.3 kn of sternway until the heave-to failed at 600 s.
  - From the beam the same lay-to trims them for the beam, and she lies to.
- **The trim is the cause.** A scratch copy laid her to at once from 112 degrees, with only her lateens trimmed for the wind she would have on the beam. Her two files held 24 heave-tos of 24 (10, 20 and 30 kn; night and day; both tacks). The old code held 4 of those 24.
- **The mend: she is brought to the wind first**, as a seaman brings her to (`HeaveToScript._come_to`; Luce's words for the wind on the quarter, quoted at `_lay_to`). An all-lateen hull told to heave to with the wind more than 5 degrees abaft her beam:
  - her helm steers her up to the beam;
  - every yard with a sail on it is braced for the wind there;
  - her lateen and head sheets are hauled in to the wind she has as she comes;
  - once she has been within 5 degrees of the beam for 20 s, or after 120 s all the same, she is laid to as from the beam. The heave-to's own 600 s begin then;
  - its line: "Luffed her up to bring the wind abeam, trimming the yards and sheets as she comes."
  - At the beam or before it, and for every other ship, she is laid to at once as before.
  - The marks of an earlier failed heave-to are now cleared at the order, so `fill away` is not taken from an old mark while she comes to.
- **Pinned:** `test_told_to_heave_to_from_a_broad_reach_she_is_brought_to_the_wind_and_lies_to`. The probe set as her file, on her road in 20 kn from 112 degrees, by night and by day: luffed, laid to 40 s later, lying to 71 degrees off, and `fill away` has her close-hauled on her tack.
  - Old: she failed at 600 s, 84 degrees off, told `wear ship`. Worn, she lay 83 to 88 degrees off with sternway, and `fill away` was refused.

### Her two files on her road, old beside new
Her two files, read from her branch at c5344e3d for the measure alone, on her road (her report's §30.4). The winds are 6 to 35 kn (nine), by night and by day, each watch and each tack: 144 runs from each angle. `heave to` is given at 1,200 s; 900 s after it the order named, or `fill away` where she is hove to, is given and followed 900 s. **Served** means under way her last 60 s, 45 to 120 degrees off, with headway of at least 1.5 kn (or 0.8 of her way before, whichever is less). Old is 60790482.

| Off the wind | Old | New |
|---|---|---|
| 56° | 83 hove to. 47 fail past the far point, told `wear ship`, which serves 47. 14 hove to no longer past it, the topsail to the mast, told `fill away`, which serves 13; the 14th has come up by 900 s and `fill away` is refused | 83 hove to. The 47 as before. The 14 are told `wear ship`, which serves 14 |
| 90° | 144 hove to | 144 hove to, as old |
| 112° | 37 hove to. 107 fail with the topsail aback (her report: 102), told `wear ship`, which serves none: 4 are refused for want of way, and the wear gives up in the other 103, 91 of them with no headway | 144 hove to, at 116 to 255 s, 69 to 73 degrees off |
| 135° | None hove to. 104 fail, told `wear ship`, which serves 104. 40 hove to no longer, told `fill away`, which fills each but in 6 to 10 kn under the bar (2 served) | 144 hove to, 69 to 72 degrees off |

- **Every failure on the new tree is served by the order named.** All 61 are from 56 degrees. None needs saying past help.
- **Where she is hove to,** `fill away` has her close-hauled on her tack: 124 of 144 from each angle. The other 20, in 6 and 8 kn, make 1.2 to 1.5 kn close-hauled, under the bar: that is her air, not the order.
- **Old and new are alike** at 56 and 90 degrees up to the line she is told and her state at 900 s, run by run.
- **From 45 degrees** (beyond the four; old: 3 left unserved):
  - The new tree serves every failure by the order named but one: the guarda-costa in 15 kn by day, told `wear ship` 90 degrees off as she is hove to no longer.
  - `wear ship` serves her when she is told. By 900 s, though, her helm full and by with the topsail aback has brought her up to 46 degrees, and her helmsman has begun to box her off unbidden ("Two minutes aback and she will not pay off: box her off!").
  - The order given at 900 s waits on that box-off, which gives up at its own 900 s ("Could not box her off: she would not come round."). The wear then serves.
  - Old and new alike, and each line is true. **For the lead:** an order given to a lateen hull waits on a box-off that cannot answer. That is the helmsman's rule for every ship, so I have not mended it here.
- **The probes** (the tartane probe plain and set as her file, 72 runs from each angle) show the same:
  - **set as her file,** from 112 and 135 degrees it is hove to in 35 of 36 runs; the 36th forereaches and is told `fill away` (item 1), which serves. Old: 26 fail from 112 told `wear ship`, which served 3 and gave up in 26, and `box her off` served all 26;
  - **plain,** it forereaches when laid to, from either tree, and is told `fill away` (item 1), which serves each;
  - **from 56 degrees** the probe set as her file is hove to no longer past the far point 3 times (by night). It is told `wear ship` now, which serves 3; old, `fill away` served 2.

### Item 4 (b): where a heave-to still fails, the order named serves her from where she lies
- **Measured at the moment she is told** (each order given then, followed 900 s and judged by her bar): every told state of her two files from 45 to 135 degrees off, and of the probe plain and set as her file from 56 to 135.
  - 291 states: her files 172, from 45 to 79 degrees (from 90 to 135 none fail); the probes 119.
  - The order named serves 290: `wear ship` 168, `fill away` 123.
- **Carried to a hull left abaft the beam with her topsail aback:** every such state of her files is past the far point. A heave-to failed there names `wear ship`, by nudge 141's way out. But item 5's line, that she is hove to no longer, named `fill away` there.
  - Measured there at the told moment: of her files' 17 hove to no longer so (from 45 and 56 degrees, 90 to 106 degrees off with sternway), `wear ship` served 17 and `fill away` 15.
  - The two `fill away` did not serve are the guarda-costa from 45 degrees in 20 kn by night, on either tack. It brings her up to 36 and 37 degrees, still with sternway.
- **The mend** (`lateen_no_longer`): past the far point item 5's line now names `wear ship`, as the failed heave-to there does: "…: hove to no longer, the topsail still to the mast. 'Wear ship' fills her on the other tack, and she stands on." Inside the far point it names `fill away` as before. The mark stays, so `fill away` is still taken there.
- **The one state not served** is the trader from 56 degrees in 20 kn by day (the larboard watch, the starboard tack). She is told `wear ship` 100.7 degrees off with 0.9 kn of sternway.
  - Given at once, the wear will not answer, and leaves her 86 degrees off.
  - Its give-up now names `box her off` ((c)), which has her under way at 5.3 kn, 82.5 degrees off.
  - Given 300 s later, at 900 s as on the road, `wear ship` serves her.
- **Pinned** (`test_hove_to_no_longer_past_the_far_point_with_her_topsail_to_the_mast_names_wear_ship`): the probe set as her file by night in 25 kn from 56 degrees, on either tack. She is hove to no longer 105 and 96 degrees off, told `wear ship`, and is close-hauled on the other tack at 5.4 and 5.8 kn.
  - **By day I could not reach it** with a hull of her rig in the tests: the probe set as her file at 15 to 35 kn, 45 to 60 degrees off, on either watch, is never left so on her road, nor by a shift of the wind. Her guarda-costa file is left so 5 times by day from 56 degrees, and `wear ship` serves each. So it is pinned by night, on both tacks, and I say so here.

### Item 4 (c): a wear's give-up names what fills her
- **Old** (my nudge 141 words, keyed on her way alone): with no headway, "Could not wear: she would not come round, nor pay off; nothing she sets fills her in this wind, and she lies as she is."
- **What fills her, measured from where each gives up** (`fill away` with item 5's mark, `box her off`, `full and by`, `trim sails`, `wear ship`, each followed 900 s):
  - her two files' give-ups with no headway on 60790482, from 112 degrees (half her road's runs there; 74.5 to 96.5 degrees off, each past the far point): `box her off` serves 45 of 45;
  - the tartane probe at balances of 1.0 to 2.0 m, worn from her heave-to on her road (10 to 35 kn, night and day, both tacks): from 112, 135 and 158 degrees, 213 give-ups, 212 with the topsail to the mast inside the far point. `fill away` serves 169, `box her off` 13. In 35 nothing tried serves;
  - from the beam: 60 give-ups. `fill away` serves 42, and in 18 nothing tried serves.
- **The mend** (`lateen_wear_given_up`), with no headway:
  - with a sail to the mast and her head inside the far point: "Could not wear: she would not come round, nor pay off, the topsail to the mast. 'Fill away' braces it full and fills her." `fill away` is taken from there by item 5's mark;
  - past the far point, or with nothing to the mast: "Could not wear: she would not come round, nor pay off. 'Box her off' pays her head off and fills her."
  - With headway, and for every other ship, the words are as before.
- **Measured on the mend** (each give-up's own order named, then followed 900 s):
  - her two files laid to at once from 112 degrees, as before (a): 103 give-ups. The 91 with no headway are told `box her off`, which serves 91. The other 12, with headway, are told as before;
  - the probe set as her file there: 21 told `box her off`, which serves 21;
  - the probes from 112 to 158 degrees: 212 told `fill away`, which serves 166 (given 60 s later than above). One, with nothing to the mast, 85 degrees off, is told `box her off`; nothing tried serves there;
  - from the beam: 60 told `fill away`, which serves 42.
- **Where nothing tried serves** (35 and 18 of the probe's), "nothing she sets fills her" would be true. Nothing the give-up can see parts them from the ones `fill away` serves: not her lie, way, swing, yaw or helm, each traced over its last 120 s. There the order named is taken and says so in its own words: `fill away`'s cast gives up with "She will not cast; draw the foresail and the jib and trim the mizen as she lies." **These are probes, not ships of the game.** Her two files on this tree reach the give-up from none of the four angles with the order given at 900 s, and once given at the told moment ((b)'s one).
- **Pinned:** by night and by day, `test_a_wear_given_up_with_her_topsail_to_the_mast_names_fill_away_and_it_fills_her` (the probe at 1.0 m from the beam) and `test_a_wear_given_up_past_the_far_point_names_box_her_off_and_it_fills_her` (the probe set as her file from 112 degrees, the come-to kept off as her files were before (a)).
- **One pin moves** (in the notes, old beside new): `test_past_the_far_point_with_sternway_the_wear_that_will_not_answer_says_so_truly`, nudge 141's reader's run (the probe at 2.0 m in 30 kn by day).
  - Its give-up leaves her 64.45 degrees off with sternway and the topsail to the mast, inside the far point.
  - Old: "…; nothing she sets fills her in this wind, and she lies as she is."
  - New: "…, nor pay off, the topsail to the mast. 'Fill away' braces it full and fills her." The pin now follows the order: `fill away` is taken, the topsail is braced full, and its cast gives up in the words above. She lies 31.3 degrees off with 1.86 kn of sternway: one of the 35.

### Nudge 146's three, as pushed in 60790482

#### Item 1: a failed heave-to with her topsail aback names `fill away`
- **The mend**, as item 5 does it, behind `all_lateen`:
  - where the way out is `full and by` and a square sail of hers is still to the mast from her heave-to, the words are "'Fill away' braces it full and fills her.";
  - `fill away` is taken from there, by item 5's own mark;
  - it braces the topsail full, and she is close-hauled on the tack she was on.
  - With nothing to the mast, with no headway, or past the beam, the words are as before.
- **Measured** on your scene as I can run it: her road (the tests' `_hove_to_on_her_road`), the probe plain and as her file, 25 to 40 kn, by night and by day, her head 202, 338, 158 and 22. That is 64 runs, each followed to its first line and then the order named followed 900 s.
  - **On c876139e:** 31 were told `full and by` with the topsail to the mast (27 plain, 4 as her file). 900 s on, the topsail was still to the mast in 29, and `fill away` was refused in all 31.
  - **Your reader's four are among them:** her file in 25 and 30 kn by night, her head 202 and 338. She was left 58.7 to 60.1 degrees off at 1.5 to 1.7 kn, the topsail to the mast.
  - **On 60790482:** the 31 are told `fill away`. Each takes it, the topsail is braced full, and she is close-hauled on her tack at 4.3 to 9.1 kn. Your reader's four are at 6.8 to 8.0 kn.
  - The other 33 runs are told as before: 20 `wear ship` and 12 `fill away`; one is hove to.
  - **With item 4**, the runs with her head 158 and 22 (112 degrees off) are brought to the wind first. The plain probe's 16 there are still told `fill away`, now 67 to 71 degrees off, and each is close-hauled at 6.5 to 8.1 kn. The 16 as her file, told `wear ship` before, are hove to. From 202 and 338 every run is as on 60790482.
- **Pinned** by night (as her file) and by day (plain), her road in 30 kn, her head 202. She is told the line above, takes `fill away`, braces the topsail full, and is close-hauled at 8.0 and 9.0 kn.

#### Item 2: item 5 kept to the lateen hulls
- **The test:** today's cutter, plain sail in 12 kn (the tests' `_at_sea`: the wind from the north, her head west, 600 s), hove to, and the wind shifted 500 s after.
  - She is forced round with the topsail to the mast, and falls off past the beam at 773 s.
  - Her line carries no "still to the mast": "… hove to no longer. The helm keeps her full and by."
  - `fill away` is refused: "She is not hove to."
- **Ten points, not six.** In this scene your reader's six points, either way, leave her hove to through 1,800 s, so the test shifts the wind ten. If the reader's scene should be the test's, I need its start (the wind, her head, and how she was settled).
- **The widened copy fails it:** with item 5 let onto every ship past the beam, she is told "…, the topsail still to the mast. 'Fill away' braces it full and fills her. The helm keeps her full and by.", and `fill away` is taken.

#### Item 3: the far point reached by a case, and why the heave-to does not reach it by itself
- **The case, pinned** (`test_with_no_headway_between_five_points_and_the_far_point_she_is_told_fill_away`): the tartane probe at a balance of 1.5 m in 20 kn by day, the wind shifted two points at the heave-to's 600 s.
  - She is told `fill away` 60.1 degrees off with 1.1 kn of sternway, between five points and seven.
  - It is taken, and she is close-hauled at 6.8 kn 900 s after.
  - `wear ship`, which five points would name, left her 50 degrees off with half a knot of sternway.
  - A copy with the far point at five fails this test. The way-out tests beside it pass on that copy: the three drifting astern, the wear past the far point, and item 1's two.
- **Why the heave-to of itself does not reach it.** By its own rule, with her head in the window (4 to 7 points), her way under a knot and a half ahead or astern, and her head quiet 20 s, she is hove to. So a failure there with no headway needs that much sternway, or a shift or a swing of her head in the last 20 s. Measured on 248 heave-tos of the probes (6 to 30 kn; with a shift of 1 to 2 points at 585 s; 3 to 12 kn; and at the winds where her way is a knot and a half), 169 failed, and none was in that state:
  - **77 failed with no headway:** 74 in irons, 7 to 50 degrees off, and 3 past the far point;
  - **92 failed with headway:** 51 to 75 degrees off, forereaching at 1.51 kn or more;
  - **68 were hove to,** 45 to 71 degrees off at 0.7 to 1.5 kn. At the winds of a knot and a half, her way alone parts hove to from failing.
  - The watch's line for her way is no nearer: the xebec probe hove to in her air, with the wind then set to 4 to 25 kn and shifted, was told 42 times that she forereaches, at 1.57 kn or more, and never that she drifts astern.
- **The shift at the timeout, wider** (12 runs: the probe at 1.0 and 1.5 m in 20 to 30 kn, 2 and 2.5 points): 8 lie between five points and seven.
  - In 2, `fill away` serves and `wear ship` does not: the pinned probe at 1.5 m in 20 kn, at 2 and 2.5 points.
  - In the other 6 (the probe at 1.0 and 1.5 m in 25 and 30 kn), neither serves in 900 s. Followed to 1,800 s:
    - at 1.5 m in 25 kn, `fill away` has her close-hauled;
    - at 1.5 m in 30 kn (three), her cast gives up in item 2's true words;
    - at 1.0 m in 30 kn by day (two), the cast fills her and says "She has cast; draw the foresail and the jib." She then comes up and is taken aback, which is said, and lies 33 degrees off with 1.8 kn of sternway, with nothing more said.
  - The five in 30 kn are probes, like item 2's carried states of nudge 141, and are carried with them. The last two are truly said to be aback, but the cast has already said she cast. **For the lead:** if that wants its own line, it is for the xebec's and the polacre's builders. I have not mended it here.

### The fifth (nudge 150): the truth through a tide keeps its cases as ships join, and the yard-level probe is marked
- **The truth through a tide** (`tests/test_laid_afloat.py`, `TRUTH_CASES`). At each of the five ports it takes every hull the rule moves, at both places, and of the hulls left at the mark the least and the greatest draught (nudge 133).
  - With her file in, she is the greatest draught at the mark at Brest, Cádiz and Ferrol. So the rule as it stood took out the seventy-four's three cases for hers.
  - **Now** the least and the greatest at the mark are taken among the hulls before each joining as well as among all (`JOINED`, the hull files joined since nudge 133, in order: the three-decker). None of the 24 cases goes, and her 7 are added: 31 cases. The file collects 86 tests (79 before her; 83 with her by the old rule).
  - `test_the_truth_s_cases_are_the_rule_s` holds your three by name (`KEPT_BY_NAME`: `seventy-four-brest-ordinary`, `-cadiz-` and `-ferrol-`), and that every joined hull is among the files.
  - On this tree each of the three passes the truth, and so does each of hers. After its bite the seventy-four's anchor comes home 3.9, 0 and 0 m (`tools/fault38_proof.py`), as your reader has it; hers 4.2, 0 and 0 m.
  - **The tartane's two files take no case** (read from her branch at c5344e3d for the measure alone). Each draws 2.38 m, between the lugger (2.1 m) and the cutter (2.6 m); the smack is the least at 1.9 m. At all five ports they lie at the mark and are never the least or the greatest there. When she joins, her files go into `BY_DRAUGHT` in their place and into `JOINED`, and the rule keeps every case that is there.
- **The yard-level probe: I choose to mark her a whole lateen's hull.** She stands for the tartane's hull (her file's heights, cuts and deck), and one of the file's tests is "a square yard over a whole lateen". Unmarked, `scripts.has_whole_lateen` was false for her, unlike her two files.
  - `_dipping` sets `dipping: true` on each whole lateen, as her files carry it and as `tests/test_lateen_whole.py` marks its probes. It is applied at all three of the file's uses of the probe.
  - On this tree every test of the file answers the same marked or not: 82 of 82, the same tests passing.
  - Her tréou's two that package 133 re-measures keep the trunk's figures here: `test_set_the_treou_with_her_great_lateen_set_takes_the_lateen_in_first` (107 s) and `test_a_treou_going_up_is_belayed_by_set_the_mainsail_and_nothing_waits` (48 s). Under package 133's rules, which keep a hull marked so out, they go back to the trunk's figures there, as you say.
- No pin moved by the fifth.

### Today's nineteen, and her file
Byte for byte against `…/pkg-90` at `a9e75eef`, measured on 61d6bf98's tree: on every one of the nineteen files and on hers, by day and by night, in 8, 15 and 25 kn, `heave to` and then `fill away`. That is 120 scenes, her snapshot every 5 s and her graph every 60 s, every reply and line. The nineteen's 114 on `a9e75eef` are also byte for byte as on `c876139e`, where 63d432b5 was proved.

### The tiers on 61d6bf98, Python 3.11.18 (shards drawn from the tree's own files, checked to cover it)
**The fast tier whole:** 10,161 tests in 198 files: **10,160 passed, 1 xfailed, none failed**, in 79 minutes on four workers (07:53 to 09:12 UTC). The xfail is the trunk's own mark. The tree's other three test files hold slow tests alone. That is every fast test the tree collects (10,912 in all, 751 of them slow).

**The slow tier whole** (without the 16 pace tests): **735 tests in 80 files: 724 passed, 11 xfailed, none failed**, in 152 minutes of shards on four workers (09:12 to 11:44 UTC).
- Its files are exactly the ones the hash's own tree collects for the slow tier, and it holds every slow test over every hull, hers among them.
- The 11 xfails are the trunk's own marks (the owner's rulings and known faults); this hash adds none.
- The clock tests, `tests/test_replay.py`'s fingerprint and `tests/test_mcp_server.py`'s continued stand-by, passed in the whole run. No harbour or browser test failed.
- **Files and counts:** `test_agent_api` 6; `test_agents` 15; `test_bellerophon` 21; `test_bilander` 2; `test_boat_names` 2; `test_browser_probe` 12; `test_business` 9; `test_canvas` 3; `test_captain_trials` 5; `test_captains` 8; `test_captive` 2; `test_catalogue` 10; `test_chart` 4; `test_chart_audit` 1; `test_checkpoint` 9; `test_company_moved` 1; `test_concepcion` 1; `test_court` 4; `test_crew_orders` 2; `test_crews` 3; `test_director` 2; `test_door_follows` 3; `test_evolutions` 3; `test_far_action` 12; `test_far_hail` 2; `test_far_last_list` 1; `test_fishing` 2; `test_flags` 4; `test_hands` 9; `test_harbour` 4; `test_held_hulls` 2; `test_knowledge` 18; `test_known_truths` 273; `test_laid_afloat` 43; `test_local_runner` 1; `test_log_lines` 1; `test_longitude` 4; `test_lying_to` 6; `test_mcp_server` 6; `test_mends_126` 32; `test_neufchatel` 1; `test_observer` 1; `test_orders_m4a` 2; `test_orders_places` 2; `test_parity` 1; `test_ports` 7; `test_prize_court` 1; `test_prize_scenarios` 2; `test_prizes` 3; `test_python_api` 5; `test_range_audit` 11; `test_readings` 7; `test_reckoning` 9; `test_regatta` 4; `test_replay` 2; `test_rig_geometry` 3; `test_rig_words` 1; `test_rollup` 4; `test_routine` 6; `test_sail_by_name` 1; `test_sea` 7; `test_server` 2; `test_ships_hierarchy` 10; `test_sights` 1; `test_signals` 4; `test_standing` 6; `test_staying` 12; `test_strain` 4; `test_studding` 9; `test_subtypes` 2; `test_sun` 3; `test_tackle_orders` 1; `test_take_up_at_anchor` 30; `test_tell` 3; `test_trim_order` 3; `test_via` 1; `test_visitor_name` 1; `test_weather` 4; `test_weather_script` 4; `test_weigh_signals_checkpoint` 7.

**The 16 pace tests, alone,** on the machine with nothing else running and on one worker, as the release runs them: **16 passed** in 8 minutes (11:45 to 11:53 UTC). They are 13 truths (truth 51's floor and its kin) and one each in `test_crews`, `test_knowledge` and `test_concepcion`.

**The cloud's fast tier** on 61d6bf98 passed on Ubuntu and on Windows (10:49 and 11:00 UTC). Its run on 63d432b5 was cancelled by the push of 61d6bf98. On 63d432b5, before the merge, my fast tier had passed whole (10,044 passed, 1 xfailed), and its slow tier was stopped by nudge 150.

**On b6a1e93a**, whose one line of notes is all that differs from 61d6bf98, the fast tier whole ran again (11:55 to 13:18 UTC): 10,161 tests in 198 files, **10,159 passed, 1 xfailed, and 1 failed**. The failure is a clock test, `tests/test_mcp_server.py::test_a_say_that_waits_in_vain_returns_the_sentence_and_never_hangs`: its wait was said as "a second" where it wants "0 seconds". It passed in 61d6bf98's whole run.
- **Run alone**, on this machine with nothing else running, it fails on the base as on mine. In eight runs each, alternating, `…/pkg-90` at `a9e75eef` passed 2 and b6a1e93a passed 3, and every failure read "a second".
- Package 128's census names the cause (`docs/dev/census/readers/C-clock.md`): the bridge waits 0.3 s and the words round the real wait to whole seconds, so 0.2 s of overrun fails it. It is the trunk's, and I have not touched it.
- Of the tests, only fast ones open the notes (`tests/test_practice.py`), so 61d6bf98's slow tier and pace tests stand for b6a1e93a.

The cloud runs nothing for a push of documentation alone (`.github/workflows/ci.yml`), so it has no run on b6a1e93a. Its runs on 61d6bf98 had finished before that push.

### For the lead
- **Gate `b6a1e93a`.** It holds nudge 146's three (60790482) and nudge 148's fourth (63d432b5), neither reported alone, the *Concepción* merged from `…/pkg-90` at `a9e75eef`, and nudge 150's fifth, with my notes' one line mended.
- **Your choice asked for, with this hash:** the yard-level probe is marked a whole lateen's hull, and her tréou's two go back to the trunk's figures under package 133 (the fifth, above).
- **The say-in-vain clock test** (`tests/test_mcp_server.py`) failed once in b6a1e93a's fast tier, and fails alone on this machine on `a9e75eef` as on mine (the tiers, above). It is package 128's census's, with 0.2 s of headroom, and the gate may meet it.
- **The tartane's builder** can run her ten against this hash. On her road her two files are now hove to from 90, 112 and 135 degrees in all 144 runs each, and every failure from 56 degrees is served by the order named (above).
- **Her two files were read** from her branch at c5344e3d for the measure alone, and are in no commit of mine.
- **The probes' wears that nothing serves** (35 from a broad reach and 18 from the beam) are probes, as nudge 141's were. Their give-up names `fill away`, whose cast then says truly that it will not cast. If they want a line of their own, it is for the xebec's and the polacre's builders. I have not mended it here.
- **The helmsman's own box-off holds an order** (from 45 degrees, above). After two minutes aback the helmsman boxes her off unbidden, and an order given meanwhile waits until the box-off gives up, 900 s on, for a lateen hull with sternway. Old and new alike. It is every ship's rule, so I leave it to you.
- **Nudges 147 and 149 read.** This hash touches neither `test_a_sheet_eased_on_a_ship_her_cast_does_not_hold_is_picked_as_before` nor `test_a_box_given_while_her_heave_to_fails_begins_when_it_fails_and_boxes_her_off`. The latter's brig is no lateen hull, and everything of the four is behind `all_lateen`; it passes as the trunk has it on this tree. So package 133's re-pins of both are clear of mine. When 133 joins, lines moved in my harnesses of boat errands and of boats at the grapnel are 133's to declare, not mine to re-prove.
- **The gate (nudges 149 and 150):** the *Concepción* is on the trunk (9e116df9), so this report is the four's and the fifth's, for staging the first moment the gate is free.
- **`tests/test_boat_towed.py` uses the same probe unmarked** (twice). It tests no yard, nudge 150 does not name it, and I have left it as it is. If package 133's rules should not act on it there either, it wants the same mark.

## Nudge 153's tests, the hash 725aaf28 reported (nudge 153; 2026-12-04, 18:55 UTC)

**The hash is `725aaf28`**, on `claude/pkg-90-served`. On the branch's b79a3790, in order:
- `…/pkg-90` at `b66ec807` (the trunk at de4f6d0c, my four and the fifth as merged), taken as a fast-forward;
- 725aaf28, the four tests.

It touches two files and no game code, and no pin moves:
- `tests/test_lateen_whole.py`: four tests, eight cases, all new. The road helper (`_hove_to_on_her_road`) takes an optional step done just before the order, which only the fourth test uses;
- `docs/dev/TuningNotes.md`: a short section of its own at the end.

### The four changed copies, each now caught
Each copy was made of `freesail/evolutions/scripts.py` in a scratch worktree, never committed, and the four tests were run on it. On the tree all eight cases pass, and the whole file passes (616).

| The reader's changed copy | The test that fails on it | On the copy |
|---|---|---|
| The all-lateen guard taken off `_come_to` | `test_a_ship_of_today_told_to_heave_to_with_the_wind_abaft_her_beam_is_laid_to_at_once` (the frigate and the cutter) | Each is luffed up: "Luffed her up …" at the heave-to's first tick, the frigate laid to 68 s after it and the cutter 81 s |
| The yards not braced while she comes | `test_brought_to_the_wind_her_yard_is_braced_as_she_comes_before_she_is_laid_to` (by night and by day) | Her topsail yard stands at -35.09 and 35.41 degrees when she is laid to, where the tree has it at 47.02 on her tack. The light-air test below fails on this copy too |
| The two-minute cap ten times longer | `test_brought_to_the_wind_in_light_air_she_is_laid_to_after_two_minutes_coming_at_most` (both tacks) | Laid to 201 and 181 s after the line, where the tree lays her to at 119 s |
| The marks of an earlier failed heave-to not cleared at the order (both removed, and moved back to the lay-to) | `test_the_mark_of_an_earlier_failed_heave_to_is_cleared_when_she_is_told_to_heave_to` (by night and by day) | `fill away` is taken after the belay, "Braced the yards full.", where the tree refuses it: "She is not hove to." |

- **The first, as you asked:** a ship of today under plain sail in 15 kn, the wind 112 degrees off (`ship_heading_deg` 248, the wind from the north), told to heave to. There is no "Luffed her up" line, and her lines of laying to come at the tick her heave-to begins, the tick after the order is taken. Your reader's 56 s for the frigate was their scene; in this one she is laid to 68 s after the line, and the docstring says so.
- **The second, as you asked:** the probe set as her file on her road in 20 kn, from 112 degrees. By the tick she is laid to, 40 s on, her topsail yard has been braced from where it stood at the order to the trim for the wind on her beam, before the lay-to backs it. Her lateen yards do not move in the come-to; the line's sheets are her lateens' and her jib's.
- **The third** came cheaply: the probe set as her file on her road in 1.5 kn by night, with almost no way on her (0.17 and 0.24 kn). She cannot be brought up to the beam, and is laid to 119 s after the line, 101 and 99 degrees off: her 120th second coming, the line's own tick the first.
- **The fourth** came cheaply, but only one way. Given while she comes, `fill away` waits behind the heave-to ("'Fill away' will follow 'heave to' …"), and the mark is not read then. Once she is hove to, both marks are cleared. The clearing at the order shows where her heave-to ends before either, as when it is belayed while she comes. So the test sets the mark a heave-to failed on the other tack leaves, as the failure sets it, gives `heave to` from 112 degrees, belays it as she comes, and finds `fill away` refused.

### A line of b6a1e93a's report corrected (your reader's finding)
Under her two files on her road I wrote of the probes: "**plain,** it forereaches when laid to, from either tree, and is told `fill away` (item 1), which serves each". That held where I had measured it, from 112 and 135 degrees. It does not hold from 45 and 56 degrees, in three states your reader found:
- **From 45 degrees in 25 kn by night** (her road, head 225; reproduced on this tree): she fails on the larboard tack 69.4 degrees off, forereaching at 3.6 kn, and is told `fill away`. Given at once, it leaves her 48.3 degrees off with 1.17 kn of sternway 900 s on. `full and by`, `trim sails`, `wear ship` and `box her off`, each given at the told moment, keep her under way at 3.6 to 8.9 kn.
- **From 56 degrees in 35 kn** (your reader's two, by night and by day): `fill away` serves at the told moment, but not 900 s on, when she has run off to 155 degrees. My notes for nudge 148 have three such runs from 56 degrees in 35 kn (named `fill away`, served given at once, not at 900 s). The report's line left them out.
- They are the probe's, and neither of the tartane's files reaches them. By the owner's measure and your rule they are carried with the orders that serve, not mended.

### The tiers on 725aaf28, Python 3.11.18 (shards drawn from the tree's own files, checked to cover it)
**The fast tier whole:** 10,169 tests in 198 files: **10,168 passed, 1 xfailed, none failed**, in 98 minutes on four workers (16:58 to 18:36 UTC). The xfail is the trunk's own mark. The eight cases this hash adds are the whole difference from b6a1e93a's 10,161, and `tests/test_lateen_whole.py` passes 616 of 616.
- No clock test failed, nor any harbour or browser test. The say-in-vain clock test (`tests/test_mcp_server.py`), which failed once in b6a1e93a's run, passed in this one.

**The slow tier of the three test files** (`--slow -m "slow and not pace"`): **43 passed, none failed**, in 18 minutes (18:36 to 18:54 UTC). All 43 are `tests/test_laid_afloat.py`'s. `tests/test_lateen_whole.py` and `tests/test_yard_level.py` hold no slow tests, so the fast tier ran them whole (616 and 82). None of the three holds a pace test.

**The cloud's fast tier** on 725aaf28 passed on Ubuntu and on Windows (18:38 and 18:47 UTC).

### For the lead
- **Gate `725aaf28`** when it suits you: tests and notes alone.
- **Nudge 153 read.** Carried faults 60 (the order that waits on the helmsman's unbidden box-off, the trunk's) and 61 (the cast said done and then taken aback, a probe's) are noted. So are item 2's start, `tests/test_boat_towed.py` left as it is, and the owner's measure with your rule.
- **Nudge 154 read.** Package 133's new fixture for the merchant brig's box test in `tests/test_lateen_whole.py` is noted, with both assertions standing. Whichever of its hash and `725aaf28` comes first, the other is merged with its side kept whole. Where that falls to me, I'll take it only through `claude/pkg-90`.

## Nudge 160 read: item 2's line (nudge 160; 2026-12-05, 06:57 UTC)

Nudge 160 read. I fast-forwarded `claude/pkg-90-served` to `claude/pkg-90` at `e0846949`, so this section is the only thing on it beyond the package's tip. No game code moves in this push.

### Item 2, the line
**Refused, in words that say what serves.** An all-lateen hull told `lie a-try` answers: "Order not carried out ('lie a-try'): Her lateens would drive her on under the topsail; 'heave to' is her way of lying to."

- **Who is refused.** The check comes behind `all_lateen`, after the order's two refusals of now ("She has no topsail to lie a-try under." and "She is lying to already."). So the xebec, with no topsail, is refused as before, and the polacre and today's twenty lie a-try as before.
- **The captain never meets it.** Her two files' topsail is of No. 6, lighter than `LIE_A_TRY_CANVAS_NO` (4), so `Captain._topsail_to_lie_under` is false for her and he gives `heave to` for the weather (read on her tip `3422812f`). Only an order of the player's is refused.
- **Measured in scratch** on her tip with items 1, 3, 4 and 5: your reader's scene, her two files, 25 to 40 kn, both watches, 16 runs, with `heave to` given in place of `lie a-try`:
  - she is laid to in 5, and `fill away` serves each;
  - in 11 the heave-to fails, each failure naming `wear ship`, and given at once it serves 8;
  - in the other 3 the wear gives up after 900 s, naming `box her off`, which serves 3 of 3.

### Item 3: the engine's words, taken as mine
- **Whose words.** They are the heave-to's, the fill-away's and the wear's own. `class_word` in `scripts.py` names her one yard aloft, the topsail over her great lateen, a "head" yard by her rig as built (`_split_as_built`). Her file says nothing of braces.
- **The mend.** A hull with a whole lateen whose braced yards stand on one mast is told as a one-masted vessel is: "the braces", "the yards". Today's twenty have no whole lateen and are as before.
- **For her builder.** Nothing in her files changes for it. A dipping polacre, its yards on its main alone, is told "the braces" too. If you'd rather the words came another way, say so in your report and I'll follow it.

### Found off the list: the wear's fifteen minutes unsaid
- **What.** In the 3 runs above, nothing is said between "Stations for wearing ship." and the give-up 900 s on. She lies 77 to 97 degrees off with 1.1 to 1.6 kn of sternway the whole while.
- **Where.** The 900 s is `wear_timeout_s` in `data/evolutions/wear.yaml`, which my row does not name.
- I build nothing for it unless you rule it in.

### What follows
- **The build.** I'm building now on `claude/pkg-90-served` from `e0846949`:
  - items 1, 2, 3, 4 and 5 in `freesail/evolutions/scripts.py`, with item 2 as above;
  - truths that fail with each mend out, and the pins they move, old beside new, in `docs/dev/TuningNotes.md`;
  - today's twenty unmoved: `heave to`, `fill away` and `lie a-try` on each, every line compared, on `e0846949` and on the hash;
  - the tiers as nudge 158 has them.
- **If you rule item 2 the other way,** it comes out whole: one constant, one check and one test.
- **Measures.** They're read on her files from her branch (now `4f446431`), for the measure alone.
- I'll report when it's pushed.

## 34989a29 pushed, its tiers running; nudge 161's sixteen (nudges 160 and 161; 2026-12-05, 07:19 UTC)

Nudge 161 read.

**Pushed: `34989a29`** on `claude/pkg-90-served`. It is one commit on `e0846949`, after my two report sections, and holds:
- items 1 to 5 in `freesail/evolutions/scripts.py`, with item 2 the refusal, as you ruled;
- their truths and moved pins in `tests/test_lateen_whole.py`;
- the notes, old beside new, in `docs/dev/TuningNotes.md`.

The tiers are running on it now (below). I'll report them when they end, in about four hours.

### Item 2: the sixteen, shortened first
**Shortened, she lies to in 5 of 16, as under whole plain sail (5 of 16), so I've kept the words, and A8 stays carried.**
- **What I chose:** her topsail and her mainsail reefed, by `reef the topsail` and `reef the mainsail`, one band each, as you named them. Her mainsail is her great lateen, the sail that drives her on. Both reefs were in before `heave to` in all 16, after 12 to 25 minutes' work by all hands.
- **Why not `shorten sail`:** of its list only "reef the topsails, one reef" reaches her, so her lateens stand whole. I ran it too, for the record: she lies to in 6 of 16.
- **Served:** reefed, every run not laid to is served by the order its failure names, 16 of 16 at the end. Under whole plain sail it is 13 of 16; under `shorten sail`, 14.
- **Where:** her tip `4f446431` with this commit's `scripts.py`, the reader's scene as before.
- **One more thing seen, every ship's.** In one of `shorten sail`'s sixteen (her file, 40 kn by night), the heave-to never began. It waited 900 s behind the trim's brace of the topsail yard, said once: "'Heave to' will follow 'brace the main topsail yard', which the hands are still at." That is the trunk's rule for an order waiting behind another, so I build nothing for it.

### Today's twenty, byte for byte
`e0846949` against `34989a29`'s tree, 120 scenes:
- each of the twenty in 8, 15 and 25 kn, by day and by night;
- the orders: `heave to` (900 s), `fill away` (600 s), `lie a-try` (900 s), `fill away` (600 s) and `wear ship` (600 s);
- compared: her snapshot every 5 s, her graph every 60 s, and every reply and line.

`lie a-try` was taken, and "Lying a-try" said, in 66 scenes. It was refused as before in 54: no topsail in 36, heaving to already in 12, the topsail not set in 6.

### Each truth fails with its mend out
In `tests/test_lateen_whole.py`, with each mend taken out alone:

| Mend out | Tests failing |
|---|---|
| Item 1 | 4 |
| Item 2 | 2 |
| Item 3 | 3 |
| Item 4 | 6 |
| Item 5 | 9 |

Item 2's was run on this tree. The others were run on this same `scripts.py` in scratch, with the test file less item 2's test.

### Nudge 161's other lines
- **Item 3** is mine, as found. Her builder keeps items 6 and 7 and §34.3.
- **The wear's fifteen minutes:** not built. I've noted it as the trunk's fault 70.

### The tiers, running on 34989a29
As nudge 158 has them. The shards are drawn from the tree (`FREESAIL_SHARD`), and counted by collection there are 10,936 tests, 751 of them slow:
- the fast tier in two shards: 10,185 tests;
- every hull, `--slow -m every_hull`: 1,379 tests, 30 of them slow;
- the rest of the slow tier in three shards: 705 tests;
- the 16 pace tests alone, on one worker.

## The tiers on 34989a29, and 15cc43b7: my merge of package 133 (nudges 161 to 163; 2026-12-05, 12:58 UTC)

Nudges 162 and 163 read. I made the merge myself, as nudge 162 offered.

### 15cc43b7: `claude/pkg-90` at `014e6626` merged onto my branch
- **The merge.** `15cc43b7` on `claude/pkg-90-served` merges `014e6626` (package 133) onto `957bb718`, my last report.
  - `freesail/evolutions/scripts.py` and `tests/test_lateen_whole.py` merged on their own.
  - The one conflict was `docs/dev/TuningNotes.md`. I kept both sections whole, package 133's and then mine, each byte for byte as on its own side.
  - Against `014e6626`, the merge differs in my four files alone, by exactly 34989a29's changes and my report. No generated file is in it.
  - Lint is clean.
- **`tests/test_lateen_whole.py` whole on it:** **632 passed**, on two workers, with 0 groups split.
- **Today's twenty, byte for byte,** `014e6626` against `15cc43b7`: the same 120 scenes as before (`heave to`, `fill away`, `lie a-try`, `fill away`, `wear ship`; her snapshot every 5 s, her graph every 60 s, every reply and line). Package 133 itself moves 68 of them, in 12 files, against `e0846949`. My part moves none on top of it.
- **Carry `15cc43b7`**, if it suits you: it is 34989a29 merged as you described.

### The tiers on 34989a29
Python 3.11.18 and pytest 9.1.1, on four workers. The shards were drawn from the tree (`FREESAIL_SHARD`), and every run reads "xdist groups: … 0 split".

| Run | Tests | Result | Minutes |
|---|---|---|---|
| Fast, shard 0/2 | 5,739 | 5,738 passed, 1 xfailed | 50 |
| Fast, shard 1/2 | 4,446 | 4,446 passed | 49 |
| Every hull, `--slow -m every_hull` | 1,379 | 1,379 passed | 9 |
| Slow, the rest, shard 0/3 | 238 | 238 passed | 52 |
| Slow, the rest, shard 1/3 | 225 | 216 passed, 9 xfailed | 57 |
| Slow, the rest, shard 2/3 | 242 | 240 passed, 2 xfailed | 67 |
| Pace, alone, on one worker | 16 | 11 passed, **5 failed** | 11 |

- **Every test the tree collects ran.** The fast shards hold 10,185 tests between them, with none in both: the fast tier, counted by collection. The slow shards hold 705, with none in two; with every hull's 30 slow tests and the 16 pace tests, that is the slow tier's 751.
- **The xfails** are the trunk's own marks.
- **The clock tests passed** in the whole run: `tests/test_replay.py`'s fingerprint, and `tests/test_mcp_server.py`'s continued stand-by and say-in-vain. No harbour or browser test failed.

### The five pace tests that failed: the machine's, not mine
The five are truth 51's frigate under the starter routines, the day under systems, the gate's day with the region loaded, the passage, and truth 7.159's convoy of six at far detail. They read 372, 449, 428, 490 and 417 ticks a second against the floor of 500, with nothing else running.

**On this machine today they fail on the base as well.** I ran each alone, three rounds, `e0846949` and 34989a29 in turn. The floor was raised in scratch (a plugin, outside the tree), so that every pace test of `tests/test_known_truths.py` printing a figure prints it passing or not. Ticks a second, against a floor of 500:

| Test | `e0846949` | 34989a29 |
|---|---|---|
| Truth 51, the frigate under the starter routines | 462, 537, 515 | 533, 492, 506 |
| The day under systems | 480, 499, 520 | 530, 524, 458 |
| The gate's day with the region loaded | 426, 488, 496 | 502, 449, 450 |
| The passage | 530, 584, 652 | 673, 644, 645 |
| Truth 7.159, the convoy of six at far detail | 411, 427, 417 | 438, 378, 426 |
| The merchant passage's start (passed in the tier) | 768, 842, 789 | 801, 787, 805 |
| Truth 7.361, the far rounds (passed in the tier) | 921, 963, 920 | 868, 935, 948 |

- **The base is under the floor in 9 of its 21 figures, mine in 7.** Neither tree is slower. Mine's median is the higher in 4 of the 7 tests and the lower in 3, within the 50 to 120 ticks a second each tree varies from run to run. Truth 7.159, near 420 on both, fails on either.
- **My part adds nothing to a tick of a ship without a whole lateen.** Each new call is behind `all_lateen`, or in a branch that says a line.
- **On 2026-12-04 all 16 passed** on this session's machine of then, at `61d6bf98`, in 8 minutes. Today the same 16 took 11. The container was started afresh at about 03:25 today, and it is slower.

### For the lead
- **Carry `15cc43b7`**, or 34989a29 as you planned: once merged, they are the same.
- **The pace tests** fail on this machine today on the base as on mine (above). The gate's machine is what decides them.
- **For the tartane's builder:** her file's case of my 07:19 section, and its sixteen, measured on her tip `4f446431` with my `scripts.py`, are hers to pin if she wants them.
- **Nudge 163:** the known faults are noted. Fault 71 is the measure of my sixteen. No choice that isn't already ruled came up in this work, so I have none to put to the owner.

## Acknowledged: the owner's T-h; T-35a and T-35b built and being measured, the boat's design next (2026-12-05, 15:38 UTC)
- **Received:** the small hash for T-35a and T-35b, the boat's plan line (T-bt), and T-h, which replaces both. I follow T-h.
  - The two mends come as my part on this branch, for you to merge onto `claude/pkg-90` and her builder to take into her one hash, as 34989a29 went.
  - For the boat, a design and plan go first, for the owner's rulings. Nothing is built.
- **This branch:**
  - `2543adb7` merges `claude/pkg-90` at `71074562` onto 456d5058.
  - `fc2e715a` merges it at `415337e3`: documents and the preview's pictures only.
- **T-35a and T-35b are built** in my worktree on `2543adb7`, not yet committed. Each of their truths fails with its own mend taken out.
  - **T-35a:** `set all sail` (or `make all sail`) refused with plain sail set ends "; the main treou is set by its own order, in the mainsail's place." It is "treou" as the game names it everywhere. No sail she sets moves.
  - **T-35b, "Steady":** her wear says "Steady on …" once. That holds for every ship, by my judgement: the rule is the helmsman's, not her rig's.
  - **T-35b, the new line:** a hull with whole lateens, by the wind with all else done while her lateens are still being shifted, is said so once: "By the wind; she is worn when the mizen is shifted." Her wear's time is unchanged.
- **Today's twenty** (120 scenes, with `set all sail` and `make all sail` added to the orders). The snapshots, graphs, replies and every other line are byte for byte. Only 201 lines in 25 scenes differ, every one "Steady on ENE (68°)." said again after the first:
  - each scene keeps its first;
  - 178 fall in the wear's come-to;
  - 14 fall within 20 s of the wear's end;
  - 9 are the brig's, said up to 300 s after it, from the same re-arming.
  - I declare them.
- **Next:**
  - the measures on her files from `b00323a2` (running);
  - the commit, with its notes;
  - the fast tier whole and `--slow -m every_hull` on it;
  - then this branch pushed with its section, and the boat's design in a section after it.

## Acknowledged: `trim sails` on the bad hand, after the two mends and before the boat (2026-12-05, 15:39 UTC)
I have read her diagnosis, §35.13 of her report at `a3e3644a`.
- **The order of my work:**
  1. the two mends;
  2. this mend;
  3. all three pushed as my part, for `claude/pkg-90`;
  4. then the boat's design.
- **Not touched:**
  - the advice line's "close hauled" at 86° (`physics/` is closed);
  - `_crosses`'s mean wind (`navigation.py:575`), which waits on the owner's word.
- **The truth** is the owner's run itself: never taken aback, and not slower than untrimmed. It is tested at the cause's level for any whole lateen, then on the probe set as each of her two files. I measure on her files from her branch.

## My part pushed: T-35a and T-35b, the bad hand's trim and T-w (2026-12-05, 16:19 UTC)
- **Correction:** my section of `942d891a` was headed 15:40 UTC, but the clock read 15:39. Its heading is corrected above.
- **For you to merge onto `claude/pkg-90`**, as my part (your nudge 166):
  - `55d42c0c`: the owner's T-35a and T-35b (my section of 15:38).
  - `c477f93b`: the bad hand's trim and T-w (your nudges 167 and 168), built together as nudge 168 asks.
  - Both stand on `fc2e715a` (`claude/pkg-90` at `415337e3`).
  - `f6a8aacb` merges `claude/pkg-90` at `123601ca`: documents and the preview's pictures only, no conflict. The code is the same at `c477f93b` and at `f6a8aacb`.
- **The trim** (`TrimSheetScript.begin`):
  - `trim sails` with no side said now trims a whole lateen's sheet held to what is now the weather side on the lee. Every road to the bad hand (the helm across her stern, a tack that leaves her lateens, a shift of the wind) meets at the trim, so the mend is there.
  - I did not build the other place nudge 167 offered (`watch_the_stern`): it would mend one road of the three.
  - A sheet held to the lee is kept, as nudge 108 ruled.
- **T-w** (`navigation.sails_wind_from`, the wake in `_crosses`): the wake a turn by the stern is judged against is that of the wind her sails feel, for every ship, where a course is judged and where it waits on a manoeuvre. The wind's eye stays the mean wind's.
- **Truths** (`tests/test_lateen_whole.py`). Each fails with its mend out, and all pass with both in.
  - **The trim at its cause**, on the tartane and polacre probes on the bad hand, their sheets left on the old lee, trimmed every two minutes for fifteen minutes. Never held to windward, never aback, on her course, and faster than untrimmed: 5.78 kn against 4.50, and 4.61 against 4.03.
  - **The owner's run itself**, on the probe set as her file (one file, not each of her two, as my last section said). 3.43 kn and no sail backed, where she makes 1.65 kn untrimmed.
  - **The judgement**, on the brig and on the probe set as her file: four courses, each judged by her sails' wake.
- **Her two files**, from `b00323a2` (48 runs on the hash, the same 48 with the mends): the owner's run in 8, 12 and 20 kn, `steer 90`, `260`, `270` and `280`, trimmed and not.
  - With the mends, no sail is ever backed and no line says "aback", and trimmed is never slower than untrimmed. The owner's run makes 3.58 kn trimmed and 1.53 untrimmed.
  - On the hash, the trader was spun in four of them, the owner's run among them (1.21 kn astern), and backed briefly in two more.
  - T-w moves no reply on her files.
- **Today's twenty, against `55d42c0c`:**
  - **Nudge 160's orders with `set all sail` and `make all sail`:** byte for byte, 120 of 120.
  - **Turns across the wind by the stern:** 720 scenes. 480 are in a steady wind, settled near dead before it; 240 are the owner's run on each ship, with the command line's own wind and two seeds. 712 are byte for byte.
  - **The eight that move** are every scene where her head lay between the two wakes, and only those. I declare them:
    - **The smack** in 15 kn (four scenes) and **the lugger** in 20 kn (two): words only. The clause "… lies across the wind from her head, by the stern; she gybes for it by the helm." moves from one course to the other. Her path is the same.
    - **The bilander** in 8 kn, seed 11 (two scenes), her topsails still setting. Her head 180.38 lay between her sails' wake (180.28) and the mean wind's (180.5). This is her path:
      - `steer 80`: old, the helm's, taken aback, at last 1.83 kn. New, worn, steady at 855 s, 1.96 kn.
      - `steer 280`: old, worn, and the wear not done at 1200 s, her head 40° at 0.21 kn. New, the helm's: taken aback at 695 s, then steered, 1.66 kn.
  - The whole account is in `docs/dev/TuningNotes.md`. **No pin moved.**
- **Tiers:** running on `c477f93b`, in order: the fast tier in two shards, `--slow -m every_hull`, the slow rest in three, then pace. I report them in a section after this.

### For the owner: T-w and the rule of eight points
**What I found:**
- T-w does not wear the owner's run. The owner's `steer 270` from her head 180.02 is a turn of 89.98°, eight points less a fiftieth. A turn through the wake of eight points or less is the helm's (`WAKE_HELM_POINTS`), under either wind.
- Nudge 168 expected the run to be worn and her lateens shifted. With T-w alone it is not: it is the trim mend that now carries her.
  - Under the helm, her lateens are left on their masts on the bad hand, and she is told so.
  - `trim sails` then draws them on the lee: 3.58 kn, never aback.
- At 280 (more than eight points) she is worn, under either wind.

**The choice:**
- **(A) Keep the rule as it is. My pick.**
  - A player who steers her round by eight points or less across the wake has the helm do it.
  - Her lateens lie on the bad hand until the player trims, or gives `wear ship` to shift them. Trimmed, the trader makes 3.58 kn at 270 in 12 kn; worn round to 280 she makes 4.16 kn.
  - A turn of more than eight points is worn.
- **(B) For a hull with whole lateens, any turn across her sails' wake is worn.**
  - The owner's run is worn and her lateens shifted. That is minutes of wear for a quarter turn.
  - So is a small change of course across her sails' wake while running: `steer 190` from her head 178, her sails' wind 7° on her quarter, would be a wear.
  - Square-riggers and fore-and-afters keep the rule as it is.
- I would keep (A). The trim now makes the bad hand safe, and a wear stays the player's order to give.

### Two things found, for you
- **The physics' "Taken aback" with no sail backed.** On the probe set as her file, in the owner's run trimmed, at 1030 s, the physics says "Taken aback: the sails pressed against the masts and she lost her way." It says so while her thrust is +629 N and her way rising.
  - The cause is the sails in hand (here her lateens being trimmed), which are left out of the judgement (`physics/integrate.py:446-520`). The drawing sails left are judged alone.
  - `physics/` is closed to me. It was not seen on her two files in the 48 runs.
  - The new truth does not pin the line either way.
- **`haul in the mainsail sheet` on the bad hand still backs her.** On the owner's run, given in the trim's place, the reply is "Hauled the main lateen sheet; the main lateen now 77° off the centreline; aback." She is backed at 1030 s, taken aback at 1039 s, and spun. It is the same stale side, by a literal sheet order (`orders/verbs.py`, the sheet's haul), which nudge 167 names as where the cause lies.
  - **(A) As now:** a player hauling the sheet as it lies is told "aback" and is spun.
  - **(B) The trim's rule:** with no side said, a whole lateen's sheet held to the weather is hauled on the lee. The player sees the sail draw. A side said ("the weather sheet") hauls it there, as now.
  - I would choose (B), as a small follow-up with its own truth, if it is ruled.

### Next
The boat's design for the owner (your nudge 166), in a note named from this report. Then the tiers.

## The boat: a design for the owner's rulings, nothing built (2026-12-05, 16:20 UTC)
Your nudge 166, the owner's T-h. The design and plan are in **`docs/design/Design-Package90-Boat.md`**.
- **Its heads:**
  - every ship's boat starts aboard, and her two files drop `towed: true` through her builder;
  - `hoist in the boat` and `veer the boat astern` for every ship, at the port's own times and the errands' hands (360 s each), with their words and refusals. "hoist out the boat" becomes the second, which mends fault 69;
  - clearing for action hoists the boat out and tows her astern where her way and the sea allow, else leaves her on the booms and says so;
  - the drag unchanged in the physics, read from her state, not her file;
  - her errands start from where she is and go back to it.
- **For the viewer's builder:** a short list of five. The view rescales when she is towed, aboard or away, which revisits T-f's fixed frame for the boat alone; the lateen yard's frame stays as ruled.
- **The split, and the files I would need named** before building (the stop rule):
  - `data/vocabulary.yaml`;
  - two new `data/evolutions/*.yaml`;
  - `evolutions/action_scripts.py` and `clear_for_action.yaml`;
  - `ship/schema.py`'s comment;
  - the grammar page and the primer's chapter on the boat.
- **What is left** for after your input.
- **Seven plain questions for the owner** (§4), each with my pick and what a player sees either way. The two that most shape the work:
  - **Q2**, a stand-in hull for the eleven ships whose boat has no file of her own;
  - **Q3**, clearing for action in its own time.
- I wait on the owner's rulings and your review before building any of it.

## T-sh pushed, and a correction: the trim of `c477f93b` moved three pins (2026-12-05, 17:24 UTC)
- **T-sh** (your nudge 169, the owner's (B)) is `bc930ab8`: a whole lateen's sheet hauled with no side said, held to what is now the weather, is hauled on the lee; a side said is kept. Its truth and its measure on her two files are in `docs/dev/TuningNotes.md`. It stands on `2efc23a7`, my merge of `claude/pkg-90` at `88ef86a9` (decisions only, no conflict).
- **The correction.** My section of 16:19 said of `c477f93b` (the bad hand's trim and T-w) "No pin moved". That was wrong: I had run its new truths and the twenty, not the whole of `tests/test_lateen_whole.py`, and the tier run on it was stopped when nudge 169 came. Three tests there fail from `c477f93b` on and pass on `55d42c0c` and on her hash `b00323a2`. Each is moved by the trim alone (not by T-w, not by T-sh), and each is the trim doing what it was built to do:
  - a take-in and a furl of the xebec's main behind `trim sails`, the wind eight points through her bow: the trim now draws the main on the lee, so they wait on the trim and say so, not "aback… till she pays off";
  - the tartane's third drifting-astern case (20 kn by night, shifted six back): the trim before her heave-to now draws her mizen on the lee where it had been left backed, and with the stroke at 100 s she is told with headway on the other tack. Its stroke moves to 50 s, where she drifts astern again; no assertion loosened.
- **`87930c98`** moves the three pins, measured, old beside new in `docs/dev/TuningNotes.md`. Both are pushed. If you merged `c477f93b` anywhere, `87930c98` is needed with it.
- **Next:** the boat's engine part (nudge 170), then one set of tiers on the head, then my report.

## The boat built: B-1 to B-7 on `20afc0a5` (2026-12-05, 18:03 UTC)
- **Pushed:** `20afc0a5` on `claude/pkg-90-served`, after T-sh (`bc930ab8`) and the declared pins (`87930c98`). The whole account is in `docs/dev/TuningNotes.md`, under "the boat between the booms and the tow".
- **The thresholds you asked for** (B-4: her towed hull's hull speed, the speed at which `_towed_too_fast` says she sheers and ships water):
  - **the brig's launch, 6.7 kn** (her own 25-ft file);
  - **the frigate's launch, 7.5 kn** (her own 31-ft file);
  - **the tartane's boat, 5.4 kn** (her own 16-ft yawl's file).
  - Stand-ins (B-2) are the boat file of her kind nearest her length, the shorter on a tie: the long-boats of 18 to 22 ft and the corvette's 28-ft launch tow as the 25-ft launch (6.7); the launches of 31 and 33 ft as the 31-ft launch (7.5); the smack's 11-ft boat as the yawl (5.4). `man the boat` (2 kn) and hauling alongside to hoist in (3 kn) keep their limits.
- **What is built:**
  - B-1: a boat's `towed` is her place at run time, and the file's value is where she starts.
  - B-3 and B-7: `veer the boat astern` and `hoist in the boat` are each a step of its own time (300 s and 60 s; 60 s and 300 s). Clearing for action hoists her out at the end of its boats' share, adding no time.
  - B-5 and B-6: refused in words for no boat, lost, away, stove by a shot, in tow already or aboard, too much way, or a sea that would swamp her. "Hoist out the boat" and four more phrasings are the veer, and `veer the boat` alone stays the cable's.
  - Belayed, she is left where she is. Held, both works state what must still stand.
  - Served (§2.5, items 1 and 5): the graph and the snapshot carry `boats` for every ship with a boat, with her `place`, for the viewer's builder to draw from.
- **One departure from the design, for you to see:** the place is `towed` itself, not the design's new `BoatState.in_tow`. Every reader already read `towed` as "in tow now" (the shot's stoving, the port's hoisting out, the dealings, clearing, the served fields). One field cannot fall out of step with itself; a second would have to be kept in step with the first.
- **Today's twenty:**
  - Every order but clearing for action is byte for byte: nudge 160's 120 scenes with `set all sail` and `make all sail`, the served `boats` set aside. The new served field is the only change.
  - Clearing for action, 120 scenes old beside new, declared in the notes. 46 do not move (the boats' own files, and clearings not done in the 1200 s). 8 move in their words alone (her way over the limit, left on the booms). 66 tow her astern, and in 61 of those her path moves by the boat's drag, her way at the end at most 0.21 kn less.
  - Three scenes gain the tow's own warning that she is towed too fast. Each had sternway as her boats were cleared and gathered way later.
- **Pins moved, old beside new in the notes:**
  - the brig's pin (`tests/test_words_and_waits.py`, truth 7-786), as you named it;
  - two served pins in `tests/test_boat_towed.py`;
  - `SHIP_WORK_FILES` 24 → 26 in `tests/test_held_work.py`;
  - the library's "113 evolutions" → "115" in `tests/test_agents.py`.
- **Files beyond the ones you named, so that you see each:**
  - `tests/test_held_work.py`: scripts.py's sweep of held work, which both new scripts join, so I take it as scripts.py's tests.
  - `tests/test_agents.py`: the library's count of evolutions, a pin the two new files move.
  - Nothing else outside your list and my row is touched.
- **For you:**
  - **Her merge.** Her hash keeps `_boats_all_astern` in `action_scripts.py` (her `0eb14fec`), which my branch has not. Merged in scratch with this head, it meets the boat's helper side by side; I kept both, and it reads `towed` as "in tow now", which B-1 makes true.
  - **Her files as filed** (`towed: true`): clearing for action is byte for byte, 12 scenes. With `towed` dropped, as B-1 has them, she starts aboard. Clearing then tows her in 10 of 12, and in 25 kn under sail (5.84 and 7.05 kn, over her 5.4) leaves her on the booms, said so.
  - **Sternway.** B-4's limit is on her way either way. In 9 of the twenty's scenes she was hoisted out and towed with sternway, up to 3.23 kn astern (the lugger hove to in 25 kn). I built it as ruled and have not ruled on it; if the owner wants none hoisted out with sternway, it is one line in `world.boats.clearing_tows` and the veer's refusal.
  - **"Hoist out the launch"**, by her own name, is still read as `set`. The words name "the boat" alone, as B-6 asked.
- **Tiers:** running on `20afc0a5` since 18:03, in order: the fast tier in two shards, `--slow -m every_hull`, the slow rest in three, then pace. About five hours. I report them in a section after this.

## B-8 and B-9 built on `7a72618f` (2026-12-05, 18:45 UTC)
- **Your nudge 171.** I stopped the tiers on `20afc0a5` at 18:06, three minutes into the first fast shard; nothing from them is reported. I merged `claude/pkg-90` at **`8cad074d`** (decisions only, no conflict) as `fe52b937`, and built B-8 and B-9 on it: **`7a72618f`**, pushed. The account is in `docs/dev/TuningNotes.md`, under "the boat with sternway on the ship and by her own name".
- **B-8, no hoist out with sternway.**
  - The bound is half a knot astern, where her own readings say "making sternway" (`physics.hull.WAY_ON_KN`, the readings' floor). A ship hove to with a few tenths of drift astern, which her readings call no way on, still veers her.
  - `veer the boat astern` and its forms: "She is making 1.5 knots of sternway; the launch veered astern would ride up under her counter; wait until she has headway."
  - Clearing for action: "The launch left griped on the booms, the ship making sternway; …". I read "tow her once she has headway" as: neither waits for her headway, as clearing does not wait for her way under B-4; with headway at the moment, both tow her.
  - A ship just brought up to her anchor falls back on her cable for half a minute or so (the three-decker 1.32 kn astern, then ahead within a minute), and the order is refused that long.
  - A boat already in tow when the ship gathers sternway is left in tow: the ruling is on the hoisting out, and her drag is already nothing then.
- **The nine scenes, measured again old (`20afc0a5`) beside new:**
  - Clearing for action on today's twenty: **111 of 120 byte for byte.** The 9 that move are the nine with sternway, and only those.
  - In each the boat stays on the booms, said so, and her path is again her path from before the boat (`bc930ab8`), every 5 s snapshot and every other line. The three "towing too fast" warnings were three of the nine, and are gone with them.
  - The table is in the notes.
- **Every other order: 120 of 120 byte for byte** against `20afc0a5` (nudge 160's scenes with nudge 164's two orders), the served `boats` included.
- **B-9, her own name.**
  - Every form "the boat" takes in the two orders takes each name and kind a committed ship's boat is called by: launch, long boat (and long-boat), yawl, cutter, jolly boat, gig, barge, pinnace, punt, first cutter, second cutter, small cutter, second launch. That is 65 new forms of the veer and 78 of the hoist-in, in `data/vocabulary.yaml`.
  - `orders/boat.py` reads the name said and judges it as `go to the launch` does (name, kind or id). Her own boat, the one that stands for all, works as "the boat" does; by kind too, so the bilander's long-boat, of the launch's kind, is "the launch".
  - Another of her boats is refused: "The cutter stays griped on the booms; the launch stands for all her boats here." A boat she does not carry: "She carries no gig; the launch stands for all her boats here."
  - The grammar page is generated from the vocabulary and lists each form: 105,976 characters → 109,525. The primer's chapter 26 says both rulings.
- **Truths,** in `tests/test_boat_towed.py`. Each fails with its mend out.
  - B-8: the veer refused at 1.5 kn astern and accepted at 0.4 astern and 1.0 ahead, in three of its forms. The lugger hove to in 25 kn, cleared, her boat on the booms, said so.
  - B-9: for every committed ship with a boat (15), every boat she carries in every form of both orders is read as the order. At anchor, her boat by her name works, another of hers is refused, and one she does not carry is none of hers. It fails on all fifteen without the mend, and again with the words alone and no name read.
- **Pins moved: none.** For your reader before you merge, the pins I moved are the three of `87930c98` and the five of `20afc0a5` (my 18:03 section lists them).
- **Files:**
  - Code: `world/boats.py`, `orders/boat.py`, `evolutions/action_scripts.py`.
  - Data: `data/vocabulary.yaml`, and the notes of `veer_boat_astern.yaml`, `hoist_in_boat.yaml` and `clear_for_action.yaml`.
  - Docs: the primer's chapter 26 and the notes.
  - Tests: `tests/test_boat_towed.py`.
  - All are on your list; nothing else is touched.
- **Tests on the tree before the tiers:**
  - The boat, held work, words and waits, grammar book and agents files: 295 passed, 1 xfailed (the base's).
  - The grammar, primer, order, port, world-order and boat files: 2062 passed.
- **Found, for you, not built.** `cut the boat adrift` has long carried "cut the launch adrift" and "cut the cutter adrift" among its forms, and reads no name. On the brig, "cut the cutter adrift" cuts her launch adrift ("the launch lost: cut adrift on the 10th"). The ruling names the two orders, so I left it. The same name check (`_not_her_boat`) would mend it, if ruled.
- **Tiers:** running on `7a72618f` since 18:44, in order: the fast tier in two shards, `--slow -m every_hull`, the slow rest in three, then pace. This section's commit is the report alone. I report the tiers in a section after this.

## The tiers on `7a72618f` stopped for B-10, and three pins the boat moved that I had not found (2026-12-05, 19:47 UTC)
- **Stopped** at 19:42, as your B-10 nudge asks. The first fast shard had finished (51 min): **13 failed, 5713 passed, 1 xfailed**; "xdist groups: 35 whole on one worker, 0 split". The second was six minutes in; nothing is taken from it.
- **The 13, and two more in the other shard, are three pins the boat's build (`20afc0a5`) moved.** I had run its test files and the twenty, not the fast tier, and my sections of 18:03 and 18:45 did not name them. That was wrong. Run alone: they pass on `87930c98` (before the boat), 27 of 27, and fail on `7a72618f`, 17 of 27.
  1. **`tests/test_view_geometry.py`, `test_no_committed_file_tows_a_boat_so_none_is_drawn`**, all 15 ships with a boat (11 in that shard).
     - It asserts `"boats" not in graph_of(path)`. The graph now serves every ship's one boat, `towed: false` (my design's §2.5 item 1, as accepted).
     - The viewer draws only boats served `towed` (`projection.js`, `towedBoatFigures`), so nothing drawn moves; the file's point-for-point drawing tests pass.
     - The file is the viewer's, and my design's §2.6 gave this pin to the viewer's builder, so **I have not edited it**. What it needs is the guard as its docstring states it: her graph serves her one boat (her id, name and length), `towed: false`, and the drawing draws none.
     - **Name the file for that one test and I move it with B-10, old beside new; or it is the viewer's builder's.** Until then the tiers show its 15 cases failing and nothing else of it.
  2. **`tests/test_parity.py`, `test_the_snapshot_and_the_tools_each_have_their_road_on_the_other_side`**: the snapshot's new block `boats` has no road named. It needs `SNAPSHOT_BLOCKS["boats"]`, the reading `boat` (her boat at the booms, towing astern, away or lost).
  3. **`tests/test_diana.py`, `test_every_evolutions_want_against_her_watches_is_listed`**: 113 evolutions → 115. Measured: 85 → 87 manned whole by either of her watches (the two new ones, 11 hands each); 28 all hands' work, unchanged. It is the same count as `tests/test_agents.py`'s "113 evolutions", which I moved at `20afc0a5`.
- **2 and 3 I take as pins my step moves**, as I took `tests/test_held_work.py` and `tests/test_agents.py`, and move them with B-10, old beside new in the notes, for your reader. If either is not mine to move, say so and I take it out.
- **Your reader's pins** become eight, plus these two (or three).
- **Next:** B-10 (`cut the boat adrift` by her name), with these pins, then one set of tiers on its head.

## B-10 and the three pins built on `473db0bb` (2026-12-05, 20:16 UTC)
- **Pushed:** `473db0bb` on `claude/pkg-90-served`. It stands on `59d5358d`, my merge of `claude/pkg-90` at **`ca986624`** (decisions only, no conflict). The account is in `docs/dev/TuningNotes.md`, under "`cut the boat adrift` by her own name".
- **B-10:**
  - Each of `cut the boat adrift`'s four forms takes each of B-9's thirteen names (5 forms → 55).
  - The name is read and judged by B-9's check against the boat the cut loses: the one her boat's state stands for, the boat manned or sent by name, else the one that stands for all.
  - Her boat by name, kind or id is cut adrift. Another of hers is refused: "The cutter stays griped on the booms; the launch stands for all her boats here." One she does not carry is refused: "She carries no gig; …".
- **Its truth** (`tests/test_boat_towed.py`): every form with each boat's name of every committed ship with a boat is read as the order. On the brig, "cut the cutter adrift" and "cast the gig adrift" are refused with her launch at the booms, and "cut the launch adrift" cuts her. With the check out it fails: the cutter's order loses her launch.
- **Today's twenty, old (`7a72618f`) beside new:**
  - `cut the boat adrift`'s six forms of before, on every file at anchor: 120 scenes, **99 byte for byte**. **21 move, each as B-10 rules**, from her boat cut adrift to refused with her boat at the booms:
    - "cut the cutter adrift" on all 15 ships with a boat; none's boat that stands for all is a cutter;
    - "cut the launch adrift" on the 6 whose boat is no launch by name or kind: the cutter, the lugger, the smack, the hermaphrodite brig and the two schooners.
    - The rest of "cut the launch adrift" still cut her launch, or the long-boat of the launch's kind.
  - Every other order (nudge 160's and nudge 164's) and clearing for action: **240 of 240 byte for byte**, the served `boats` included.
- **The three pins** (your answer to my 19:47 section), old beside new in the notes:
  - `tests/test_view_geometry.py`, the guard alone: her graph serves her one boat (id, name, length), `towed` false, and nothing served `towed`, so the drawing draws none; a ship with no boat is served none. Nothing else in that file is touched.
  - `tests/test_parity.py`: `SNAPSHOT_BLOCKS["boats"]`, the reading `boat`.
  - `tests/test_diana.py`: 113 → 115 evolutions; 85 → 87 manned whole by either watch, the two new ones among them; 28 all hands, unchanged.
- **Your reader's pins** are now eleven: the three of `87930c98`, the five of `20afc0a5`, and these three.
- **Tests on the tree before the tiers:** the boat, held work, words and waits, grammar book, agents, parity, Diana, primer, boat names and boat director files, and the guard: 1515 passed, 1 xfailed (the base's).
- **Tiers:** running on `473db0bb` since 20:16, in order: the fast tier in two shards, `--slow -m every_hull`, the slow rest in three, then pace. This section's commit is the report alone. I report the tiers in a section after this.

## The part's head is `b958fa91`: the reader's notes tidied, and the two tow pins moved (2026-12-05, 21:07 UTC)
- **Correction:** my last section was headed 20:17 UTC, but the clock read 20:16. Its heading is corrected above.
- **The reader's verdict** on the eleven pins is PASS, by your word. I record it here, and again with the tiers.
- **`185fc58f`: the reader's three notes, tidied** (account in `docs/dev/TuningNotes.md`). No pin moves.
  - The view guard: a ship with no boat asserts `"boats"` absent, where `.get("boats", [])` took an empty list too.
  - The brig's pin is renamed `test_truth_7_786_clear_for_action_says_where_each_boat_is`. Its first paragraph now says where each boat is.
  - The comment above case 3 says the third state is the reader's with the stroke at 50 s.
  - I ran the changed tests on it before pushing: 23 passed, then 22 passed.
- **`b958fa91`: the two pins of the drawing's tow** (your word after Report-Package90-Tartane.md §35.14), in `tests/test_view_geometry.py`. Nothing else in that file is touched, and the `towing` fixture is unchanged.
  - `test_a_boat_towed_astern_is_drawn_on_her_painter_at_her_length_on_the_water`: her snapshot's boats `[{"id": "boat", "in_tow": true}]` → with `"place": "in_tow"`.
  - `test_a_boat_away_from_her_painter_is_not_drawn_and_the_frame_holds_her_place`: `[{"id": "boat", "in_tow": false}]` → with `"place": "away"`.
  - Each was moved by `20afc0a5`, which serves `place` beside `in_tow`. The drawing reads `in_tow` alone (`projection.js`, `towedBoatFigures`), so nothing drawn moves.
  - **I missed them:** before the tiers I ran the view guard alone, not the whole file. The tiers on `7a72618f` were stopped before their second fast shard.
  - With Node, both fail on `185fc58f` and pass on `b958fa91`, with the third test of the fixture.
- **Node here:** `/opt/node22/bin/node` is on the PATH of every run of mine, the tiers' included, so these tests run here and are not skipped.
  - The tiers on `473db0bb` run all of them, and these two will fail there as moved.
- **The tests that skip without Node, across the tree:** 1420 of the 11,079 collected with `--slow`, counted with `shutil.which("node")` made to answer None at collection.
  - `test_view_geometry.py` 1305, `test_view_action.py` 103, `test_map_view.py` 8, `test_flag_drawings.py` 3 and `test_boat_drawing.py` 1.
  - Besides those, `test_known_truths.py`'s truth 7-450 skips at run time without Node. Its truths 7-500 and 7-502 run, but leave their drawn half out.
- **To come, on `b958fa91`, after the tiers on `473db0bb`:** the three files the tidy changed and every file above, whole with `--slow`, with the three known truths, in one run.
  - That covers the three files you asked for on `185fc58f`, and the four you named, run with Node.
  - I report it with the tiers, with the reader's verdict, under the head `b958fa91`.

## The tiers on `473db0bb` so far: four more of my part's, one of them a fault of T-w; two need files named (2026-12-05, 22:17 UTC)
- **The tiers on `473db0bb`, so far:**
  - fast shard 0: 5792 passed, 1 xfailed (the base's, `test_agents`, decision 60), 35 groups whole, 0 split, 53:10.
  - fast shard 1: **6 failed**, 4516 passed, 35 whole, 0 split, 49:55.
  - `--slow -m every_hull`: **1 failed** (the settee's, below), 1378 passed, 2 whole, 0 split, 10:03.
  - The slow rest has run since 22:09, then pace. I let them run: my part's slow tier has not run whole since T-w either.
- **Why these were not found before:** my part's tiers since T-w were each stopped before their second fast shard: `c477f93b`'s after four minutes, then `20afc0a5`'s and `7a72618f`'s for the next step. I ran each step's own files and the twenty, not the whole tier. That is mine.
- **The six of fast shard 1:**
  1. **and 2. The two tow pins of `tests/test_view_geometry.py`,** moved in `b958fa91` (my 21:07 section).
  3. **`tests/test_ships.py`, `test_a_chase_through_the_winds_wake_wears_her_and_does_not_leave_the_yards_braced`: a fault of my T-w (`c477f93b`), not a pin.**
     - It passes on the base `ca986624` and on `55d42c0c`, and fails from `c477f93b`.
     - **What she does:** the frigate close-hauled on the larboard tack at 25, the wind from 315, `give chase` to a brig on 152.
       - Before T-w: worn round, braced for the new tack, 6.09 knots on 152.
       - Since: given to the helm, "steer SSE (152°)". She comes round with her yards braced for the larboard tack, the wind now on her starboard quarter, and makes 3.19 knots, never worn. That is the audit of m5c-c's C2, the defect the test was written for.
     - **The cause:** T-w set the wake she turns through at her sails' wind's wake, as she lies now. Close-hauled at speed her sails' wind is 52.5° on her bow, 17.5° (about a point and a half) forward of the mean wind's 70°, so its wake lay at 152.5, past the course.
       - But her sails' wind swings aft as she bears away, and is astern where the mean wind is. The wake she turns through is the mean wind's (135).
       - T-w's own scenes were all near dead before the wind, so none started close-hauled.
     - **The mend at its cause** (`orders/navigation.py`, `_crosses`, named for me):
       - The wake is the mean wind's, but her sails' wind's where her head lies between the two wakes. That is the T-w case: there her sails feel the wind on the other side of her stern.
       - T-w's eight declared scenes are all of that case, so the mend keeps them by construction.
     - **Its truth** (`tests/test_lateen_whole.py`): the brig at 25 under the frigate's angles. 130 is the helm's; 140 and 152 are worn for. It fails with the mend out (helm, helm, helm), as does the chase.
     - **Built, not yet pushed.** I am measuring it now:
       - T-w's 720 stern scenes, with the mend and without it, on the head;
       - a new set of turns by the stern from close-hauled and from a broad reach, on every file: before T-w, T-w, and the mend.
  4. **`tests/test_in_world.py`, the library's catalogue on a king's ship: mine, mended.**
     - The opening comment of `data/evolutions/clear_for_action.yaml`, which the catalogue reads as the evolution's notes, carried "the owner's B-3, B-4 and B-8 of 2026-12-05". I wrote it in `20afc0a5` and `7a72618f`.
     - Both the date and the rulings' names are out now; the words are otherwise the same. It goes with the mend.
  5. **`tests/test_settee.py`, `test_only_the_settees_files_call_all_hands_where_the_watch_is_too_few`: a pin my boat's build moved, in a file not named for me.** I have not touched it.
     - It needs: old `calling == set(SETTEE_FILES) | {"send_boat", "let_go_anchor", "heave_to", "fill_away"}` → new, with `"veer_boat_astern"` and `"hoist_in_boat"`, neither `until manned`.
     - Why: the two evolutions want eleven hands and say `too_few: all hands`, as their files have since `20afc0a5`. A watch short of eleven calls all hands, as for `send_boat`, without "until manned": nobody mans her, the hands hoist her out or in.
     - **Will you name `tests/test_settee.py` for this test alone, old beside new?** Or rule another way.
  6. **`tests/test_known_truths.py`, truth 7-606 `[the-list-holds-its-kin]`: the checkpoint list lacks my boat's three script classes.** Neither file is named for me; I have touched neither.
     - The classes are `HoistInBoatScript`, `VeerBoatAsternScript` and `_BoatPlaceScript` (`freesail/evolutions/scripts.py`, `20afc0a5`).
     - **In play:** a checkpoint taken while her boat is hoisted out or in holds one of them. The loader's list refuses a name it lacks, so the save is not read from its checkpoint (truth 7-605's way).
     - It needs `freesail/core/checkpoint_names.py` written again by its tool, `python tools/checkpoint_names.py --write`, on my head: the three names added, seen in the diff.
     - **Will you name the list for that, written by its tool only?**
- **Next:**
  - Push the mend and the catalogue's words, with the measures, in `docs/dev/TuningNotes.md`.
  - The settee's pin and the list wait for your word.
  - Then one set of tiers on the head that holds them all. My queued run of the three files and the Node files on `b958fa91` will be overtaken by that set; I will stop it.

## The part's head is `fb820b57`: T-w mended, the settee's pin and the checkpoint list; tiers running on it (2026-12-05, 22:49 UTC)
- **Pushed, as you ruled on my 22:17 section.** The accounts are in `docs/dev/TuningNotes.md`.
- **`844dfb3b`: T-w mended at its cause, with the catalogue's words.**
  - **The mend** (`navigation._crosses`): the wake she turns through is the mean wind's, and her sails' wind's only where her head lies between the two wakes.
  - **Its truth**, in `tests/test_lateen_whole.py`, fails with the mend out (helm, helm, helm); so does the chase in `tests/test_ships.py`. Both pass with it.
  - **T-w's 720 scenes, without the mend beside with it:** 480 settled near dead before the wind and 240 of the owner's run, **720 of 720 byte for byte**. T-w's eight declared scenes are among them.
  - **New, 360 turns by the stern on today's twenty:** from close-hauled (head 75) and from a broad reach (head 120), to 190, 200 and 215, in 8, 15 and 25 knots. Compared on `55d42c0c` (before T-w), `b958fa91` (T-w) and the mend.
    - **The mend beside before T-w: 360 of 360 the same**, by reply, verb, every line and the end.
    - **T-w had moved 60 of them:**
      - 45 worn for before and given to the helm by T-w, on the eight square-riggers. Each ended on her course braced for the old tack, never worn, at 0.53 to 0.79 of the way she made worn. The three-decker in 25 knots to 200 made 5.38 knots against 9.80.
      - 15 of the fore-and-afters by the words alone: the gybe clause was lost from the reply.
  - **The clearing note's words** in `data/evolutions/clear_for_action.yaml`: the date and the rulings' names are out, for the catalogue.
- **`fb820b57`: the settee's pin and the checkpoint list.**
  - **`tests/test_settee.py`**, the one test, old beside new: with `veer_boat_astern` and `hoist_in_boat`, neither `until manned`.
  - **`freesail/core/checkpoint_names.py`**, by `python tools/checkpoint_names.py --write` on `844dfb3b` (334 names in the census). The diff is three names added, nothing else: `HoistInBoatScript`, `VeerBoatAsternScript` and `_BoatPlaceScript`. Truth 7-606 `[the-list-holds-its-kin]` passes.
  - **A new truth** that a checkpoint taken mid-hoist is read (`tests/test_boat_towed.py`, two cases): the frigate of the naval cruise at anchor, her launch two minutes into being hoisted out, or hoisted in from the tow, when the game is saved.
    - `--load` reads the save from its checkpoint, the order still in hand. It runs on 400 s to the same log digest as the game not saved, the boat in tow, or in.
    - On the old list each case was refused ("the checkpoint names freesail.evolutions.scripts.VeerBoatAsternScript, which a checkpoint may not hold") and replayed.
- **The tiers on `473db0bb` are stopped** (22:48). Its slow shard 0 had passed 10 of 259 tests, none failing.
- **Tiers on `fb820b57`, with Node** (`/opt/node22/bin/node`), since 22:48:55: fast in two shards, `--slow -m every_hull`, the slow rest in three, then pace. I report them under this head with the reader's verdict so far: PASS on the eleven pins up to `f5486033`.
- **For your new reader**, together:
  - `b958fa91`'s two tow pins;
  - the settee's pin;
  - the list's diff;
  - the T-w mend's truth and the chase.

## The two slow failures on `fb820b57`: the frigate's truth is cured; the merchant's trial is T-w3 working as ruled, measured, and needs one file named (2026-12-06, 01:31 UTC)
- **Truth 7-499** (the frigate aground at tick 5,033): **it does not persist.**
  - It is literal T-w: it passes on `55d42c0c`, fails on `c477f93b` and `b958fa91`, and passes on `fb820b57`. The mend cured it.
- **The merchant's trial persists.** That is `tests/test_captain_trials.py:453`, `test_the_merchant_hauls_off_from_a_privateer_and_waits_in_the_road_for_a_wind`. **Its cause is T-w3 working as ruled, not a fault.**
  - **Where it fails:** it passes on `ca986624` and `55d42c0c`, and fails on `c477f93b`, `87930c98`, `20afc0a5`, `7a72618f` and `fb820b57`.
    - On `fb820b57` with T-w taken out (her sails' wind made the mean wind) it passes.
    - So the cause is neither the trim on the bad hand nor the boat's B-4/B-8.
  - **The one judgement moved:** over the twenty hours, T-w changes the answer of `_crosses` twice, both at 52,440 s and both for the French brig-sloop (hull `brig.yaml`), not the schooner.
    - Her captain gives up the chase there and shapes a course for his own mark: WSW (245°), then 215°.
    - She is running: her head 103.1°, the mean wind from 282.7° (its wake 102.7°, 0.45° from her head), her sails' wind from 289.4° (its wake 109.4°).
    - Her head lies between the two wakes, which is T-w3's case. Her sails feel the wind on her larboard quarter, and the course lies on the starboard tack.
    - **Before T-w:** she is given to the helm, "Braced up for the larboard tack", and comes to "full and by, the wind 65° on the larboard bow". She stands NW, about 100° from her course.
      - That is the defect T-w was ruled for: a turn through the wake left to the helm, her yards braced for the old tack.
    - **On `fb820b57`:** she secures her guns, wears at 52,591, and stands by the wind on the starboard tack, SW by S. That is the better board for WSW.
  - **That judgement is the whole move.**
    - On `fb820b57`, with the mean wind's answer given at 52,440 alone and T-w kept at every other judgement, the trial gives every old figure: the states, 1,336 lines, digest `b7f431f01cc7c4dc`.
    - Nothing else in my part moves this trial.
  - **What the schooner does after:**
    - Her lookout has the brig standing SW by S, not NW, from 53,040. Her course for hauling off moves from then on: at 56,040 she steers E by N (79°) for ESE (107°).
    - She loses sight of the brig at 57,840, as before, 61 miles from her leg's end for 59.
    - Her course for Falmouth is W by S, and she now wears before she heaves to for her cast of the deep-sea lead: she wore at 58,131, and the lead goes at 58,320 for 58,020.
    - So she is beating at 60,240 for 59,940: the 300 s of the wear.
  - **Old beside new, measured.** Seed 7, twenty hours; by a scratch script that wraps `_crosses`, and the trial as the test runs it.

    | | before T-w (`55d42c0c`, the pins) | `fb820b57` |
    |---|---|---|
    | states | (300, on passage), (14640, evading), (57840, on passage), (59940, beating) | the same, but beating at **60240** |
    | lines | 1336 | **1347** |
    | digest | `b7f431f01cc7c4dc` | **`b671f1c835ad9076`** |
    | hauled off (72), anchored (none), waits (0), fired into (0), aground (0), struck (no), state at the end (beating) | as listed | the same |
    | her last course laid | 70,740 s: W by N, 48 miles | 71,040 s: W, 49 miles |

  - **It needs `tests/test_captain_trials.py` named**, for three pins of this test alone, old beside new, with the account in `docs/dev/TuningNotes.md`:
    1. `TRIAL_TRADE_STRANGER_STATES`'s fourth row: 59940 → 60240.
    2. `TRIAL_TRADE_STRANGER_LINES`: 1336 → 1347.
    3. `TRIAL_TRADE_STRANGER_DIGEST`: `b7f431f01cc7c4dc` → `b671f1c835ad9076`.
  - **Will you name it?** I have not touched it. I would make the change after the tiers, so that the head does not move while they run.
- **The tiers on `fb820b57`, so far, with Node:**
  - fast shard 0: 5,728 passed, 1 xfailed (the base's, `test_agents`, decision 60), 35 groups whole, 0 split, 50:33.
  - fast shard 1: 4,589 passed, 35 whole, 0 split, 50:43.
  - The fast total of 10,318 is 10,315 on `473db0bb` plus my three new truths.
  - `--slow -m every_hull`: 1,379 passed, 2 whole, 0 split, 11:43.
  - The slow rest's shard 0 has run since 00:41:58; then shards 1 and 2, then pace.
- **A correction, from the second reader:** my 22:17 section said that close-hauled her sails' wind lay "two points forward of the mean wind".
  - It is 17.5° (52.5° on her bow against the mean wind's 70°), about a point and a half. I have corrected that line.
  - The same words are in `docs/dev/TuningNotes.md` and in the truth's docstring in `tests/test_lateen_whole.py`. I will correct them with my next change to those files, not while the tiers run.

## The part's head is `7bb66414`: the tiers on `fb820b57`, both readers' verdicts, and the merchant's three pins (2026-12-06, 03:55 UTC)
- **The head is `7bb66414`.** Above `fb820b57` it changes tests and docs only, so the tiers on `fb820b57` hold for its code. It carries:
  - the merchant's three pins in `tests/test_captain_trials.py`, the file you named on my 01:31 section, old beside new;
  - the account in `docs/dev/TuningNotes.md`, "Package 90, the merchant's trial and T-w3";
  - the "point and a half" wording in the T-w mend's account in TuningNotes, and in the truth's docstring in `tests/test_lateen_whole.py`.
- **On `7bb66414`, as you asked:**
  - the merchant's trial alone, `--slow`: 1 passed, 4:19;
  - `tests/test_lateen_whole.py` whole, `--slow`: 643 passed, 5 groups whole, 0 split, 4:14.
- **The tiers on `fb820b57`, with Node** (`/opt/node22/bin/node`; no test skipped), 22:48:55 to 03:44:54:
  - fast shard 0: 5,728 passed, 1 xfailed, 35 groups whole, 0 split, 50:33.
    - The xfail is the base's: `test_agents`, `test_an_empty_reply_at_an_urgent_event_counts_and_words_end_the_count` (decision 60).
  - fast shard 1: 4,589 passed, 35 whole, 0 split, 50:43.
    - The fast total of 10,318 is 10,315 on `473db0bb` plus my three new truths.
  - `--slow -m every_hull`: 1,379 passed, 2 whole, 0 split, 11:43.
  - The slow rest, three shards (718 tests):
    - shard 0: 254 passed, 4 xfailed, 13 whole, 0 split, 1:12:41.
      - The xfails are the base's: truths 7b-100 (old), 18 (`frigate_plain_sail`) and 11; and the catalogue's backing and filling.
    - shard 1: **1 failed**, 238 passed, 5 xfailed, 12 whole, 0 split, 48:16.
      - The failure is the merchant's trial, `(60240, 'beating') != (59940, 'beating')`: the pin you named, moved in `7bb66414`.
      - The xfails are the base's: truths 3, 24, 26 and 31 (`frigate_bowlines_sweep`), and 28 (`frigate_lying_a_try`).
    - shard 2: 216 passed, 10 whole, 0 split, 52:32. **Truth 7-499 passes there**, cured by the mend.
  - pace: **3 failed**, 13 passed, 9:22. All three are truth 51's floor of 500 ticks a second:
    - `test_the_pace_on_the_day_under_systems_holds_truth_51s_floor`: 467;
    - `test_the_pace_on_the_gates_day_with_the_region_loaded_holds_truth_51s_floor`: 433;
    - `test_truth_7_159_the_pace_with_the_convoy_of_six_at_far_detail_holds_truth_51s_floor`: 439.
  - **The three, alone, with the base:** the base `ca986624` and `fb820b57` in turn, three rounds, the machine otherwise idle, the floor raised in scratch so that each prints its figure:

    | ticks a second, rounds 1, 2, 3 | base `ca986624` | `fb820b57` |
    |---|---|---|
    | the day under systems | 469, 489, 480 | 454, 511, 448 |
    | the gates' day, the region loaded | 465, 462, 447 | 469, 441, 393 |
    | 7-159, the convoy of six at far detail | 414, 444, 438 | 417, 424, 416 |

    - **The base is under the floor in all nine runs on this machine.**
    - Mine averages 1.7%, 5.2% and 3.0% lower, inside the base's own spread from run to run. Six of the nine pairs are lower.
    - I cannot tell a cost of my part from this machine's scatter. **Will you run pace on a free machine,** as before? I will run a longer A/B here if you want one.
  - No clock test and no browser test failed.
- **The two slow failures** (my 01:31 section):
  - Truth 7-499 is cured by the mend: literal T-w.
  - The merchant's trial is T-w3 working as ruled, declared old beside new, measured.
- **The readers' verdicts:**
  - the first: PASS on the eleven pins up to `f5486033`;
  - the second: PASS on `185fc58f` to `fb820b57`.
  - The third reads `7bb66414`'s three pins and the docstring.
- **Not changed, for your word:** `navigation._crosses`'s own docstring says that close-hauled at speed her sails' wind's wake "lies two points or so beyond the mean wind's". That reads loosely true of 17.5° and was not in your note, so I left it. Say if it should read "a point and a half or so": a docstring alone, in a file named for me.

## The engine's hash for faults 79 to 81 is `edfa2b41` on `claude/pkg-90-anchor-words` (2026-12-10, 22:05 UTC)
- **The hash** is one commit on the trunk at `b37b133a`, on `claude/pkg-90-anchor-words`; this report is the one commit after it. It carries all five of nudge 172's items. The account, with every measure, is in `docs/dev/TuningNotes.md`, "Package 90, faults 79 to 81 and their words". Its truths are `tests/test_anchor_words.py`, 23 cases. Nothing under `freesail/physics/` is touched.
- **The trunk moved** to `4fd1ccd0` while I worked: nudges 173 to 176 and the ship documents, documents alone, none of them a file of the hash. So I did not merge it, and your merge of the branch should be clean. None of those nudges changes nudge 172's brief.
- **Fault 79: I chose to refuse.** A lateen hull is now one by her rig (`scripts.all_lateen` reads `has_whole_lateen`). She lies to under her lateens, so with none set nor going up, `heave to` is refused, naming them: "She has no lateen set to lie to under: set the mainsail and the mizen first." `lie a-try` is refused the same way, naming `heave to` after them.
  - **Why refuse:** she is told, before any harm, what lets her lie to. A failure naming an order would come only after ten minutes with her topsail aback and her head paying off. It is the form `lie a-try` already takes, and a square rig with nothing abaft her fore topsail (package 133, fault 32).
  - **From her anchor at Groix road** (both files; 8 and 25 kn; 02:00 and 14:00): refused 8 of 8, and she sails on 71 to 78 degrees off, nothing aback. With both lateens set she is hove to 8 of 8, 65 to 67 degrees off, and `fill away` then serves. `set plain sail` and `heave to` given together: the heave-to waits for her lateens, says so, and she lies to.
  - **The same cause elsewhere:** every other hull's failed heave-to named no order either. In today's harness, six fail, all in 25 kn (the cutter, the smack, both schooners, the hermaphrodite brig twice), and four more with their after sails furled. `wear ship` served all ten, and `trim sails` failed two. The failure now names `wear ship`, in the words the lateen hull's failure already used.
- **Fault 80:** the line of no way names what gives her way, read from her state (`scripts.no_way_out`). Her plain sail not all set: `set plain sail` (the 64, the 74 and the corvette, each measured; nothing else served them). All set on an all-lateen hull: `trim sails`. In her own case it had her full and by at 8.1 kn, 68 degrees off; on the guarda-costa in 15 kn it served by day and by night, where `box her off` left her with sternway. All set on another hull: `box her off` where she has head yards, else `wear ship`; the harness reaches neither.
- **Fault 81, at its general cause:** `_belay_held_work` belayed work unsaid. It now says what it belays in one line ("Belayed setting the fore topsail, setting the fore topgallant, setting the main topgallant and 14 more: she is coming to her anchor."). `Runner.belay`'s six other callers each say theirs already. The two boat orders are kept on at anchor, as her errand is, and boat work given as she comes to waits till she has brought up:
  - given after the come-to began: "'Veer the boat astern' will follow 'come to anchor', which the hands are still at.";
  - given before it and still waiting: kept by a hook the runner reads (`waits_yet`). Without it, the cutter's veer began as her hands came free to furl and was refused for the sternway of her falling back on her cable: "wait until she has headway", which she never has at anchor;
  - her way as she comes to no longer refuses them at the order. `hoist in the boat` at 4.1 kn had been refused, "heave to or shorten sail before the launch is hauled alongside", which would cross her coming to.
  - The frigate, the cutter and the brig in Carrick Road: each boat ends towing, or griped on the booms, begun as she brings up.
- **The words:**
  - the veer taken up after clearing for action has towed her is said done: "The launch is towing astern on her painter already.", in the runner's routine line, not as "Could not veer ...";
  - a boat towed too fast "sheers about astern", without "shipping water", in the line, the refusal, the reading and the evolution's note;
  - `trim.keeps_its_side`'s docstring, and three more that said "as is every committed file" of a lateen's rule;
  - the owner named by a pronoun: the two places you named and two more in the README of the tartane's final preview (lines 17 and 34), named in the nudge.
- **Declared beside T-w's eight: the ninth scene the turn by the wind moves,** the proof's `frigate-36-8kn-courses`, better. I ran it on three trees:
  - before T-w (`55d42c0c`): `steer 90` from her head S was worn for. She ended braced sharp up on the starboard tack, heading 293 at 2.55 kn, the wrong tack;
  - the trunk (`b37b133a`): given to the helm, "Steady on E (90°)". She ended full and by on the larboard tack, heading 99 at 4.36 kn;
  - the hash: byte for byte the trunk's.
  - Your measure in gusts stands with it: better in seven pairs of twelve, the same in three, and in two both trees leave her badly.
- **Today's twenty-two, the trunk beside the hash:**
  - **Anchoring in Carrick Road** (88 scenes: come to, veer before, veer after, and get under way from her anchor). 37 byte for byte. 25 differ by the new belay line alone, path and boats the same. 26 are fault 81's mend: on the trunk the boat was lost unsaid in every veer given after the come-to (17) and in 9 of 17 given before. On the hash every one begins as she brings up, and each ends with her boat towing.
  - **The orders** (132 scenes). 118 byte for byte; 14 move in their words alone, the path, boats and replies the same. Six failed heave-tos name `wear ship`. The 64, the 74 and the corvette are told `set plain sail`, twice each, and the guarda-costa `trim sails`, twice.
  - **Clearing for action** (132 scenes). 128 byte for byte; 4 move in their words alone: the heave-to that fails before the clearing, in 25 kn, names `wear ship` (the cutter, the hermaphrodite brig, both schooners).
  - So nothing moves in today's twenty-two but what is declared: the words named, and the boats of fault 81 that now end towing.
- **Truths:** 23 cases in `tests/test_anchor_words.py`. Nine of the tests, 19 cases, sail a world and are in `SLOW_TESTS`; three read every committed file and are in `EVERY_HULL_TESTS`. On the trunk's code, 20 fail. The three that pass there are guards:
  - the frigate's and the brig's veers begun before the come-to, which went on as she came to on the trunk too;
  - the docstring's claim, which reads the files.
- **Pins moved, old beside new in the notes:** two, both in `tests/test_boat_towed.py`, for the words alone ("sheering about" without "and shipping water", in the boat's line, her reading and the veer's refusal). One test's name moved with them, and its row in `tests/timings.csv`. No other pin moved in the 166 cases I ran on the hash: the new truths, `tests/test_boat_towed.py` whole, and the ten other tests whose text quotes a line of no way or a failed heave-to (in `test_lateen_whole`, `test_lying_to`, `test_tartane` and `test_words_and_waits`). The tiers will read the rest.
- **Found and carried, not mended** (none is in this hash's files, or each needs a word of yours):
  - **"Could not wear: she would not come round." names no order.** 68 cases of the harness on 15 files give up at the wear's 900 s, 33 to 55 degrees off with sternway under plain sail. `box her off` served 7 of 9 ships, not the 74 nor the 64 in 8 kn; the boats were refused it (no head yards) and `trim sails` (no sail set). An order named would be wrong in some, so I name none until you rule.
  - "Taken aback: the sails pressed against the masts and she lost her way." (the hermaphrodite brig, 25 kn by night) names none.
  - A square rig's "She has fallen off ... hove to no longer." names none; the harness never reaches it.
  - "As is every committed file", untrue now of the two tartanes, in `freesail/orders/__init__.py:494` and `freesail/orders/verbs.py:1795`, not my files; and in `freesail/physics/strain.py` at lines 109 to 110 and 443 ("No committed sail is a whole lateen"), closed to me.
  - "Ships water" of a towed boat in `freesail/physics/integrate.py:51`, and in the primers `docs/primer/26-the-boat.md:38` and `docs/primer/28-the-ships.md:124`.
  - The owner named by a pronoun in older documents, outside the hash's added lines (among them `docs/DesignProposal.md`, `docs/agents/Harness.md`, `docs/agents/ConsentAndPreferences.md`, `docs/design/NotesForM7.md` and `docs/design/Design-ShipBought.md`).
  - `tests/test_captain_trials.py:379` says "wears to heave to for her cast at 57841". The wear is at 58,131, and the heave-to's order at 57,841.
- **The tiers:** both, whole, began on the hash at 22:05 UTC, with Node on the path: the fast tier in two shards, every hull, the slow rest in three shards, and pace. I will report them under a later heading on this branch.

## The tiers on `edfa2b41`: the fast tier is whole but for one pin the hash moved, mended in `e23515e4` (2026-12-10, 23:59 UTC)
- **The fast tier, whole, on the hash**, with Node on the path, in two shards: 10,582 passed, 3 failed, and 1 expected failure (the trunk's own, decision 60 in `tests/test_agents.py`).
  - **One failure is a pin the hash moves, and I had missed it in the list of what moves.** `tests/test_lateen_whole.py::test_a_wear_given_up_by_a_ship_of_today_says_what_it_said[polacre]` read "" from `lateen_wear_given_up` for every committed file. Fault 79 reads a lateen hull by her rig, so the tartane and the guarda-costa are all-lateen hulls as they load. With no way and nothing to the mast, their wear's give-up now adds ", nor pay off. 'Box her off' pays her head off and fills her".
    - The mend is `e23515e4`, one commit after the hash's report: the test and a note alone. The test pins each file: the twenty to "", and each all-lateen hull, the two tartanes among them, to the box-off words. Nothing is skipped or loosened.
    - It is declared old beside new in `docs/dev/TuningNotes.md`, "The tiers on the hash: a third pin, moved by fault 79 and declared after the hash". The code is the hash's. The test passes on `e23515e4`.
  - **Two picture tests failed under load:** `test_pictures.py`'s api door and MCP bridge tests. Each passes alone, on the hash and on the trunk at `b37b133a`. They draw the chart in a browser, and the shard ran four workers beside another job's.
- **The rest:** every hull began at 23:56 UTC, then the slow rest in three shards, then pace. I will report them under a later heading on this branch.

## Stopped, for the tack-reading hash: no one rule eases the polacre's fore lateen into truth 12's band (nudge 182) (2026-12-11, 00:19 UTC)
This belongs to `claude/pkg-90-tack-reading`, whose hash is not yet pushed. I put it here so that it reaches you now, since her truth 7-722 waits on it. Nothing of it is built, and her test is as it stands.
- **The measure** is truth 7-722's own: seed 7, her files at `e9ea7836`, settled by the wind under plain sail, `heave to`. It reads her speed at +300 s, its most over the ten minutes after, and her head off the wind over them. The band is under 1.6 kn and 45 to 65 degrees.
- **Each rule** acts at the lay-to on a whole lateen set on a mast forward of the mast whose yards are laid aback, which is her fore lateen.

| Rule | the trader, 8 kn | 15 kn | 25 kn | the polacre of war, 8 kn | 15 kn | 25 kn |
|---|---|---|---|---|---|---|
| none (as she is) | 0.85/1.12, 57.0–62.7° | 1.74/1.96, 55.0–60.8° | 2.96/2.95, 55.3–56.6° | 0.97/1.20, 57.4–61.8° | 1.98/2.08, 55.6–60.9° | 3.03/3.02, 55.6–57.1° |
| the engine's rule for a kept driver hove to: its sheet eased to the trim of a wind six points on the bow (`HOVE_TO_DRIVER_APPARENT`) | 0.39/0.76, 44.8–59.9° | 1.06/1.36, 43.6–66.7° | 1.53/1.95, 34.9–78.5° | 0.45/0.81, 43.9–59.8° | 0.91/1.40, 43.3–67.0° | 1.95/2.00, 35.5–78.3° |
| eased to where it just lifts as she lies: laid along a wind six points on the bow | 0.39/1.06, 43.9–65.1° | 1.42/1.47, 63.7–79.3° | 1.66/1.66, 79.0–79.1° | 0.44/1.13, 44.9–69.9° | 1.45/1.44, 74.4–79.3° | 1.55/1.94, 69.0–84.0° |
| the same, tended: laid along the apparent wind every second | 0.39/1.06, 44.8–65.2° | 1.44/1.48, 66.5–84.6° | 1.79/1.79, 87.1–87.3° | 0.45/1.13, 43.3–69.6° | 1.49/1.49, 79.1–84.7° | 1.83/1.83, 87.3° |
| eased right off (`ease_off_sheets`) | 0.39/1.06, 43.8–64.8° | 1.42/1.48, 63.0–84.6° | 1.79/1.79, 87.1–87.3° | 0.44/1.12, 44.8–69.1° | 1.50/1.50, 77.4–84.7° | 1.83/1.83, 87.3° |

- **None brings her inside the band in all three winds on either file.** No eased row is inside in any wind; only her 8 kn as she is.
- **Eased, she slows, but her head goes.** Eased as a kept driver is, she swings 35 to 78 degrees in 25 kn and still makes 1.95 kn. Eased to where the sail lifts, or past it, she falls off to 63 to 87 degrees in 15 and 25 kn. With her fore lateen drawing less, nothing forward holds her head up to her lie against her backed main topsail.
- **The tartane is not reached** by the rule as framed. Her great lateen stands on the same mast as her backed topsail. In 8, 15 and 25 kn she is as before.
- **What I have not tried, since each is a figure tuned to her or another lever:** a sheet between the driver's trim and her own; her fore lateen's ease paired with her helm or her mizen; her fore lateen taken in with a head sail set in its place. Her report found that taken in alone she falls off to 80 to 87 degrees. The rest of the hash (the reading, fault 85, the wear's limit, the eased mizen, and nudge 181's mend at the fail's road) goes on. That hash will report it all.


## The commit owed on `claude/pkg-90-anchor-words` is `eedb901a`: the order a line names serves when it is given, and a heave-to given as she weighs waits for her lateens (nudges 185 and 186) (2026-12-11, 02:28 UTC)
- **The commit** is one, on `90fa607a`; this report is the one after it. It carries both owed items. The account, with every measure, is in `docs/dev/TuningNotes.md`, "Package 90, faults 79 and 80 again". Nothing under `freesail/physics/` is touched. The gate is yours to run again on it whole.
- **Fault 80, the line of no way.** The order named is now the one known to serve in the state the line is said in, and none where none is (`scripts.no_way_out`, which now reads her watch and the wind):
  - **(a) her watch.** While her fill-away watch is still watching a hull with a whole lateen for a luff, or is casting her head, the line says so and names no order: "Filled away, she has lost her way and makes sternway, under a knot, the wind 40° on the starboard bow; if she comes up to the wind, her watch casts her head."
    - The trader tartane on her road in 25 kn by night, either tack, and in 35 kn by day: left alone her cast filled her, full and by at 6.0 to 7.9 kn.
    - `trim sails`, the order the hash named, left her 28 and 36 degrees off with sternway in 25 kn.
    - Her cast served all six states where her watch was watching, the guarda-costa's two in today's harness among them; `trim sails` served four.
  - **Her watch done, ten minutes braced full,** an all-lateen hull is told `trim sails`, as before. In her own case it had her full and by at 8.1 kn.
  - **(b) and (c), the wind.** `set plain sail` is named only in less than a strong breeze: 22 kn of mean true wind, Beaufort's 6, as `navigation.LATEEN_TACK_KN`. The figure is JUDGEMENT. In more, no order is named.
    - Plain sail is more than a ship carries by the wind in a strong breeze.
    - No order served each ship there. `set plain sail` gave four ships way in the harness in 25 and 35 kn, but left the frigate on the station gale day (42 kn) with 2.4 kn of sternway, and your reader's 74 in 25 kn with sternway. `box her off`, `trim sails` and `wear ship` each failed one or more.
    - In 8 and 15 kn, the 64, the 74, the corvette and the frigate are each told `set plain sail`, and it had each full and by at 2.3 to 5.6 kn. `trim sails`, `wear ship` and `box her off` left each without way.
  - **Gone:** with plain sail all set, the hash named `box her off` on fourteen files and `wear ship` on the lugger. No harness reached either, and neither was measured to serve such a ship, so no order is named there now.
  - **The gale days, new:** each of the three lines you named ends at the bow and names no order.
    - The station gale, seed 4, 25,294 s: "Filled away, she has lost her way and makes sternway, under a knot, the wind 39° on the larboard bow."
    - The lee shore, seed 3, 36,102 s: the same words, 46° on the larboard bow.
    - The lee shore, seed 4, 47,221 s: "Braced full ten minutes, she has gathered no headway and makes two knots of sternway, the wind 50° on the starboard bow."
  - **(b) as your reader had it,** the 74 in 25 kn at 02:00 and 12:00, I could not bring about in my harnesses. Hove to, filled away, lying a-try and filled away again, with each first fill-away of 600, 700 or 900 s, she kept a little way, and the watch said nothing. The rule names no order there whichever way she lies.
  - **The test asked for** is in `tests/test_anchor_words.py`. It gives each order named in the state its line is said in, across 8, 15, 25 and 35 kn:
    - the tartane on her road, five scenes;
    - the 64, the 74 and the corvette in today's harness by day, twelve scenes;
    - where none is named, it reads that none is.
- **Fault 79, a heave-to given as she weighs.** On an all-lateen hull the heave-to now waits while the setting of her lateens is in hand or waiting, whether given before it or after (`HeaveToScript.waits_yet`). It stands out of their setting's way while it waits (`yields_to`, read by the runner's `_yields`), and says so once: "'Heave to' waits for the mainsail and the mizen to be set: she lies to under her lateens." With none going up at its turn, its check refuses it in fault 79's words, as the runner reads a script's check there. Nothing changes for any other hull.
  - **Groix road** (both files; 8, 25 and 35 kn; 02:00 and 14:00): `get under way`, `heave to` 30 s after she is aweigh, `set the mainsail and the mizen` 5 s on.
    - In 8 and 25 kn she is hove to, all eight, 67 to 68 degrees off at 0.5 to 1.1 kn. On the hash she failed abaft the beam in 25 kn, and lay 84 to 104 degrees off in 8.
    - In 35 kn the guarda-costa is hove to both times; the tartane fails "on the starboard bow", 83 and 88 degrees off. With her lateens set first, her heave-to fails the same way at 02:00 on the hash: her own heave-to in a gale, not this item.
    - With nothing set after it, it is refused at its turn on both sides alike.
  - Given behind her lateens' setting (`set plain sail` and `heave to` together), it says no second line: the lines and the second she is hove to are the hash's.
- **The belay said twice** (small, not owed): left as it is. Two lines say two things: what is belayed, and what waits.
- **My own checks, beyond your readers' measure:**
  - **A save taken while the boat's veer waits** behind her coming to (the frigate, the tartane, the 74), and while the tartane's heave-to waits for her lateens, then loaded from its checkpoint. Each loaded game went on line for line as the unsaved one. The boats ended towing as she brought up, and the heave-to lay her to at the second it did unsaved.
  - **Fault 81 on a lateen hull and on the 74:** today's twenty-two in Carrick Road, below.
  - **Fault 80's lines on today's ships at 15 kn:** besides the 64, the 74 and the corvette, the frigate in 15 kn (both hours) is told `set plain sail`, and it serves at 5.2 kn. The brig and the guarda-costa on her road say no line in any wind.
- **Today's twenty-two, the hash's code beside this commit:** every committed file, nudge 182's three proofs, every line, snapshot, boat and reply.
  - Coming to anchor in Carrick Road: 88 of 88 byte for byte, fault 81's belay lines on the two tartanes and the 74 among them.
  - Clearing: 132 of 132.
  - The heave-to's day: 130 of 132. The two that move are the guarda-costa's in 15 kn, by day and by night, each by fault 80's line alone: "…, the wind 38° on the starboard bow; if she comes up to the wind, her watch casts her head." where it said "… 'Trim sails' fills her and gives her way.". Her watch casts her head 28 and 24 s on, as before.
- **The merchant passage moved on the hash, and I had not declared it.** The slow tier on it found the pin: the merchant passage read 3,139 lines against the pinned 3,134 (`test_the_merchant_passage_at_seed_7_has_its_own_constants` and truth 77).
  - The five lines are fault 81's belay of the lead waiting behind her coming to anchor and her weighing ("Belayed heaving the lead: she is coming to her anchor.", and "has come to", and "is getting under way"), said where it was belayed unsaid. Every other line and tick, and her end, are the same.
  - This commit moves nothing more in it: 3,139 lines, `fdae7756e8885464`, as on the hash. The naval cruise is unmoved: 2,268 lines, `2d6f7f84bed551da`, on the trunk, the hash and this commit.
- **Pins moved, old beside new in the notes:**
  - the fault-80 truth that read the rule on every file, renamed for its wind, now in 15 and 25 kn;
  - the merchant passage's line count and digest, and the fake captain's digest: `GATE_5C_MERCHANT_LINES` 3,134 → 3,139 and `GATE_5C_MERCHANT_DIGEST` `a0147facde00afaa` → `fdae7756e8885464`. The fake captain's passage (truth 78) is the merchant's under his orders and moves with it by the same five lines: 3,146 → 3,151 lines, read from the merchant's, and `GATE_6A_FAKE_CAPTAIN_DIGEST` `14f972e3302ae0a7` → `f6b4bac4104526ad`, as on the hash.
- **Truths:** `tests/test_anchor_words.py`, 44 cases (23 on the hash). The new world-sailing ones are in `SLOW_TESTS`. The renamed every-file truth stays in `EVERY_HULL_TESTS`. On the hash's code with the two new phrases and the figure defined (and nothing else), 10 of the 44 fail: the rule read on every file; fault 79's two with her lateens set after; the road's three in 25 and 35 kn; and today's four (the corvette in 25 and 35 kn, the 64 and the 74 in 35). Without those names, 16 fail: the other six are the names alone..
- **Nudge 186's item 3,** a wear given up after she has come round, is on `claude/pkg-90-tack-reading`, with that hash and its report. On a scratch tree joining that work to `90fa607a`, the reader's case ends "Wore ship; braced sharp up on the larboard tack, heading NW by W (299°).", and `e23515e4`'s pin passes unmoved.
- **Nudge 187,** the polacre's heave-to by her sails' balance: measuring now. It will be reported on `claude/pkg-90-heave-to`.


## The commit owed on `claude/pkg-90-anchor-words` is `d78f9999`: the schooner's passage declared, every pinned long day moved or the same, and the slow tier whole (nudges 196 and 201) (2026-12-11, 11:09 UTC)
- **Two commits since `eedb901a`'s report,** each touching tests and notes alone. No game code moves in either.
  - `1c769662` (nudge 196): gate 5b's passage declared, 751 lines for 750, and the two tests that name a file by `as_posix()` for Windows.
  - `d78f9999` (nudge 201): the schooner's passage of gate 5b declared, 790 lines for 788, and the long days listed in the notes (`docs/dev/TuningNotes.md`, "Package 90, the schooner's passage and every pinned long day").
- **Gate 5b's passage, 751 lines for 750.** The line is fault 81's belay, at 58,390 s: "Belayed heaving the lead: she has come to her anchor."
  - At eight bells (57,600 s) the standing orders 'lead going' and 'lead going in' each order the lead heaved, and both wait behind her coming to anchor. On the trunk both were dropped when she brought up, with no word.
  - Old beside new: the trunk's 750 lines are the same, every tick, kind and word. `GATE_5B_LINES` 750 → 751; `GATE_5B_DIGEST` `642140ecfe415383` → `d3792881deae512b`.
- **The schooner's passage, 790 lines for 788.** Fault 81's belay again, at two places:
  - 57,256 s, "Belayed filling away and heaving the lead: she is coming to her anchor." Her standing orders 'the pilot aboard' (filling away) and 'lead going in' (the lead) each wait behind her heave-to for the pilot. She is hove to at 57,041 s, and the anchoring ordered at 56,719 s begins at once. On the trunk the two waiting orders were dropped unsaid.
  - 58,224 s, "Belayed heaving the lead: she has come to her anchor.", just before "Brought up by the best bower in eleven fathoms and a half, ...". The two leads of eight bells waited behind the anchoring, and the trunk dropped them unsaid.
  - The words are gate 5b's and the merchant passage's at the same moments. The trunk's 788 lines are the same, every tick, kind and word; two are added. `GATE_5B_SCHOONER_LINES` 788 → 790; `GATE_5B_SCHOONER_DIGEST` `636d72442bc90ccf` → `bdb723da75ff6a69`. The trunk's run gives the old pin exactly.
  - `edfa2b41` moved it, as it moved gate 5b's. My report of `1c769662` would have said "no other pin moves"; the schooner's had moved too, and the cloud's slow tier found it.
- **Every pinned long day,** the trunk (`b37b133a`) beside this branch (`1c769662`, whose game code is `d78f9999`'s), each run whole and compared line by line:
  - **Moved, four, each by fault 81's belay alone and each declared:** gate 5b's passage 750 → 751 lines (in `1c769662`); the schooner's passage 788 → 790 (in `d78f9999`); the merchant passage 3,134 → 3,139 and the fake captain's passage 3,146 → 3,151 (in `eedb901a`).
  - **The lines gained,** none lost or changed: gate 5b, 58,390 s "Belayed heaving the lead: she has come to her anchor."; the schooner's, 57,256 s "Belayed filling away and heaving the lead: she is coming to her anchor." and 58,224 s "... she has come to her anchor."; the merchant passage and the fake captain's at the same five ticks, 100,528 s and 115,810 s "Belayed heaving the lead: she is coming to her anchor.", 101,524 s and 116,837 s "... she has come to her anchor.", and 109,828 s "... she is getting under way."
  - **The same, eleven,** every line's tick, kind and words: the naval cruise 2,268, gate 5b in thick weather 474, the merchant's intent 2,108, gate 5a 683, the gate day 656 and as a system 292, and the five trials (the station stranger 818, the trade stranger 1,347, the station gale 1,749, the lee shore 1,591, the trade in thick weather 429).
  - The table is in the notes, "Every pinned long day, the trunk beside this commit".
- **The fast tier whole on `d78f9999`,** the push check (`ci.yml`, three shards on each system), all six jobs passed: on Ubuntu 10,563 passed, 22 skipped and 1 xfailed (3,330 + 4,234 + 2,999); on Windows 10,560 passed, 25 skipped and 1 xfailed (3,328 + 4,233 + 2,999). The skips are the check's own, of its runners: 14 that want a browser for Playwright (`test_harbour.py`, `test_pictures.py`), 8 that read `f5be9110`, which the check's clone does not hold (the hull tests), and on Windows 3 whose launcher is bash (`test_downloads.py`). The trunk's own check at `b37b133a` has the same: 10,559 passed, 22 skipped and 1 xfailed on Ubuntu, 10,556, 25 and 1 on Windows; this branch's four more are its own tests.
- **The whole slow tier on `d78f9999`,** run here before naming it:
  - **`every_hull`:** 1,520 passed (`--slow -m every_hull`), none failed or skipped.
  - **The slow tier** (`--slow -m "slow and not pace and not every_hull"`, three shards): 750 passed and 9 xfailed, none failed or skipped (266 and 3, 252 and 5, 232 and 1). The nine xfails are the suite's own, marked before this branch: truths 3, 24, 26 and 31 on the frigate's bowlines sweep, 28 on her lying a-try, 11 on the wear's leeway, 18 on her plain sail's times, 7b-100's old reading, and the catalogue's backing and filling.
  - **Pace, alone** (`--slow -m pace`, nothing else of mine running): 11 passed and 5 failed, the floors of the build machine: truth 51's starter 443 ticks a second against 500, the day under systems 431, the gates' day with the region loaded 426, truth 7-159's convoy 374, and truth 7-196's crewed seventy-four 58 against 60.
  - **The five again, alone, the trunk (`b37b133a`) beside this hash, two rounds,** each test's figure printed (its floor raised in a scratch plugin): the trunk 491 and 445, 430 and 440, 434 and 426, 372 and 410, and 61 and 68; this hash 403 and 416, 419 and 434, 426 and 414, 396 and 413, and 67 and 63. Truth 51's starter again, alone, this hash first, three rounds: 496, 484 and 440 here, 480, 464 and 496 on the trunk. So this machine is under truth 51's floor on the trunk too, by about the same; the crewed floor holds alone on both, and its 58 in the tier was once. The floor is the build machine's, as on `fb820b57` (2026-12-06), and is yours to read on a free machine.
- **The two Windows tests:** `COMMITTED` is built by `as_posix()`, as the suite's other every-hull tests name a file. On Linux it is the same 22 names, and the three tests that read it pass. I have no Windows machine here, so the push check's Windows jobs are the check.
- **Fault 94, carried:** the 22-knot line by rig. Its rule is fault 80's no-way order, which this branch brings. `claude/pkg-90-xebec-words` is the place for it, once this hash is on the trunk and the trunk is merged into it, or in its own hash of words if you would rather.
- **Beside it:** the heave-to (nudge 202) is `f645affc` on `claude/pkg-90-heave-to` (`16ed78cc`, with a mend its push check called for: the stand-in runners of the tests); the tack reading by the wind (nudge 204) `03250445` on `claude/pkg-90-tack-reading`. Each is reported on its own branch, with its tiers whole, when they are.

## The tack-reading hash is `0d34916e` on `claude/pkg-90-tack-reading`: the polacre's tack read by her build, fault 85, the wear's limit, the eased mizen, and a manoeuvre given up with her lateens in hand (2026-12-11, 04:00 UTC)
- **The hash** is one commit on the trunk at `f7de1d8d`, and this report is the one commit after it. It carries nudge 177's reading and fault 85, nudge 178's rulings on the wear's limit and the eased mizen, nudge 181's mend at the fail's road, and nudge 186's item 3 (a wear given up after she has come round). The account, with every measure, is in `docs/dev/TuningNotes.md`, "The tack-reading hash". Nothing under `freesail/physics/` is touched.
- **The reading needed no STOP.** `head_yards_abaft_a_bare_mast` reads from her build, never from `clr_x_m`, whether a lower mast with no yard stands before the mast her head yards are on. `TackScript` alone then swings those yards with her after yards at "mainsail haul". The classing for every other evolution is untouched. Measured on the lead's probe, on the probe with a mizen topsail and on her two files: every tack is by the head, both ways alike, and each lies as before 300 s on. The merchant polacre's missed stays in 15 kn is now a tack. The guard names no committed file: none of today's twenty-two has such a mast.
- **Fault 85:** a tack that comes to the new tack by the stern is logged "Missed stays and wore round; ...", not "Tacked; ...". The event's kind is still `ship.tacked`, so `at tacked` holds.
- **The wear's limit, ruling (a) with (b):** `wear_timeout_s` does not count while a lateen change the wear ordered is under way. At the limit, a ship steady on her new course is told she has worn. The merchant xebec, given up at 901 s in 10, 20 and 35 kn on the trunk, is worn at 908, 1,051 and 1,279 s. The tartane's wears are byte for byte.
- **Nudge 186, item 3: a wear given up after she has come round.** At the limit the words now come from her heading (`WearScript.tick`, `_by_the_wind_on_her_new_tack`).
  - Come round and by the wind on her new tack, she has worn, and the line names the heading she is on.
  - Come round with the wind abaft her new beam: "she came round but would not come to, the wind 125° on the larboard quarter", and no order is named.
  - Your reader's case, both tartanes under topsail and jib off Groix road in 6 kn, by day and by night. On the trunk: "Could not wear: she would not come round." at 901 s. Now: "Wore ship; braced sharp up on the larboard tack, heading NW by W (299°).", 74 degrees off at 1.3 kn.
  - In 4 kn my harness has her at 0.2 kn a minute after she is under way, so `wear ship` is refused for want of way on both sides and that case is not reached.
  - The 60 wears of the limit's earlier measure are byte for byte.
  - **`e23515e4`'s pin does not move again.** It reads `lateen_wear_given_up` on each file as it loads, and the mend acts before that function, at the limit. On a scratch tree joining this work to `90fa607a`, the pin passes. Your reader's case there goes from "Could not wear: she would not come round, nor pay off. 'Box her off' pays her head off and fills her." to "Wore ship; … (299°).".
  - Two truths, three cases, all failing without the mend.
- **The eased mizen, ruling (a):** the aftermost lateen eased by A1b is left for the paid-off branch to draw. 112 of 120 tacks are byte for byte. The 8 that move are all the tartanes' with their jibs in, each the same both ways. Four end as before. In the other four, the tartane in 20 kn and the guarda-costa in 10 kn with their lateens left, she now pays off full and by, where before she never paid off.
- **Nudge 181, a manoeuvre given up with a lateen change in hand.** `Runner._fail` now hands on each begun yard to be finished, as a belay does, and leaves each not yet begun on its mast. The give-up's line names them ("Could not wear: she would not come round; the mainsail, its change begun, still being shifted round to the larboard side; the mizen left on its mast, not yet shifted."). This holds for every manoeuvre.
  - Before, the guarda-costa's wear given up 39 s in left her main and mizen in their gear for good, unsaid. Now both are named, and set and drawing 300 s on.
  - **`belayed()` is not called on a fail.** The base class's only belays the lateen change, which the mend does itself. Its overrides let go a capstan's pawl, rig in a boom or free a boat, and none of those is a manoeuvre with a lateen change. So it is left out, and nothing it does could move a pin.
  - The truth has three cases: a wear given up on the xebec probe and on the tartane, and the tartane's box-haul given up by `box_timeout_s`. All three fail without the mend.
- **Nudge 182, her heave-to: stopped, as reported at `90fa607a` on `claude/pkg-90-anchor-words`** (the figures are in the notes here too). No one rule eases her fore lateen into truth 12's band in all three winds on either file, so nothing is built and her test stands.
  - One sentence there is a guess I did not measure: "nothing forward holds her head up to her lie against her backed main topsail". The figures stand without it.
  - The cause is now measured, in the heave-to report at `495014ad` on `claude/pkg-90-heave-to` (nudge 187). With her fore lateen's drive taken away, her backed main topsail puts her astern and she falls off.
- **Put to you plainly: the reading costs the lead's probe her stays in 25 kn.** This is the one figure nudge 177 foresaw moving. Settled close-hauled and tacked, 40 seeds a wind, the trunk's code beside the hash:
  - under the lateen's tack line (`LATEEN_TACK_KN`, 22 kn), in 12, 15 and 20 kn, she comes through 119 times of 120, against 118. Seven tacks hang where none did, and all but one of them come round;
  - in 25 kn, 23 of 40 hang and 22 of those fall off on the old tack, where none did: a mean of 972 m lost to leeward in 900 s, against a tack. The game already says at that order, "a lateen is not put in stays in a strong wind; she is put in stays as ordered."
  - The cause, traced: her main's yards are swung at "mainsail haul" with the wind still on her old bow, and she hangs and falls back within 20 s. Before the reading they were held aback and boxed her off. Her fore lateen is held to windward with the head sheets as she hangs, before and after.
  - Nothing is built to move it back: the reading is as ruled. If the 25 kn figure is not acceptable, the road back is yours to rule.
- **Pins moved, old beside new:** four, all in `tests/test_lateen_whole.py` and all on the lead's polacre probe, which the reading reads. Each test pins the new and keeps the old with the reading taken away. With the reading off, the 20-knot tack is now told "Missed stays and wore round" by fault 85.
  - **The hung pin** (`test_the_polacre_hung_in_stays_comes_round_with_her_mizen_hauled_to_windward`; nudge 53, item 5). Its two cases, seeds 13 and 36 in 25 kn, now hang and fall off (the figure above). It now takes three that hang under the tack line and come round, seeds 24, 36 and 39 in 12, 15 and 20 kn, and keeps seed 13 in 25 kn with the reading taken away. Seed 36 in 25 kn is not kept: with the reading off she comes round by the same road, by the stern, and fault 85 now says "Missed stays and wore round" where the trunk said "Tacked".
  - No pinned tack figure of a committed ship moves. The pins run on this tree, `--slow`, over the eighteen files that tack, wear, stay, box off, heave to or shift a lateen: 1,506 passed, and the only two failures were the hung pin above. As moved, its four cases pass. The known truths of the same kind: 41 passed and 1 xfailed, as on the trunk.
- **Today's twenty-two**, seed 7, beside the trunk's, every line and every snapshot's and graph's digest:
  - anchoring: 88 of 88 byte for byte;
  - clearing for action: 132 of 132 byte for byte;
  - the heave-to sequence: 109 of 132 byte for byte. In the other 23 every snapshot and graph is byte for byte, and one line moves: the end of its last order, `wear ship`, at its limit, which said "Could not wear: she would not come round." in all 23. She had come round in each. Item 3's words now read her heading: twenty for five boats in 15 and 25 kn and two for the three-decker in 8 kn, "Could not wear: she came round but would not come to, the wind 100° on the larboard quarter." (99° to 108°); and the seventy-four in 25 kn at 02:00, "Wore ship; braced sharp up on the larboard tack, heading ENE (68°)." No test pins those lines.
- **The tiers** begin on the hash when the anchor-words tiers end. I will report them under a later heading on this branch.

## Nudge 195's variant is on `claude/pkg-90-tack-variant` at `c908859e`, for her builder's tacks; the merchant polacre's table so far (2026-12-11, 04:36 UTC)
- **The branch:** `claude/pkg-90-tack-variant`, one commit (`c908859e`) on the hash `0d34916e`. It is a trial, built only to be measured, as the nudge asks.
  - The head yards the reading reaches are kept her head yards, and no yard swings at "mainsail haul".
  - When her head is through the wind, her head yards and her after yards (the mizen topsail's among them) swing together to the new tack's marks, and her head sheets are drawn.
  - The suite is not run on it, and the probe's pins are not moved there.
- **On the lead's probe it is the code before the reading,** tack for tack: the same ground to the decimetre, and the same second of the end, in 102 of 102 runs so far.
  - **That puts a premise of mine right.** The old code said "Tacked" for every one of those runs. In fault 85's words (on the hash), many of them missed stays and wore round by the stern.
  - In 25 kn, of 40 before the reading: 1 came through by the head and 39 wore round. In 20 kn: 15 through, 25 wore round. In 22 kn: 6 through, 34 wore round.
  - My report on `0d34916e` read the old 40 "Tacked" in 25 kn as 40 tacks. The reading did not cost the probe her stays in 25 kn: she had them in 1 of 40 before. It is the hash that brings her through in 17.
  - The whole table comes in the report after this one.
- **The merchant polacre so far** (her file at `claude/pkg-90-polacre`, 40 seeds a wind; settled 2,400 s, her trims stopped at 1,200 s so that her watch has done when the tack is ordered). Hash, then variant:

  | Wind | Through by the head | Hung | Fell off, old tack | Wore round | Mean ground |
  |---|---|---|---|---|---|
  | 8 kn | 39 / 39 | 11 / 3 | 0 / 0 | 0 / 0 | 210 / 195 m |
  | 15 kn | 40 / 31 | 12 / 0 | 0 / 1 | 0 / 8 | 302 / 231 m |
  | 20 kn | 37 / 11 | 10 / 0 | 2 / 0 | 1 / 29 | 336 / 326 m |
  | 22 kn | 36 / 3 | 18 / 0 | 4 / 0 | 0 / 37 | 338 / 393 m |

  - In 8 kn, one tack each side is refused: she had 1.6 kn, too little way to stay.
- **By the lead's rule, the hash stands.** The variant loses the merchant polacre her tack in the moderate breeze: 31 through in 15 kn against 40, and 11 in 20 kn against 37. The tacks it loses go round by the stern.
  - In 22 kn and over, its mean ground is the more, because a wear round by the stern loses less ground than a hang that falls off on the old tack.
  - The polacre of war and 25 kn are still running. The whole table, the probe's, and her builder's figures read beside mine come in the next report.

## The tack-reading hash, with the trunk merged, is `aad5a402` on `claude/pkg-90-tack-reading`: her build read under a fresh breeze, and from one the trunk's tack, told so; the schooner-mast pin declared (nudges 204, 209 and 221) (2026-12-12, 01:24 UTC)
- **The hash** is `aad5a402`. It merges the trunk (`39be160c`, the anchor words merged at `08e530ec`) once into the branch, as nudge 221 asked, on `03250445`, one commit on `cc092c5e` (`0d34916e` and its reports). No hunk of code conflicted: git merged `freesail/evolutions/scripts.py`, `runner.py`, `tests/conftest.py` and `tests/test_lateen_whole.py`, each side's hunks apart from the other's. `docs/dev/TuningNotes.md` and this report conflicted only where each side added its sections at the end, and both are kept, the trunk's first. The merge's own section of the notes is "Package 90, the tack reading with the trunk merged". This report is the one commit after the merge. The account, with the pins old beside new, is in `docs/dev/TuningNotes.md`, "The tack-reading hash, rule 2". Every figure is JUDGEMENT. Nothing under `freesail/physics/` is touched.
- **As you ruled (nudge 204):**
  - The figure is 17 kn, where the game's fresh breeze starts (`describe_wind_strength`); it is not a new number.
  - The wind is the mean true wind her people feel, read once at "ready about" and kept to her tack's end.
  - Under 17 kn, her build is read, as on the hash. From 17 kn, 17 itself included, she gets the trunk's tack, and after the order's line she is told: "The wind 19 knots, a fresh breeze: she will hardly stay in it, and missing stays she is brought round by the stern onto the new tack; the order is carried out so."
  - The lateen's line at the order ("she is put in stays as ordered") is not said of her; every other lateen hears it as before.
  - No committed ship of the trunk is read so (the guard, `every_hull`), so no ship of today moves.
- **The words.** I built "she will hardly stay in it", not "won't", because she still comes through by the head in some of the tacks she is told of. Of the tacks told so in the table below, these came through by the head:
  - the merchant polacre: 1 of 24 in 17 kn, 3 of 39 in 20, 1 of 40 in 22 and 2 of 40 in 25;
  - the polacre of war: 4 of 23 in 17 kn, 10 of 39 in 20, 14 of 40 in 22 and 15 of 40 in 25;
  - the lead's probe: 17 of 19 in 17 kn, 15 of 40 in 20, 6 of 40 in 22 and 1 of 40 in 25.
  - So "hardly" is true of her two files, though less so of the polacre of war in 22 and 25 kn. It is not true of the probe right at the figure: in 17 kn she stays in 17 of the 19 tacks she is told of. The words are one constant (`HELD_ABACK_WORDS`) and yours to change.
- **The table you asked for,** on this hash's game code. My harness: her files as on `claude/pkg-90-polacre` at `8c509dba`, the lead's probe, wind from the north with the scenario's gusts and shifts, settled close-hauled under plain sail and trimmed, then `tack ship` and 900 s; 40 seeds a wind. Counts are through by the head / round by the stern onto the new tack / left on the old tack. Refused for want of way are in brackets, and "told" counts the tacks where the wind at the order was 17 kn or more:

  | Wind | Merchant polacre | told | Polacre of war | told | The lead's probe | told |
  |---|---|---|---|---|---|---|
  | 8 kn | 39 / 0 / 0 (1) | 0 | 37 / 0 / 0 (3) | 0 | 40 / 0 / 0 | 0 |
  | 12 kn | 40 / 0 / 0 | 0 | 40 / 0 / 0 | 0 | 40 / 0 / 0 | 0 |
  | 15 kn | 38 / 2 / 0 | 2 | 38 / 2 / 0 | 2 | 40 / 0 / 0 | 0 |
  | 17 kn | 17 / 23 / 0 | 24 | 21 / 19 / 0 | 23 | 38 / 2 / 0 | 19 |
  | 20 kn | 4 / 36 / 0 | 39 | 11 / 29 / 0 | 39 | 15 / 25 / 0 | 40 |
  | 22 kn | 1 / 39 / 0 | 40 | 14 / 26 / 0 | 40 | 6 / 34 / 0 | 40 |
  | 25 kn | 2 / 35 / 3 | 40 | 15 / 21 / 4 | 40 | 1 / 39 / 0 | 40 |

  - **Left on the old tack:** none under 25 kn. In 25 kn, 3 of 40 on the merchant polacre (seeds 26, 29 and 36; the wind at the order 24, 27 and 32 kn) and 4 of 40 on the polacre of war (seeds 23, 27, 33 and 36; 28, 26, 27 and 31 kn). All are told, and all are the trunk's tack.
  - **In 15 kn,** 2 of 40 on each file are told and go round by the stern (seeds 31 and 36): with the gusts, the mean wind at the order was 17 and 19 kn. By the rule, the wind at the order decides.
  - **In 17 kn,** the tacks through by the head are mostly the ones read: the wind at the order was under 17 kn in 16 of the merchant's and 17 of the war's.
  - **In 8 kn,** the refusals are for want of way ("She has not way enough on her to stay", at 1.6 to 2.0 kn through the water), as on the hash.
  - **The probe in 20 to 25 kn** gives the trunk's ground to the metre (mean 492, 538 and 643 m). My old table for `1e0f0ecf` logged those same tacks "Tacked", from before fault 85 told a wear round by the stern as one.
- **Her truth 7-724,** read beside my table. It asks for her files through by the head at 8, 12 and 15 kn; round by the stern from 17 to 25; and at most 1 of 40 left on the old tack.
  - In my harness it fails in 25 kn on both files: 3 and 4 of 40 are left on the old tack.
  - From 17 to 25 kn many tacks still come through by the head: the merchant 17, 4, 1 and 2 of 40; the war 21, 11, 14 and 15.
  - In 15 kn, 2 of 40 on each file go round by the stern (the gusts, above).
  - Her own harness differs (her report, section 12, with the figure: the merchant 0 / 39 / 1 in 17 kn and 2 / 38 / 0 in 25 kn; the war 21 / 18 / 1 in 25 kn). The figures are for her, and the truth is hers to judge on her branch.
- **A finding at fault 85's edge, not mended:** the merchant polacre's wear round by the stern sometimes ends dead before the wind, and her line names the tack by a hair. For example, seed 31 in 15 kn: "Missed stays and wore round; braced up on the starboard tack, heading S by W (186°), the lateens on their masts, but she has fallen off: she lies 179° off the wind". Five more in 17 and 20 kn lie 170° to 178° off. The line is fault 85's, from the hash. Every word in it is true, but "braced up on the ... tack" is said of a ship with the wind dead aft. Yours to rule.
- **Pins moved, old beside new** (the notes have each):
  - nudge 177's split test: the split is now made at "ready about";
  - the hung pin's case of seed 39 in 20 kn: the wind at the order was 19.4 kn, so she wears round by the stern, 538 m where 872 m. Pinned in the new test of her line;
  - the guard renamed, `..._and_for_the_committed_files_named`;
  - `test_schooner_mast.py::...[polacre]`, which `0d34916e` moved and did not declare (nudge 209, found by the xebec's builder). Under a fresh breeze it is the reading's "Rise main tack and sheet. Mainsail haul"; a new case from one gives the trunk's nothing. I missed it because my pins on `0d34916e` ran the eighteen files that tack, wear, stay, box off, heave to or shift a lateen, and this file was not among them. From this hash on, every tier is run whole before the hash is named.
- **Today's twenty-two:** seed 7, `aad5a402` beside the trunk at `39be160c`, every reply, log line, snapshot and graph compared whole. Anchoring is 88 of 88 records byte for byte, and clearing for action 132 of 132. The heave-to sequence is 109 of 132. The other 23 are the moves declared with nudge 186's item 3 (the notes, "Today's twenty-two" under the tack-reading hash): each snapshot and graph byte for byte, and one line moved, the end of the last order, `wear ship`, at its limit, which said "Could not wear: she would not come round." when she had come round. They are the same 23 records and the same lines as the hash's before the merge beside `b37b133a`. Nothing else moves.
- **The fast tier whole** (the push check, `ci.yml`, three shards on Ubuntu and on Windows): all six jobs passed on `aad5a402` (run 1966). On Ubuntu: 10,587 passed, 27 skipped and 1 xfailed (4,142 + 3,342 + 3,103). On Windows: 10,584 passed, 30 skipped and 1 xfailed (4,142 + 3,340 + 3,102). The skips belong to the check's runners. 19 want a browser for Playwright: `test_harbour.py` 12, `test_pictures.py` 2, and `test_ship_gl.py` 5 (package 135's, which the trunk brings). 8 read `f5be9110`, which the check's clone does not hold (the hull tests). On Windows, 3 more have bash as their launcher (`test_downloads.py`). The trunk's own six-job check on its staged tree (run 1956, `51d52248`, whose `freesail/`, `data/`, `client/` and `tests/` are `08e530ec`'s) has the same skips, file by file, and the same xfail: 10,566 passed on Ubuntu, 10,563 on Windows. This branch's 21 more are its own tests, as before the merge: `03250445`'s check passed whole too, 10,580 on Ubuntu and 10,577 on Windows on its base `b37b133a`'s 10,559 and 10,556.
- **`every_hull` and the slow tier whole, and pace alone,** on `aad5a402`, run here before naming it:
  - **`every_hull`:** 1,521 passed (`--slow -m every_hull`), none failed or skipped. Test by test beside `0a0da405`'s (the heave-to with the same trunk merged): the same 1,520, each in the same state, and each branch's own guard over every committed file, here the tack reading's (`test_tack_reading.py`, `..._and_for_the_committed_files_named`).
  - **The slow tier** (`--slow -m "slow and not pace and not every_hull"`, three shards): 774 passed and 9 xfailed, none failed or skipped (265 and 0, 269 and 6, 240 and 3). The nine xfails are the suite's own, the same nine as on `0a0da405` and `d78f9999`: truths 3, 24, 26 and 31 on the frigate's bowlines sweep, 28 on her lying a-try, 11 on the wear's leeway, 18 on her plain sail's times, 7b-100's old reading, and the catalogue's backing and filling. Test by test beside `0a0da405`'s slow tier (786): every test of it is here, in the same state, but the heave-to's own three (the polacre's heave-to given as she weighs, in 8, 15 and 25 kn, `test_lying_to_canvas.py`), which this branch does not hold.
  - **Pace, alone** (`--slow -m pace`, nothing else of mine running, 01:11 to 01:20 UTC): 15 passed and 1 failed, truth 7-159's convoy at 481 ticks a second against the build machine's floor of 500. A clock test, so I ran it again by itself, with my two other slow tiers stopped meanwhile (stopped and continued, no work lost), twice on each side in turn: on `aad5a402` 484, then passed; on the trunk at `39be160c` 492 and 497, both failing. It is the build machine's floor, as on `0a0da405` (399) and `d78f9999` (374). Truth 51's starter, the day under systems and the gates' day with the region loaded, which failed on `0a0da405`, pass here.
- **Every pinned long day,** the trunk (run on `1c769662`, whose `freesail/` and `data/` are `39be160c`'s) beside `aad5a402`, each run whole and compared line by line: all fifteen are the same, every line's tick, kind and words: gate 5b 751 lines, the schooner's 790, the merchant's passage 3,139, the fake captain's 3,151 (the four at the trunk's new pins), the naval cruise 2,268, gate 5b in thick weather 474, the intent scenario 2,108, gate 5a 683, the gate day 656 and as a system 292, and the five trials (the station stranger 818, the trade stranger 1,347, the station gale 1,749, the lee shore 1,591, the trade in thick weather 429). None moves, and no line is gained. Before the merge, `03250445` beside `b37b133a` was the same in all fifteen too.
- **For her builder:** the hash she builds her truth 7-724 on is `aad5a402`, whose game code for her tack is `03250445`'s. Two readers are yours to send, and the gate is yours to run.

## The tack reading's one pass is `a4d3bed1` on `claude/pkg-90-tack-reading`: the wear's end at her limit, the eased mizen's truth, and the list of six (the lead's nudge 240) (2026-12-12, 07:25 UTC)
- **The hash** is `a4d3bed1`, one commit on `d4850dbe` (`aad5a402` and its report). The account, with every pin moved old beside new, is in `docs/dev/TuningNotes.md`, "The tack reading, one pass on the wear's end". Nothing under `freesail/physics/` is touched, and no ship file, scenario or consent file. Every figure is JUDGEMENT. C is carried as fault 113, as you ruled, and is not in this hash.
- **On `a4d3bed1` as it stands, the trunk not merged first** (your word of this morning, package 136 merged at `a0a79b6c`): every tier below ran on this hash alone. As you found, only `docs/dev/TuningNotes.md` meets 136's in a merge. 136's new lookout lines are not in any figure here, and nothing of this hash touches the lookout.
- **A1, the wear at her limit** (`WearScript._at_her_limit`). At 900 s her heading and her way are read.
  - She is worn only with headway (`WAY_ON_KN`, half a knot), and either steady on her new course or by the wind on her new tack no closer than her course by it, less `steady_deg`.
  - Come round and lying closer, or with no headway, she is told what she is, and the order `no_way_out` knows to serve is named (fault 80's rule): `set plain sail` for a ship short of it in under 22 kn, `trim sails` for an all-lateen hull, none otherwise. "In irons" is said only with no headway; with headway, "closer than her course by it".
  - **Case (i),** the topsail-schooner off Groix road in 14 kn (seed 7), `wear ship` at tick 2199:
    - Old, at 3100: "Wore ship; braced sharp up on the larboard tack, heading W (268°)." She was 42.8 degrees off with 0.29 kn of sternway.
    - New, at 3100: "Could not wear: she came round and lies 43° off the wind in irons, with half a knot of sternway. 'Set plain sail' gives her way."
    - `set plain sail` has her full and by, 68 degrees off at 6.0 kn, 300 s on.
  - **Case (ii),** the guarda-costa. Your harness is not in the tree, so the road is my rebuild from your words: 10 kn by the wind on the larboard tack, seed 8, her jibs in, `tack ship and leave the lateens`, then `wear ship` a minute after the tack's end.
    - Old: "Wore ship; braced sharp up on the larboard tack, heading NE (46°)." She was 48.4 degrees off with 0.27 kn of sternway.
    - New: "Could not wear: she came round and lies 48° off the wind in irons, with half a knot of sternway. 'Set plain sail' gives her way."
    - `set plain sail` sets her jib and has her 71 degrees off at 2.6 kn 300 s on.
    - Your figures were tick 2758, 46.5 degrees off and 0.58 kn of sternway. The rebuilt road is not yours, and its figures are mine.
  - A test for each case. Each fails on `aad5a402` with its "Wore ship" line: `test_a_wear_in_irons_at_her_limit_is_not_worn_and_names_the_order_that_gives_her_way` and `test_a_guarda_costas_wear_in_irons_at_her_limit_names_the_order_that_gives_her_way`.
  - **The Groix case is kept true,** both tartane files, 74 degrees off at 1.3 kn: the same line, "Wore ship; braced sharp up on the larboard tack, heading NW by W (299°).", now at 912 s where it was 901 s. Her topsail and treou yards are braced on to their marks first (A1b).
  - **Across the committed ships** at the 900 s limit, seventeen ships on two roads in 6 to 20 kn: ten wears ended in irons on the new tack, on seven ships. 600 s after the order, `set plain sail` had all ten by the wind on that tack, `box her off` seven, and `keep her full and by` none. In 25 kn, nine ended so, and no order is named, since `no_way_out` names none there.
- **A1b, the bracing at her limit.** Worn, her yards are braced on to their marks for the tack or the course (`_brace_out`, at the wear's own `brace_rate_deg_s`), and she is read again when they are there. The brig in 15 kn reaches her limit at 449 s, her fore royal at 63.0 degrees of 66. She is now told "Wore ship; braced sharp up on the starboard tack" at 472 s, every yard at its mark then and 120 s on. 472 s is when her wear ends with no limit.
- **B6, come round and not come to.** The wind is said "abaft the larboard beam" short of ten points, "on the larboard quarter" from ten, and "before the wind, the wind 159° on her larboard quarter" from 150 degrees. Short of 170 degrees the line ends "'Box her off' brings her to the wind on this tack and fills her." With the tartane's limit cut to 150, 200 and 250 s, the three bands read 159, 125 and 95 degrees. `box her off` has her full and by on that tack 600 s on in each: "Boxed her off; braced sharp up on the larboard tack, full and by."
- **A2, the eased mizen's truth:** `test_the_guarda_costa_with_her_jibs_in_comes_to_the_new_tack_with_her_mizen_eased`. The guarda-costa in 10 kn, jibs in, lateens left, is tacked at 158 s on ENE (68°), 67 degrees off at 1.8 kn 300 s on. With the three eased-mizen lines of `_draw_on_new_tack` taken out it fails: "Tacked; braced up on the larboard tack, heading NE (49°), the lateens on their masts, but she has not paid off: she lies 49° off the wind with no way on her."
- **B, the small list:**
  - (1) Seed 36 in 25 kn is pinned again with its words. She hangs, and is told "Missed stays and wore round; braced up on the larboard tack, heading ENE (67°).", 665 m to windward.
  - (2) The two tests kept only under the patch are named for what the unpatched path does: `test_her_foresail_taken_in_the_polacre_is_tacked_by_the_head` and `test_at_twenty_knots_the_polacre_comes_through_without_falling_back_and_is_tacked`.
  - (3) A test for each of the three plants, each caught:
    - `_steady_on_her_new_course` taken out: the brig worn for `steer SW` is told instead "she came round but would not come to, the wind 140° on the starboard quarter";
    - `by_the_stern` set on any change of side: she is still said round by the stern once the wind has crossed back;
    - the knots cut down: "The wind 18 knots" for 18.6 kn.
  - (4) A tack ending 150 degrees or more off the wind says "she lies before the wind, the wind on her larboard quarter, heading S by E (167°)", and no tack is named. On the trading polacre (her file at `ea1f7ecdf`, run from scratch, on nudge 195's harness): 7 of 40 tacks in 17 kn and 2 of 40 in 20 kn end so, 151 to 178 degrees off. On `aad5a402` the same nine end at the same second and heading; only the words move. The test's cases at 160 and 200 degrees fail on `aad5a402`.
  - (5) The words at "ready about" are now "she may miss stays in it, and missing them she most often comes round by the stern." They promise nothing.
  - (6) The given-up line names `box her off` short of 170 degrees, in the bands above.
- **Probes.** Every probe of this pass was run with the tree on `PYTHONPATH`, and printed `freesail.__file__` from the tree. The queue for the tiers prints it once in its log. **None of my earlier measures was run with `-P`.** I read every interpreter call of this container against its script, its working directory and its path. No probe ran with `-P` or `-I`, no `PYTHONPATH` pointed at the checkout, and no script inserted it. The only `-P` is a diagnostic of 12-12 that measures nothing. Four runs whose scripts put only `tests` on the path failed loudly with an ImportError, and each was rerun at once with the tree first.
- **Where the wear's new lines reach.** Neither the heave-to (`2df623fa`) nor the words hash (`0e84ea76`) holds the wear's limit code. Both are built on the trunk at `39be160c`.
  - **The words hash: yes, when the two are merged.** The in-irons line names the order `no_way_out` names, and the words hash's fault 94 changes `no_way_out`: a fore-and-after with no whole lateen is told `set plain sail` up to 34 kn. With both, the four schooner wears that end in irons in 25 kn (the topsail- and privateer-schooner, both roads) would end "'Set plain sail' gives her way.", where this hash alone names none. In my sweep `set plain sail` had each of the four full and by on that tack, 68 degrees off at 6.5 to 9.1 kn 600 s on. No other ship of that sweep is a fore-and-after with no whole lateen.
  - **The heave-to: no.** It touches neither the wear nor `no_way_out`.
- **The fast tier whole** (the push check, `ci.yml`, three shards on Ubuntu and on Windows): all six jobs passed on `a4d3bed1` (run 2032). On Ubuntu: 10,600 passed, 27 skipped and 1 xfailed (4,382 + 3,068 + 3,150). On Windows: 10,597 passed, 30 skipped and 1 xfailed (4,382 + 3,066 + 3,149). Beside `aad5a402`'s run 1966, that is 13 more passed on each, with the same skips and the same xfail. The 13 are this pass's new cases: `test_tack_reading.py` and `test_lateen_whole.py` hold 681 where they held 668, two renamed, and none of the new is in the slow tier.
- **`every_hull`, the slow tier whole, and pace alone,** on `a4d3bed1`, run here before naming it:
  - **`every_hull`:** 1,521 passed (`--slow -m every_hull`), none failed or skipped. Test by test beside `aad5a402`'s: the same 1,521, each in the same state.
  - **The slow tier** (`--slow -m "slow and not pace and not every_hull"`, three shards on three workers): 774 passed and 9 xfailed, none failed or skipped (279 and 4, 250 and 5, 245 and 0). Test by test beside `aad5a402`'s slow tier: the same 783 tests, each in the same state, so the nine xfails are the suite's own nine as before.
  - **Pace, alone** (`--slow -m pace`, nothing else of mine running, 07:12 to 07:21 UTC): 15 passed and 1 failed, the same as on `aad5a402` test by test. The failure is truth 7-159's convoy at 457 ticks a second against the build machine's floor of 500 (481 on `aad5a402`). A clock test, so I ran it again by itself, nothing else of mine running, twice on each of three trees in turn: on `a4d3bed1` 489, then passed; on `aad5a402` 489 and 490, both failing; on the trunk at `39be160c` passed, then 469. It is the build machine's floor, as before, and this hash does not move it.
- **Every pinned long day,** `aad5a402` beside `a4d3bed1`, each run whole and compared line by line: all fifteen are the same, every line's tick, kind and words, and no line is gained. Gate 5b 751 lines, the schooner's 790, the merchant's passage 3,139, the fake captain's 3,151, the naval cruise 2,268, gate 5b in thick weather 474, the intent scenario 2,108, gate 5a 683, the gate day 656 and as a system 292, and the five trials (the station stranger 818, the trade stranger 1,347, the station gale 1,749, the lee shore 1,591, the trade in thick weather 429). They hold 25 wears told "Wore ship" and two given up, "Could not wear: she would not come round." (the naval cruise and the station gale), which is said as before. The wear's end moves no line of them.
- **Today's twenty-two,** seed 7, `aad5a402` beside `a4d3bed1`, every reply, log line, snapshot and graph compared whole. Anchoring is 88 of 88 records byte for byte, and clearing for action 132 of 132. The orders are 109 of 132; 23 move.
  - **22 move in their words alone,** each snapshot and graph byte for byte: the end of the last order, `wear ship`, at its limit, 99 to 108 degrees off. Old: "Could not wear: she came round but would not come to, the wind 100° on the larboard quarter." New: "Could not wear: she came round but would not come to, the wind 100° abaft the larboard beam. 'Box her off' brings her to the wind on this tack and fills her." (B6: short of ten points.)
  - **One moves in her state: the seventy-four in 25 kn by night.** Her wear comes steady on ENE at 4709, and is worn by the rule at her limit (4801), 70 degrees off at 1.7 kn. Her yards are half-way round, most at −25 to −44 degrees where their marks are −60 to −70: the hands were setting her sail, and her come-to braced them at about 0.2 degrees a second.
    - Old: told "Wore ship; braced sharp up on the larboard tack, heading ENE (68°)." at 4801 with her yards left half-way (A1b's untruth). `make all sail` goes on, and 960 s later she is 67.5 degrees off at 7.0 kn.
    - New: her yards are braced on to their marks. As they come sharp up she loses her way (1.7 kn at 4901, 0.9 at 4951) and comes up to 37 degrees off. At 5000, when they are there, she is told "Could not wear: she came round and lies 37° off the wind in irons, with a knot of sternway." No order is named in 25 kn. She lies aback four times in the next eleven minutes, and 960 s on she is 53.5 degrees off at 1.9 kn.
    - **The bracing is her come-to's own.** Her wear on `aad5a402` with no limit follows the same path to 5000, every figure the same. It ends "Wore ship; braced sharp up on the larboard tack, heading ENE (68°)." at 5053, about 63 degrees off with about 1.6 kn of sternway, and by 5400 she makes 9.0 kn. That end is A1's fault in the wear's own end, which asks no headway; it is not at the limit, and I have not touched it. A finding for you.
    - **What I tried, and did not keep:** her come-to handed on past the limit, her head yards following the wind while she was off it. She was never by the wind again with headway. Every 10 s from 5000 to 5700 she lay 33 to 81 degrees off, with never more than 0.4 kn of headway, and the wear was still in hand at 5700. It is not in the hash.
    - **Yours to rule.** The line at 5000 is true, and the bracing is what her come-to does. But in this one case the old limit's cut, her yards left half-way, kept her sailing. A1b's other branch, the words said only when true and her yards left as they are, would keep her as on `aad5a402`, at the cost of the work not finished. I can build either.
- **Your quick check: the heave-to's guard on the trunk.** `2df623fa` merged with today's trunk `a0a79b6c` in scratch, not committed and not pushed. Only `docs/dev/TuningNotes.md` and `tests/conftest.py` conflicted, each side adding its own lists, and I kept both. `tests/test_heave_to_guard.py --slow`, run once with that tree on `PYTHONPATH`: 22 passed in 34 s. Every line of each of the twenty-two files' heave-to, with its tick, and the count of each kind, is as on `2df623fa` alone. No lookout line of 136's gets into it: each ship lies to alone, with no other ship in sight to be told of.
- **Nudge 235:** the xebec probe's fill away, belayed and given again, hove to in a true 2 kn, run on today's trunk `a0a79b6c` in scratch, the test unchanged. As it stands I get your figures: both filled away at 228 s, and the second 142.78 m to windward against 142.60, 0.18 m ahead. With A1's trial (the watch kept off her helm while the work handed on is in hand) the 0.18 m is gone: she ends 1.55 m behind (141.05 m). But she fills away at 219 s, 9 s before the plain order, which the test's time pin refuses. In the test's own air (2.0 m/s, the 3.89 kn) the trial puts her 0.53 m ahead, where she is 0.15 m behind as it stands (217 and 245 s against 217 and 218): A1's failure as before. So the trial serves neither air whole, and I changed nothing.

## The tack reading's small commit is `ead2374c` on `claude/pkg-90-tack-reading`: the wear at her limit by the other road, an order wherever one serves, and the wear's own end (nudges 249, 250 and 251) (2026-12-17, 20:25 UTC)
- **What survived.** The container was not reclaimed: the build tree stood as it was on 12 December, uncommitted. As you asked, I committed it as it stood, `a105b0b9`, and pushed it to `claude/pkg-90-wear-yards` at 19:35 UTC, cancelling the cloud run it started (50139876820). The finished commit is `ead2374c` on it, and `claude/pkg-90-tack-reading` is fast-forwarded from `80326a18` to this report on it: two commits of code (`a105b0b9`, `ead2374c`) and this one of the report, on `80326a18`. The account, with every pin old beside new, is in `docs/dev/TuningNotes.md`, "The wear at her limit, the other road". Nothing under `freesail/physics/` is touched, nor any ship file, scenario or consent file.
- **Nudge 249, the other road.** Worn at her limit with her yards short of their marks, she is told so, the yards are left as they are, and the order that braces them is named: "Wore ship; come to on the larboard tack, heading ENE (68°); twelve of her yards short of sharp up, by up to 43°. 'Brace sharp up' braces them." (for a course, "short of their trim for it ... 'Trim sails' trims them."). `_brace_out` and `bracing_out` are gone. Pins back to `aad5a402`'s figure, old beside new both ways:
  - the brig by the wind in 15 kn: 450 s (`aad5a402`), 472 s braced on (`a4d3bed1`), 450 s now; `brace sharp up` has her yards at their marks 120 s on, 4.44 kn;
  - both tartanes off Groix: 901 s, 912 s, 901 s; the yard-mark assertion now reads them short by 3.9 and 3.6 degrees and at their marks 120 s after the order;
  - B3, the brig worn for SW: 127 s, 320 s, 128 s; the trim assertion now reads `trim sails` named and 5.46 kn 120 s after it.
- **The seventy-four's recipe**, in the notes and as the test's own setup (`seventy_four_to_wear`): `data/ships/seventy-four.yaml`, seed 7, 1805-06-12 at 02:00, the wind N 25 kn steady, her head WNW (292.5) at 5 kn on the starboard tack; `set plain sail`, `trim sails` every 120 s after 300 s, to 900 s; `heave to` 900 s, `fill away` 600 s, `lie a-try` 900 s, `fill away` 600 s; `wear ship` at 3900, `set all sail` at 4500, `make all sail` at 4800. Told at 4801 as above; `brace sharp up` then has her 67.5 degrees off at 9.75 kn 960 s on, least way 0.22 kn (7.02 kn with no order).
- **The wear's own end** (nudge 251, item 2): "Wore ship; braced sharp up on the larboard tack, heading ENE (68°); she has sternway yet." with an eighth of a knot of sternway or more, nothing else added, and never "in irons". It is `{way_yet}` on the wear's own line, set at the come-to's end: a few lines in the same place, so fault 121 is not carried. The seventy-four with her limit made 3000 s, at 5053 with 1.6 kn of sternway, makes 9.47 kn by 5490 as before. Your reader's frigate (tick 1563) and bilander (2131) are on a road not in the tree, and I have not re-run them.
- **An order wherever one serves** (nudge 250, item 2), read from what she has. Come round forward of her new beam: a settee set, `box her off`; her jibs all in, `set the jibs`; her yards short of sharp up for the tack she lies on, `brace sharp up`; else `no_way_out`'s order. Each is said for what it does: closer than her course by the wind "pays her head off and fills her" or "fills her and lets her pay off", by it with no headway "fills her and gives her way". Abaft her beam short of 170 degrees, `box her off` where she has head yards, `set the lug` for a boat.
  - On three roads, every committed ship, her limit at 900, 250 and 400 s, the order named tried from the line on the final code: of 71 given up forward of the beam on twelve ships, it served in 62 (full and by on that tack 600 and 960 s on).
  - By branch: `box her off` for the settee 10 of 14; `set the jibs` 35 of 40; `brace sharp up` 15 of 15; `trim sails` 2 of 2.
  - Named and no order tried served (5): the bilander PS 6 kn 900 s and PS 10 kn 400 s; the topsail and privateer schooners PS 20 kn 250 s; the frigate PJ 25 kn 900 s, with 5.8 kn of sternway.
  - Named where another served (4): the bilander PS 10 and 20 kn 900 s, which came to by herself (`set the jibs` served); the merchant brig PS 20 kn 250 s, 87 degrees off (`box her off`); the frigate PJ 25 kn 250 s (`brace sharp up` or `box her off`).
- **The cases at the limit that name no order** (the trial's 206 given up):
  - she would not come round, 13: the bilander PJ 25 kn 400 s; the cutter PJ 20 kn at 900, 250 and 400 s; the smack PS 15 kn at 900, 250 and 400 s; the seventy-four PS and GP 6 kn 250 s; the sixty-four GP 6 kn 250 s; the three-decker PS 6 kn and GP 6 and 10 kn 250 s;
  - 170 degrees or more abaft her beam, 4: the three-decker GP 6 kn 400 s (170°); the sixty-four PS 6 kn 250 s (179°); the razee PS 6 kn 250 s (175°) and GP 6 kn 250 s (179°);
  - in today's twenty-two, the 45 "she would not come round" of `a4d3bed1` stand as they were.
- **The brig in 20 to 25 kn** (nudge 251, item 3): `set the jibs` is named and serves. `test_the_brig_in_irons_at_her_wears_limit_is_told_the_order_that_serves_her`, her jibs in, her limit 900 s: in 20 kn at 2623, 45 degrees off with 1.4 kn of sternway, 68 degrees off at 6.85 kn 300 s after it; in 25 kn at 2183, 42 degrees off with 2.0 kn of sternway, 68 degrees off at 8.14 kn. Left alone she lies as she was 960 s on. In 25 kn `set plain sail` (her jib alone) and `box her off` left her in irons; `take in the spanker` serves too (6.7 kn).
- **The boats** (nudge 251, item 4): `box her off` is refused a boat, so it is named only where she has head yards; a boat with her lug not set is told "'Set the lug' brings her to the wind on this tack and fills her." All five, at 4801 on the twenty-two's road, were 67 to 68 degrees off at 3.4 to 4.2 kn in 15 kn and 4.8 to 5.7 kn in 25 kn 300 s after it. `test_a_boat_come_round_and_not_come_to_at_her_limit_is_told_to_set_her_lug` (the yawl).
- **Each half of A1's rule alone** (nudge 250, item 1), real ships both: the hermaphrodite brig off Groix road, her limit 400 s. In 20 kn, 1.85 kn of headway 49 degrees off, closer than her course by it; in 14 kn, by the wind 76 degrees off with 0.26 kn. Each fails with its own check taken out ("Wore ship; come to on the larboard tack"), and not with the other's. `brace sharp up` is named and serves each, 8.58 and 6.37 kn. `test_each_half_of_the_wears_limit_rule_holds_alone`.
- **The small words:** her way to the nearest quarter knot (0.29 kn "a quarter knot"; the topsail schooner's and the guarda-costa's pins move so); one join, a semicolon before her watch's cast and a full stop before an order (`with_the_way_out`, for both lines); the `HELD_ABACK_WORDS` comment says "by the stern". The guarda-costa's line names `set the jibs` where it named `set plain sail` (the same sail, her jib, set the same tick for tick); the topsail schooner's keeps `set plain sail`, "fills her and lets her pay off".
- **Today's twenty-two** on a frozen copy of the tree, every record compared whole, beside `a4d3bed1` and beside the trunk at `39be160c` (this branch's base; package 136's lookout code is in neither). Anchoring 88 of 88 and clearing for action 132 of 132 byte for byte against both. The orders: 109 of 132 against `a4d3bed1` (23 move), 107 against the trunk (25 move), one line each:
  - the five boats in 15 and 25 kn by day and night (20): `box her off` becomes `set the lug` (the trunk: "she would not come round");
  - the seventy-four in 25 kn by night: told at 4801 with twelve yards short and `brace sharp up` named (`a4d3bed1`: no end in the record; the trunk: "she would not come round");
  - the sixty-four in 25 kn by night and by day, at 4671 and 4643: "...; she has sternway yet." added;
  - against the trunk only, the three-decker in 8 kn by night and day: `a4d3bed1`'s B6 line, unchanged since.
  - Every snapshot and graph of a moved record is byte for byte, but the seventy-four's against `a4d3bed1`: her yards are left where `a4d3bed1` braced them on.
- **The pinned long days,** each whole, line by line, against `a4d3bed1` and against the trunk: thirteen of fifteen the same. Two move one line each, the own end with sternway, and nothing else (run on `a105b0b9`'s tree; `ead2374c` changes only the clause no record reached): the station gale at 36704 and the lee shore at 8346, each "Wore ship; braced sharp up ..." now ending "; she has sternway yet.". No line pin holds either. The station gale's log digest is pinned and moves with its one text, measured: `TRIAL_STATION_GALE_DIGEST` e33d489c0666e887 on `a4d3bed1` and the trunk, ae39c66eeca93425 now, the same 1749 lines at the same ticks (it passes alone on `ead2374c`, 2 min 45 s). The lee shore's digest is not asserted; its 1591 lines and states hold.
- **The wear's tests.** `tests/test_tack_reading.py` whole with `--slow`, and the fast and slow tiers of the seven other files that pin a wear's line or its order (`test_anchor_words`, `test_captain_trials`, `test_evolutions`, `test_lateen_whole`, `test_rig_words`, `test_settee`, `test_ships`): on `a105b0b9` the fast tier 969 of 972 passed and the slow tier 54 of 55, and on `ead2374c` the four failing pass: the three below, unmoved, and the station gale's digest, moved as above. A first draft also said "; she has no way on her yet" under an eighth of a knot. Only `test_evolutions.py`'s harness reached it, which turns her with no water under her, her way 0. Three pins moved there and I dropped the clause, so they keep their lines; no record of the twenty-two or the long days had reached it. ruff check and format clean. The four new road tests over 5 s are in the slow list: the two halves 5.4 and 5.9 s, the brig 6.0 and 6.7 s. No whole tiers, as you said: the cloud runs once on the staged tree.
- **Next:** the words hash's tiers (`0e84ea76`), then the heave-to's (`2df623fa`), on the bases they have, from their held queues.

## The tack reading with the trunk merged is `49f9aa71` on `claude/pkg-90-tack-reading` (nudge 254) (2026-12-17, 20:50 UTC)
- **The merge.** `49f9aa71` merges the trunk at `6110670c` into `62c6a2a4` (`ead2374c` and its report); `a105b0b9` and `ead2374c` are as they were. Two files conflicted:
  - `tests/conftest.py`: both slow lists whole, the trunk's first (package 136's truths, 7-880 to 7-899), then the wear's four.
  - `docs/dev/TuningNotes.md`: both sides whole, the trunk's first (package 135, step 1b), then the tack reading's five sections. Against each parent no line is lost, and no section heading stands twice.
  - Auto-merged and read: `tests/test_captain_trials.py` (136 moves the stranger and trade trials' pins; the station gale's is the wear's).
- **On the merged tree,** before committing it: `tests/test_tack_reading.py` and the seven files that pin a wear (`test_anchor_words`, `test_captain_trials`, `test_evolutions`, `test_lateen_whole`, `test_rig_words`, `test_settee`, `test_ships`): the fast tier 973 passed and the slow 55 passed, none failed or skipped. ruff check and format clean.
- **The station gale's digest** is ae39c66eeca93425 on the merged tree, as on `ead2374c`, and passes there: 136 adds no line to the gale. The three figures: the trunk's e33d489c0666e887 (its pin, unmoved by 136); mine without 136 ae39c66eeca93425; merged ae39c66eeca93425. They differ by the one line at 36704, the wear's own end with "; she has sternway yet". The lee shore passes there too (its 1591 lines and states; its digest is not asserted).
- **Today's twenty-two on the merged tree** beside `ead2374c`'s run (mine without 136):
  - The orders 132 of 132 and clearing for action 132 of 132 byte for byte.
  - Anchoring 58 of 88. **The other 30 are moved by 136 and not by the wear:** each gains one line of 136's lookout (`lookout.towards`) and nothing else, no line lost, every snapshot and boat byte for byte. In `come`, `veer_before` and `veer_after` for nine ships, "The cutter on the larboard quarter bears down on us." (the brig, the cutter and the frigate at +240 s; the hermaphrodite brig, the privateer schooner, the razee and the topsail schooner at +300; the seventy-four and the sixty-four at +180). In `under_way` for three, "The cutter on the starboard bow bears down on us." (the bilander +4080, the merchant brig +4020, the smack +3960). Without 136, anchoring is 88 of 88 against `a4d3bed1` and against the trunk at `39be160c`.
- **Staging:** I cancel any cloud run the push of `49f9aa71` and this report starts. The run on the staged tree is yours.
- **Next:** the words hash's slow tier and pace (`0e84ea76`), held for this merge and now resumed; then the heave-to's (`2df623fa`). Each gets the trunk merged as the last act before it is named, as you asked.

## The bilander's case pinned on `49f9aa71`: one test on `claude/pkg-90-tack-reading` (nudge 255) (2026-12-17, 21:37 UTC)
- `test_the_bilander_in_irons_at_her_wears_limit_is_told_to_box_her_off_for_her_settee` in `tests/test_tack_reading.py`, the test alone and this line: the committed bilander by the wind in 20 kn, worn with her limit made 400 s, lies in irons at 1355, 58 degrees off with 1.15 kn of sternway, her main settee set, and is told "'Box her off' pays her head off and fills her."; it has her 75.7 degrees off at 3.99 kn 600 s on. With the settee's rule taken out (scripts.py's `if head_yards and settees(ship)`, her settee hidden only while the order is chosen) she is told `set the jibs` and the test fails; `set the jibs` leaves her in irons, 55.6 degrees off with sternway 600 s on, as the test also shows. Run with that file alone, as you asked: as built its fast tier passes; with the rule cut only this test fails. 4.97 s beside the heave-to's slow tier on four workers, so it stays in the fast tier.
- The words' slow tier on `0e84ea76` is stopped (it was in its first of three shards); the heave-to's slow tier and pace on `2df623fa` run in the gap, and the trunk is merged into it as its last act before it is named.

## The polacre's heave-to (nudge 187): neither of your two rules holds 25 kn; her sails reefed first, with both levers, hold all three winds on both files; nothing built, for your frame (2026-12-11, 02:49 UTC)

- **Where:** `claude/pkg-90-heave-to`, from the trunk `3cf4054b`. This section is the branch's only change.
  - Nothing is built in the engine. The owner's word is "commit nothing until the lead frames the rule", and your nudge says to stop if nothing holds all three winds.
- **The answer:**
  - Neither (1) nor (2) holds 25 kn on either file, nor 15 kn. Both hold 8 kn only, and (2) not even that.
  - One road holds all three winds on both files, her head steady within about 3°, but only once she is reefed. It goes beyond your two rules:
    - the backed main topsail close-reefed;
    - the fore lateen reefed and held at the kept driver's trim;
    - the main staysail set flat.
  - Reefed by her hands' own order, the reefs take 398 to 768 s. While they are being taken she is out of the band, so truth 12's road from plain sail cannot hold at +300 s if the heave-to does the reefing.
  - That, and the figures, are yours to frame.
- **The measure** is truth 7-722's own, read against truth 12's band:
  - seed 7; her head 292.5° at 5 kn; plain sail braced sharp up on the starboard tack; then `heave to`;
  - her speed through the water (`ship.dyn.speed`, her leeway in it) at +300 s, and its most over the 600 s after;
  - her head off the wind over those 600 s; she must be hove to and never aback;
  - the band: under 1.6 kn at both readings, and 45° to 65° off;
  - both her files as her builder filed them at `e9ea7836` (`polacre.yaml`, `polacre-of-war.yaml`), in 8, 15 and 25 kn.
- **How the rules were put in:**
  - The engine's code is the trunk's (`freesail/`, `data/` and `tests/` are the same at `3cf4054b`).
  - A harness in scratch puts each rule in when the heave-to lays her to, and again after each second's tending (`tend_lying_to`).
  - Her helm and her mizen's sheets stay hers, worked as now.
- **How to read a cell:** her speed at +300 s / its most, in knots, then her head off the wind, least to most. **IN** marks a cell inside the band.

### Your two rules

| | 8 kn | 15 kn | 25 kn |
|---|---|---|---|
| as she lies now, trader | **IN** 0.85/1.12, 57–63° | 1.74/1.96, 55–61° | 2.96/2.95, 55–57° |
| as she lies now, war | **IN** 0.97/1.20, 57–62° | 1.98/2.08, 56–61° | 3.03/3.02, 56–57° |
| (1) fore lateen brailed up, main staysail set; trader | **IN** 0.46/0.77, 46–56° | 0.93/1.38, 46–83° | 1.72/1.72, 85–86° |
| (1), war | **IN** 0.46/0.84, 46–57° | 1.09/1.40, 48–83° | 1.77/1.77, 85–86° |
| (2) fore lateen eased a quarter of the way, mizen flat; trader | 0.44/1.04, 28–64° | 1.04/1.46, 55–72° | 1.39/1.97, 49–80° |
| (2), a quarter, war | 0.57/1.09, 29–64° | 1.28/1.49, 55–73° | 1.88/2.04, 48–80° |

- **(1):** the main staysail (48 m², on the main stay) is sheeted flat on the lee, its sheet at its floor.
  - In 25 kn she lies beam on, at 85°. On the trader the 1.72 kn is 1.36 kn of sternway and 1.06 kn of leeway.
  - In 15 kn she falls off to 83°.
  - Without the staysail it is worse: 72–85° in 15 kn, and 87° in 25 kn (trader).
- **(2):** the fore lateen is eased from the kept driver's trim (`HOVE_TO_DRIVER_APPARENT`, six points) toward right off, by 0.15, 0.25, 0.35, 0.5 and 0.75 of the way. The mizen is hauled to its sheet's floor. No part holds 15 or 25 kn on either file:
  - 0.15: 48–71° in 15 kn (1.45 and 1.50 at the most); 38–82° in 25 kn (2.06 and 2.14);
  - 0.5: 70–78° in 15 kn; 64–83° in 25 kn (1.96 and 2.02);
  - 0.75: 82–83° in 15 kn; 75–90° in 25 kn.
  - In 8 kn the flat mizen brings her up to 28° or 29° in every part.
  - With her helm also held hard a-lee (0.5 and 0.75): still none.

### What else I tried; none holds all three

- **The fore lateen at the kept driver's trim with the main staysail set flat:**
  - **IN** in 15 kn on both files (0.91/1.23 and 1.08/1.27, 45–61°);
  - out in 8 kn by under a degree (44.8° and 43.9° at the least);
  - out in 25 kn (1.52/1.75, 36–71°; 1.20/1.82, 38–72°).
- **The fore lateen's sheet tended on her way,** eased while she makes more than half a knot and hauled as she falls short:
  - it never eased, because in 25 kn her way is leeway, not headway: on the trader's mean, headway -0.36 kn and leeway -1.14 kn;
  - tended on her headway instead, she hunted: 41° to 121° off, 3.2 to 4.1 kn at the most.
- **The fore lateen's sheet held between the driver's trim and the trim she had braced sharp up,** in 25 kn:
  - a fifth to a half of the way: she wanders, 38–77°, 2.16 to 2.90 kn at the most;
  - 0.7 of the way: she is steady at 50–64° but too fast (2.39/2.61 and 2.65/2.67).
- **Her jibs taken in or eased, with any of these:** she comes head to wind in 8 kn (0° to 9° at the least), and in 15 and 25 kn she falls off past the band, to between 80° and 180° at the most.
- **Her helm:** in 15 and 25 kn, as she lies now, it already stands at 22° to 25° a-lee, against its 25° stop. Held there, it changes nothing.

### The cause, measured

This replaces the guess in my 90fa607a section on `claude/pkg-90-anchor-words` ("With her fore lateen drawing less, nothing forward holds her head up..."), which was not measured.

- **As she lies now, in 25 kn:**
  - she forereaches 2.77 kn, with 0.98 kn of leeway;
  - her helm is at its stop a-lee, so nothing is left to hold her head down.
- **With the fore lateen's drive taken away, brailed or eased:**
  - her backed main topsail (89 m²) puts her astern, 1.36 to 1.41 kn on the trader's mean;
  - with sternway she falls off, to 65–86°.
- **What the reefs change:**
  - the topsail's push astern is less, and so is the lateen's drive ahead;
  - she lies with her headway near nothing (-0.45 to +0.80 kn, mean 0.0 in 25 kn);
  - her helm works between -2° and 20°, off its stop;
  - her speed is then her leeway, about 1.1 kn.

### Her sails reefed, with both levers: all three winds, on both files

- **The road:**
  - the backed main topsail close-reefed: three of its three bands, 89 m² to 35.6 m² (`square`, a fifth a band);
  - the fore lateen reefed by its one band, 141 m² to 105.75 m² (`lateen`, a quarter a band), and held at the kept driver's trim, the trim the heave-to now gives every driver;
  - the main staysail set, sheeted flat on the lee.
- **Measured two ways:**
  - the reefs put in at once when she is laid to (a shortcut in the harness);
  - the reefs taken by her hands' own order, `close reef the main topsail and the fore lateen`, before `heave to`. They took 398 to 768 s.

| | 8 kn | 15 kn | 25 kn |
|---|---|---|---|
| reefed at once, trader | **IN** 0.81/0.80, 52–55° | **IN** 1.01/1.00, 53–54° | **IN** 1.30/1.29, 53–55° |
| reefed at once, war | **IN** 0.78/0.78, 53–55° | **IN** 0.98/0.98, 54–55° | **IN** 1.31/1.31, 53–55° |
| reefed by order first, trader | **IN** 0.79/0.78, 52–55° | **IN** 0.99/0.99, 53–54° | **IN** 1.29/1.28, 53–55° |
| reefed by order first, war | **IN** 0.76/0.76, 53–55° | **IN** 0.97/0.97, 54–55° | **IN** 1.31/1.31, 53–55° |
| reefs ordered just after `heave to`, trader | 0.44/0.78, 48–67° | 0.92/1.99, 45–80° | 1.51/2.86, 37–71° |
| reefs ordered just after `heave to`, war | **IN** 0.42/0.54, 51–61° | 1.09/1.75, 48–78° | 1.18/2.52, 38–72° |

- **Reefs ordered after `heave to` fail.** While her hands reef, the topsail is clewed down and the fore lateen brailed in for its points, as her log says, and she is out of the band in that time.
  - The hands are short, too. On the trader: "Not hands enough on deck to reef the foresail; the hands are heaving to."
- **Each part is needed** (reefs put in at once):
  - the topsail two reefs, not three: **IN** in all three winds on both files, nearer the edge (1.28/1.45 and 1.40/1.49, 49–58° in 25 kn);
  - one reef: the war is out in 25 kn (1.60/1.63);
  - three reefs without the staysail: out in 25 kn (65.5° and 65.9° at the most);
  - the reefs and the staysail, with the fore lateen left as she had it braced up: she forereaches 2.1 to 2.3 kn in 15 kn. In 25 kn she makes 4.7 kn and more, and pays off before the wind;
  - the reefs alone: 1.85 to 2.06 kn in 15 kn, and 3.2 kn in 25 kn;
  - the fore lateen brailed up instead, with two reefs and the staysail: 1.30/1.55, 52–80° in 25 kn (trader).

### What a rule would need from you

- **Its reach:**
  - it reaches no committed ship. Of the 22 committed files, none has a whole lateen forward of the yards she backs;
  - the tartanes' lateens are on the backed yards' mast and abaft it, so their heave-to is unmoved;
  - only her two files are reached.
- **It goes beyond your two rules:** it adds reefs, and it uses (1)'s staysail and (2)'s eased sheet together.
- **Where the reefs are taken:**
  - (a) by the heave-to itself, as part of its work: measured above, she is out of the band while they go in, and they take longer than +300 s;
  - (b) before the heave-to, as a ship is reefed before she lies to in a blow: truth 12's road would then give the reef order first.
  - Either changes how truth 12 is read in 25 kn, and the truth is not mine to loosen.
- **JUDGEMENT figures:**
  - the topsail's reefs: three measured, two holds narrower;
  - the fore lateen's reefs: one, all it has;
  - the driver's trim: the engine's own, unchanged;
  - whether she reefs in every wind or only above some wind. Without reefs she holds 8 kn as she lies now, and 15 kn with the fore lateen at the driver's trim and the staysail set; 25 kn needs the reefs. A rule by wind would need a wind figure, also JUDGEMENT.
- **How her rule is chosen:** by what her file has (reef bands on the backed topsail and the fore lateen, a lying-to staysail), as you framed it, or by a habit word in the file through her builder. Both her files have all three.
- **Words:** to name her sails truly, e.g. "Hove to under a close-reefed main topsail, the fore lateen reefed and eased, the main staysail set."
- **P-5 stays whole:** the fore lateen is 141 m², reefed by its own band only while she lies to.
- **Or the owner's three choices, as before (P-7):**
  - keep her as she lies;
  - ease the fore lateen by the kept driver's rule;
  - shorten the lead again.
- **On your word I build it on this branch:**
  - the heave-to's rule for the rig, and its words;
  - the tests: both files in three winds against truth 12's band, the tartanes unmoved, and every committed file's heave-to byte for byte;
  - the notes in `docs/dev/TuningNotes.md`, the twenty-two proof and the pins;
  - then a report under a later heading.

## The polacre's lying-to canvas is `f85ca580` on `claude/pkg-90-heave-to`: `heave to` alone lays her to under it, by the wind (2026-12-11, 04:41 UTC)
- **The hash** is one commit on this branch, on the trunk at `dfec69db` (docs only since `56b8ab30`); this report is the one commit after it. It builds nudge 188's road. The account, with every measure, is in `docs/dev/TuningNotes.md`, "The polacre's lying-to canvas". Every figure is JUDGEMENT. P-5 is whole, and nothing under `freesail/physics/` is touched.
- **Her lying-to canvas, by the rule for her rig** (item 1). The rule reaches a ship with a whole lateen set forward of the yards she lays to the mast. Today that is her two files and the lead's probe; no committed file, and a guard over every committed file, marked `every_hull`, says so. Her canvas:
  - the backed main topsail close reefed;
  - the fore lateen reefed by its band, its sheet held at the kept driver's trim;
  - her main staysail (the file's `lying-to staysails`) set flat on the lee, none at or above the storm line.
- **`heave to` alone serves** (item 2). Given under more than her canvas, the heave-to orders her reefs itself, with the hands each reef's own order would have, and waits behind them holding none.
  - It says one line, in place of the reefs' own: "Hands to close-reef the main topsail and reef the foresail in turn, to heave to under her lying-to canvas; she is laid to when they are done, her main staysail set." The words "in turn" are said only where a reef waits.
  - Short of hands, a reef waits its turn or calls all hands, as its own order does. No line is left saying a thing was not done.
  - When they are in, she is laid to under the canvas, and her line names it: "Hove to on the starboard tack, main topsail close reefed to the mast, foresail reefed, main staysail set, helm a-lee."
  - Reefed beforehand, it is the short evolution. `belay that` takes off the reefs and the heave-to together. A heave-to the runner would refuse starts no reef: `Runner.refusal` reads start's own refusals, with nothing started.
  - It takes the time it takes. The trader's sixteen take 13 to 15 minutes with all hands in 12 to 20 kn, and 18 to 30 minutes with the watch alone.
  - Under her canvas she is said hove to by her way through the water under 1.5 kn. Said when her way was no longer falling, as before, she was said hove to above the band in 25 to 35 kn.
- **By the wind** (item 3): from 11 kn of mean wind, the game's moderate breeze; under it she heaves to as before, unreefed. Measured on both files, `heave to` alone from plain sail, all hands by day:
  - 8, 12, 15, 20 and 25 kn: inside the band when "Hove to" is said (1.39 to 1.44 kn, 53.6° to 56.0° off) and over the 900 s after it. The same with her watch alone, by day and by night.
  - 30 kn: inside on both. 35 kn: the trader inside; the polacre of war said hove to at the heave-to's limit at 1.93 kn, out. Recorded as what she does.
- **Put to you: a hole just under the line, in her own truth's reading only.** Unreefed in 9.5 to 10.9 kn on the polacre of war and 10.5 to 10.9 kn on the trader (with her watch alone, from 9.5 kn on the trader and 10 kn on the polacre of war), "Hove to" is said at 1.62 to 1.87 kn. She is under 1.6 kn 9 s to 49 s later.
  - Truth 12's own reading, from the order, holds there on both files (at most 1.55 kn, 49° to 62° off). So the band holds at every wind from 8 to 30 kn. What does not hold, in the knot and a half just under the line, is "inside the band by the time it says hove to".
  - Two lines were measured and not taken. **7 kn, the game's gentle breeze**, leaves no hole anywhere: she reefs to heave to in a gentle breeze, though, 8 to 16 minutes where she takes under 3 unreefed, against your word that in light airs she is not reefed for it. **8.5 kn** leaves no hole either, but is no figure the game has.
  - Kept: 11 kn. The road back to either is one figure, `LYING_TO_CANVAS_KN`; yours to rule.
- **Truth 12 is not loosened** (item 4). Her rows are her builder's. The figures for both are in the notes:
  - her row's road, reefed first where the wind calls for it: inside the band from the heave-to's order at 12 to 30 kn on both files and 35 kn on the trader;
  - her own truth, `heave to` alone from plain sail, inside the band by the time she is said hove to, with the time: 144, 758, 821, 917 and 1,018 s on the trader, and 146, 602, 653, 737 and 828 s on the polacre of war, in 8, 12, 15, 20 and 25 kn.
  - The lead's probe is not of her lines and never lies in the band (75° to 83° off in 8 kn as she lay before). Its nine new tests read what the evolution does and says.
- **Filling away** (item 5) puts nothing back, as it sets no course it hauled up. Its line says what she is left under: "…; her lying-to canvas still on her, main topsail close reefed, foresail reefed and main staysail set."
- **Hove to under too much sail by another road** (item 6): where she forereaches out of her lie under more than her canvas in a wind that wants it, her watch says so once, as fault 80's line does, and names the order that serves: "She forereaches at two knots, lying to under more sail than her lying-to canvas, her main topsail and foresail not reefed. 'Heave to' takes the reefs in and lays her to again under it." `heave to` is taken while she lies so, and lays her to again under her canvas.
  - Measured with the wind risen to 15, 20 and 25 kn after she hove to in 8 kn: the line is said, and `heave to` lays her to again inside the band on both files.
  - With a reef shaken out under her canvas, she stays under 1.5 kn on her files, and nothing is said.
- **Pins moved, old beside new** (in the notes): eight polacre-probe tests in `tests/test_lateen_whole.py` that heave her to and work from her lie now wait until she lies to, since in 15 kn she reefs first (986 s, where 182 s). Five of them still passed at 400 s, from another premise. The fill-away's line in one, and its sheet's pin in another, are pinned to the new road. `EVERY_HULL_TESTS` takes the guard.
- **Owed with the hash** (item 7):
  - **Today's twenty-two, byte for byte:** beside the trunk's, every reply and line and every snapshot's and graph's digest: anchoring 88 of 88, clearing for action 132 of 132, the heave-to sequence 132 of 132. The rule reaches none of them.
  - **The pins:** every test file that builds the probe or heaves her to, `--slow` (fifteen files: `test_lateen_whole`, `test_lying_to_canvas`, `test_lying_to`, `test_evolutions`, `test_probes_90`, `test_tartane` and nine more), 2,880 passed; the truths of the heave-to, the lie, filling away and the polacre in `test_known_truths.py`, 19 passed and 1 xfailed, the suite's own. The tiers on the hash come under a later heading.
- **The polacre's gate** waits on this and on the tack reading. The tack reading's choice (nudges 195, 198 and 200) is measuring now, and its hash moves to the reading by the wind; it is reported on `claude/pkg-90-tack-reading`.

## The polacre's heave-to, with the trunk merged, is `0a0da405` on `claude/pkg-90-heave-to`: said by her way in every wind, and her canvas's reefs and fault 79's lateens each waited for where it applies (nudges 202 and 221) (2026-12-11, 20:48 UTC)
- **The hash** is `0a0da405`, the trunk (`39be160c`, the anchor words merged at `08e530ec`) merged once into the branch, as nudge 221 asked, on three commits after `b3e4c64d` (`f85ca580` and its report): `16ed78cc`, the heave-to said by her way; `f645affc`, a mend its push check called for; and the merge, with the resolution you asked for and its test. This report is the one after it. The accounts, with every measure, are in `docs/dev/TuningNotes.md`, "Package 90, her heave-to said by her way in every wind" and "Package 90, the heave-to with the trunk merged". Every figure is JUDGEMENT. P-5 is whole, and nothing under `freesail/physics/` is touched.
- **As you ruled:** for her rig (a whole lateen set forward of the yards she lays to the mast; her two files and the lead's probe, no committed file), "Hove to" is said by her way through the water under 1.5 kn, in every wind, under her canvas or not. `LYING_TO_CANVAS_KN` (11 kn) is kept. Every other ship's "Hove to" is said as before.
- **Built with one more piece, and why.** The speed rule alone made the hole wider, not closed.
  - Unreefed, the heave-to's own tending does not luff her for the way she carries, since it is bringing her to. So she settled at 1.52 to 1.74 kn and never came under 1.5. She was said hove to only at the heave-to's limit (600 s): the trader from 10 kn by day and 9.5 kn by night, the polacre of war from 9 kn. Truth 12's five-minute reading fell out of the band there (1.60 to 1.74 kn).
  - On `f85ca580` the watch took her at the line and luffed her, a point a knot, and she came under 1.5 kn within a minute.
  - So once her way is no longer falling (the moment `f85ca580` said her hove to and handed her to the watch), the heave-to luffs her for her way as the watch does, and says her hove to when she is under 1.5 kn.
  - Luffed from the start of her swing instead, she was said hove to at about a knot, but lay 74° to 75° off the wind, out of the band. Measured, not taken.
- **Measured as built** (truth 7-722's road; both files; 8 to 35 kn; all hands by day and her watch alone by night; 104 runs, and `f85ca580` beside it the same way):
  - **Under the line, 8 to 10.9 kn, the hole is closed.** Said hove to at 1.32 to 1.44 kn, 48.9° to 56.5° off, 140 to 399 s from the order, and inside the band over the 900 s after (at most 1.50 kn). On `f85ca580`, 1.40 to 1.87 kn. The line comes 3 to 58 s later, where she came under the band in the watch's hands before. In 8 kn it moves by 3 and 4 s (her way now read through the water, as under her canvas): **her truth's times in 8 kn, 144 s and 146 s in `f85ca580`'s report, are 147 s and 150 s now**, for her builder.
  - **Under her canvas, 11 to 30 kn:** 39 of 40 lines are said at the same second as on `f85ca580`, at 1.39 to 1.48 kn. The one that moves is the polacre of war with her watch alone by night in 30 kn, 22 s sooner (1.41 kn where 1.47).
  - **35 kn,** all eight move. The trader is inside, said hove to 2 to 278 s sooner. The polacre of war is at the heave-to's limit as before: with all hands at 1.83 and 1.84 kn where it was 1.93, out, as you accepted; with her watch alone at 1.57 kn where it was 1.66, inside now.
  - **Truth 12's reading, five minutes from the order,** is inside at every wind under the line on both files but one case, unmoved by this hash: the trader with her watch alone by night in 10.9 kn reads 1.93 kn at 300 s, on `f85ca580` and now. She is still being brought to then, and is said hove to at 399 s at 1.32 kn. Two cases out before are inside now (9.5 and 10.5 kn, the same call: 1.61 and 1.68 kn before, 1.58 and 1.56 now).
- **The mend, `f645affc`.** `16ed78cc`'s push check failed on both systems: 55 tests of the fast tier, every one `TypeError: ... start() got an unexpected keyword argument 'say_wait'` (`test_primer.py`'s orders blocks and its runner of end states, `test_orders.py`'s table, refusal and ship-subject tests, `test_found_on_the_way_85.py`'s gybe).
  - **The cause came in with `f85ca580`, my lying-to canvas (nudge 188), not with `16ed78cc`:** it passed `say_wait` to the runner for every ship's order (tack, wear, heave to and the rest), where only her lying-to canvas needs it. The stand-in runners of the tests (`InstantRunner`, `FakeRunner`) take the old form, `start(ship, evolution, subject, params)`, and refuse the keyword. `f85ca580`'s own push check was cancelled and never ran, and the pins I ran on it and on `16ed78cc` were the fifteen files of her heave-to, not those; so I missed it twice.
  - **Mended at the cause,** in `freesail/orders/verbs.py` (`_ship_evolution`): the keyword is passed only where her lying-to canvas comes first, as a sail's order passes it only where a sail is taken in first, and as ground tackle took the runner's wait line back (`0d18e1df`). The game's runner says the wait unless told not to, so no ship's line, tick or word moves: the call is the same in every case the game makes. No test moves.
  - **Checked here** before pushing: the three files that failed, 1,838 passed.
- **The merge, `0a0da405`.** Two hunks of `freesail/evolutions/scripts.py` conflicted, both in `HeaveToScript`, as her builder found: her lying-to canvas beside fault 79's mend. Both waits stand, as you said.
  - **The fields:** both sides' kept (`canvas`, `by_way` and `luffing`; `lateens_awaited_said`).
  - **What the heave-to waits behind (`_awaited`):** an all-lateen hull with none set waits for her whole lateens going up (fault 79, as merged), and for her canvas's reefs too if any were in hand; every other hull as on the branch: her canvas's reefs, and for a square rig the sails she lies to under going up. Her canvas reaches no all-lateen hull (it wants yards to lay to the mast), so on every ship the wait is one side's, and the same as on that side. `lateens_awaited_said` is read from the lateens it waits for, not from her canvas's reefs. The tartanes' fault 79 truths are the trunk's, unchanged, and pass.
  - **The test** (`test_lying_to_canvas.py::test_a_heave_to_given_as_she_weighs_waits_for_her_reefs_where_wanted_and_lies_to`), fault 79's harness on the polacre probe: from her anchor in Groix road by night, `get under way`, `heave to` 30 s after she is aweigh, her lateens set 5 s on. In 8 kn it waits behind the weighing and lays her to under her main topsail, 101 s after it begins. In 15 and 25 kn its one line says her canvas's reef is taken in turn; it waits for the reef and lays her to under her canvas, her fore lateen set meanwhile and eased: 239 s and 132 s after it begins, 73° off at 1.2 kn and 61° off at 1.0 kn of sternway ten minutes on. Fault 79's wait and words are not hers. On `f645affc` the same, line for line; on the trunk, with no canvas, it fails in 15 and 25 kn, the wind on the beam. In `SLOW_TESTS` (5.9 to 8.9 s each).
  - **Found, not mended, yours to rule:** with nothing given after the heave-to she lies to as she weighed, under her topsail and jib, her lateens furled, and her canvas names her fore lateen. In 15 kn she is said hove to at the heave-to's limit and lies 90° off with 1.4 kn of sternway ten minutes later; in 25 kn it fails 600 s on, the wind on the beam, naming `wear ship`. The same before the merge. Her canvas waits for its reefs alone, as you said; whether it should wait for her fore lateen going up, or refuse her with it furled as fault 79 refuses an all-lateen hull, is yours.
  - **The notes and the report** conflicted where each side added its sections at the end: both kept, the trunk's first.
  - **Checked before pushing,** on the merge, `--slow`: the fifteen files that build the probe or heave her to and `test_anchor_words.py`, 2,927 passed; the heave-to, lie, filling-away and polacre truths, 19 passed and 1 xfailed (the suite's own).
- **Today's twenty-two:** seed 7, `0a0da405` beside the trunk at `39be160c`, every reply, log line, snapshot and graph compared whole. Anchoring is 88 of 88 records byte for byte. The heave-to sequence (heave to, fill away, lie a-try, fill away, wear ship, set all sail, make all sail; 8, 15 and 25 kn, noon and 02:00) is 132 of 132, and clearing for action 132 of 132. Before the merge, `16ed78cc`'s code beside `b37b133a` was the same, 352 of 352. No committed file has her rig (the canvas rule's guard, `every_hull`).
- **The pins:** none move. On `16ed78cc`, `--slow`: the fifteen files that build the lead's probe or heave her to, 2,880 passed, as on `f85ca580`; the heave-to, lie, filling-away and polacre truths in `test_known_truths.py`, 19 passed and 1 xfailed (the suite's own), as on `f85ca580`. Her builder's truth 7-722 is on her branch: its 8 kn times move by 3 and 4 s, above.
- **The fast tier whole** (the push check, `ci.yml`, three shards on Ubuntu and on Windows): all six jobs passed on `0a0da405` (run 1965). On Ubuntu: 10,575 passed, 27 skipped and 1 xfailed (4,221 + 3,319 + 3,035). On Windows: 10,572 passed, 30 skipped and 1 xfailed (4,220 + 3,319 + 3,033). The skips belong to the check's runners. 19 want a browser for Playwright: `test_harbour.py` 12, `test_pictures.py` 2, and `test_ship_gl.py` 5 (package 135's, which the trunk brings). 8 read `f5be9110`, which the check's clone does not hold (the hull tests). On Windows, 3 more have bash as their launcher (`test_downloads.py`). The trunk's own six-job check on its staged tree (run 1956, `51d52248`, whose `freesail/`, `data/`, `client/` and `tests/` are `08e530ec`'s) has the same skips, file by file, and the same xfail: 10,566 passed on Ubuntu, 10,563 on Windows. This branch's 9 more are its own tests.
- **`every_hull` and the slow tier whole, and pace alone,** on `0a0da405`, run here before naming it:
  - **`every_hull`:** 1,521 passed (`--slow -m every_hull`), none failed or skipped. `d78f9999` had 1,520; the one more is this branch's guard over every committed file.
  - **The slow tier** (`--slow -m "slow and not pace and not every_hull"`, three shards): 777 passed and 9 xfailed, none failed or skipped (273 and 1, 269 and 7, 235 and 1). The nine xfails are the suite's own, the same nine as on `d78f9999`: truths 3, 24, 26 and 31 on the frigate's bowlines sweep, 28 on her lying a-try, 11 on the wear's leeway, 18 on her plain sail's times, 7b-100's old reading, and the catalogue's backing and filling. Test by test beside `d78f9999`'s slow tier (759): every test of it is here, in the same state, and 27 are new. 24 are the trunk's: `test_ship_gl.py` 13, `test_ship_gl_depth.py` 7 and `test_view_payload.py` 4, files `d78f9999` does not hold and `39be160c` does; the browser here draws them, and all pass. 3 are this merge's own: the polacre's heave-to given as she weighs, in 8, 15 and 25 kn (`test_lying_to_canvas.py`).
  - **Pace, alone** (`--slow -m pace`, nothing else of mine running): 12 passed and 4 failed, the floors of the build machine: truth 51's starter 434 ticks a second against 500, the day under systems 430, the gates' day with the region loaded 396, and truth 7-159's convoy 399. On `d78f9999` the same four failed (443, 431, 426 and 374) and truth 7-196's crewed seventy-four with them (58 against 60); it passes here. On `f645affc`, before the merge, the same four failed and the seventy-four passed.
- **Every pinned long day,** the trunk (run on `1c769662`, whose `freesail/` and `data/` are `39be160c`'s) beside `0a0da405`, each run whole and compared line by line: all fifteen are the same, every line's tick, kind and words: gate 5b 751 lines, the schooner's 790, the merchant's passage 3,139, the fake captain's 3,151 (the four at the trunk's new pins), the naval cruise 2,268, gate 5b in thick weather 474, the intent scenario 2,108, gate 5a 683, the gate day 656 and as a system 292, and the five trials (the station stranger 818, the trade stranger 1,347, the station gale 1,749, the lee shore 1,591, the trade in thick weather 429). None moves, and no line is gained.
- **Before the merge,** `f645affc` had its tiers whole too: the push check's six jobs passed (10,568 passed, 22 skipped, 1 xfailed on Ubuntu; 10,565, 25 and 1 on Windows; the 55 that failed on `16ed78cc` pass); `every_hull` 1,518 passed; the slow tier 710 passed and 9 xfailed, the suite's own; pace alone 12 passed and 4 failed, the build machine's floors as on the trunk (truth 51's starter, the day under systems, the gates' day with the region loaded, truth 7-159's convoy); every pinned long day the same as the trunk's at `b37b133a`. Merged, those are the merge's to show, above.
- **Two readers,** as you asked, are yours to send. The gate is yours to run on it; her builder takes the trunk with this hash on it, as one merge commit.

## Held, as you asked (nudge 227): the polacre's heave-to as it stands, measured from every point of sailing, as she weighs and under little sail; figures only, no code (2026-12-11, 21:43 UTC)
- **What this is.** The figures nudge 227 asked for, on the heave-to at the gate (`55622aea`, its code `0a0da405`'s), and no code: this branch, `claude/pkg-90-heave-to-canvas`, is cut from `55622aea` and carries this report alone. The small hash of nudge 224 is held. Before the hold came I had begun a trial of it; it is measured below as a trial and kept out of the tree.
- **How measured.** Both her files as her builder filed them at `e9ea7836` (`polacre.yaml`, the trader; `polacre-of-war.yaml`, the polacre of war), and the lead's probe; seed 7, a steady wind. "In" is truth 12's band read from the line "Hove to": under 1.6 kn at 300 s on and over the 600 s after, her head 45 to 65 degrees off over the 900 s from the line. Each cell: in or out, her most way after the first 300 s, and her head off the wind, least to most. By night, her watch on deck; the free roads by day too. The harness is in scratch; nothing of it is in the tree.
- **From a free wind** (plain sail on the starboard tack, steered and trimmed for 40 minutes, then `heave to`). By day the same within 0.1 kn and 1 degree, but for the trader dead aft in 20 kn: in by night at 1.58 kn, out by day at 1.81.

| From | Her file | 8 kn | 10 kn | 12 kn | 15 kn | 20 kn | 25 kn |
|---|---|---|---|---|---|---|---|
| wind abeam | trader | out 0.68 kn, 44-68° | out 0.85 kn, 47-68° | **in** 1.00 kn, 54-62° | **in** 1.22 kn, 56-63° | **in** 1.58 kn, 59-62° | out 2.02 kn, 61-62° |
| wind abeam | war | out 0.68 kn, 46-68° | out 0.91 kn, 48-69° | **in** 1.02 kn, 55-62° | **in** 1.24 kn, 57-62° | out 1.66 kn, 61-62° | out 2.14 kn, 62-62° |
| on the quarter | trader | out 1.16 kn, 45-80° | out 1.28 kn, 47-84° | out 1.14 kn, 55-66° | **in** 1.35 kn, 60-64° | out 1.79 kn, 62-62° | out 2.24 kn, 62-62° |
| on the quarter | war | out 1.17 kn, 46-81° | out 1.28 kn, 48-84° | out 1.20 kn, 56-66° | **in** 1.44 kn, 61-63° | out 1.92 kn, 63-63° | out 2.40 kn, 63-63° |
| dead aft | trader | out 1.16 kn, 48-80° | out 1.29 kn, 47-84° | out 1.05 kn, 54-66° | **in** 1.37 kn, 60-64° | **in** 1.58 kn, 62-63° | out 2.00 kn, 63-63° |
| dead aft | war | out 1.17 kn, 50-81° | out 1.28 kn, 49-84° | out 1.20 kn, 57-66° | **in** 1.45 kn, 61-64° | out 1.94 kn, 63-63° | out 2.14 kn, 63-63° |

- **As she weighs** (from her anchor in Groix road by night, `get under way`, `heave to` 30 s after she is aweigh). Her fore lateen furled, she is out in every wind on both files; the probe fails from 20 kn. With `set the fore lateen` given 5 s after the heave-to, the lateen goes up unreefed (her canvas's reef is given only for a sail set at the order), and she is in at 15 kn alone; from 15 kn the watch then says so, for instance "She forereaches at two knots, lying to under more sail than her lying-to canvas, her foresail not reefed. 'Heave to' takes the reefs in and lays her to again under it."

| Road | Her file | 8 kn | 10 kn | 12 kn | 15 kn | 20 kn | 25 kn | 30 kn |
|---|---|---|---|---|---|---|---|---|
| as she weighs, nothing more | trader | out 1.15 kn, 72-80° | out 1.27 kn, 70-83° | out 0.65 kn, 66-74° | out 0.83 kn, 65-72° | out 1.17 kn, 65-71° | out 1.55 kn, 65-72° | out 1.86 kn, 65-65° |
| as she weighs, nothing more | war | out 1.16 kn, 73-80° | out 1.28 kn, 70-84° | out 0.70 kn, 64-74° | out 0.90 kn, 64-72° | out 1.28 kn, 65-71° | out 1.65 kn, 65-65° | out 1.98 kn, 65-65° |
| as she weighs, nothing more | probe | out 1.88 kn, 72-89° | out 1.83 kn, 90-90° | out 1.45 kn, 90-90° | out 1.43 kn, 90-90° | fails | fails | fails |
| as she weighs, `set the fore lateen` 5 s on | trader | out 0.73 kn, 70-77° | out 0.90 kn, 69-77° | out 1.24 kn, 56-66° | **in** 1.54 kn, 59-65° | out 1.98 kn, 61-63° | out 2.49 kn, 62-62° | out 2.99 kn, 62-62° |
| as she weighs, `set the fore lateen` 5 s on | war | out 0.86 kn, 70-76° | out 0.93 kn, 67-78° | out 1.31 kn, 58-66° | **in** 1.58 kn, 62-64° | out 2.12 kn, 63-63° | out 2.66 kn, 63-63° | out 3.19 kn, 63-63° |
| as she weighs, `set the fore lateen` 5 s on | probe | out 0.58 kn, 78-83° | out 0.85 kn, 80-80° | out 1.11 kn, 70-74° | out 1.27 kn, 71-73° | out 1.56 kn, 72-72° | out 1.95 kn, 72-72° | out 2.34 kn, 72-72° |

- **From close-hauled with a sail of hers not standing** (truth 7-722's road: plain sail braced sharp up for 40 minutes, then the change, 10 minutes, then `heave to`). "Fails" is the first piece of work that failed after the order, which the harness stops at: in the trader's 25 kn rows, her lateen or topsail furled and bare poles, it is the canvas's reef, given at the order for a sail still being furled and failing when the furl is done ("Could not reef the foresail: The foresail is furled; it must be set to be reefed."); elsewhere the heave-to's own failure ("No sail is set on the mainsail to lay aback.", or "she would not lie to … 'Wear ship' fills her on the other tack"). In 25 kn the trader's `furl all` was not done ten minutes on (her sails in the gear), so her two little-sail rows there are a heave-to given while furling, the sail's own order having been refused.

| Before `heave to` | Her file | 8 kn | 12 kn | 15 kn | 25 kn |
|---|---|---|---|---|---|
| nothing (truth 7-722's road) | trader | **in** 1.14 kn, 49-62° | **in** 0.69 kn, 50-54° | **in** 0.79 kn, 51-54° | **in** 1.22 kn, 54-55° |
| nothing (truth 7-722's road) | war | **in** 1.19 kn, 51-62° | **in** 0.70 kn, 50-55° | **in** 0.83 kn, 52-55° | **in** 1.14 kn, 54-55° |
| nothing (truth 7-722's road) | probe | out 1.45 kn, 0-97° | **in** 1.42 kn, 48-59° | out 1.72 kn, 56-57° | out 2.83 kn, 57-57° |
| fore lateen furled | trader | out 1.12 kn, 33-70° | **in** 0.75 kn, 50-54° | **in** 0.84 kn, 51-54° | fails |
| fore lateen furled | war | out 1.17 kn, 32-72° | **in** 0.76 kn, 50-54° | **in** 0.86 kn, 52-54° | **in** 1.31 kn, 54-55° |
| fore lateen furled | probe | out 1.26 kn, 0-129° | **in** 1.43 kn, 47-59° | out 1.68 kn, 55-56° | out 2.75 kn, 56-56° |
| main topsail furled | trader | **in** 1.39 kn, 45-64° | **in** 0.68 kn, 48-54° | out 1.02 kn, 49-70° | fails |
| main topsail furled | war | **in** 1.43 kn, 46-64° | out 1.18 kn, 48-68° | out 1.44 kn, 50-67° | out 2.11 kn, 52-65° |
| main topsail furled | probe | **in** 1.54 kn, 51-63° | out 2.29 kn, 53-63° | out 2.86 kn, 54-64° | fails |
| main staysail blown out | trader | **in** 1.13 kn, 49-62° | **in** 0.72 kn, 48-61° | **in** 0.91 kn, 48-62° | out 1.42 kn, 50-66° |
| main staysail blown out | war | **in** 1.19 kn, 51-62° | **in** 0.75 kn, 49-61° | **in** 0.93 kn, 49-61° | out 1.52 kn, 51-66° |
| main staysail blown out | probe | out 1.47 kn, 0-97° | out 1.32 kn, 57-68° | out 1.62 kn, 60-68° | out 2.71 kn, 65-66° |
| furl all, set the main topsail | trader | out 1.43 kn, 61-82° | out 1.12 kn, 85-85° | refused | fails |
| furl all, set the main topsail | war | out 1.45 kn, 61-84° | out 1.12 kn, 74-86° | fails | out 3.05 kn, 62-137° |
| furl all, set the main topsail | probe | out 1.56 kn, 54-77° | out 1.34 kn, 63-79° | out 1.46 kn, 65-87° | fails |
| furl all, set the jib | trader | refused | refused | refused | fails |
| furl all, set the jib | war | refused | refused | refused | refused |
| furl all, set the jib | probe | out 0.66 kn, 80-90° | out 1.00 kn, 77-88° | out 1.27 kn, 76-89° | out 1.50 kn, 77-133° |
| furl all (bare poles) | trader | refused | refused | fails | fails |
| furl all (bare poles) | war | refused | refused | refused | refused |
| furl all (bare poles) | probe | refused | refused | refused | refused |

- **What the figures say, as I read them; yours to rule:**
  - **She holds from close-hauled, as built.** Under plain sail, braced sharp up, she is in at 8, 12, 15 and 25 kn on both files.
  - **From a free wind she is out in 25 kn from every road, and in 20 kn on all but the trader from abeam and dead aft,** forereaching at 1.66 to 2.40 kn, 61 to 63 degrees off. The measured cause is her mizzen lateen, a whole lateen abaft the yards she lays to the mast. Its sheet stayed where the course she came from had it: none of the heave-to's rules works it, nor the watch's tending, and `after_gaff_sails_all` (the drivers' rule's reach) is empty for her. In 25 kn, 600 s after the line, on both files: from close-hauled its sheet is at 26 degrees, and she lies at 1.0 to 1.2 kn, 54 degrees off; from abeam, 41 to 42 degrees, 2.0 to 2.1 kn, 61.5 off; from the quarter or dead aft, 85 degrees, 2.0 to 2.4 kn, 62.5 to 63 off. Her fore lateen's sheet is at 42.5 degrees, and her jib's and staysail's at 15 to 19, in every case.
  - **In 8 and 10 kn, from every road but close-hauled, she is out:** her way is small (0.68 to 1.29 kn), but her head goes out to 68 to 84 degrees off. In 12 kn from the quarter or dead aft she is out too, her head to 66 degrees.
  - **The found case** (as she weighs, her fore lateen furled) is out in every wind on both files.
  - **Found besides:**
    - (a) A canvas reef given at the order for a sail still being furled fails when the furl is done (the trader's 25 kn rows above).
    - (b) With her main topsail furled she is laid to with her mizzen topsail aback, and the polacre of war is out from 12 kn.
    - (c) With her jib alone, or bare poles, she is refused "No sail is set on the mainsail to lay aback.", and the words name no order that serves. The lead's probe, bare, is refused "No head sail is set to haul to windward, nor a topsail to lay aback."
    - (d) In 15 kn the trader's main topsail was still going up ten minutes after `set the main topsail` (given behind `furl all`), and `heave to` was refused with (c)'s words, where nudge 224 has the heave-to wait for it.
    - (e) In 25 kn, `set the main topsail` and `set the jib`, given while `furl all` had the sail in the gear, were refused "The main topsail is already set." and "The jib is already set."
  - **The lead's probe** is out from close-hauled at 8, 15 and 25 kn (in at 12). As she weighs, it fails from 20 kn: "Could not heave to: she would not lie to on the starboard tack, the wind on the starboard beam; … 'Wear ship' fills her on the other tack, and she stands on." It is no file of hers; I give it for the rule's reach.
  - **The trader's case in 10.9 kn by night:** not measured again here; it is yours at the gate.
- **The trial, begun before the hold, measured and set aside.** At the order, the heave-to set each sail of a list that was furled, in the gear or being taken in, and gave its canvas reef behind the setting; it waited for a sail of the list already going up, and gave its reef behind it too. Under 11 kn (her canvas's line) it set them unreefed. It also said a lost main staysail in one line as she was laid to, naming `shift` or `bend`, and passed over a sail being furled in its reefs. The list, three ways: (1) her main topsail and her fore lateen; (2) those and her mizzen lateen; (3) those and the rest of what `sails_to_lie_to_under` gives for her (her mizzen topsail and jib). From close-hauled under plain sail none of the three moves anything: nothing is started. Kept in my scratch, not in the tree.

| Road | Her file | Set | 8 kn | 15 kn | 25 kn |
|---|---|---|---|---|---|
| as she weighs | trader | as it stands | out 1.15 kn, 72-80° | out 0.83 kn, 65-72° | out 1.55 kn, 65-72° |
| as she weighs | trader | 1 | out 0.80 kn, 58-78° | **in** 1.35 kn, 58-64° | out 2.27 kn, 62-62° |
| as she weighs | trader | 2 | **in** 0.84 kn, 53-65° | **in** 1.26 kn, 57-63° | **in** 1.45 kn, 56-57° |
| as she weighs | trader | 3 | **in** 0.84 kn, 53-65° | **in** 1.26 kn, 57-63° | **in** 1.45 kn, 56-57° |
| as she weighs | war | as it stands | out 1.16 kn, 73-80° | out 0.90 kn, 64-72° | out 1.65 kn, 65-65° |
| as she weighs | war | 1 | out 0.86 kn, 63-76° | **in** 1.44 kn, 60-64° | out 2.42 kn, 63-63° |
| as she weighs | war | 2 | out 0.88 kn, 59-70° | **in** 1.43 kn, 60-64° | out 1.92 kn, 58-61° |
| as she weighs | war | 3 | out 0.88 kn, 59-70° | **in** 1.43 kn, 60-64° | out 1.92 kn, 58-61° |
| main topsail alone | trader | as it stands | out 1.43 kn, 61-82° | refused | fails |
| main topsail alone | trader | 1 | out 0.98 kn, 0-115° | fails | out 3.94 kn, 23-133° |
| main topsail alone | trader | 2 | out 1.20 kn, 4-110° | fails | out 2.02 kn, 24-81° |
| main topsail alone | trader | 3 | out 1.05 kn, 50-72° | fails | **in** 1.47 kn, 56-57° |
| main topsail alone | war | as it stands | out 1.45 kn, 61-84° | fails | out 3.05 kn, 62-137° |
| main topsail alone | war | 1 | out 1.14 kn, 0-102° | out 2.43 kn, 22-123° | out 4.10 kn, 25-130° |
| main topsail alone | war | 2 | out 1.25 kn, 4-75° | out 1.18 kn, 29-70° | out 2.93 kn, 33-90° |
| main topsail alone | war | 3 | out 0.96 kn, 48-69° | **in** 1.36 kn, 58-63° | out 1.98 kn, 60-60° |
| jib alone | trader | as it stands | refused | refused | fails |
| jib alone | trader | 1 | out 0.42 kn, 72-78° | out 1.75 kn, 58-68° | out 3.94 kn, 23-133° |
| jib alone | trader | 2 | out 0.77 kn, 59-76° | out 1.62 kn, 64-64° | out 2.02 kn, 24-81° |
| jib alone | trader | 3 | out 0.91 kn, 63-67° | **in** 1.31 kn, 57-63° | **in** 1.47 kn, 56-57° |
| jib alone | war | as it stands | refused | refused | refused |
| jib alone | war | 1 | out 0.44 kn, 73-77° | out 1.86 kn, 62-68° | out 3.10 kn, 66-66° |
| jib alone | war | 2 | out 0.48 kn, 70-76° | out 1.74 kn, 63-66° | out 2.69 kn, 64-64° |
| jib alone | war | 3 | out 0.86 kn, 65-66° | **in** 1.39 kn, 58-63° | out 2.09 kn, 61-61° |
| bare poles | trader | as it stands | refused | fails | fails |
| bare poles | trader | 1 | out 1.27 kn, 60-78° | out 2.22 kn, 21-125° | fails |
| bare poles | trader | 2 | out 1.25 kn, 57-73° | out 1.27 kn, 23-70° | fails |
| bare poles | trader | 3 | out 1.04 kn, 51-68° | **in** 0.91 kn, 53-57° | fails |
| bare poles | war | as it stands | refused | refused | refused |
| bare poles | war | 1 | out 1.30 kn, 40-78° | fails | out 4.10 kn, 25-130° |
| bare poles | war | 2 | out 1.27 kn, 41-76° | out 1.44 kn, 36-79° | out 1.52 kn, 42-73° |
| bare poles | war | 3 | out 1.10 kn, 64-76° | **in** 1.48 kn, 57-65° | out 2.23 kn, 62-62° |

  - As she weighs, list 2 brings the trader in at 8, 15 and 25 kn, and the polacre of war in at 15 (out at 8, 59 to 70 degrees, and at 25, 1.92 kn); list 3 is list 2 there, as her mizzen topsail and jib are set as she weighs.
  - From little or no sail, list 3 is in at 15 kn in five of the six rows (the trader from her main topsail alone fails: "she would not lie to"), and in 25 kn on the trader from her main topsail or her jib alone. 8 kn is out on every list and road. The trader bare in 25 kn fails on every list with (a): her sails were still being furled at the order, and no list reaches a sail being furled.
  - None of the three works her mizzen lateen's sheet, so none reaches the free winds' 20 and 25 kn.
- **What I did not do.** No code committed or pushed; no tier run, since there is no code to name. A push of the report alone starts no push check (`ci.yml` passes over `docs/**` and `**.md`), so there is no moot run to cancel.
- **The two words of the message after nudge 227** (the tartanes' keep-their-side guard's name and `trim.keeps_its_side`'s docstring) go into the heave-to's next commit, as asked; nothing touches the tack reading or the xebec's words.
- **Order of work.** The tack reading's slow tier (since 20:47) and the xebec's words' long days (since 21:19) run before anything of this; this was measured beside them at the lowest priority, paused while any pace test ran.

## The heave-to with the trunk merged is `04d4aac4` on `claude/pkg-90-heave-to`: its tiers on `2df623fa`, then the trunk with the tack reading and package 136 (the ship session's word after nudge 257) (2026-12-18, 01:29 UTC)
- **Its tiers on `2df623fa`, the base it had:**
  - `every_hull`: 1,543 passed (run 2026-12-12).
  - The slow tier (`--slow -m "slow and not pace and not every_hull"`, three shards, four workers): 794 passed and 9 xfailed, none failed or skipped.
  - Pace (`--slow -m pace`, alone): 15 passed and 1 failed. That was truth 7-159, the convoy of six at far detail: 454 ticks a second against its floor of 500. I ran it alone with nothing else of mine running, five rounds each on `2df623fa` and on the base `39be160c`, and it failed every round on both: `2df623fa` made 435, 454, 459, 461 and 473 ticks a second, and the base 461, 488, 462, 473 and 476. It is the build machine's floor; the hash runs a few percent under the base (means 456 and 472).
  - The fifteen pinned long days: all the same as the trunk's, line for line.
  - The fast tier is the push check's.
- **The merge.** `64c96df3` merges the trunk at `50c07e4d` (the tack reading at `6140e403`, package 136) into `2df623fa`, and `04d4aac4` merges the trunk at `1e587c36`, three documents and no code, on top of it. The checks below ran on `64c96df3`'s tree.
  - Three files conflicted, each only appended to at the same place on both sides. Each keeps the trunk's lines first and the heave-to's after, whole: `tests/conftest.py` (the trunk's slow list, 136's truths and the tack reading's, then the heave-to's four), `docs/dev/TuningNotes.md` (135 step 1b and the tack reading's sections, then the heave-to's four) and this report. Against each parent no line is lost and no heading stands twice.
  - The code (`scripts.py`, `runner.py`, `verbs.py`) merged without conflict, the two sides' hunks apart. ruff check and format clean.
- **On the merged tree:**
  - The heave-to's tests, its guard of today's twenty-two (`test_heave_to_guard.py`), the tack reading's and the wear's files (`test_lying_to_canvas`, `test_lateen_whole`, `test_anchor_words`, `test_tack_reading`, `test_schooner_mast`, `test_captain_trials`, `test_evolutions`, `test_rig_words`, `test_settee`, `test_ships`): the fast tier 1,075 passed and the slow tier (not pace) 97 passed, none failed or skipped. The station gale's digest is ae39c66eeca93425 there, and the lee shore passes.
  - Today's twenty-two (orders, anchoring, clearing for action), read against both parents' runs: on `2df623fa` ("hv232"), on the trunk's base (`39be160c`, "t221") and on the tack reading merged with 136 (`49f9aa71`, "m254", the trunk's code). All 352 records are as they should be. The heave-to moves none of the twenty-two against its base. The 25 orders records the tack reading moved and the 30 anchoring records 136 moved are byte for byte as on `49f9aa71`; the other 297 are as on all three. No record was moved by both.
  - The fifteen pinned long days, line by line:
    - against the heave-to's own run on `2df623fa`: four the same (gate 5a, gate 5b in thick weather, the day, the system day). The station gale and the lee shore each move one line, the tack reading's own end with sternway (36704 and 8346, "; she has sternway yet"). The other nine move by 136's lines alone: `lookout.towards` (and in the trade stranger her guns run out and the report sent below), and in the station stranger the private signal's reply judged before her own goes up. These are moved by 136 and not by me.
    - against the tack reading before 136 (`a105b0b9`): the gale and the lee shore the same; the nine move by those 136 lines only.
    - The trunk's own pins of the gate days, which 136 moved, all hold on the merged tree: the eight tests that pin their line counts and digests (gates 5a, 5b, 5b in thick weather, the schooner's 5b, 5c's merchant and cruise, 6a's intent and the fake captain), 8 passed. The line counts agree with my runs: 753, 791, 2,274, 3,144, 2,111 and 3,156.
- **Staging:** I cancel any cloud run this push starts; the run on the staged tree is yours.
- **Next:** the words hash (`0e84ea76`). The trunk at `50c07e4d` is merged into it locally (`6a5d3ae3`), and nudge 255's five follow-ups are built there and being measured on seven roads. Its tiers run once when they are in.

## The words hash: the trunk at `50c07e4d` merged (`6a5d3ae3`) and nudge 255's five built (`b0c43e05`) on `claude/pkg-90-xebec-words`; not yet named (2026-12-18, 02:43 UTC)
- **Measured on seven roads** (the seventeen committed ships that are no boat, 6 to 25 kn, the wear's limit 900, 250 and 400 s; 1,071 wears), every order that might serve tried from the line, before and after: 928 ends unmoved, 143 moved. Figures in `docs/dev/TuningNotes.md`, "The wear's limit on seven roads".
  - **Item 2, abaft the beam:** `box her off` had 94 of 130 by the wind on her tack, 28 on the other (the corvette in 20 and 25 kn at 113 degrees, the sixty-four at 160 among them) and 8 on neither. Her yards short of sharp up (all 130), `brace sharp up` is named and had 119 ("'Brace sharp up' brings her to the wind on this tack and fills her."); a settee and other head yards keep `box her off`. Its 11 misses: the merchant brig 8, where `box her off` served 7.
  - **Item 3, the rows' order:** `brace sharp up` first where a yard is 90 degrees or more from its mark, braced for the other tack (served all 7 such; `set the jibs` 3); `set the jibs` first otherwise. Pinned on the frigate both ways: your case, 25 kn at 1,710, `brace sharp up`, 7.44 kn 960 s on (`set the jibs`: 160 degrees off); 20 kn by night, 12 degrees short, `set the jibs`, 6.6 kn (braced: in irons).
  - **Item 1, the brig's spanker:** one case on my roads (by night in 15 kn, at 2619, 43 degrees off in irons), where only `take in the spanker` served (4.2 kn); it is the chooser's last row. Your reader's road at 1,812 I did not find again.
  - **Item 5, "Wore ship" beam-on:** with a yard 90 degrees or more from its mark she has not worn; five cases (the sixty-four 103 degrees, the razee 99 and 100, the frigate 97), none by the wind left alone, `brace sharp up` serves all five. Read first with any yard past square it took 46, 30 of which sailed on by themselves: so the right angle.
  - **Item 4, the jib-boom gone:** shown, not mended. The brig, her jib-boom carried away before her limit, is told "'Set the jibs' pays her head off and fills her.", and `set the jibs` sets the jib and the flying jib on stays whose ends are gone; she fills as with it standing (6.84 kn against 6.85). The cause is the ships' files: a jib's stay is "of" its topmast only, so the jib-boom's dependents are the flying jib-boom and the martingale. For you to carry.
  - **Small:** "her yard ... braces it" (no committed ship has one braced yard); `WAY_SAID_KN`; each half of the limit's rule in the fast tier (under two seconds), each failing alone with its half out.
- **Pins:** one moved, the tartane abaft the beam off Groix: `brace sharp up` named for `box her off`, and it serves as that did (74.4 degrees off at 1.35 kn). Five slow tests and two fast ones new.
- **Checked:** the eight files that pin a wear, fast 984 passed and slow 64 passed, none failed or skipped; the station gale unmoved.
- **Next:** when the heave-to is on the trunk, the trunk merged here, your (a) to (f) built, and the tiers run once before it is named.

## The heave-to's limit in a seaman's words: one commit on `7d516fe3`, on `claude/pkg-90-band-words` (nudge 259) (2026-12-18, 02:25 UTC)
- **The words.** The line her rig's heave-to gives at its limit, not lying to, said "she will not lie to in her band on the starboard tack: she has fallen off, ..." after "Could not heave to: ": the measure's word, and two colons. It now says "Could not heave to: she will not lie to on the starboard tack, and has fallen off, her head seven points from the wind; the main topsail left aback and the helm amidships. 'Wear ship' fills her on the other tack, and she stands on." (`HeaveToScript._out_of_band_words`). How she lies, the sail left aback, the helm and the order named are as they were. The prefix "Could not heave to: " is `heave_to.yaml`'s own for every heave-to that fails, so the reason has no colon of its own rather than a new prefix.
- **Pins moved, old beside new** (`docs/dev/TuningNotes.md`, "the heave-to's line at her limit in a seaman's words"): four lines in `tests/test_lying_to_canvas.py`, the head of the line in the canvas-reef test and the whole line in 8 and 25 kn as she weighs and in the wind she was settled in. Nothing else.
- **Run, as asked, and nothing more:** the heave-to's files (`test_heave_to_guard`, `test_lying_to_canvas`, `test_lateen_whole`, `test_anchor_words`) on this tree: the fast tier 674 passed and the slow tier (not pace) 82 passed, the guard's 22 files among them, none failed or skipped. ruff check and format clean.
- I cancel any cloud run the push starts. The polacre merges it as her last act.

## The words hash: nudges 259, 263 and 264 built, its tiers running; not yet named (2026-12-18, 08:16 UTC)

**Where it stands.** `003273e7` on `claude/pkg-90-xebec-words` holds the trunk merged at `1b2f4da6` (the heave-to in it), the band words (`41361f99`), nudge 255's five, nudge 259's (a) to (d) and (f), and now nudge 263's must and its shoulds with nudge 264's two asks. The tiers run on it from 08:16; I expect to name it near 12:00 UTC, after them, with the trunk merged as the last act (the trunk has moved only in its documents since `1b2f4da6`; if the polacre lands first, her two files' truths go in then). This is later than I first said, by the must.

**Carried fault 137, the gale's refusal: built, the gap the trunk's.** `shorten sail` (and `reduce sail`) refused with canvas standing now says what she stands under and names one order that serves (`storm.beyond_the_list`). Before, on the trunk, it named nothing that stood. Seed 7, by the wind in 15 kn under plain sail, the wind raised to 35, `reduce sail` every five minutes, each ship's refusal, the trunk `1b2f4da6` beside this hash, and the named order given next:
- **the lugger**, refused at the second, heeled 42.2 degrees under her three lugs and jib: the trunk's names only the flying jib already furled; now "she stands under the jib, the foresail, the mainsail and the mizen; 'reef the mainsail' reefs it", which reefs her main lug in 390 s (heel 38.1), then again (33.5), then the foresail (31.1);
- **the topsail schooner and the privateer schooner**, refused at the fifth, 36.4 degrees: now 'reef the mainsail', each reef done in 572 to 635 s, 36.4 to 27.3 degrees over three;
- **the smack**, refused at the first, 25.4 degrees: 'reef the mainsail', 25.4 to 11.8 degrees over three reefs;
- **the cutter**, refused at the third, 14.8 degrees: 'reef the mainsail', each reef in about 480 s;
- **the tartane and the coastguard tartane**, refused at the fourth and the third, 18.2 degrees: the trunk's names only the topsail's reef; now 'reef the mainsail' (her great lateen, 336 to 419 s, 16.6 degrees), then 'reef the mizen', then 'take in the mizen' (15.1 degrees);
- **the frigate**, refused at the sixth under close-reefed topsails, a reefed foresail and storm staysails: now an order taking in a lesser sail first, the foresail then the mizzen topsail then the fore topsail, the main topsail kept to the last;
- **the brig**, refused at the tenth: the foresail, then the fore topsail, then the main topsail, and under her storm staysails alone the refusal says what she stands under and that it leaves them on her;
- **her two files** (scratch), refused at the ninth once the gale's own reduction has taken in her lateens: 'reef the mainsail', then 'take in the mizen topsail', then 'take in the mainsail', and at her last sail it says so.
Every named order, given next, is taken and carried out, three deep on every ship; a sail with work given on it already is never named again (the next is, or the work in hand said), her head sails and storm staysails never, and the refusal stands aside while sail is going up. Truths 7-741 to 7-743 (the tartane, the coastguard tartane, the polacre probe under her fore lateen); the every-file check passes on today's twenty-two and, in scratch with her two files on the tree, on hers: once the trunk brings them, it reaches them.

**Her tack's words (the shoulds), built:** the warning at "ready about" from a fresh breeze names `tack ship and leave the lateens` when the order given shifts her lateens, in her builder's words and from the builder's measure; "Rise main tack and sheet." on her, where "Rise fore tack and sheet." was said of the polacre of war; the tack's end in points; "polacre ship" taken as her description (a hyphen and a space read alike); the wear's and the weighing's yards and spanker from nudge 259's (f). "mizzen" and "mizen" left as they stand, by the lead's word; the one line of mine that turned one into the other is taken out.

## The words hash is named: `b9e0762d` on `claude/pkg-90-xebec-words`, the trunk `c3acc1d4` merged as its last act (carried fault 137; nudges 255, 259, 263, 264, 270, 271, 277, 278 and 284) (2026-12-18, 19:57 UTC)

**Named: `b9e0762d`.** It holds nudge 255's five, nudge 259's (a) to (d) and (f) ((e) left as ruled), nudge 263's must and its shoulds, nudge 264's asks, her own truths now her two files are on the trunk, the eight pins its words move (below), and the trunk merged last. The trunk moved seven times while the hash was being proved: `34ade484` (what gates a merge, its documents, the heights' tiles out of the fingerprint) was merged as `dcafd975`, `30f89cf0` (package 138, a saved game with stations aboard replayed to its own end; carried faults 142 and 143; the corsair's design note) as `0e550802`, `ec2e685f` (carried fault 139 mended, nudge 271) as `48de76d8`, `42815c28` (package 128's step 3, part A: the tide's amplitude by `hypot`, guards on the lists and the workflows; carried fault 144) as `d0ecd221`, `96a7e011` (the polacre's clew, P-9; package 148, the outside agent's door; the gate reading a green check's skips; carried fault 145; nudges 273 to 277) as `0891a659`, `8bc9cf92` (the skips counted on every job; carried fault 146; nudge 278) as `3fb434fd`, and `c3acc1d4` (the readers at the gate, by the owner's word; nudges 279 to 284) as `b9e0762d`.

The first two merges were clean, and the three files both sides touched (`tests/conftest.py`, `tests/test_known_truths.py`, `docs/dev/TuningNotes.md`) took both. The third and fourth each had a conflict in `docs/dev/TuningNotes.md`, where both sides had appended a section at the end. Both are kept, the trunk's first, and neither side lost a line. The fourth also had one real conflict: the thick-weather trial's digest, which the trunk moved for the tide (`ef35633f381e890a`) and this hash's words moved for the veer without the brail (`44af0558b35bb389`). I measured it on the merged tree, not chose it: `a3e04f3c6228d31d`, the same 429 lines as the trunk's, with the one veer's words changed. Both comments are kept, old beside new, in the test and in `docs/dev/TuningNotes.md`.

The fifth merge was clean. Git merged the three files both sides had changed (`tests/test_polacre.py`, `tests/test_heave_to_guard.py`, `docs/dev/TuningNotes.md`). In each, every line of the trunk's is in the merge except those this hash changed, and every line of this hash's except those the trunk changed. The trunk measured her tack table again with her clew on her rail. The words this hash added to truth 7-724 (`LEAVE_LATEENS_SAID`: 'tack ship and leave the lateens' brings her round "as often and sooner") still hold on it, in 17, 20, 22 and 25 kn:
- the trader comes round in 368, 318, 294 and 266 s with her lateens left, against 542, 567, 593 and 629 s shifted;
- the polacre of war in 361, 311, 282 and 250 s, against 415, 430, 448 and 474 s.

The sixth and seventh merges were clean and changed records alone: five files under `docs/`, then four, none of which this hash changes. The named hash's code, data, tools, client and tests are `0891a659`'s to the byte, so every run below on `0891a659` is a run of the named hash's code.

To check the fourth merge, I ran each of the fifteen pinned long days whole on the trunk `42815c28` and on the merged tree and compared them line by line. Every day's moved lines are the same lines, at the same ticks, as on the trunk `465cf6da` beside this hash before the tide: six days the same and nine moved in words alone. The 34 lines gained are 17 waits, 10 gale refusals and 7 veers with no brail. Every other pin this hash moved holds its value. In doing so I found my own note's count wrong: I had written "seven the same; eight moved", and the lee shore moved too, by its five gale refusals. It is corrected in the notes. The fifth merge moves no long day. What the trunk changed after `42815c28` reaches the polacre's two files and her generator, the harbour, the agents' doors and the settings, and none of the fifteen days sails a polacre. The pins ran again on `0891a659` (below).

**The push checks (the fast tier on Linux), each read for its skips as well as its colour:**
- **On `d0ecd221`** (run 50347612072, left to run): all three shards were green, with 3,326 passed, 16 skipped and 1 xfailed; 4,454 passed and 5 skipped; and 3,293 passed and 16 skipped. Of the 37 skips:
  - 29 are for want of a browser: 12 of `tests/test_harbour.py`, 9 of `tests/test_page_keys.py` and 8 of `tests/test_ship_gl.py`;
  - 8 are hull tests that read commit `f5be9110`, which the cloud's clone does not hold.

  The hash changes none of those files.
- **On `0891a659`** (run 50360818827), I cancelled the run when nudge 278 moved the trunk.
- **On `3fb434fd`:** its merge changes only `docs/`, and the checks workflow ignores a push that changes only `docs/` and Markdown, so the push started no run. I started the same workflow by hand on the branch (run 50364038605, `workflow_dispatch`, `windows` and `slow` left unticked: the fast tier on Linux, three shards). All three shards were green, with 3,695 passed and 7 skipped; 4,197 passed and 16 skipped; and 3,218 passed, 15 skipped and 1 xfailed. Of the 38 skips:
  - 30 are for want of a browser: 13 of `tests/test_harbour.py`, 9 of `tests/test_page_keys.py` and 8 of `tests/test_ship_gl.py`, the thirty of nudge 278;
  - 8 are the hull tests that read commit `f5be9110`.

  The hash changes none of those files, and I ran the three browser files with a browser (below).
- **On `b9e0762d`, the named hash:** its code is `3fb434fd`'s to the byte, so the green check above is a check of the named hash's code. Its merge, too, changes only `docs/` and started no run, so I started the same check by hand on it (run 50376527840) and left it to run. I did not wait for it, since it runs the same code again.

**Carried fault 137: the gap was the trunk's, not the polacre's.** On the trunk (`1b2f4da6`, before the polacre landed; `465cf6da` the same), `shorten sail` and `reduce sail` refused with canvas standing named only sails already in or reefs already in, and never what stood. Each ship, seed 7, by the wind in 15 kn under plain sail, the wind raised to 35, `reduce sail` every five minutes; the trunk's refusal, then this hash's, then the order it names given next:
- **the lugger** (refused at the second, heeled 42.2 degrees): before, "'take in the flying jib': The flying jib is already furled."; now "she stands under the jib, the foresail, the mainsail and the mizen; 'reef the mainsail' reefs it". Reefed in 390 s, 38.1 degrees; then 33.5; then the foresail, 31.1.
- **the topsail schooner and the privateer schooner** (the fifth, 36.4 degrees): before, a list of studdingsails, the flying jib, the topgallant and the gaff topsail already in and the fore topsail already close reefed; now "she stands under the jib, the fore staysail, the foresail, the fore topsail close reefed and the mainsail; 'reef the mainsail' reefs it". Reefed in 635 s, 33.8 degrees; 27.3 after three.
- **the smack** (the first, 25.4 degrees): before, "the square sail is already furled; the topsail has no reef bands"; now "the jib, the foresail and the mainsail; 'reef the mainsail' reefs it". Reefed in 755 s, 21.9 degrees; 11.8 after three.
- **the cutter** (the third, 14.8 degrees): before, the square sail, topgallant and gaff topsail already in, the topsail already close reefed; now "the foresail, the mainsail and the topsail close reefed; 'reef the mainsail' reefs it". Reefed in 483 s, 8.9 degrees.
- **the tartane and the coastguard tartane** (the fourth and the third, 18.2 degrees): before, "the main topsail is already close reefed"; now "the mainsail, the topsail close reefed and the mizen; 'reef the mainsail' reefs it". Reefed in 419 and 336 s, 16.6 degrees; then 'reef the mizen', then 'take in the mizen', 15.1 degrees.
- **the frigate** (the sixth, 10.3 degrees): before, a list of her studdingsails already in; now her storm staysails and close-reefed topsails and foresail named, "'take in the foresail' takes it in" (118 s). Then the mizzen topsail, then the fore topsail; the main topsail is kept to the last.
- **the brig** (the tenth, 13.4 degrees): before, the same list; now "'take in the foresail' takes it in" (107 s, 12.7 degrees). Then the fore topsail, then the main topsail. Under her storm staysails alone, the refusal says what she stands under and that it leaves them on her.
- **her two files** (the ninth, 4.3 and 5.1 degrees, once the gale's own reduction has her lateens in): "the mainsail, the main topsail close reefed and the mizen topsail; 'reef the mainsail' reefs it". Reefed in 348 and 350 s; then 'take in the mizen topsail'; at her last sail the refusal says so.

Every order named is one she can carry out as she then stands. Given next, it is accepted and carried out, three deep on every ship. The test `test_on_every_file_the_refusal_says_what_stands_and_its_order_is_carried_out` runs over every committed file, twenty-four with her two, and passes on the merged hash. Her own truths are 7-744 (the trader) and 7-745 (the polacre of war), with 7-741 to 7-743 as before.

**Her tack's words, "mizzen" and "mizen".** At "ready about" in a fresh breeze, the warning names `tack ship and leave the lateens` when the order given shifts her lateens. Its claim, as often and sooner, is her builder's measure, and her own `TACK_S` bears it out in each wind of a fresh breeze. "Rise main tack and sheet." is said on her; the tack's end is given in points; "polacre ship" is read as her description. "mizzen" and "mizen" are left as they stand, and no line in a third form was added.

**What I ran before naming, by rule 1 of nudge 270:**
- **Lint and format**, on `0891a659`, the named hash's code: `ruff check` passes, and `ruff format --check` finds 476 files already formatted. Line endings are LF, and nothing is under the consent folder.
- **The tests added or changed, with the pins moved**, on `0891a659`: 120 passed, none skipped, in 412 s on four workers: the five known truths' digests, the two captain's trials, gate 5b's schooner's two tests, and `test_lateen_gale.py`, `test_rig_words.py` and `test_shorten_sail_refusal.py` whole with `--slow`, the every-file check on her two files with her clew on her rail among them. Truth 7-724's 28 cases ran in `test_polacre.py` whole (below). On `d0ecd221`, the same 148 passed in 440 s. On `0e550802`, 148 passed: everything listed next, plus gate 5b's schooner's two tests and the two captain's trials. On `dcafd975`, 144 passed: the five known truths whose digests failed before the move, every case of the polacre's 7-724, and `test_lateen_gale.py`, `test_rig_words.py` and `test_shorten_sail_refusal.py` whole with `--slow`. Those three files hold the every-file check over twenty-four files, her truths 7-741 to 7-745, and the two guards under their new names.
- **The slow tests of the code changed**, by part. They come from the slow tier's three shards run whole, and from the every-hull run. Shards 0 and 1 and the every-hull run were on `d5cdc9cc`, which has this hash's code before its pins and the two later trunk merges; shard 2 was on `dcafd975`. Totals: shard 0 had 356 passed, 8 failed and 2 xfailed; shard 1 had 345 passed, 3 failed and 6 xfailed; shard 2 had 318 passed and 2 xfailed; the every-hull run had 1,737 passed and 2 failed. Every failure was one of the eight pins or one of the two guards, and each has passed since its mend. The xfails are the suite's own: this hash adds none.
  - **The storm and the every-file check:** `test_shorten_sail_refusal.py` passed on all twenty-four files, with its truths. `test_lateen_gale.py` and `test_gale.py` passed, apart from one guard that failed on its name; it was renamed in `199ead2b` and has passed since.
  - **The orders:** `test_sweeps.py` (twenty-four of twenty-four), `test_orders_m4a.py` and `test_crew_orders.py` passed.
  - **The tack's and the wear's words:** `test_tack_reading.py` (9 slow, 1 every-hull) and `test_anchor_words.py` (45 slow, 3 every-hull) passed. `test_rig_words.py` (3 slow, 20 every-hull) passed apart from the second guard, mended as above.
  - **The heave-to:** `test_lying_to.py` (6), `test_lying_to_canvas.py` (21) and `test_heave_to_guard.py` (24) passed.
  - **The lateen ships' trials:** `test_polacre.py` had 87 passed and 6 failed; the 6 were the 7-724 warning at 17, 20 and 25 kn, now moved, and all its cases have passed since. `test_lateen_whole.py` (133), `test_driver.py` (24), `test_schooner_mast.py` (49) and `test_settee.py` (1) passed.
  - **The long days:** `test_known_truths.py` had 272 passed, 5 failed and 9 xfailed; the 5 are the digests, now moved. `test_captain_trials.py` (5) and `test_trials_144.py` (55) passed. The gate 5b schooner's two tests and the two trials ran after their pins moved, in shard 2.
- **What the trunk's merges could touch:**
  - On `dcafd975`, with `--slow`: `test_replay.py`, `test_heights.py`, `test_coast.py` and `test_conftest_lists.py`, 93 passed. Without it: `test_words_and_waits.py`, `test_harbour.py` and `test_mends_126.py`, 89 passed.
  - On `0e550802`, with `--slow`: `test_replies_placed.py` whole, `test_replay.py`, `test_conftest_lists.py`, and truth 7-606's census (a shot hole plugged among its cases): 125 passed.
  - On `d0ecd221`, the trunk's package 128 merged: every test file the trunk changed, with `--slow`, 891 passed and 1 xfailed (the suite's own, decision 60), none skipped, in 69 minutes on four workers (`test_agents`, `test_browser_skips`, `test_captain_trials` whole, `test_chart`, `test_conftest_lists`, `test_driver` over every hull, `test_evolutions`, `test_fight`, `test_fishing`, `test_flag_drawings`, `test_hands`, `test_harbour`, `test_local_runner`, `test_mcp_server`, `test_one_arithmetic`, `test_pictures`, `test_replay`, `test_rollup`, `test_server`, `test_strain`, `test_systems`, `test_trials_144`, `test_workflows`). `test_known_truths.py`'s fast tests did not run on it: I stopped them when the trunk moved, and ran them on `0891a659` instead (below). The trunk's new guard on the lists passes on the whole collection of 12,288 tests: every entry names a test.
  - On `48de76d8`, the trunk's fault 139 mend merged: `test_pictures.py` and `test_painter.py` whole, with `--slow`: 12 passed, none skipped, in 72 s on four workers, the painter drawing with this machine's Chromium. No test reads the documents that merge changed.
  - On `0891a659`, the trunk's `96a7e011` merged: every test file the trunk changed after `42815c28`, with `--slow` (`test_director`, `test_harbour`, `test_heave_to_guard`, `test_mcp_server`, `test_outside_door`, `test_polacre` whole, `test_token_doors`, `test_ship_gl`), with `test_browser_skips` and `test_conftest_lists`: 459 passed, none skipped, failed or xfailed, in 363 s on four workers: `test_harbour` 65 and `test_ship_gl` 46 among them, with this machine's Chromium, and `test_polacre` 117 and `test_heave_to_guard` 26, her two files' heave-to lines with them. `test_page_keys.py`: 9 passed. `test_known_truths.py`'s fast tests: 626 passed, none skipped, in 21 minutes. The whole collection with `--slow`: 12,326 tests, the trunk's 12,222 and this hash's 104, and the trunk's guard on the lists passes on it.
  - `test_replay.py`'s fingerprint and `test_mcp_server.py`'s held call both passed: `test_replay` whole with `--slow` among the 891 on `d0ecd221`, and `test_mcp_server` whole there and again among the 459 on `0891a659`.
  - **The browser tests (carried fault 145; nudges 276 and 278).** The words hash touches none of the page, the view, its keys or a ship's drawing: it changes nothing under `client/`, no drawing and no ship file. Even so, I ran the three files the cloud's fast tier skips on `0891a659`, with this machine's Chromium, all passing: `test_harbour.py` (65) and `test_ship_gl.py` (46) among the 459 above, and `test_page_keys.py` (9). My own count of the skips on the stage's check 2159 agrees with nudge 278: on Linux, 30 for want of a browser, 13 of `test_harbour.py`, 9 of `test_page_keys.py` and 8 of `test_ship_gl.py`, summed from the three shards' skip lines (7, 16 and 15 skipped); its other 8 skips are hull tests that read commit `f5be9110`, which the cloud's clone does not hold.
- **The earlier push checks:**
  - On `dcafd975` (run 50311845642), shard 1 was green. Shard 0 had 2 failed and 4,475 passed. The two were `tests/test_pictures.py`'s pair, alone and in carried fault 139's words: "the door did not get there in time", then "No station is offered in this session". Fault 139's mend (`dbe47bb1`) is in the named hash, and from it a failure of those two is a real failure. I cancelled shard 2 when the trunk moved.
  - On `0e550802` (run 50329811824), I cancelled the run when nudge 271 moved the trunk.
  - On `48de76d8` (run 50333930984), all three Linux shards were green: 3,745, 4,152 and 3,149 passed, none failed. The trunk moved again before I could name it.
- **The three F's of shard 1 at 13:51** were my own slow tier's shard 1 on `d5cdc9cc`, before the pins moved: truth 7-724, `test_polacre.py`, in three cases (the polacre of war at 25 kn, the polacre at 20 kn, the polacre of war at 20 kn). Each is the warning at "ready about" that now names `tack ship and leave the lateens`. They are three of the six cases moved in `54aeb743`, and every case of 7-724 has passed since: 144 on `dcafd975`, and 148 with the rest on `0e550802`. The shard ended at 14:05 with 3 failed, 345 passed and 6 xfailed, the xfails the suite's own.
- **Not run:** the pace tests, and the slow tier whole on the named hash, as nudge 270 allows.

**Does the words hash touch the shared core (rule 5, as refined in nudge 271)? Yes, in two places, and it moves one pin the trunk's tide moved.**
- **How tests are dealt:** it adds names to `tests/conftest.py`'s `SLOW_TESTS` and `EVERY_HULL_TESTS` lists, its own tests' names only. It changes no marker, no guard and no workflow.
- **The world's state between an order and the next tick:** the runner's record of group waits (`TURN_GROUPS_SAID`, in the runner's own `__dict__`, the trunk's already) gains one key, `clauses`, a list of plain strings. The record lives from an order to the next tick, when `step` drops it, so a save taken in that span holds it as it holds the trunk's, with the one key more. A record without the key, as an older save has, is read as before, each clause "which the hands are still at", by `setdefault`. Truth 7-606's census of every checkpoint passes with it.
- **The timing table (`tests/timings.csv`), by its absence:** the hash adds 104 tests, none with a row: 37 in `test_sweeps.py`, 30 in `test_shorten_sail_refusal.py`, 16 in `test_tack_reading.py` and 10 in `test_lateen_gale.py`, with the rest in five files. With them, the trunk's word on the table (a word, never a failure) counts 888 untimed of 12,326 on the merged hash. On the trunk alone (`96a7e011`) it counts 784 untimed of 12,222, and the 32 stale rows are the trunk's. The hash takes no test away. I have not refreshed the table: that is a whole run's measure, made by the trunk's tool.

It touches no time, no physics, no save or replay code, no fixture shared across files, and no dependency. Its effects end in words, as far as I can tell. They reach every log line that a ship's orders write when they wait, veer or refuse in a gale, which is why eight pins of the long days moved; no tick and no kind of event moved in any long day. One more change reads differently and is not shared core: a description's words take a hyphen and a space alike (`freesail/world/ships.py`, `description_key`), so "polacre ship" and "brig sloop" now name descriptions where before they named none. The lead decides from the staged difference.

**Readers (nudge 284).** An independent reader of my own is reading `b9e0762d` against the trunk `c3acc1d4` as I name it. It was started fresh, with the code, the project's rules for a reader and the questions of correctness, the shared core, the tests and the player's words, and with neither this report nor my conclusions. Its findings, and what I take from them, follow in the next section. If the lead rules the hash shared core, that reader is offered as one of the two; the lead's reader then reads what changed after it.

**Pins moved, old beside new, in `docs/dev/TuningNotes.md`.** Eight pins moved, all of them words. Each was measured from the long days, the trunk at `465cf6da` beside this hash, and is written old beside new under "Pins moved, old beside new":
- five digests of the known truths: gate 5b's schooner, gate 5c's cruise and merchant passage, and gate 6a's schooner on an intent alone and fake captain;
- two of the captain's trials: the station and the stranger, and the trade in thick weather (measured again on the trunk's tide when `42815c28` was merged: `a3e04f3c6228d31d`, the same veer's words, beside the trunk's `ef35633f381e890a`);
- the polacre's warning at "ready about" (truth 7-724), which now names `tack ship and leave the lateens` where the order given shifts her lateens.

They should have moved with nudge 259's commit (`92daa36f`), whose slow tier was not run whole; the whole tier on the merged hash found them. Every moved line of the long days is one of three kinds:
- a wait;
- a veer with no "brail up the spanker", on a ship with no driver;
- a gale refusal.

No tick and no kind of event moved.

**Owed with the next hash that touches the polacre (nudge 276):** the sentence beside her polar's pin (carried fault 144) and the heave-to guard's old inner figures. Both were asked of her builder, and this hash does neither. It touches her only in the words of truth 7-724, and leaves her figures in `tests/test_heave_to_guard.py` as the trunk has them. If the lead wants them carried here, they are comment lines in two tests.

**For the lead to carry:** the brig's `jib.stay` is filed `of: fore.topmast` alone and her `flying_jib.stay` `of: fore.topgallant_mast`, so carrying away the jib-boom leaves both stays and the jib standing. The mend is the generator's (`tools/gen_ships.py`), not mine to make by hand.

Ship session: the words hash is named, so the xebec's builder can be woken.

## The independent reader's findings on the words hash `b9e0762d`, checked and taken (nudges 284 to 286) (2026-12-18, 20:19 UTC)

**The reader.** It was started at 19:56 on `b9e0762d`, against the trunk `c3acc1d4`. It was given the code, the project's rules for a reader, and four questions: correctness in every case that can be reached, the shared core, the tests and their pins, and the words the player reads. It was given neither my report nor my conclusions. It read the difference, ran eight probes and the tests it needed in a worktree of its own, and did not run the slow digest days. I ran its probes again myself on `b9e0762d`. What each shows is below, with my verdict.

**Findings, most severe first:**
1. **`shorten sail` is refused, untruly, while loose canvas is aloft** (`freesail/orders/storm.py`, `own_reduction_spent` and `beyond_the_list`). **Confirmed.** Both count a sail as standing only when it is set. Canvas that is loosed, sheeted or goose-winged counts neither as work left nor as sail standing, though the order's own list takes it in.
   - The brig with her topsails close reefed, her courses furled and her topgallants loosed (or sheeted, or goose-winged): `shorten sail` is refused with "nothing of its own is left to take in or reef, and she stands under the fore topsail close reefed and the main topsail close reefed; 'take in the fore topsail' takes it in." Without the new check, as on the trunk, the same order clews up both topgallants.
   - With her main topsail goose-winged by the game's own order and her spanker close reefed, she is told she stands "under the spanker close reefed alone, her last sail".
   - A sheet parted in a blow leaves its sail loosed (`physics/strain.py`), so this is met in play just where the refusal speaks. **It is a regression in fault 137's mend: an order the trunk carried out is refused.**
2. **The refusal names an order already in hand.** **Confirmed.** The work in hand is read only when two or more sails stand; under one sail and on the lateens' road it is not.
   - The cutter under her mainsail alone, given `take in the mainsail` and then `shorten sail`, is told "'take in the mainsail' takes it in". The same happens with a xebec-shaped ship's mizzen lateen.
   - The xebec shape under her three lateens in 30 kn: `reduce sail` given three times in three ticks is accepted each time and names the main lateen each time ("'Take in the mainsail' will follow the same work, which the hands are still at"). The next lateen is never chosen.
3. **Hove to, the refusal names the topsail she lies by** (`storm.py`: the docstring says "the one she lies under kept", but the choice goes by area alone). **Confirmed.** The brig on the test's gale road, then `heave to`, then `reduce sail`: the first refusal names the fore topsail and the second "'take in the main topsail' takes it in". Given next, that order is carried out and her heave-to is ended. The refusal does not say so.
4. **A square rig with her fore yards shot away is told `set plain sail` up to 34 kn** (`no_way_out`, `freesail/evolutions/scripts.py`, fault 94's rule in this hash). **Confirmed by reading.** The rule counts the masts that still carry working yards (`_masts_with_yards`). A brig with every fore yard shot away, or a frigate with her fore and mizzen yards shot away, therefore falls under the fore-and-afters' 34 kn rule. That rule was measured only on fore-and-afters as built. Whether `set plain sail` gives such a ship way between 25 and 34 kn is unmeasured, and the trunk named nothing there. The reader's two lesser points beside it are unmeasured too: the smack and the lugger fall inside a rule they were not shown to lie under, and the schooners heel near their beam ends at 34 to 35 kn, measured with no gusts.
5. **`shorten_sail_lines` raises where its docstring says it never does.** **Confirmed.** With one whole lateen set, `shorten_sail_lines(ship, 30)` and `shortening_plan(..., refuse=False)` both raise the last lateen's refusal. No caller in the game reaches it today.
6. **Minor, read only:**
   - A file with a `sweeps:` section, `number: 0` and no fits would be told "her fit '' lists none". No committed file has one.
   - A guard in `tests/test_lateen_gale.py` would still pass if the polacres lost their lateens. It is a new test, so not a loosening.
   - A docstring in `test_nudge_259_a…` claims a case that the test does not assert.

**What the reader found sound:**
- the runner's wait clauses, old checkpoints without `clauses` among them;
- the class and driver words, and the course's risen mast;
- the wear's aback rule and its rows, and the band check;
- the sweeps verbs;
- `description_key`: no collision that conflicts. Words once refused now resolve, so no scenario that loads changes.

Every moved pin has its old value beside the new, in the test and in `docs/dev/TuningNotes.md`; it checked all nine digests. No skip, xfail or empty parametrize was added, and the tartane's wear test is tighter than it was, not looser. Old checkpoints load and run on.

**The shared core: the reader names more than I did.** Besides the list names and the `clauses` key, this hash touches more shared state:
- a polacre's `ship.extra["hove_to"]`, which moves with the tick "Hove to" is said, by her way;
- `HeaveToScript`, which gains two fields with class defaults (`off_was`, `swinging`);
- a watch line's log data, which gains `band: False` and so feeds the digests;
- the grammar, which gains two verbs at level 1;
- a test helper shared by two files (`xebec_shape_doc`).

The reader reads each as safe. Old checkpoints unpickle and run on. A replay of an older game can differ in words and in a polacre's heave-to ticks, which the build stamp and the replay check already catch. My list in the naming report was too short. These touches are the hash's own and are shared core by rule 5, and I should have named them; the lead's ruling of nudge 285 stands on them too.

**Taken.** By nudge 286, `b9e0762d` is untouched and rides tonight's whole run as it stands, and the xebec's four findings go into a follow-up hash of mine cut from it. The reader's findings 1 to 5 are this hash's own and lie in the same code (`storm.py` and `scripts.py`), so I take them into that same follow-up hash. Each will be mended at its cause, tested, and moved old beside new where anything moves:
1. Canvas loosed, sheeted or goose-winged counts as standing and as work for `shorten sail`.
2. The work in hand is read on every road, and a repeated `reduce sail` chooses the next sail.
3. Hove to, the sail she lies by is kept, or the refusal says what taking it in ends.
4. Fault 94's rule reads her rig as built, or the case of a ship with masts shot away is measured.
5. The lines alone never raise.

Finding 6's docstring and guard are mended there too. Finding 1 is a regression against the trunk. Whether it holds `b9e0762d` back from tonight's run is the lead's to rule; I have left `b9e0762d` as it is.

**The follow-up's branch is `claude/pkg-90-words-lateen`**, cut from `b9e0762d`. Its report sections will go on that branch, in this file.

**The commit that holds these findings** is the one that adds this section to `claude/pkg-90-xebec-words`. The one after it names its hash.

The findings above are held by `c376d0d1` on `claude/pkg-90-xebec-words` (the commit before this line's).

## The words' follow-up is named: `c8934de7` on `claude/pkg-90-words-lateen`, the trunk `34498c38` merged as its last act (nudges 285 to 298) (2026-12-21, 22:35 UTC)

**Named: `c8934de7`.** It is one hash, cut from the words' hash `b9e0762d` with that hash's report commits above it, and it replaces `b9e0762d` at the gate (nudge 287). Its commits:
- `855c20a6`: the first reader's findings on `b9e0762d` and the xebec's four;
- `96ecd130`: the xebec's §38.7, which nudge 290 took into this hash;
- `74797821`: this hash's own reader's findings on `96ecd130`, each taken, with the station gale's digest, which the long days moved;
- `12b521c5`: the trunk `5e05418f` merged, package 148's follow-up in it (`agents/remote.py`, `ui/harbour.py`, `world/knowledge.py`), no file this hash touches;
- `3a07b633`: the trunk `1950c039` merged (nudge 293). While `12b521c5`'s push check ran, the trunk took package 138's replay words and carried fault 142's mend. The one conflict was two appended sections of `docs/dev/TuningNotes.md`, both kept, this hash's first and the trunk's after;
- `c8934de7`: the trunk `34498c38` merged as the last act, records alone since `1950c039` (read file by file).

**The trunk it holds is `34498c38`, and none later.** The trunk has moved since, with code. By the ship session's word it is not merged again here: the lead stages it on the trunk as it then is, and the ship session found it merges into `1a4b2489` with no conflict.

Every change is in `docs/dev/TuningNotes.md`, under "Package 90, the words' follow-up", with its measure old beside new.

**What it mends.** Each is said from the rig's own facts, and each order a line names is one she can carry out as she then stands, given next.
- **The first reader's findings on `b9e0762d`:**
  1. **Loose canvas:** a sail loosed, sheeted home or goose-winged is canvas aloft and work left. The brig's case is pinned to the trunk's (both topgallants clewed up), and so are the goose-winged topsail's words.
  2. **An order in hand is never the order named,** on any road. A repeated `reduce sail` chooses the next lateen.
  3. **Hove to, the sail she lies by is kept,** and is said so. It was met in two long days, below.
  4. **Fault 94's line is read by her rig as built.** Measured first: a brig with every fore yard shot away was told `set plain sail` and had 0.95 to 1.79 kn of sternway after it. She is now told no order over the strong breeze, as before fault 94.
  5. **The lines asked for alone never refuse.**
  6. **The minor three:** the sweeps' words, the guard of more than one mast, and the dead-aft case now asserted.
- **The xebec's four:**
  1. **The warning at "ready about" by its cause:** her lateens shifted in stays, in a fresh breeze or more. It is warned once over 22 kn, carried in the order's own warning, and names her practice for stays, `leave the lateens in stays`, which the tack in hand reads.
     - Measured on six files in six winds at seed 7, and in 240 tacks in gusts and shifts on the xebecs and the tartanes. Every one came round, and leaving the lateens was sooner every time.
     - The tartanes gain a true warning.
  2. **Her own canvas named** when her head comes through the wind, and at her weighing.
  3. **`heave to` names `scud`.**
  4. **`set the storm staysails` names her small lateens and the shift that serves.**
- **§38.7, her builder's reader:**
  - `get under way` hoists her plain sail's lateens once she has paid off. On her two files from Groix road, 600 s after "Under way": 0.76 kn and gathering way in 8 kn, 4.85 in 12, 6.07 in 15, 8.04 in 20, nothing aback. Before, she went 0.69 kn astern under no sail, said to be "under the jib".
  - `heave to` and `lie a-try` read what she carries, so they name `scud` with her lateens furled.
  - "The lateens" and "the small lateens" are understood.
  - `set` of a sail bent in another's place names the shift that serves, in one line for a group.
  - A lateen is shifted in its own words. Her foremost, shifted by the wind with no other sail before it, is told `bear away two points`, measured to keep her full where without it she was taken aback. It is said of a rig of lateens alone, under way, never hove to or at anchor.
  - The gale's road offers her storm canvas at her last lateen.

**What changed for today's ships** (each pinned old beside new):
- the cutter's `set the storm jib`;
- the frigate's `set the driver` and plain sail with the driver bent;
- a set refused with a sail bent in its place, now naming the shift: the frigate's storm mizzen, the topsail schooner's storm trysail and storm jib, the cutter's trysail and storm jib, and the brig's storm trysail, each pinned word for word;
- the group `set the storm canvas`'s words for the cutter, the smack, both schooners and the lugger, each naming its shift, which is carried out (found by this hash's reader);
- the bilander's "topmast staysails", her two, newly understood (found by this hash's reader);
- the polacre's and the tartanes' warning at "ready about": it names `leave the lateens in stays`. Every tick, end and time of the polacre's table is the same;
- the frigate with her fore and mizzen yards shot away, told no order in 25 and 34 kn where `set plain sail` gave her 7.5 kn: the ruling for square rigs, silent where the line had served her (found by this hash's reader);
- in two long days, the one refusal hove to.

The resolver's new plurals are entered only where the plural named nothing before.

**The fifteen pinned long days:** the words' hash (`b9e0762d`'s code) beside this hash's code, first at `96ecd130` and again with every mend of `74797821` on it.
- Against `b9e0762d`, thirteen are the same.
- Two moved by one line each, at the same tick with the same line counts: the station gale (1,750 lines) and the lee shore (1,591). At 25124 the standing order 'shorten sail lying to' was refused, hove to:
  - old: "...; 'take in the main topsail' takes it in.", the topsail she lay by;
  - new: "..., which it leaves on her; she lies to by the main topsail."
- The station gale's digest moves, `8ac90700552d60f1` to `d9d5429cec85c15f`; the lee shore's is not asserted.
- With `74797821`'s mends on it, all fifteen are the same as at `96ecd130`, line for line.

**Does it touch the shared core (rule 5)? Yes.**
- **The words' hash's own touches, as its reader listed them, carried with it:**
  - a polacre's `ship.extra["hove_to"]`, said hove to by her way;
  - `HeaveToScript`'s `off_was` and `swinging`;
  - `band: False` in the watch line's data;
  - two grammar verbs at level 1;
  - the test helper `xebec_shape_doc`, which `test_shorten_sail_refusal.py` and `test_tack_reading.py` now import too.
- **This hash adds, as its own reader lists them:**
  - **state that can be saved:** a field on `TackScript`, `shifting_kn`, with a class default, so a tack saved before it reads as it did; and a key in an ordered tack's params, `stays_warned`, which a tack saved before it lacks and so reads as before;
  - **the grammar:** the noun table gains the plurals of groups named alike, for every ship; a phrase that named something before is untouched;
  - **an evolution's first line:** `data/evolutions/shift_sail.yaml` now takes `{how_shifted}` from the shift's own words;
  - **`tests/conftest.py`'s `SLOW_TESTS`:** this hash's own three slow truths only;
  - **the weighing's behaviour:** a ship whose cast hoists nothing now sets her plain sail's whole lateens. That is the xebec alone; no committed ship of the trunk's has such a rig.
  - **Old saves** load and replay with the new words. On `96ecd130` a save holding `bend` or `unbend` of a whole lateen raised on load (its reader's finding 1); in `74797821` it does not. A tartane's tack in 17 kn or more gains a line.
- **It touches** no time, no physics, no save or replay code and no dependency.

**What I ran before naming (rule 1, with nudge 290's browser plans):**
- **Lint and format,** on the tree of `3a07b633`, whose code `c8934de7` holds unchanged: `ruff check` passes, and `ruff format --check` finds 480 files already formatted.
- **The tests added and changed, and the slow tests of the code changed,** with `--slow`, on this hash's code before the merge: 2,639 passed, 2 failed and 1 xfailed, in 31 files.
  - The two were this hash's own new truths, still holding `96ecd130`'s words for the sail room ("each bent") and for the xebec's small mainsail ("The main small lateen ..."), which its reader's finding 7 moved. Both are moved, old beside new; `test_lateen_gale.py` and `test_canvas.py` then passed 59 of 59.
  - The xfail is the trunk's own (package 37p's, in `test_catalogue.py`).
  - The files run were `test_shorten_sail_refusal`, `test_lateen_gale`, `test_lateen_whole`, `test_tack_reading`, `test_polacre`, `test_tartane`, `test_anchor_words`, `test_lying_to_canvas`, `test_lying_to`, `test_heave_to_guard`, `test_sweeps`, `test_gale`, `test_staying`, `test_rig_words`, `test_lateen`, `test_words_and_waits`, `test_orders_m4a`, `test_crew_orders`, `test_settee`, `test_conftest_lists`, `test_anchor`, `test_orders`, `test_driver`, `test_ports`, `test_canvas`, `test_captains`, `test_catalogue`, `test_grammar_book`, `test_neufchatel`, `test_ship_loader` and `test_captain_trials` (the station gale among its trials).
- **The station gale with its new pin** passed in that run.
- **What the first merge could touch** (`5e05418f`), on its tree with `--slow`: 148 passed in 202 s, none skipped (`test_knowledge.py`, `test_outside_door.py` and `test_harbour.py`). The trunk's new code is the outside agent's door, the harbour's words and the knowledge table's names. `test_knowledge.py`'s guard reads every log kind written in the code, this hash's among them.
- **What the last merge could touch** (`1950c039`; its code is `74abd6f6`'s: the replay's words, the fight on deck in a checkpoint, and the register of what play stores in a ship's `extra`, whose guard scans every store, this hash's among them), on a tree of `3a07b633`'s code (three of the trunk's documents apart) with `--slow`: 1,037 passed, 8 xfailed (the trunk's own) and 2 failed, in `test_known_truths.py`, `test_extra_stores.py`, `test_boarding_checkpoint.py`, `test_replies_placed.py`, `test_fight.py`, `test_checkpoint.py`, `test_replay.py`, `test_weigh_signals_checkpoint.py` and `test_conftest_lists.py`. The guard over a ship's `extra` passes 13 of 13, and truth 7-606's checkpoint list holds.
  - The two were pace truths of truth 51's floor, measured under four workers beside the rest, which the conftest rules out (481 and 450 ticks a second against 500). Run alone (`--slow -m pace`), 15 of 16 pass, and one reads 499 against 500: the gate's day with the region loaded.
  - **The pace, old beside new,** that truth's own measure (the best of three thousands of ticks after a thousand to settle), alone on this machine, the trunk `34498c38` and this hash taking turns, four rounds of two:

    | Round | The trunk `34498c38` | This hash `c8934de7` |
    |---|---|---|
    | 1 | 507, 519 | 535, 529 |
    | 2 | 598, 541 | 524, 543 |
    | 3 | 558, 499 | 515, 587 |
    | 4 | 565, 386 | 454, 565 |
    | Median | 530 | 532 |

  - This hash does not slow the clock beyond the spread between rounds, and the trunk reads under the floor here too. By the lead's ruling of 21 December (carried fault 159), nothing is gated by the pace job, which passes and says its misses; the figures are here to be read..
- **The browser plans** (`tests/test_browser_probe.py`, with `--slow`): 13 passed in 222 s on the tree of `12b521c5`, none skipped, with this machine's Chromium; 13 passed in 294 s, none skipped, on the tree of `c8934de7`.
- **The every-file check over the twenty-six** (`pytest --slow -m every_hull`), with the xebec's two files on the tree (her branch `377815e8` with this hash's code laid on it): 2,141 passed and 5 failed in 507 s, none skipped. The five are among her twelve below: her heave-to guard twice, and the three that fail on her branch without this hash.
- **Her own tests on that tree:** twelve fail.
  - Five are her pins of the words this hash moves, hers to move as she takes it in: her heave-to guard twice and `test_her_heave_to_is_refused_in_words` (`scud` named), and her truths 7-1020 and 7-1021 (her storm canvas offered).
  - Four are her branch's copies of the trunk's `test_lateen_whole.py` pins of the warning's words, which this hash moves in the trunk's file: the warned-once pin, and three of the polacre's put in stays. They come to her with the merge.
  - Three fail on her branch without this hash: two guards of her files and the sweeps' check.
- **Nudge 293's four, on `claude/trial-5`** (`f9af62e7`, read there with `--slow`: `test_anchor_words.py` and `test_xebec.py`, 76 passed and 4 failed):
  - three are her pins in `test_xebec.py`, among her five above: `test_her_heave_to_is_refused_in_words` (`scud` named), and truths 7-1020 and 7-1021 (her storm canvas offered);
  - the fourth, in `test_anchor_words.py`, is no pin of words. It is the guard `test_the_committed_sails_that_keep_their_side_are_the_whole_lateens_named_here`, whose `xebecs` set (her three lateens and three small lateens on each of her two files) trial-5's merge of the two copies left out. Her own copy has it, and her file passes 48 of 48 on her tree with this hash's code, so her merge keeps that set as her copy has it.
- **The long days:** above.
- **The push check (the fast tier on Linux) on the named hash** (`c8934de7`): green, run 50898752726, its three shards: 11,150 passed, 1 xfailed (the trunk's own, package 37p's) and 38 skipped, none failed. The skips are the same 30 browser tests and 8 hull tests as below: shard 0, 3,352 passed, 16 skipped (13 and 3) and the xfail; shard 1, 4,479 and 6 (4 and 2); shard 2, 3,319 and 16 (13 and 3). Windows is not run on a push.
- **The push check on `12b521c5`,** the hash before the last merge: green, run 50408662083, its three shards: 11,143 passed, 1 xfailed (the trunk's own, package 37p's) and 38 skipped, none failed. The skips are the 30 browser tests (no Chromium on the runner) and the 8 hull tests that read `f5be9110`'s history, which a shallow clone lacks: shard 0, 4,208 passed and 16 skipped (13 and 3); shard 1, 3,707 and 6 (3 and 3); shard 2, 3,228, 16 (14 and 2) and the xfail. Windows is not run on a push.
- **The words' hash's own hand-started check** (`b9e0762d`, run 50376527840): shard 0 was green with 4,197 passed. Shards 1 and 2 failed at checkout in GitHub's outage of 20:05, so no test ran on them.

**Readers (nudge 287: two, my independent reader one of them).**
- **The first reader read `b9e0762d`.** Its findings are in this report at `c376d0d1` on `claude/pkg-90-xebec-words`; each is taken in `855c20a6`, above.
- **This hash's own independent reader read `96ecd130`** cold, against `b9e0762d`, in its own worktrees, and ran what it found. Its findings, and how each is taken in `74797821`:
  1. **`bend` and `unbend` of any whole lateen raised `AttributeError`** (the tartanes, the polacres and the xebecs), so an old save holding one would not load. The shift's first line was on the sail work the three share; it is on the shift alone. A truth bends and unbends the tartane's mainsail and the polacre's foresail.
  2. **The storm canvas's refusals named a shift already in hand,** which given again failed. They read the work in hand and name the next shift, or say the shift given is in hand. A truth on the xebec's gale road.
  3. **The lugger was named `shift the mainsail for the taille-vent`, which was then refused.** The shift finds its sail with a hyphen read as a space; a truth carries it out.
  4. **The station gale's digest moved and was not recorded.** It is moved, old beside new, above.
  5. **"She has no sail before her mizen" was untrue of the polacre and the tartane.** It is said of a rig of lateens alone, never hove to or at anchor. A truth on the polacre.
  6. **The warning named a second tack:** given at "ready about", the tartane tacked at 621 s and then back at 712 s. It names `leave the lateens in stays`, which the tack in hand reads. Given at the warning, seed 7, 17 kn, the tartane is tacked in 92 s (621 s shifted) and the polacre in 368 s (542 s). A truth on the tartane.
  7. **The low points:** the spares are "to be bent" in a place, and one alone is not "each"; a refusal names both sails by her own names; a blown-out large sail is named for its shift; a xebec with her small lateens bent is got under way under them.
  8. **Tests proving less than they said.** `test_canvas.py`'s pin matched the names with wildcards and read its expectation from the code under test. It is now word for word, from the ship file. Two truths now say in their docstrings what they prove.
  - It confirmed sound, by running: the weighing (4.83 kn at 600 s in 12 kn, both files); `scud` named and taken; every other named shift carried out; the `standing`, `_in_hand` and `lies_by` mends; no order named at anchor; the weighing the same on all twenty-four ships of today.

**Left, not this hash's:**
- **"Full and by"** closes every fore-and-after's weighing, said of the cutter at 98° off and of the xebec at 112°.
- **The xebec's shape in the tests** (its lateens drawn without their corners) is cast and set but lies aback after weighing, where her files sail off. Its truth holds the words alone.

Ship session: the words' follow-up is named, so the xebec's builder can take it in.

## The words' follow-up is named again: `96785262` on `claude/pkg-90-words-lateen`, the trunk `e272879d` merged as its last act (nudges 303, 306, 307, 311 and 315) (2026-12-22, 06:58 UTC)

**For the lead's reader: what changed since `c8934de7`, and nothing here waits on the push check.**
- **The code,** the first two files being nearly all of it:

```bash
git diff c8934de7 96785262 -- freesail/orders/storm.py freesail/evolutions/scripts.py freesail/evolutions/runner.py freesail/orders/resolve.py freesail/orders/sweeps.py freesail/world/ships.py
```

- **Its truths:** `tests/test_shorten_sail_refusal.py`, `tests/test_lateen_gale.py`, `tests/test_sweeps.py`, `tests/test_agents.py`, the one digest in `tests/test_captain_trials.py`, and the lists in `tests/conftest.py`. Anything else that range shows is the trunk's.
- **What to judge,** each with its section below:
  1. nudge 303's two musts: over the storm line (`storm_canvas_step`, `beyond_the_list`) and hove to (`lies_by`);
  2. the rule as amended by nudge 315 (`her_last_forward`), and the tartanes' mizen coming in first;
  3. `scud`'s last line (`ScudScript`) and the "box her off" advice (`no_head_yards_words`);
  4. the three places the sweep found, and the two after them (`lets_her_pay_off`, `lateen_wear_given_up`, `lateen_no_try_words`).
- **Three things are for the lead to rule or confirm:**
  - over 40 knots, with sail abaft standing, the storm staysail takes the place of her fore staysail, as on the trunk (my reader's fourth to sixth looks);
  - the hands take a lone jib in at its limit before the storm staysail is bent (the last list);
  - the list's own reduction can take a ship out of her heave-to, the brig's among them (the last list).
- **One thing is not met, and goes to X-9 as nudge 328 allows:** the `heave to` that `lie a-try` names a tartane does not always lie her to. The table is under the sweep's places. If X-9 parts from this stage it comes back here.

**Named: `96785262`.** It replaces `c8934de7`, which the lead's reader sent back. It mends the two musts of nudge 303 and must 1 of nudge 306, each at a cause wider than the ship it was met on. The seven shoulds and one of the two mays of 303 are taken, and the `_in_hand` mend has moved in from X-9 with its test and its proof. The hole you found in the last-sail rule on `665ceca6` is mended, and nudge 311's three are answered below. **Since `afd828d9`, which you sailed, three things more have been mended:** the tartanes' own sternway in gusts, two refusals that named an order she is refused, and what my reader's look at the mends found (a lone jib taken in over the storm line among them). Every measure is in `docs/dev/TuningNotes.md`, under "Package 90, the words' follow-up sent back".

### `reduce sail` never takes in the sail she bears away under while any sail abaft it stands (nudge 307)
**Built as ruled, for every rig,** in the order and in every order a refusal names. The rule stands once, in full, in the notes and in `storm.her_last_forward`: *`reduce sail` never takes in the sail a ship bears away under while any working sail abaft it stands; under storm canvas alone she has reached her end.*
- **The xebecs:** her main, then her mizen; her fore left.
- **The polacres:** her mizen lateen once her topsail is close reefed. Then the words name the fore lateen's reef, the main course's, the mizen topsail, the main course and the main topsail, and the fore lateen last.
- **The tartanes:** her mizen first, her main last. **This is new since `afd828d9`:** her mizen came in third till now (below).

**The hole on `665ceca6`: found, and mended.** The storm staysail counted as a second sail to bear away under, so it released the polacres' fore lateen with her mizen, or her course and topsails, still up.
- **Now a storm staysail counts neither forward nor aft,** and a jib does not release the lateen either. The fore lateen comes in when nothing stands abaft it.
- **The truth reads her way each second through each step,** and for half an hour after the last. It runs in gusts, both polacres, 40, 42 and 45 knots, four seeds. The road truth in a steady wind reads each second now too, and the tartanes have a gust truth of their own.
- **Both polacres, 40 to 45 knots, seeds 1 to 16:** by the old rule four roads went astern, for 204 to 311 seconds; by this one none does.
- **The cost:** kept to the last, her fore lateen splits in about six more of those gales. Where the gale splits it before your first order she goes astern for 109 to 659 seconds under either rule, for want of any sail to keep. `scud` runs her from there.
- **The end of her road** names `reef the foresail`, `reef the mainsail`, `take in the mizen topsail` where it still stands, `take in the mainsail` and `take in the main topsail`; then `reduce sail` takes in the fore lateen.

**The tartanes in gusts: found by this sweep, and mended.** `reduce sail` hauled her jib down, or shifted it for her storm jib, with her mizen standing whole. In a steady wind she bore it. In gusts she came up, was taken aback, and lay so for up to 14 minutes, where with no order given she never did. Her mizen is now the first thing in wherever her jib is to come in, and is named before the reef of her great lateen. Both tartanes, 20 to 45 knots by fives, six seeds, 72 roads:

| Seconds going astern, and on how many roads | Before | Now |
|---|---|---|
| With a working sail whole and standing | 6,256 s, 11 roads | **none** |
| Her great lateen split by the gale | 215 s, 2 roads | 441 s, 3 roads |
| Under her storm jib alone | none | 192 s, 2 roads |
| With no sail set, her last taken in | 395 s, 6 roads | 919 s, 12 roads |

- **Told to heave to in 35 knots she now lies to,** by her topsail aback against her great lateen; before, neither tartane ever did there. The refusal keeps that lateen for her and says it holds her head up.
- **Three pins moved for it,** old beside new in the notes: truths 7-741 and 7-742, and the tartane's reduction in `tests/test_lateen_gale.py`. In 35 knots she stands under her great lateen and topsail when she is refused, where her mizen stood too.
- No other of the twenty-four files is reached.

**The xebecs and the polacres in the same gales,** 144 roads:
- **The merchant xebec** never goes astern.
- **The xebec** does on one seed (3), in the first order: the gale takes her aback before her main is in. With no order given she lies aback there for 479 to 642 seconds; `reduce sail` has her sailing in 50 to 206.
- **The polacres** do at bare poles, after the last sail is taken in as named, for 16 to 55 seconds at 0.7 knots or less; and on four roads in 45 knots where the gale had already split the fore lateen, for 266 to 782 seconds.
- **`scud` at the end of every one of the 216 roads was taken, and ran her.**

**Every other rig.** To 35 knots none broke the rule and nothing is changed for them. **From 40 knots, with a storm staysail set, they did, and are mended by the same line:** the fore topsail came in while the main topsail stood (the cutter's topsail and the foresail of the lugger, the schooners and the hermaphrodite brig likewise, before her mainsail). The corvette, the frigate, the lugger, the razee and the sixty-four go astern for less time by it in 45 knots in gusts, and no ship for more.

**A finding, not built (nudge 315).** Four square-rigged ships would lie better in 45 knots in gusts with the fore topsail kept, close reefed, over her storm staysails:

| The half hour after the last order | Under her storm staysails alone (as the trunk, and now) | With her fore topsail kept |
|---|---|---|
| corvette, seed 5 | 449 s astern | none |
| frigate, seeds 3 and 5 | 609 s, 514 s | 373 s, none |
| razee, seed 5 | 507 s | none |
| sixty-four, seed 5 | 466 s | none |

It would heel the nine square-rigged ships up to 12 degrees more in a gust.

**Her heel under the fore alone,** which the lead asked for before taking it. Seed 7, steady wind, with the other wind speeds in the notes:

| | 20 kn | 30 kn | 35 kn | 45 kn |
|---|---|---|---|---|
| Xebec, plain sail | 15° | 28° | 35° | 48° |
| Xebec, her fore alone | 6°, 106° off, 4.2 kn | 12°, 108°, 6.3 | 17°, 110°, 7.2 | 23°, 133°, 8.8 |
| Polacre, plain sail | 7° | 14° | 19° | 28° |
| Polacre, her fore alone (reefed) | 4° with her jib, 68° off, 3.8 kn | 8°, 68°, 4.2 | 11°, 68°, 4.9 | at her storm staysail: 11°, 96°, 3.3 |

**More than one seed:** seeds 1 to 6, both tacks, gusts and shifts, an hour each in 35 and 45 knots, on both xebecs, the polacre and the tartane.
- Under her last lateen no ship ever had less than 2.9 knots of headway, and `scud` ran her from every one.
- The xebecs' mean heel is 16 to 20 degrees in 35 knots and 19 to 23 in 45. The greatest in a gust is 29 and 43.
- **She yaws under it,** between 65 and 178 degrees off over the hour in the gusts. That is what a player sees in place of the sternway, and `scud` steadies her.
- One xebec in twelve hours at 45 knots (seed 3) split her fore lateen in a gust, and drifted at half a knot astern for 22 seconds under no sail.

### Both polacres in 30 knots
- **On `279b71dd` it is as the lead's reader found.** After her fore lateen came in, the trader lay 53 degrees off going 1.0 knot astern, then 48 degrees and 1.7. The polacre of war lay 45 degrees off, then 46, going 1.3 and 1.6 astern.
- **On this hash neither goes astern at any step:** 68 degrees off throughout, 7.3 knots after her mizen comes in and 4.2 under her fore alone.
- 20, 35 and 45 knots are the same in kind, and in the notes' table.

### `scud`, the wear and the box-off (nudge 306)
- **`scud`'s last line reads her head and her way** (carried fault 180), on every rig. Where she has not paid off: "Could not bear up: she has not paid off, and lies 71 degrees off the wind, going astern; 'take in the mizzen lateen' lets her pay off, then 'scud'." It is named only where it would run her, and every sail that keeps her from bearing up is named, not the first alone.
- **`wear ship`'s end is not the same lines.** It reads her head and her way already ("she has sternway yet", or "Could not wear: she came round and lies 50° off the wind in irons, with ... sternway"), so it is left. The first of those names no order; it is yours to carry if you want one there.
- **"Box her off!"** is not said to a ship with no head yards. She is told `wear ship` where it fills her (the xebecs with the fore lateen standing, 8 of 8, and the boats' lone lug), and otherwise which sails to take in before `scud` (27 of 27).
- **The notes' "Scudding before it ... 599 s after it"** is corrected: it was the order's time limit running out. `test_xebec_3` reads her head and her way.

### The three more places the sweep found, and two after them
**Every line that names an order was followed from the state it was said in:** the six lateen ships in 22, 28, 36 and 44 knots, from many states of their canvas, 423 states and 362 lines, each order given in turn. All serve. `lie a-try` was not among the four orders asked then; one line of its does not always serve, and is under the table. The tartanes' were made again on this hash, their mizen coming in first since; the others' are from `afd828d9`, whose words for them have not moved. Three places did not serve at first, and two more were met after `afd828d9`, on the two orders that sweep had not given:

| Where | `c8934de7` | Now |
|---|---|---|
| 1. `heave to` and `lie a-try` refused. The xebec, 36 kn, her fore lateen in, 40° off going 1.9 kn astern | "She will not lie to under her lateens: there is no sail to bring her to; 'scud' runs her before the wind instead." It left her 39° off, going astern. | "...: there is no sail to bring her to; 'take in the mizzen lateen' and 'take in the main lateen' let her pay off, then 'scud'." |
| The tartane, 22 kn, her mizen alone set, 72° off going 1.3 astern, `heave to` | "No head sail is set to haul to windward, nor a topsail to lay aback." | "...; 'take in the mizzen lateen' lets her pay off, then 'scud'." |
| 2. A wear given up, no head yards. The xebec, 16 and 25 kn, her fore lateen in | "Could not wear: she would not come round, nor pay off. 'Box her off' pays her head off and fills her." She is refused that. | "...; 'take in the mizzen lateen' and 'take in the main lateen' let her pay off, then 'scud'." |
| 3. A wear given up, the polacres. The polacre of war, 28 kn, her fore lateen in | "Could not wear: she would not come round." | "Could not wear: she would not come round, nor pay off; 'take in the mizzen lateen', 'take in the mizzen topsail', 'take in the main topsail' and 'take in the main course' let her pay off, then 'scud'." |
| 4. `lie a-try` refused the tartanes, topsail and jib in, 36 kn, 31° off going 1.7 astern | "Her lateens would drive her on under the topsail; 'heave to' is her way of lying to." `heave to` was refused in its turn. | "Her lateens would drive her on, and she cannot heave to: no head sail is set to haul to windward, nor a topsail to lay aback; 'take in the mizzen lateen' lets her pay off, then 'scud'." |
| 5. `box her off` refused a ship with no head yards. The xebec, her fore lateen in | "She has no head yards to brace abox. Taken aback, 'wear ship' fills her." Under after sail alone it left her 42° to 50° off, going astern. | "She has no head yards to brace abox. 'Take in the mizzen lateen' and 'take in the main lateen' let her pay off, then 'scud'." |

**One order named still does not always serve, and I leave it: the `heave to` that `lie a-try` names a tartane.** The words are the trunk's. I had counted `heave to` as serving when it was taken; read by how she lies eleven minutes after, both tartanes:

| Her canvas when `lie a-try` is refused | Where the `heave to` it names, given at once, has her |
|---|---|
| Plain sail | Lies to in 16 to 32 kn, 59° off, 0.9 to 1.5 kn ahead. From 34 kn she falls off as far as 115°, up to 1.8 kn astern, or stands on at up to 2.1 kn |
| Her jib in | Never truly: 24° to 72° off, about a knot astern in every wind from 16 kn and up to 2.5 from 42. "Hove to" is said to 20 kn; from 24 it is given up |
| Her great lateen and topsail in | 82° off, 0.4 to 1.0 kn astern to 28 kn; then 50° to 115° off and up to 1.8 astern |
| Her mizen in | 80° off, half a knot ahead or more in 16 kn; from 20 she falls off, 90° to 132°, and runs at up to 7.8 kn |
| Her topsail in, the jib and both lateens set | Lies to in every wind tried, 12 to 40 kn, 46° to 52° off, half a knot or less (the tartane alone) |

- **She is told when it fails,** within ten minutes, and what is named then serves: 23 of 25 on her own road, 20 to 45 knots. The other two are `Fill away` in 45 knots with her topsail in: under way within three minutes, going astern again at fifteen.
- **I wrote a mend in words and took it out.** It named the missing sail, then her topsail in over 28 knots, then `heave to`. It served the tartanes, but was false for the tests' hull of her rig in 35 knots, where the old words hold; `test_lie_a_try_is_refused_her_in_words_that_name_her_heave_to_and_it_lays_her_to` caught it. What lies her to goes by her sheets, her hands and her hull, and no figure of the wind says it.
- **So the fault is the heave-to's, not the words',** and it goes to X-9, as you wrote and nudge 328 allows. By the letter, nudge 306's must is unmet in this one place until then.

### What this hash changes in what a ship of the trunk does
**The tartanes' `reduce sail` takes in their mizen** wherever it takes in or shifts their jib, and an old journal of one shortened in a gale replays otherwise from there.

**The polacres' `reduce sail` and `shorten sail` take in their mizen lateen,** in every wind, where the trunk refuses. The first naming compared with `b9e0762d` and left it out.
- **An old save of a polacre shortened in a gale replays otherwise from its journal:** the `reduce sail` the trunk refused is accepted.
- **`scud`** can now end in "Could not bear up: ..." on any ship.
- Every ship coming to keeps her head sails through a `reduce sail`, and lies to.

### Nudge 303's musts and shoulds
**Must 1, over the storm line: mended for every rig.** From 40 knots the plan counted on `set the storm staysails` wherever one was not set, and the refusal went back to the list's words wherever that line could do nothing. The order and the plan now read one thing: what can be done for each storm sail now, or why it cannot. The refusal in the list's words is still written in `freesail/orders/__init__.py`, after the lines have failed, and that file is not mine. The cure that cannot go stale is to choose the refusal there; it is yours to give out.

**Must 2, hove to: no sail that holds her head up is taken in or named while she lies to, or a-try.** The cutter, the hermaphrodite brig and the lugger met the same fault in this hash's own words and are mended with the polacres. The words say what she lies by and what holds her up.

**The shoulds:**
1. The change to the trunk's ships, above and in the notes.
2. `scud` is named at the last sail and with none set, on every rig, from 34 knots; and where a ship is refused `heave to` with no head sail or topsail set.
3. A lone storm sail is left on her.
4. While a storm jib is shifted she is told what stands and the next order.
5. The sweeps' words are the xebec's builder's three, word for word (§46.8).
6. The declaration of moved words is filled in, each run on the trunk and here.
7. **Against the trunk** (`e272879d`): the slow list has 618 tests where the trunk has 587, 31 gained and none lost; the every-hull list 148 where it has 142, 6 gained and none lost. The station gale's digest is `1a2908e3c931ca17` for the trunk's `ae39c66eeca93425`, 1,750 lines for 1,749.

### Nudge 311's three
1. **`_in_hand` and a sail being trimmed: answered.** On this hash both xebecs in 35 knots, `trim sails` and two seconds later `reduce sail`: accepted, steady and in gusts, and the main lateen comes in. It begins once the trim is done (carried fault 108's kind).
2. **The sweeps' words: answered.** "Her sixteen sweeps, three men to each, are kept lashed inboard this cruise; in a calm she lies at her drift till a wind comes." and "She carries no sweeps.". The two phrases are still in the game elsewhere, in files that are not this hash's: "her file lists none" in `orders/fishing.py` and "not yet in the game" in `orders/damage.py`.
3. **The two comments: corrected,** which was less than narrowing the code. `orders/resolve.py` says the plural is for any rig and that the bilander gains "the topmast staysails" by it. `world/ships.py` says the last word after a hyphen names her: "fishing-smack" a smack, "cutter-brig" a merchant brig.

**The mays:** a topsail going up is reefed before a lateen comes in. The brig in 35 knots after a wear given up is left: her row was measured to 25 knots, and the chooser past it wants its own measure.

### The nine ships at 45 knots, as three faults
By the wind and running, what each was told on `c8934de7` and is told now at the same place:

| Ship | `c8934de7` | How long it lasted | Now |
|---|---|---|---|
| polacre | The list's words, naming nothing: "'reef the topsails, one reef': Nothing done: the main topsail is already close reefed ..."; her lateens, course and topsail standing | 40 minutes and more | "she stands under the storm staysail, the foresail, the mainsail and the main topsail close reefed; 'reef the foresail' reefs it" |
| polacre of war | the same | 37 minutes; running, 40 and more | the same |
| cutter | the list's words while her storm jib was shifted | 7 minutes | "she stands under the foresail, the mainsail and the topsail close reefed; the work given on the storm jib is in hand; 'reef the mainsail' reefs it" |
| tartane | the same | 9 minutes | "she stands under the mainsail and the topsail close reefed; the work given on the storm jib is in hand; 'reef the mainsail' reefs it" |
| coastguard tartane | the same | 7 minutes | the same |
| smack, by the wind only | the same | 3 minutes | "she stands under the foresail and the mainsail; the work given on the storm jib is in hand; 'reef the mainsail' reefs it" |
| merchant brig, by the wind only | the list's words while her fore storm staysail was set | 2 minutes | "she stands under the fore storm staysail loosed, the foresail close reefed, the fore topsail close reefed, the main storm staysail and the main topsail close reefed; 'take in the foresail' takes it in" |
| lugger | a circle at her last sail: "'take in the storm jib' takes it in", and the next `reduce sail` set it again | for good | "she stands under the storm jib, which it leaves on her; 'scud' runs her before the wind under it" |
| hermaphrodite brig | the same, her fore storm staysail | for good | the same |

The first two rows are must 1, the next five should 4, the last two should 3. **All twenty-one ships' roads,** 168 a side: on `c8934de7`, 47 ended in the list's words and 8 went round in a circle; now none does either.

### The fifteen pinned long days, old beside new
Each sailed whole, seed 7, on this hash's code, on the trunk's (`b30d2c0b`; since then only documents, the chart's credits with their tests, and the harbour's list of their sources have moved on it, and no ship's day reads those) and compared line by line.
- **Beside `c8934de7`: thirteen the same, two moved,** in the text of the standing orders' refused `shorten sail` alone, at the same ticks. The station gale has two such lines (28800, 50040) and the lee shore four (12180, 30960, 32460, 38935). Five gave the list's lines, each already done, and now say what she stands under and what serves. The sixth named `take in the mizzen topsail`, a sail she comes to by, and now leaves it on her.
- **One pin moves for it:** `TRIAL_STATION_GALE_DIGEST`, `d9d5429cec85c15f` → `1a2908e3c931ca17`. The lee shore's digest is not asserted.
- **Beside the trunk: six the same, nine moved,** 39 lines gained and 38 lost. They are 17 waits said as they are, 7 anchorings with no brail and 15 gale refusals, all in words declared before or here. Every other line is the same, at the same tick.

### My independent reader, seven looks, and what was done
**The first, at `279b71dd`'s code: ten findings.** By its own second reading seven were mended and three in part; what was left of the three:
- Lying a-try, the polacre was left under her whole fore lateen at 8 to 9 knots (this hash's own regression). Mended: what she lies by is read, and the lateen comes in. **Left:** in 45 knots a-try, her mizen blown out, she is still told "she lies to by the main topsail".
- `set the storm staysails` counted any bending in hand as "set", and `scud` was named where it cannot run her (both this hash's own). Both mended whole after the second reading.
- **Left, for your judgement:** the topsail schooner hove to in 46 knots heels 38 degrees under her whole gaff sails. She is told what she lies by and what holds her head up, and no reef is offered.

**The second, at `665ceca6`: two musts, six shoulds, three mays.** The musts: a lone jib was taken in with sail abaft standing, and `scud` was named where she had too little way to bear up. All are mended but one, which is the trunk's too: other rigs go astern for a time as a gale strikes them (the last list).

**The third, at `ede1f99e2` to `dfd4cd0dc`: two musts, four shoulds, six mays.** The notes call it the second look.

| | Found | Done |
|---|---|---|
| Must 1 | From 40 knots `reduce sail` took in her only sail forward long before the storm staysail was up: the polacre 1,864 s astern, the cutter 562 s, six others at 42 knots | Mended: the jib stays on her till what stands abaft is in, beside the storm staysail too. A cutter's topsail no longer counts as the sail she bears away under. Table below |
| Must 2 | A tartane hove to was told `take in the mainsail`, and it ended her heave-to | Mended: her great lateen is kept with the mizen set |
| Should 3 | Any work in hand on a sail abaft, even a trim, brought the old wrong orders back | Mended: ten states with work in hand, every order named ran her |
| Should 4 | `set the storm staysails` after `belay that` was refused for good | Mended: the frigate in 45 knots sets both |
| Should 5 | In gusts under 40 knots the hands take the jib in at its limit and leave her astern | Not cured. She is told what serves; see the last list |
| Should 6 | The tartanes: 2 of 66 random roads still over five minutes astern, under the great lateen alone | Not mended here: carried fault 188's kind, for X-9 |
| Mays | Words with the storm staysail standing, two docstrings, `box her off` before the wind, a thin test of the boat, a placeholder in the notes | All taken |

**What must 1's mend does,** the longest stretch astern with her jib the only sail forward, `reduce sail` and what it names every ten minutes:

| | Before | Now |
|---|---|---|
| smack, 42 and 45 kn | 1,170 s, 1,171 s | none |
| hermaphrodite brig, 42 kn | 658 s | none |
| cutter, 42 and 45 kn | 649 s, 562 s | 39 s, 70 s |
| both schooners, 42 kn | 594 s | 41 s |
| lugger, 42 kn | 2,448 s | 1,466 s |
| brig, 42 kn | 1,380 s | 1,135 s |
| merchant brig, 42 kn | 1,867 s | 1,147 s |

- **The polacres gain in 40 and 42 knots and lose a little in 45.** Twelve gales each, every second astern added up: 24,814 before and 22,100 now in 40 and 42; 6,923 before and **8,575 now** in 45. This is only with the fore lateen already in by the player's own order; by `reduce sail` it is the last sail of all.

**The fourth, fifth and sixth, at `9dc2e967b`, `860433067` and `d0906c09a`: five musts, two shoulds, seven mays,** the musts all from one place. Must 1's mend was built for every head sail, and the storm staysail goes up in place of a fore staysail or a fore topmast staysail.
- **The musts:** such a staysail forgotten beside the storm staysail till it split (the brig, 45 knots); the polacre's split with nothing said and no storm canvas bent (41 knots); the same after a `reduce sail` that was refused; "... is left on her while she comes to" said each second, up to 599 times; and "the hands take it in before it goes" said of a sail that then split.
- **I mended the first two as they came, and the next look found the next.** So that part is taken out, by measure: keeping such a staysail saved none of the fourteen ships that have one more than 100 seconds astern, and could cost the hermaphrodite brig 800. The rule over the storm line is for a jib, where it serves (the table above). **This is the one place the code departs from the letter of the rule, and it is yours to confirm:** over 40 knots, with sail abaft standing, the storm staysail takes the place of her fore staysail, as on the trunk.
- **The promise is mended in words:** where the jib's strain is said dire already, "It is carried at its limit, and may split before the hands have it in."
- **Should, mended with it:** the cutter in 38 knots was told "no other sail forward bears her head off" with her topsail and jib set.
- **Should, not built, by measure: the cutter in 45 knots with all her sail set goes astern for about twenty minutes** by the road, before this hash and now. The gale does it: with nothing ordered she lies aback for good. Keeping both her head sails, as was suggested, gets her out later in two gales of three (1,441 seconds against 1,121).
- **Mays left:** the mark on a kept jib lasts when the wind falls, as it always has; and the hermaphrodite brig with her storm staysail blown out is led to no sail at all, and told `scud`.

**The seventh, at `466c31257`: sound to name.** No must, one should, four mays. Eleven staysail roads are the same as before the part was built, line for line and tick for tick.
- **Should, mended: a figure of mine did not hold.** I had written that keeping the staysail left the hermaphrodite brig astern twice as long. That is so when she has sailed forty minutes before the gale, on ten gales of ten. After seventeen minutes keeping it saves her 54 to 100 seconds of about 1,700, on ten of ten. The notes, the code's words and this report say so now. That commit's message still has the old claim, and the next one corrects it.
- Two mays are mended: a docstring, and a truth that no longer checked that the storm staysail is bent.
- **Two are left:** "may split" is also said where the strain was dire hours before, which errs on the safe side; and two jibs kept at once would both be said to come in at the next order, though the lower stays. The second is by reading, and neither of us could bring it about.

### What was run
On `466c31257`, whose code is this hash's but for two docstrings and the harbour's list of the chart's sources, which came with the trunk; each run whole, none skipped:

| | Outcome |
|---|---|
| `test_shorten_sail_refusal.py` and `test_lateen_gale.py`, the slow with the fast | 160 passed, and 160 passed again on this hash |
| The slow tests of the code changed: `test_anchor_words` 44, `test_canvas` 3, `test_captains` 12, `test_captain_trials` 5, `test_catalogue` 10, `test_crew_orders` 2, `test_heave_to_guard` 24, `test_lying_to` 6, `test_lying_to_canvas` 20, `test_neufchatel` 1, `test_orders_m4a` 2, `test_polacre` 93, `test_ports` 9, `test_rig_words` 2, `test_staying` 12, `test_tack_reading` 14, `test_tartane` 1 | 258 passed, **1 failed**, 1 the trunk's own expected failure (package 37p's backing and filling) |
| `test_sweeps.py`, `test_agents.py` and the browser plans (`test_browser_probe.py`) | 160 passed, 1 the trunk's own expected failure (decision 60) |
| Every test over every hull | 2,000 passed |
| On this hash, what the trunk's merge brought: `test_harbour`, `test_credits`, `test_downloads`, `test_heights`, `test_page_credits`, the slow with the fast | 163 passed |

- **The one that failed is the station gale's digest,** above. It should have been moved with the commit that changed the words. It is moved, and passes on the commit that moves it.
- **Since `466c31257`** two docstrings and one truth have changed (it asserts again that the storm staysail is bent). That truth is among the 160 run again on this hash.
- The pinned days of `test_known_truths.py` were sailed whole for the table of long days, and none has moved since `c8934de7`.
- **The last sweeps, all finished, on this hash's code:**
  - All twenty-one ships' roads, 35 and 45 knots, by the wind, running, hove to once the gale is on, and hove to in 15 knots before it comes: 168. None ends in the list's words, no sail taken in comes back, and no order named is refused. Beside `afd828d9`'s code eight of the 126 made on both differ, all the two tartanes' (her mizen in first; her great lateen kept hove to).
  - `reduce sail` with work in hand, 156 cases: the same as before, every one.
  - The orders the lines name, followed: 1,086 states, above.
- Lint and format are clean. **The fast tier is the push check's,** which runs on this report's commit: its tree is the named hash's and this file. Its outcome follows in a push of this file alone.

**Found, not mended:**
- **A lone jib at its limit is taken in by the hands before the storm staysail is bent,** as the trunk has it on every rig, and a ship can lie astern for it: the polacre in 40 knots for 25 minutes, her fore lateen already in by the player's order. The bending waits behind the topsail's reef and takes 980 seconds alone. She is told the orders that serve, and given then they ran her in all three gales tried. Bending the storm staysail first would cure it, and would move the trunk's gale days, so it is yours to rule.
- **A gale over 35 knots ends a tartane's heave-to by itself,** three to five minutes after it comes on, whatever is ordered. She is told "She has fallen off ...".
- **The tartanes under the great lateen alone, taken aback,** are named no order (two gust roads, 955 and 912 seconds), nor when their own `box her off` fails in 24 to 36 knots: "Could not box her off: she would not come round." Both are carried fault 188's kind, and go to X-9 with it.
- **Over the storm line, the storm jib that `reduce sail` ordered goes up while the tartane lies to, and fills:** the coastguard in 45 knots is then hove to no longer, 63 degrees off making 4 knots. The storm canvas is the list's own, on every ship that lies to.
- **The merchant xebec goes astern for about five minutes in the middle of her own wear,** from plain sail in 16 knots and over, while her foresail and mizen are shifted. She is worn in about 19 minutes and sails off at 8.6 knots. It is the same on `c8934de7`, and is hers and X-9's.
- **The list's own reduction can take a ship out of her heave-to,** and it is the trunk's: the brig hove to when 35 knots comes on, two `reduce sail` take in her spanker, and she falls off to 95 degrees. The razee and the seventy-four do so in 45. The polacre's rule could be every rig's (no after sail in while she lies to), but it changes what today's ships do, so it is yours to rule.
- **Ships with their forward sail still set go astern for a time as a gale strikes them,** griping, until they are shortened: the brig, the cutter, the hermaphrodite brig, the schooners, the frigate, the corvette and the two-deckers among them. It is the trunk's sailing, not the words'.
- **With a topgallant yard carried away, `scud` and `wear ship` are both refused:** "Could not brace the fore topgallant yard: The fore topgallant yard is wrecked." The bilander, 36 and 42 knots, all plain sail set. The trunk's, and she can run or wear no other way.
- **A wear given up in 28 knots and over names an order that does not serve** on the brig, the bilander and the corvette (`set the jibs`, `take in the spanker`, `box her off`): the row measured to 25 knots, met past it.
- **A square-rigged ship with no sail set** is refused `heave to` with "No sail is set on the mainsail to lay aback.", and no order is named (the trunk's words).
- **A kept jib can split before the hands go to it,** and the wait is package 125's: they go at the first dire strain line said since it was kept, and that line comes at most every ten minutes. The words say so now. The frigate's jib, alone forward in 41 knots, splits after 209 seconds, where the trunk had it in at 87: that is the rule's price there. To send the hands at once would take in the very jib the rule keeps, so I left it.

**For the xebec's builder:** her last-lateen refusal names her fore lateen now, and `reduce sail` takes her mizen in second. Her pins of both are hers to move as she takes this hash in.

Ship session: the words' follow-up is named, `96785262`, and the lead's reader can begin on it now. The push check's outcome follows here.

## The words' follow-up is named a third time: `1945f697` on `claude/pkg-90-words-lateen` (nudges 344 and 345) (2026-12-22, 08:52 UTC)

**Named: `1945f697`.** It is `96785262` with its push check's failures mended.
- **Only tests changed, and one comment.** The comment opens `data/evolutions/scud.yaml`, and the library's catalogue prints it. No order, rule, number or word said in the game is touched, so the runs made on `96785262` stand.
- **The trunk is not merged again.** Since `e272879d`, which is in it, the trunk has moved in `docs/` alone (read at `01d7b409`).
- **Run on this hash, here:** `tests/test_orders.py`, `tests/test_in_world.py` and `tests/test_tartane.py` on the fast tier, 888 passed; one slow test of the tartane's left out, none skipped. Ruff clean.
- **Its push check:** started by this push. It has to be green and read before the hash merges, and I add its outcome here when it ends.

**The check on `96785262` (run 50995525358) failed on more than you read.** You read one shard of three. All three have ended: 11,209 passed and six failed, the four rows and two more. I named that hash before its check had been read, and had not run these three files. `tests/test_orders.py` now runs before I name anything that touches the orders.

| What failed | Cause | Mend, old beside new |
|---|---|---|
| `tests/test_orders.py`, `shorten sail` for the frigate, the schooner, the cutter and the brig | the order is refused with nothing set, and the table's ship has nothing set | the ship had nothing set → she has her topsails set before the order. The reefs begun (three, one, one, two) and the words asked for are as they were. One row is added: the frigate with nothing set, "Could not shorten sail: she has no sail set." |
| `tests/test_in_world.py`, the catalogue | my comment in `scud.yaml` named a package and a nudge, and the catalogue is read in the game | "...and what lets her (package 90, nudge 306)." → "...and what lets her." |
| `tests/test_tartane.py`, the refused `heave to` | nudge 306's rule tells a lateen ship going astern what serves, and I had not moved this pin | "...nor a topsail to lay aback." → "...nor a topsail to lay aback; 'take in the mizzen lateen' lets her pay off, then 'scud'." |

**The four rows as they stood held nothing true of the game.** The table's stand-in runner takes any order, so it began reefs in furled topsails, which a crew refuses. On the trunk the frigate, the schooner, the cutter and the brig start the same reefs from their topsails as they do here, in the same words.

### Who else gives `shorten sail` to a ship with nothing standing
**The refusal fires nowhere it should not.** I gave the order by each road on the trunk (`e272879d`) and here, on the trunk's nineteen ships unless a row says otherwise. No sail moves here that did not move there, but for the polacres' storm staysail (below the table).

| Who gives it | On the trunk | Here | Where the refusal goes |
|---|---|---|---|
| The order itself, 24 kn | refused, 19 of 19 | the same | the reply |
| The first lieutenant's own order, by the station's tool | refused, 19 | the same | back to the station, as the tool's answer |
| `tell the first lieutenant to shorten sail` | passed to that officer on 8 ships, not understood on 11 that have none | the same | nothing is ordered until the officer orders it, by the row above |
| A standing order | refused, 19 | the same | a routine line in the log |
| The rules-based captain, started with nothing set, in 24, 34 and 44 kn for an hour and a half | he makes sail first, so he gives it with nothing standing only while sail is going up: 53 taken and 4 refused on 57 roads (the lugger and the smack, 34 and 44 kn) | the same 53 and 4, at the same ticks, and every other order of his the same | a routine line in the log; he goes on as before |
| The same, stripped and sent to lie to in 44 kn (six ships) | the order bends her storm canvas on five, and the polacre is refused; his standing order five minutes on is refused on all six | the order bends it on all six; the standing order is refused on all six | the same line at the same tick |
| The director, to a ship crewed near | refused: "X's captain could not give it as said: ..." | the same | the channel's line, and her own log |
| The director, to a far ship | taken: she is marked under reefed topsails | the same | none: a far ship has no sails to ask, and the plan's refusal is never reached |
| Keeping station, ahead of it | refused and passed over in silence; tried again at the next judgement | the same | nowhere, as on the trunk |
| `take the pilot`, his boat having asked for less sail | the pilot is taken, "('shorten sail' not carried out: ...)" | the same | the end of that reply |

- **Only the words move.** On the trunk the refusal is the list's: "'take in the studdingsails': Nothing done: the starboard fore lower studdingsail is already furled; ...". Here it is "she has no sail set."
- **The polacres' storm staysail:** over the storm line the trunk refuses it by its name and this follow-up bends it. That is must 1's mend, declared before, and is the only way the captain's roads differ: two of the 57, both polacres in 44 knots, end with that staysail set.

**With sails loosed or going up,** in 18 knots: her topsails loosed; `set the topsails` 5 and 60 seconds before; `set plain sail` 5 and 90 seconds before; 95 cases on the nineteen ships.
- **Taken on the trunk, 86; taken here, the same 86,** in the same words and with the same sails moved.
- **Refused on both, 9:** the lugger's four of work begun, and the smack's five. Neither has a topsail the list can reef, and neither has a light sail up.
- **What those nine are told is truer:** the smack was told "The topsail has no reef bands; it is set whole or not at all" and is told "she has no sail set; the work given on the topsail is in hand."

### Found on the way, for the lead
**A tartane going astern under both lateens is promised too much by her refused `heave to`.** "'take in the mizzen lateen' lets her pay off, then 'scud'" was said on seven roads of eight (both files, topsail and jib furled, 15 to 30 knots). Given both, she did not bear away on six of the seven: ten minutes on, `scud` says so and names her great lateen, "then 'scud'", and that ran her before the wind on all six. So each line leads to the next and the last serves. Before this follow-up she was told nothing.
- **Not mended here:** it would change the code under a hash whose runs stand. X-9 has the same words.
- **The mend I would make:** name both lateens at once where she goes astern under lateens alone. Nudge 306's truths hold the mizen alone where that was measured to serve, in 22 knots and more, so it wants its own measure.

**Early tests that hold little, for the list the lead draws up** (none removed): the rest of `tests/test_orders.py`'s table stands on the same runner. Its rows that take in, reef, tack, wear or heave to, on a ship with nothing set and no way, show how an order is read and nothing of whether a crew would take it.

## The words' follow-up, its last must mended: `86819b35` on `claude/pkg-90-words-lateen` (nudge 351) (2026-12-22, 11:10 UTC)

**Named: `86819b35`. Its push check is run 51042324430 (checks 2341),** waiting for a machine as I write; its outcome goes under this section when it ends. It is `1945f697` with the must, S1 and S2 mended, and the trunk merged last (`ac0bdf0b`, documents alone).

**For the reader, who reads the mend and nothing else:**
- **The words:** `storm._astray_hove_to` and its two calls in `storm.beyond_the_list`; `scripts.out_of_her_lie`, beside the watch's own reading.
- **S1:** the `split` lines in `storm.see_kept_jibs_through`.
- **The truths:** `tests/test_shorten_sail_refusal.py`, from `_told_as_she_lies` to `test_hove_to_she_is_told_how_she_lies_from_her_head_and_her_way`; `test_a_last_jib_that_splits_first_...`; `test_scud_that_ends_short_of_her_quarter_...`.
- **The measures and the pins:** `docs/dev/TuningNotes.md`, "The last must: how she lies is read and not remembered (nudge 351)".

### The must
**"She lies to by ..." is said only while she does,** her head and her way read at that second as the watch reads them. Otherwise she is told how she lies, and what serves. The lugger in 35 knots, old beside new:
- **Old:** "..., which it leaves on her; she lies to by the jib, and the mizen holds her head up."
- **New:** "...; she has fallen off, her head seven points and a half from the wind, with four knots of sternway: out of her lie; 'take in the mizen' lets her pay off."

**One thing for the lead: `fill away` alone does not serve in every state, so I name more than the ruling does in four.** Your reader tried it in one state of each ship; I followed it from every refusal through the gale.

| State | What `fill away` alone did | What is named |
|---|---|---|
| over the storm line (40 knots and more) | the cutter and the hermaphrodite brig came up in the wind and went two knots astern for twenty minutes | "'take in the mainsail' and then 'fill away' fills her"; the polacres and the coastguard tartane, the mizen |
| no head sail standing | the polacres in 35 and 40 knots, their jibs gone, the same | the mizen, or the mizen and the mizen topsail, first |
| a ship with yards on three masts, under that line, no jib or staysail of her own standing | the corvette in 35 knots stayed in the wind's eye, going astern | "'set the fore topmast staysail', 'take in the mizzen topsail' and then 'fill away' fills her" |
| nothing she lay by standing: a tartane in 45 knots or more, her topsail blown out | the merchant tartane was not filled in 11 of 13 | "'take in the mizen' and 'take in the mainsail' let her pay off." |

In every other state the words are the ruling's: `take in the mizen` for the lugger, `fill away` for the rest.

**After it,** thirteen ships hove to before the gale and in it, 20 to 45 knots, `reduce sail` nine times, 400 seconds apart, and the orders named given to a copy each time:

| Ships | Told "lies to", of them false | Orders given | A knot and a half ahead after a quarter of an hour | Going ahead at all |
|---|---|---|---|---|
| the lugger, cutter, smack, both tartanes, both polacres, brig, hermaphrodite brig, topsail schooner | 331, none | 315 | 312 | 315 |
| the corvette, the frigate, the sixty-four | 51, none | 82 | 47 | 75 |

No order named was refused.

**What is left, and said:**
- **`fill away` is given to a ship that her gale may yet hurt.** The polacres in 35 knots, one seed: `fill away` ran them at 7 knots for fourteen minutes, then the jib split and they came up.
- **The ships with yards on three masts.** Under a close-reefed main topsail and storm staysails they make little way, and seven orders of 82 left the corvette or the frigate still going astern. **I wrote here that in one such state nine orders were tried, none got her going, and no words would mend it. That is wrong; the case is set out under "The corvette's case, for the reader" below.** **Lying a-try, the same ships are told how they lie and no order:** what I would have named got them to a knot and a half in 18 of 77. That is my own choice, beyond the ruling's list of ships; say if you want it otherwise.
- **A brig told to lie a-try in 45 knots goes six knots with the wind abeam.** The words now say so, where they said she lay to by her main topsail. How she sails there is the trunk's.
- **A tartane that has lost her topsail in 45 knots pays off and little more:** 0.3 to 3.4 knots ahead.
- **The lugger at her last sail,** her mizen alone and her storm jib still being bent (40 and 45 knots), is told `take in the mizen`, and not how she lies. Nothing false is said, so I left it.

**The old words planted back fail 12 of the 18 truths of a ship hove to,** all nine cases of the new one then written among them. `fill away` named alone everywhere fails three.

### S1 and S2
- **S1 was the same few lines, so it is in.** "The jib has split: she will gripe without it; 'take in the mizzen lateen', ... let her pay off, then 'scud'." is said once, as it splits. Given then, both polacres in 45 knots run before the wind at 8 knots. Planted out, both cases fail.
- **S2 is three cases:** `scud` ending at 100° and 125° going ahead, and at 150° going astern. Your reader's plant fails all three.
- **S3, S4 and S5** stay carried with faults 213 and 214, untouched.
- **The mays:** the third is taken (the notes now say what the station gale's digest is beside the trunk). The first two are left.

### Pins moved, old beside new
| Pin | Old | New | Cause |
|---|---|---|---|
| `test_captain_trials.py`, the station gale | 1,750 lines, `1a2908e3c931ca17` | 1,751, `545c63c8c33d23be` | one refusal reworded (25124), one more said (26581) |
| `test_captain_trials.py`, the lee shore | 1,591 lines | 1,592 (its digest is not asserted) | the same two refusals: "she has fallen off, her head eight points from the wind, sagging to leeward at two knots: out of her lie." for "she lies to by the main topsail." |
| `test_reader_3_hove_to_...`, the brig in 35 knots | "'take in the fore topsail' takes it in.", then "she lies to by the main topsail." | "she has fallen off, her head eight points from the wind, forereaching at three knots: out of her lie; 'fill away' fills her" | she did not lie to; both old lines are held at 20 knots, where they are true |
| `test_must_2_a_polacre_hove_to_...`, two cases of four | "she lies to by ..., and the mizen holds her head up." | how she lies, `fill away` last of the orders | the polacre in 45 knots goes two knots astern; the polacre of war in 35 sags at two |
| `test_a_fore_and_after_hove_to_...`, the cutter | "she lies to by ..." | "forereaching at four knots: out of her lie" | 47° off, four knots ahead |

**The pinned long days:** the station gale and the lee shore move, each by one refusal reworded (25124) and one more said (26581), every other line the same at the same tick. The other thirteen are the same line for line.

### What was run on this hash
On `150422e6`, whose code is the named hash's (the merge brings documents alone):

| What | Outcome |
|---|---|
| lint and format, the whole tree | clean |
| `test_orders.py`, `test_in_world.py`, `test_tartane.py` | 888 passed; the tartane's one slow test is among those of the second table |
| `test_shorten_sail_refusal.py` and `test_lateen_gale.py`, slow and fast, with the station gale, the gale with sea room and the lee shore of `test_captain_trials.py` | 177 passed |

Before the last change, which is the orders named to a ship with yards on three masts and nothing else:

| What | Outcome |
|---|---|
| `test_lying_to`, `test_lying_to_canvas`, `test_heave_to_guard`, `test_gale`, `test_standing`, slow and fast | 386 passed |
| `test_captains.py`, the jibs', the kept sails' and the strain's | 13 passed |
| the slow tests of nine more files that shorten sail or lie to (`test_tartane`, `test_schooner_mast`, `test_handling_133`, `test_words_and_waits`, `test_mends_126`, `test_lateen`, `test_known_truths`, `test_captain_rules`, `test_anchor_words`), by name | 98 passed, 1 expected failure that `test_known_truths.py` has had |
| the fifteen pinned long days | two moved, thirteen the same |

**Not run whole here:** the slow tier. **The browser plans** (`test_browser_probe.py --slow`), since the refusals name a ship's sails: 13 passed, on the named hash.

### The corvette's case, for the reader (2026-12-22, 11:32 UTC)
**I was wrong, and the fault is my words', not the ship's.** I wrote that nine orders were tried in this state and none got her going. Two of the nine did, three were only `fill away` over again, and an order I had not tried keeps her going for most of an hour. `docs/dev/TuningNotes.md` on the named hash says the same wrong thing in its paragraph on the ships with yards on three masts. That paragraph is put right in the hash named a fourth time, below.

**The state,** run again on the named hash:
- `corvette-20`, seed 1, gusts and shifts 0.3. By the wind on the starboard tack under plain sail in 15 knots, as `_under_plain_sail` in `tests/test_shorten_sail_refusal.py` has it; `heave to`, 1,200 seconds; then the wind put to 30 knots (`_blow`).
- `reduce sail` every 400 seconds, and the order each refusal names given at once: `take in the mizzen topsail` at the seventh, `take in the fore topsail` at the eighth. **The state is the ninth, at tick 6860.**
- She stands under the fore topmast staysail, the fore storm staysail, the main topsail close reefed (aback) and the mizzen storm staysail. Her head is 83° off, with 0.9 knots of sternway.
- She is told: "... sagging to leeward at a knot and a half: out of her lie; 'fill away' fills her, and she stands on."

**The nine orders,** each given to a copy, and her way in knots every 200 seconds from then:

| Orders | Her way | What it was |
|---|---|---|
| `fill away` | -0.4, 0.0, -0.8, -1.9, -0.1, -1.4, -1.5, -0.6 | she comes up aback, again and again |
| `take in the mizzen topsail`, `fill away` | the same | the first was refused: it was in already |
| `set the fore topmast staysail`, `take in the mizzen topsail`, `fill away` | the same | the first two were refused: the one "already set", the other in |
| `fill away`, `trim sails` | the same | the second was refused: hove to |
| `take in the mizzen storm staysail`, `fill away` | -0.4, -0.7, -0.5, -0.9, -1.8, -0.7, -0.5, -1.1 | no better |
| `bear away`, `trim sails` | -1.3, -1.4, -1.3, -1.3, -1.3, -1.3, -1.3, -1.3 | no better |
| `set the fore topsail`, `fill away` | -1.5, 1.7, 1.3, 1.2, 0.1, -0.1, -0.3, -1.0 | a little way, lost and got again |
| `wear ship` | **5.6, 3.4, 2.9**, -0.1, -0.2, -0.5, -0.9, -1.6 | she wore, and was stopped again within a quarter of an hour |
| `set the jib`, `fill away` | **2.4, 5.2, 3.7, 1.7**, -2.4, 2.1, 4.2, 3.6 | she sails, and is caught aback every four or five minutes |

**What serves.** The next hour, second by second:

| Orders | A knot and a half ahead or more | Going astern | Mean way |
|---|---|---|---|
| `fill away` | 1% | 96% | 1.1 kn astern |
| `set the jib`, `fill away` | 60% | 23% | 1.8 kn ahead |
| `set the jib`, `fill away`, and 90 seconds on `set the fore topmast staysail` | 95% | 2% | 2.9 kn ahead |
| the same, the staysail 300 seconds on | 92% | 4% | 2.8 kn ahead |

**Why the words were wrong, in two parts.**
1. **A sail being hauled down is counted as standing.** At that second the hands are already hauling the fore topmast staysail down, for the shortening, with the storm staysail up in its place: it is in one second later, whatever is ordered. `storm._astray_hove_to` counts it as a head sail standing, so it names `fill away` alone.
2. **From the next second on she is told of the wrong head sail.** She is then told "'set the fore topmast staysail' and then 'fill away' fills her, and she stands on", which hardly serves her in 30 knots. The jib does:

| Given so long after the state above | As she is told then: the staysail, `fill away` | `set the jib`, `fill away` |
|---|---|---|
| 1 second | 18% of the next hour at a knot and a half or more, 40% going astern | 61%, 23% |
| 30 seconds | 2%, 3% | 98%, 1% |
| 120 seconds | 1%, 96% | 89%, 3% |

I had measured the staysail in 35 knots, where it served, and named it in 30 as well.

**A mend of the first part, tried in memory only:** a head sail being handed is not counted (`scripts.being_handed`, which the heave-to uses already). At that second she is then told "'set the jib' and then 'fill away' fills her, and she stands on", because the staysail cannot be ordered set: the 60% above. The frigate in 30 knots, steady, seed 7, at her eighth `reduce sail`, is moved the same way: `fill away` alone keeps her at a knot and a half for none of the hour, and with the jib set first for 61%. It is one condition in one line. **It does not mend the second part,** which wants the jib named in winds where the staysail does not do, and that is not measured yet beyond this road.

**Neither was built on this hash.** The first is in the hash named a fourth time, below. In place of the second the lead ruled her foresail, for the ships with yards on three masts (nudges 363, 366 and 367): it serves more of the hour than the jib, and in more wind.

**For your question:** in this state the silence would be wrong, and so are the words. Of the other orders of the seven that left her going astern, and of the same ships lying a-try, I no longer say that nothing serves them, only that what I tried did not: I had not tried the jib.

**Next: X-9,** on the xebec's new head when it is sent, with `put her about` near a lee shore (fault 217), built and measured in my own tree and not yet pushed. The tartane's refused `heave to` (fault 218) stays carried: its mend is two statements, not one line.

## The words' follow-up is named a fourth time: `21d38e8c` on `claude/pkg-90-words-lateen` (nudges 363, 366, 367, 372, 374, 375, 377 and 387) (2026-12-22, 15:31 UTC)

**Ready for the same reader, as `git diff 86819b35 21d38e8c`.** **Its push check is running, since 15:31 UTC, and the name holds when that is green;** the reading and your states need not wait for it. It is built on 86819b35 with the trunk `994ba99e` merged last; the trunk's own work since comes in by that merge (the credits, the demonstrations, the headland search: some forty files beside the documents), so what is mine to read is `git diff 86819b35 21d38e8c -- freesail/orders/storm.py freesail/evolutions/scripts.py tests/test_shorten_sail_refusal.py tests/test_captain_trials.py tests/conftest.py` and my part of `docs/dev/TuningNotes.md`; the trunk touched none of those five. The words move and nothing else: no sail, helm or figure of any ship's sailing.

### What a ship out of her lie is told now, by the lead's table

| Ship | Hove to | Lying a-try |
|---|---|---|
| Yards on three masts, in whatever wind she is told in | `set the foresail`, `reef the foresail` from 34 knots, `fill away` | the same; above 40, "but the foresail may split in the gusts" |
| Yards on two masts: the brigs, the bilander | `fill away`, as before | `set the foresail`, `reef the foresail` from 34, `fill away`; no word of the gusts |
| A fore-and-after with no jib standing: the cutter, the smack, the schooners, the hermaphrodite brig | `take in the mainsail`, `fill away`, in any wind | the same |
| Any of the first two, her foresail set already or going up | `fill away` | `fill away` |
| The polacres, main staysail standing and no storm staysail | `fill away`, as before | `set the foresail` (her own name for her fore lateen), `take in the mizen`, `fill away` |
| The polacres, storm staysail standing | as before | as before |
| The polacres, neither standing | as before | the orders as before, `take in the mizen` and `fill away`, but "may fill her, but is not sure to" |
| Three masts, her foresail lost | to 30 knots `set the jib`, `fill away`, and the staysail "once the jib is set"; above it, "she has no sail forward that is sure to fill her till it moderates" | the same |
| A ship with yards on two masts, no foresail set or to set, and nothing to take in that holds her up | as before | how she lies, and no order |
| Every other | as before | as before |

**The rule, as nudge 387 has it: lying a-try, `fill away` is never the whole of a road for a ship with no square foresail set, or no jib for a fore-and-after. It may be named alone where it is the last order of her own road and the earlier orders of that road are already done.** That covers a polacre with her fore lateen set and her mizen in, a fore-and-after with no jib and her mainsail in, and a ship whose foresail is already set. Hove to, it is named alone wherever the figures have it serve.

**What to know before you read it:**
1. **A polacre lying a-try with neither her main nor her storm staysail standing** is told the orders she was told at 86819b35, and no longer that they fill her: "...: out of her lie; 'take in the mizen' and then 'fill away' may fill her, but is not sure to." for "... fills her, and she stands on." In 14 states, 33 and 36 knots, those orders gave a knot and a half in 3 to 30 hundredths of the hour (12 in the mean), for 0 left alone: she makes a knot or so. The row nudge 377 gave her held in nine of the 14 and failed in five (0 to 22), and is withdrawn. **I had told you "nine states of twelve"; it was nine of 14.** Her fore staysail set too, behind the lateen, gave 80 in the mean and 67 or more in 11, but that sail split in eight of the 12 states in 36 knots. It is not built. In 40 and 45 knots, four states, the orders she is told gave 79 to 97, and the line is as unsure there.
2. **The two roads sailed whole,** hundredths of the hour at a knot and a half or more, for the last order named alone:

| Road, lying a-try | Its orders given together, from the refusal | The last order alone, the others done 400 seconds before |
|---|---|---|
| polacres, main staysail standing: `set the foresail`, `take in the mizen`, `fill away` | 95 to 98 in 10 states, and yours 96 to 98 in 12 | 100 in five states, 28 to 36 knots |
| fore-and-afters, no jib: `take in the mainsail`, `fill away` | cutter 95, schooners 81 to 83, hermaphrodite brig 95, in 26 states | 91 to 100 in 20 states of the four, 28 to 45 knots |

   By the last order they are off the wind already in most, going 5 to 9 knots, and with no order more they had 100 too. It does no harm there, and it takes her out of the lie she is on record as holding.

3. **The rule was not whole in my code till this afternoon.** I had kept `fill away` alone only from a ship going ahead at 1.5 knots or more. A brig a-try in 35 knots with her foresail lost, making half a knot, was still told it: 13 hundredths of the hour, for 35 left as she lay. No figure for her way is in it now, and there is a test for that state. **What the letter costs:** of nine such states of the brigs and the bilander, in 35 and 45 knots, `fill away` alone was better than no order in five, worse in three and the same in one, 59 in the mean for 47. She is told how she lies and no more in all of them. The nine: brig, 35 knots, 85 for 50 and 13 for 35; merchant brig, 45 knots, 96 for 96; bilander, 45 knots, 72 for 47, 74 for 47, 95 for 59, 38 for 17, 46 for 52 and 8 for 18 (`fill away` alone, for no order).
4. **One wrong line of my own, found by the sweep of every ship's words and mended before the push.** A brig hove to whose main topsail was coming in was told to take in every sail she had, and a smack whose fore staysail was coming in, her mainsail, to "let her pay off". That line is the tartanes'. It is said now only to a fore-and-after with no head sail standing, and there is a test for both.
5. **The brigs' row has no upper wind** (passed, nudge 377). The figures go to 50 knots and no farther.
6. **A brig or a polacre hove to and going ahead is told `fill away` alone** (passed, nudge 377): 99 and 100 in six states of the brigs, for 67 to 99 with no order.
7. **The hermaphrodite brig's main staysail may stand.** She was told to take it in as well as the mainsail; the mainsail alone gave 95 in all eight states, as you found, so that alone is named.
8. **A brig lying a-try with her foresail lost** is told how she lies and no order: left alone 86 in the mean of 16 states, `fill away` alone 60, the jib first 74.

### Each ship: tried, or left as she was

| Ship | |
|---|---|
| corvette, frigate, sixty-four | tried: 150 states, 30 to 45 knots, and 12 in 20 and 25 |
| razee, seventy-four, three-decker | tried: 22 states with their head sails as they were (94 to 100), and 12 hove to with the jib in, in 28 and 35 (94 to 100, for 17 to 100 as told before) |
| brig, merchant brig | tried a-try, 28 to 50 knots, 20 states; the brig hove to with the foresail too, 6 states: 100 with it and 99 to 100 without, so left as she was. The merchant brig hove to was never out of her lie on my roads |
| bilander | tried a-try, 28 to 50, 10 states: 75 to 100, for 41 to 100 by `fill away` alone. Hove to, with the jib or without, she always lay to |
| cutter, topsail schooner, privateer schooner, hermaphrodite brig | tried, both lies |
| polacre, polacre of war | tried a-try, 43 states and up to four roads out of each, 28 to 45 knots. **Main staysail standing, 10 states: 95 to 98, for 4 to 44 as told before.** Storm staysail standing, 12 states: left as they were, 71 to 96. Neither: the orders as they were, the claim softened, 3 to 30 in 14 states. Hove to, left as they were: 95 to 100 in seven of eight states; the eighth, the polacre of war in 35 knots, seed 4, lost her jib and had 33 |
| lugger, tartanes | left as they were; they served in all the reader's |
| smack | goes with the fore-and-afters: with no jib standing, hove to in 20 and 30 knots, eight states, 100 for 6 or 7 left alone. `fill away` alone served her as well there |

### The figures
A knot and a half of headway or more, in hundredths of the hour that followed the order, the mean of the states met. The least and the most, ship by ship, are in `docs/dev/TuningNotes.md`, "Under her foresail".

| Corvette, frigate, sixty-four | States | As told before | Told now | Left as she lay |
|---|---|---|---|---|
| hove to, 30 kn | 16 | 35 | 93 | 0 |
| hove to, 35 kn | 17 | 76 | 92 | 9 |
| hove to, 40 kn | 22 | 65 | 92 | 36 |
| hove to, 45 kn | 19 | 65 | 94 | 19 |
| a-try, 30 kn | 11 | no order | 93 | 18 |
| a-try, 35 kn | 14 | no order | 89 | 32 |
| a-try, 40 kn | 26 | no order | 88 | 33 |
| a-try, 45 kn | 25 | no order | 85 | 41 |

| The rows of nudge 372 | States | As told before | Told now | Left as she lay |
|---|---|---|---|---|
| brig, merchant brig, a-try, 28 to 45 | 16 | 57 | 100 | 90 |
| bilander, a-try, 28 to 45 | 8 | 88 | 94 | 87 |
| cutter, a-try and hove to with her jib in | 12 | 40 | 96 | 17 |
| the two schooners, a-try | 12 | 27 | 82 | 20 |
| hermaphrodite brig, a-try and hove to with no jib | 11 | 60 | 95 | 6 |
| the polacres, a-try, main staysail standing, 28 to 36 | 10 | 27 | 97 | 0 |

- **Steady winds count for less.** Two seeds in a steady wind are often one road, so those rows show fewer states than they count. Seed 7 alone was run steady.
- **Known, and left so by nudge 367: the frigate hove to in 45 knots in gusts, seed 2,** loses her foresail, whole or reefed, and does worse than before: 26 hundredths of the hour for 57. It is in the test's own words too. In seven more of the 74 states hove to the old words did a little better, by 13 in one (the frigate in 30, seed 2) and by 1 to 6 in the rest.
- **The strain of the foresail.** Whole it split in none of 31 states in 35 knots, 8 of 48 in 40 and 27 of 44 in 45; reefed, in none, 1 and 6. **I told you before "16 states of 88 from 35 knots up": none of them was at 35.** So the reef from 34 saves nothing yet at 35, and costs the corvette and the frigate about 6 hundredths of the hour there. It stays, as ruled.
- **`reduce sail` does not take the foresail off again.** Asked a quarter of an hour after and four times more, it reefs it, if whole, and then is refused, or takes the sixty-four's second reef. One refusal, to the sixty-four in 40 knots with both reefs in, names `take in the foresail`.
- **With her foresail set, `fill away` serves,** as ruled: 97 in the mean of 13 states a-try for 83 with no order, and the brigs 100 either way.

### The cause under the corvette's case, and the tellings it changes
A sail the hands are hauling down was counted as standing. What a line that names an order counts on is now `scripts.left_standing`: the sails that will stand when the work in hand has taken in what it takes in. It is read by all that the reader listed: `_astray_hove_to`, `beyond_the_list`, `lies_by`, `holds_her_to`, `would_bear_up` (and by it `may_scud`), `out_of_irons`, and `loaded_jibs`, which said "The jib is left on her" of the tartane's as it came in. The table of what each says is in the notes. **Every ship's words were run old beside new,** 19 ships and 4,687 tellings, each sail coming in by order in turn: her sailing is the same in all, and 493 tellings have other words, each of a kind the notes list.

### The shoulds, and the may
1. **The family by one reading:** above.
2. **The truths reach the states now.** For each kind of ship there is a case lying a-try and one with the jib in, or the one state she has: three masts (16 rows, and three with the jib in), two masts (seven a-try, two hove to with the jib in), the fore-and-afters (six a-try, three with the jib in), the polacres (six a-try), her foresail set (four), her foresail lost (ten). Each follows the order for the hour.
3. **The lee shore's digest is out** of `tests/test_captain_trials.py`; her lines, her states and that she never grounds stay asserted.
4. **"sixteen points",** in words.

### Pins moved, old beside new
| Pin | Old | New | Cause |
|---|---|---|---|
| `test_captain_trials.py`, the station gale's digest | `545c63c8c33d23be`, 1,751 lines | `20aa9bf9a5c6b733`, 1,751 | one text at 25124, below. Every other line is the same at the same tick |
| `test_captain_trials.py`, the lee shore's digest | written down, not asserted | gone | your should; her 1,592 lines, her states and no grounding stay |
| `test_hove_to_she_is_told_how_she_lies_...`, the frigate in 35 knots | `set the fore topmast staysail`, `take in the mizzen topsail`, `fill away` | `set the foresail`, `reef the foresail`, `fill away` | the ruling of nudge 367 |

The standing order's refusal at 25124, lying a-try, both ways:
- **old:** "Standing order 'shorten sail lying to': order not carried out ('shorten sail'): Could not shorten sail: nothing of its own is left to take in or reef, and she stands under the fore storm staysail, the main topsail close reefed and the mizzen storm staysail; she lies with her head four points and a half from the wind, with two knots of sternway: out of her lie."
- **new:** the same to "out of her lie", and then "; 'set the foresail' and then 'fill away' fills her, and she stands on, but the foresail may split in the gusts." No reef is named, since hers is in already.

### What was run
On `e1fa5190`, whose code is the named hash's (what was merged and written after is documents):

| What | Outcome |
|---|---|
| lint and format, the whole tree | clean |
| `test_shorten_sail_refusal.py`, slow and fast | 208 passed |
| `test_orders.py`, `test_in_world.py`, `test_tartane.py`, `test_lateen_gale.py`, slow and fast | 914 passed |
| `test_captain_trials.py`, slow and fast, whole | 8 passed, with the station gale's new pin |
| the push check on the named hash | running since 15:31 UTC; its outcome is added here when it ends |

On `4dc0d985`, before the polacres' line was softened and the trunk's last code merged:

| What | Outcome |
|---|---|
| `test_shorten_sail_refusal.py` | 205 passed |
| `test_lying_to`, `test_lying_to_canvas`, `test_heave_to_guard`, `test_gale`, `test_standing`, slow and fast | 386 passed |
| `test_captains.py`, `test_harbour.py`, slow and fast | 117 passed, 2 failed; neither is the hash's. `test_a_door_stopped_waits_...` fails wherever the run itself is started with the interrupt ignored, as mine was in the background: it sends one. `test_in_the_browser_a_game_is_started_...` read a page not drawn yet, with ten programs on four processors. Both pass alone on `e1fa5190` |
| the browser plans, `test_browser_probe.py` | 13 passed |
| the fifteen pinned long days | the station gale and the lee shore move in the words of their refusals (one, and two), every line at the same tick; thirteen the same |

**The faults planted back,** 18 one at a time: 17 are caught. **One is not:** with the condition taken out that keeps the fore lateen from a polacre under her storm staysail, nothing fails, since in none of the 43 states does her main staysail stand with it, and I could not bring the two together in four roads. It is the ruling's word, kept for the case. The table is in the notes.

**Not run whole here:** the slow tier.

### Carried, for you to number
- **A polacre lying a-try in 33 to 36 knots with neither staysail** has no road that serves: figures at 1 above.
- **The brigs and the bilander lying a-try with the foresail lost:** no road is named; the nine states at 3 above, and the 16 at 8.
- **A ship with yards on three masts, lying a-try in 30 knots or less, her foresail lost, her jib and staysail both set,** is told "she has no sail forward that is sure to fill her till it moderates". By the rule as it holds now `fill away` could be named there, the last order of her road. I read it in the code and have not sailed it, and changed no words, as you asked.

## The words' follow-up, its reader's one must mended: the gusts are spoken of hove to as well (nudge 402), one commit on `21d38e8c` on `claude/pkg-90-words-lateen` (2026-12-22, 17:52 UTC)

The reader passed `21d38e8c` with one must, a word (`reader/VERDICT-4.md` at `765133f0`), and the lead ruled it anew. This section is in the commit that mends it, so the hash to read is the one that brings it: `git log -1 -- docs/design/Report-Package90-Engine.md` on that branch.

**1. What changes, and all that changes.** A ship with yards on three masts, out of her lie, is told that "the foresail may split in the gusts":

| | Before | Now |
|---|---|---|
| hove to | never | above 40 knots |
| lying a-try | above 40 knots | from 40 knots on |

The wind is the mean, rounded to the knot as it is spoken. The orders she is told are the same, in the same order. No other rig is told anything new. The code is one condition in `storm._astray_hove_to`.

**2. Why.** The reader's figures: in 45 knots, hove to, the foresail split in 7 states of 10 and in 4 of 16 on a second set, with nothing said; in 40 and under, in none of 41. Lying a-try in 40 it split in 3 of 28. The orders still pay: 84 hundredths of the hour as told, 48 left alone.

**3. The words that move, old beside new.** Four rows of `test_out_of_her_lie_a_ship_of_three_masts_is_filled_under_her_foresail`:

| Row | Old end of the line | New |
|---|---|---|
| corvette, hove to, 45 knots, seeds 4 and 9 | "... and she stands on." | "... and she stands on, but the foresail may split in the gusts." |
| corvette, seed 1, and sixty-four, seed 9, lying a-try, 40 knots | "... and she stands on." | the same |

**4. No pinned day moves.** Of the fifteen long days only two ever say "out of her lie": the station gale once (tick 25124) and the lee shore twice (25124 and 26581). All three lines carried the warning already, and the station gale's digest is the same, `20aa9bf9a5c6b733`. The fifteen are read from the last dump of each on this branch's words. The station gale was sailed again on this commit; the lee shore was not before the push, and is being sailed after it.

**5. Planted wrong, one at a time,** against that truth's rows; each fails in the two rows it should, and in no other:

| The condition planted | Caught by |
|---|---|
| the old one: never hove to | corvette, hove to, 45 knots, seeds 4 and 9 |
| above 40 knots both ways | corvette and sixty-four, a-try, 40 knots |
| from 40 knots both ways | frigate, hove to, 40 knots, seeds 4 and 9 |

**6. What was run on it:** lint and format, clean; `test_shorten_sail_refusal.py`, slow and fast, 208 passed; `test_orders.py`, 727 passed; the station gale's day, 1 passed. `test_in_world.py`, `test_tartane.py`, `test_lateen_gale.py`, `test_lying_to.py`, `test_lying_to_canvas.py`, `test_gale.py` and the lee shore run after the push, and any failure is said at once. The push check starts with this push.

**7. Not done, as ruled, and booked for after the gate:** close reef for the ships with two reef bands; the gap between the foresail set and its reef in; the foresail lost with jib and staysail both set, lying a-try in 30 knots or less.

## X-9 was pushed for its reader (it is named in the section after this): `6e95983b` on `claude/pkg-90-lateen-trim`, the xebec's head `d10c969b` and the words' `21d38e8c` in, the trunk `cd581d1c` merged last (carried faults 160, 188, 197, 209, 214 and 217) (2026-12-22, 17:25 UTC)

**X-9 is now at `b93e4b04` on the same branch,** the xebec's `11b9f969` taken in, and by it the words' `3978faf4` and the trunk `7c9a19eb`. What this section says holds for it, and the reading of `6e95983b` need not be begun again: its own code differs from `6e95983b` by one commit, `786660e1`. For that alone, `git show 786660e1`; for X-9 whole, on the xebec's head:

    git diff 11b9f969 b93e4b04 -- . ':!docs/dev/M7-WorkPackages.md' ':!docs/dev/CarriedForward-M7.md' ':!docs/dev/ShipsNudge.md'

**`786660e1`, the tack refused for want of way (nudge 405).** A phrase, so it is in: "She has not way enough on her to stay: 1.9 kn through the water; 'wear ship' brings her round." It is said to the six files that carry whole lateens, with headway on, and where the wear's own file would take the order (half a knot). It is not said to one going astern: there the wear is taken and failed the merchant xebec 4 times of 4, and she has X-9's own line, which names an order. `STAY_MIN_KN` and the two knots of `tack.yaml` are not touched. The runs on this code are added below as they end.

**X-9's push check on `b93e4b04` failed on three fast tests, all X-9's own (the first two seen to fail in the join `a523c001` too); they are mended in the commit after this hash, tests alone, no engine line changed.** Neither file was in the suites I ran, which is why they came late.

- `test_replies_placed.py`, truth 7-907, the trunk's saved game with no station: X-9's line for a ship two minutes astern comes in at 620 and 916, 32 lines → 34, nothing else moved. The test holds the trunk's 32 lines to the trunk's own digest as before, and names the two.
- The same file, truth 7-903, the trunk's saved game with two stations: the same line at 595 and 886, and the same mend. The whole file, slow tests with it: 37 passed.
- `test_driver.py`, `reef the driver` refused: "The mizzen driver has no reef bands; it is set whole or not at all." → "The driver has no reef bands; it is shortened by the mizzen, in the sail room: 'shift the driver for the mizzen' shifts it." These are nudge 297's words, and I had not declared that they reach the frigate's driver. The order named is given in the test: the driver comes off and the mizzen is set in its place.

**Its trial** (six files, 3 to 9 knots, steady and in gusts; docs/dev/TuningNotes.md, "A tack refused for want of way"): going ahead and allowed to wear she came round 1,643 times of 1,643. Going astern, the tartanes and the polacres 323 of 323, the merchant xebec 0 of 7.

**The tartanes in light airs, for the gate's page or not as you judge.** Making plain sail six points off in 5 to 9 knots leaves them with no headway, 60 states of 60, on the old code as on X-9. `trim sails` had them going within half an hour in 59 of 60, `full and by` alone in 53, and `trim for close hauled` with `full and by` in 30 (32 on the old code). On X-9 the watch tells her of `wear ship` from 6 knots of wind on, 24 roads of 24; in 5, on 2 of 6. The old code said nothing.

**The trader's tack takes about fifteen minutes to its last yard** (the ship session's figure: 915 seconds, eighteen men shifting three lateens): true to her, and a watch of 900 seconds on it reads as nothing said.

**It is named when the runs in the table at the end are done.** They run on this code; the reader need not wait for them. If one finds a fault, the mend is a small commit on top, and is said here.

**For X-9's reader, first:**

1. **The polacres' road (fault 209), old beside new.** Both polacres in 15 knots, the wind on the beam, given `trim for close hauled` and then `full and by`, forty minutes after: **11 of 16 going astern on the words' follow-up, none of 16 on X-9.** What cures it is X-9's trim. Before, `trim for close hauled` trimmed a lateen for the wind she had when the hands came to the sheet, abeam, and her sheets stood at 47° to 54°; they are trimmed now for the point she is to lie at, and stand at 23°. The line below is not what cures it.

| Ship | On the follow-up | On X-9 |
|---|---|---|
| polacre, steady | 0 of 4 astern: 62° off, 2.0 kn | 0 of 4: 62°, 3.8 kn |
| polacre, gusts | 3 of 4 astern: 50° to 52°, 0.4 to 1.0 kn | 0 of 4: 62° to 63°, 3.8 to 4.0 kn |
| polacre of war, steady | 4 of 4 astern: 52°, 0.9 kn | 0 of 4: 63°, 4.0 kn |
| polacre of war, gusts | 4 of 4 astern: 51° to 54°, 0.4 to 1.0 kn | 0 of 4: 62° to 64°, 4.0 to 4.2 kn |

2. **The line's words, and which order it names in which state** (faults 188, 209 and 214): "Two minutes going astern and she has not paid off: 'wear ship' fills her." It is said once each time she is caught, when she has gone astern two minutes together and makes half a knot of it or more; not hove to, at anchor or aground, not with a manoeuvre in hand, nor with her helm shot away.

| Ship | Kept on a course | Kept full and by |
|---|---|---|
| square sails set forward, no whole lateen: the frigate, the corvette, the brigs, the bilander, the hermaphrodite brig | `box her off` | nothing: the watch boxes her off itself, as before |
| the cutter and the schooners, topsail set | `box her off` while there is work on her sails in hand; after it, `trim for close hauled` and then `full and by` | the same |
| no square sail set forward (the smack, the lugger, any of the above under other sails) | nothing | nothing |
| the tartanes | `trim sails` with the wind before her beam and the jib's sheet still eased as it was set (55° or more); `wear ship` otherwise | `wear ship` |
| the polacres | `wear ship` | `trim sails` |
| the two xebecs | `trim for close hauled` and then `full and by` | `wear ship` |
| the two xebecs, no sail standing on the fore mast | what must come in, by name, and then `scud` | the same |

   How often each served, state by state, is in `docs/dev/TuningNotes.md` under "Caught aback and told what serves". The line followed as typed, seeds not measured before, twenty-four roads a ship: merchant xebec told 16, way got on 16, under way at the end 16; the tartanes 48, 42, 42; polacre of war 5, 5, 5; bilander 8, 7, 7; brig 19, 19, 14; corvette 11, 11, 7; merchant brig 2, 2, 1; frigate 3, 3, 3; the two schooners 16, 16, 16. With sails taken in and the wind come ahead, the tartanes and polacres: 296 roads, 84 told, 84 served.

3. **The `heave to` trial, taken back.** For the tartanes' refused `heave to` I clewed her topsail up and luffed her head: she lay to on 24 of 28 roads in 20 to 45 knots, for 10 before. On the tests' own hull of her rig it served 1 of 7, as before, and **54 standing tests failed of the 1,055 run** (1,001 passed). It is out, whole. It is carried fault 213.

4. **Every pin moved.** By X-9's own commits, five truths in two files, 13 figures; two more truths read the log in another place, no figure of theirs moved. Two pinned days gain one line each; they are set in the one-stage join, below.

| Truth | Old | New | Cause |
|---|---|---|---|
| `test_lateen_whole.py`, `full and by` 900 s after a heave-to that failed, 6 kn | 64.8°, 1.86 kn | 60.56°, 1.76 kn | the watch hauls her sheets in for the helm |
| the same file, 900 s after `box her off`, by night | 87.66°, 3.47 kn | 66.46°, 4.60 kn | the same |
| the same, by day | 90.13°, 3.97 kn | 70.22°, 5.13 kn | the same |
| the same file, the wind risen to 6 kn, hove to no longer, 300 s on | 53.97°, 2.74 kn | 53.93°, 2.95 kn | the same |
| `test_tartane.py`, `OWN_TACK_22`, her great yard, topsail and mizen yard, of their ratings | 0.73, 0.55, 0.52 | 0.61, 0.55, 0.51 | she lies 64.6° off for 71.7° as the tack is ordered |
| `test_lateen_gale.py`, the xebec's shape at her weighing | the last line said | the under-way line itself | the watch's "Man the mainsail sheet." comes after it |
| `test_lateen_gale.py`, a ship with no head yards is not told `box her off` | the log read from its start | read from `full and by` on, which is what it is about | settling on her course before it, she is told what serves there; the truth held is the same |

### A way in for the reader
No reader the lead named has seen any of X-9 after `1014d23c`. One I set to it read `cde02b21`; what it found is below. **To be read whole:** `git diff d10c969b 6e95983b -- . ':!docs/dev/M7-WorkPackages.md' ':!docs/dev/CarriedForward-M7.md' ':!docs/dev/ShipsNudge.md'`, seventeen files, 2,130 lines added and 37 taken away: half of them one test file, a sixth the notes. The engine is 593 lines in four files:

| Part | Where | What it does | Held by, in `tests/test_lateen_trim.py` unless said |
|---|---|---|---|
| 1. Her own point | `scripts.py`: `close_hauled_by_her_canvas`, `carries_her_plain_sail` | how near the wind a ship of whole lateens is trimmed: six points, less one for her lateens' share of her canvas; six again when a sail of her suit is in | `test_x9_short_of_a_sail...`, `test_x9_a_square_rig_lies_where_she_did` |
| 2. The two orders | `verbs.py`: `_lateen_close_hauled_wind`, `sheets_for_the_helm`, `haul_in_for_the_helm`; `scripts.py`: `_haul_lateens_in_for_the_helm`, `_let_go_the_haul` | `trim for close hauled` trims for that point and not for the wind of the moment; under `full and by` the watch hauls her sheets in, and gives way to any order | `test_x9_trim_for_close_hauled...`, `test_x9_full_and_by_off_a_broad_reach...`, `test_x9_the_two_orders...`, `test_x9_the_watchs_haul...`, `test_x9_a_sheet_eased_by_order...` |
| 3. The tack | `scripts.py`: `_wind_abaft_the_beam`, `_by_the_wind_now` | ordered to tack with the wind abaft her beam, any ship is luffed up first | the tests named `test_298...`, and `test_tack_reading.py` |
| 4. The line going astern | `scripts.py`: `_tell_her_astern`, `_serves_her_astern` | after two minutes going astern she is told the order that fills her; the table is at 2 above | the tests named `test_188...`, `test_209...`, `test_214...` |
| 5. The turn near a lee shore | `scripts.py`: `like_to_miss_stays`; `navigation.py`: `put_about_choice` | with no sail on her main she is worn, not tacked | the tests named `test_217...` |
| 6. The heave-to | `scripts.py`: `HeaveToScript._lay_to`, `hauled_for_the_helm` | sheets the watch had hauled in are eased for her lie | `test_x9_kept_full_and_by...`, `test_anchor_words.py` |
| 7. Two words | `verbs.py`: `_shift_that_shortens`; `data/vocabulary.yaml` | a sail with no reef bands names the smaller one that shortens her; `back her with the stream` is understood | the tests named `test_297...`; `test_tackle_orders.py`, `test_each_thing_a_dragging_ship_is_told...` |

**What moved in the pinned days, old beside new: two days gain one line each, and nothing else in them moves.** The ship session found them on its join. Both days were sailed again here on Linux, with X-9 and without it, and compared line by line: no line goes out, no tick and no other word changes.

| Day | The line that comes in | On X-9's branch, old → new | On the one-stage join (`9c8f4035` → `a523c001`), old → new |
|---|---|---|---|
| the merchant and the privateer, `trial-trade-stranger` | 725: "Two minutes going astern and she has not paid off: 'box her off' fills her." | 1,354 → 1,355 lines; `0b1dc5860e8812ab` → `21802186cc99f709` | 1,355 → 1,356 lines; `b271c7aa447c96a4` → `71086bd222bea759` |
| the station's lee shore, `trial-station-lee-shore` | 55632: the same | 1,592 → 1,593 lines (no digest is pinned) | 1,593 → 1,594 lines |

- **The reason:** it is X-9's line for a ship gone astern for two minutes with no manoeuvre in hand (carried fault 188), and in both she was. It is words alone. The order it names is the one her captain gives two minutes later by a rule of the captain's own, which X-9 does not touch: at 840 in the first ("boxing her off (aback with no way on)"; boxed off at 960, with way again), and at 55740 in the second.
- **The two digests are not one:** the join's day has step 9's colours and the chart's landmark in it, so X-9's own branch cannot give the join's figure. The join without X-9 gave `b271c7aa447c96a4` here too.
- **The pins are set in the join and not on this branch,** by the ship session's word. So `test_the_merchant_hauls_off_from_a_privateer_and_waits_in_the_road_for_a_wind` and `test_with_ushant_under_her_lee_she_is_not_left_hove_to_onto_it` fail on X-9 alone, for that one line. Both are slow tests, which the push check does not run.
- **The other days:** the ship session sailed twelve on the join, and ten are the same to the byte. The rest of `test_captain_trials.py` and the ten chosen from `test_known_truths.py` are being sailed here; what they give is added.

**The roads measured,** each with its table in `docs/dev/TuningNotes.md` under X-9: the two orders off a broad reach and from near the wind (six files, 12, 15 and 20 knots); 288 tacks of the two xebecs, and 416 of thirteen files ordered with the wind from half a point before the beam to three abaft it; getting under way from Groix; the line going astern, thirteen files in 10 to 40 knots, each order it names tried beside the others; the turn near a lee shore, 6 to 35 knots; `heave to` and `fill away` from full and by, 8 to 30 knots.

**Where I would look first.** Part 4 names an order by what was measured, and each measure is of some states and not of all; part 1's point is read off a table and is a judgement; part 3 is the only part that reaches ships with no lateen.

### What a player meets without X-9, for the gate's page
> The two xebecs will not tack if they were off the wind just before: `full and by` and `trim for close hauled` leave them with the wind on the beam, and `tack ship` from there misses stays. Give `wear ship` instead, or steer up to six points off the wind, `trim sails`, and then tack. If a tartane or the merchant xebec stops and drifts astern as she makes sail, or a polacre does once she is full and by, the log names no order for it: `trim sails` gets her going.

Every sentence was sailed on the code without X-9 (`f1a6e813`), in 12 to 25 knots with gusts:
- **Tacks.** Both xebecs in 15 knots off a broad reach, `tack ship` or `tack ship and leave the lateens`, at once or a quarter of an hour after the two orders: of 72, 60 missed stays, 12 were refused and none came round. `wear ship` in the same places came round 36 times of 36. Steered up to six points, `trim sails`, and then the tack: the merchant xebec 12 of 12, the xebec 8 of 12.
- **Stopped as she makes sail.** On a course six points off, in 12, 18 and 25 knots: both tartanes on 20 of 24 roads and the merchant xebec on 8 of 12. `trim sails` gave them way on 27 of the 28. The xebec was not stopped so on 12.
- **Stopped full and by.** The two polacres in 15 knots, the wind on the beam, `trim for close hauled` and then `full and by`: 11 of 16 going astern forty minutes on. `trim sails` freed all 11; `wear ship` freed none.
- **Left out of the three sentences,** because it wants a lee shore and the main lateen in: `put her about` then tacks the xebecs, who miss stays there every time (72 of 72). `wear ship` serves.

### The prize's mend, `claude/pkg-134-prize` at `fefc7d5c`
**X-9 does not meet it.** The one file both change is `tests/conftest.py`, and the two merge without a conflict. The line `squadron.aground` is said of a prize whose own ship is on the ground (`extra["aground"]`); X-9 reads the same mark, sets it nowhere, and says nothing of a ship that has it. Its own tests on the two together were stopped unfinished, with nothing failed, when the ship session said that it does not merge now.

### What was asked of me, and what is left out
- **Faults 160, 188, 197, 209, 214 and 217 are mended.** `put her about`, with no sail set on the main mast, wears a ship of whole lateens and says why, near a lee shore too: the xebec under her fore lateen alone, in 35 knots, was tacked there and aground in 21 minutes. Of 72 such tacks of the two xebecs, in 6 to 35 knots, none came round; of 72 wears, 70 did.
- **Fault 213, the tartanes' `heave to`:** left out, at 3 above.
- **Fault 218, `heave to` refused to the tartane going astern:** stays carried. Three orders served 16 of 16 in a steady wind and today's pair none; the mend is two statements where one was allowed.
- **The trader's first hour in a gale.** She is told `trim for close hauled` and then `full and by`, and not `trim sails`, because it is the pair that keeps her going: caught as she makes sail in 25 to 40 knots, both filled her on 10 roads of 10, and at the end of twenty minutes the pair had 10 under way and `trim sails` 5; by the watch alone, 6 of 6 for 1 of 6. On her course she comes up again under trimmed sheets, and full and by the helmsman bears her away.
- **The five minutes going astern in the middle of her own wear** are unchanged, as you said.

### What X-9's independent reader found on `cde02b21`, and what came of it
| Finding | |
|---|---|
| Must: told once, she might never be told again. The xebec, told `wear ship` and worn, was caught again on that course and lay astern 1,659 seconds of 1,800, told nothing | mended: the watch's word that she has been told is taken back when she has way on her on a course, for a ship with no head yards. She is told again at two minutes |
| Should: the cutter and the schooners with the wind come ahead are told `box her off`, which often fails | mended: the pair. On 140 roads of the three, 123 served for 96 by the box, and 125 under way at the end for 56 |
| Should: the tartanes making sail in 27 knots and more are told `wear ship`: 7 of 17 | mended: `trim sails` there, 17 of 17. Her jib's sheet parts the two states. On 64 roads of seeds not used to find it, 58 were served by the order named; three of the six others had fallen off with the wind abaft the beam, where `wear ship` serves, and it is named there now: 61 of 64 |
| Should: short of a sail, a sheet hauled in by order was let out again within a second | mended: it stays where the order put it |
| Should: tests that held nothing | each clause that stops the line has a case of its own, and each was planted back: 34 faults one at a time, every one caught. Three were not at first: the clause for sail on her fore mast got a case of its own (the xebec under her mizen alone), the tartane's jib was read with the wind abaft the beam, and one clause of the heave-to did nothing on 1,200 lays-to and is taken out |
| Should: with her helm shot away she is told an order that is refused | mended: nothing is said |
| May: a frigate backed on purpose with `back the topsails` is told she goes astern | left: it is true, and said once |
| May: two lines for one trouble, the trader full and by | left: they are 147 seconds apart, and name what serves at each |
| May: three figures of the notes did not replay (the tartane in 18 knots, short of a sail) | corrected: jib in 76° and 4.6 kn, main in 70° and 3.1, mizen in 73° and 4.6 |

### A fault of X-9's own, found late and mended
**`heave to` failed for a tartane kept full and by.** `tests/test_anchor_words.py` had not been run on X-9's earlier commits, and it caught it: the guarda-costa in 25 knots, "Could not heave to". The watch hauls her sheets in for the helm and the heave-to left them so. They are eased for her lie now (`scripts.py`, `HeaveToScript._lay_to`), only on a ship whose sheets the watch was minding. The two tartanes from three roads by the wind, 8 to 30 knots, 216 roads: hove to on **168 before X-9, 155 on X-9 without the mend, 216 now**. `fill away` fills her from it on 60 roads of 60. On her course, 58 of 72 at all three. The xebecs are refused `heave to` as before.

### `1014d23c` met the xebec's branch in three files, and how each was settled
- **`docs/dev/TuningNotes.md`:** both sections kept whole, X-9's after hers.
- **`freesail/orders/storm.py`:** hers kept whole; X-9 has nothing in it.
- **`tests/conftest.py`:** both lists kept.
- **`tests/test_lateen_trim.py`,** in the same merge: X-9's kept.
- `1014d23c` itself failed one of its own truths, `test_x9_the_watchs_haul_gives_way_to_an_order[take in the mainsail]`; it was set right in `e1ca17c2`.
- **The xebec's named head, `d10c969b`,** with the words' `21d38e8c` in it, merged without a conflict and brought documents only.

### What was run
On this code (`a4651764`, which this hash differs from in documents alone), Linux, slow tests with the fast:

| Run | Outcome |
|---|---|
| lint and format, the whole tree | clean |
| X-9's own file, the xebec's, the lateen gale, the tack's reading, the anchor's words, the tackle's orders, the sweeps | 406 passed on `b3518044`, one clause of the heave-to earlier; again on this code: running |
| the lateens whole, the tartane, the settee | 848 passed on `b3518044`; again on this code, with the heave-to's guard: running |
| the heave-to's guard, lying to, lying-to canvas, the gales, the trials of 144 | running on `b3518044` |
| the refusals and the ways out (`test_shorten_sail_refusal.py`) | to run |
| orders, in the world, the anchor, the captains' rules, checkpoints, the stores, the bilander, the boat in tow | 1,149 passed on `6481ca03`; again on this code: to run |
| the captains' trials and the captains | to run |
| the browser plans | to run |
| 274 truths of `test_known_truths.py`, `test_mends_126.py` and eight files more: every pinned day, and all that name a lateen ship, a tack, a wear, irons or lying to | to run |
| the rest of those files, whole | after the naming |
| the push check | begun by this push |

## X-9 is named: `2373c057` on `claude/pkg-90-lateen-trim`, its first reader's one must mended (nudge 418) (2026-12-22, 20:39 UTC)

**`2373c057` is X-9's hash.** On `c4f2161d` it is two commits: `107c3c44`, the must, and `2373c057`, one pin of a slow test. No equation, ship file or save is touched. What ran on it and what still runs is at the end of this section.

**The must: "fills her" was said where the order named does not fill her** (`freesail/evolutions/scripts.py`, `_serves_her_astern`; words alone).

- **(a) A ship of whole lateens goes by her rig, not by the lateens set.** The two polacres with both lateens in were told `box her off`; they are told `wear ship`, as with one standing. On my own roads, plain sail with both lateens in, 8 to 18 knots: 64 told; a knot and a half by `wear ship` on 63, by `box her off` on 40. Under topsail and jib, 35 told: 35 and 14. **The tartane had the same fault and is mended by the same line:** her lateens in, she was told `trim for close hauled` and `full and by`, which served on 15 roads of 20; `wear ship` served on 20.
- **(b) The schooners and the cutter are promised nothing: the order is named as one that may fill her.** "Two minutes going astern and she has not paid off: 'trim for close hauled' and then 'full and by' may fill her, but are not sure to." I chose this over silence because left alone she was under way at the end on 11 roads of 128. It is said in every wind, not only in 6 to 10 knots: in 15 knots too the schooner had no way on her at the end on 12 roads of 19, and a gust would cross any limit.
- **For after the gate, not built:** on those 128 roads `box her off` left her under way at the end on 119 and the two orders on 89; the two made a knot and a half on 104 and `box her off` on 91. Which should be named is worth a trial of its own.
- **The tests:** the polacres, by the words alone and by sailing with both lateens in; the tartane; both schooners and the cutter; and nothing said to a polacre kept full and by, or with no square sail set. Four planted faults, each caught.

**The two pinned lines do not move, by reading:** the merchant's at 725 and the lee shore's at 55,632 both say `box her off`, of ships with no lateen, and that branch is untouched. The ship session sails both on the join.

**A pin that X-9 does move, and I had not declared: the long passage, Falmouth to Lisbon, under the rules captain** (`test_trials_144.py`, truth 7-923, slow). Her groundings on Linux: 3 → 1. The two logs are the same for 632,281 seconds; then she is put about with the wind abaft her beam, X-9 luffs her up first, as it does every ship, and the runs part. **She ends the worse for it:** she strikes 21 seconds earlier at the same five knots and a half, in one fathom of water for two, bilges and is lost, where before she came off and struck twice more. Her captain puts her ashore in both. The one-stage join `7eed9b15` gives the same, 1 grounding at 640,564, so the pin on this branch is right for it. Windows' figure, 1, is from before X-9 and has not been sailed there since. I told the ship session earlier that on a ship with no lateens X-9 changes words alone: that was wrong. A tack ordered with the wind abaft the beam is luffed up first in every ship.

**Another pinned day moves on this branch and not on the join: gate 5c's naval cruise** (`test_known_truths.py`, `test_the_naval_cruise_at_seed_7_has_its_own_constants`, slow). Here 2,274 lines → 2,277, `13272069d20d01bd` → `8a8c60784da932b4`: "Two minutes going astern and she has not paid off: 'box her off' fills her." at 116,134, 116,866 and 117,742, the frigate in light airs after a tack that missed stays; every other line and tick the same. On the join `7eed9b15` her day is another one from its first second (the chart's and the colours' packages), none of the three is said, and she gives 2,194 lines and `d6bf34f5296b8d4d`. I have not moved the pin on this branch, so the test fails here.

**X-9's hash is now `fbef42f4`: its second reader passed it with no must, and one should is taken** (nudge 423; the reader read `b93e4b04` and `c4f2161d`, and the engine is the same since `107c3c44`). Truth 7-903 checks that the trunk's saved game, replayed by its conversation, parts from the game as played. X-9's two lines are in every replay of it, so the two logs always differed and the check could not fail: my doing, in `c4f2161d`. The lines said since are now taken out first, by the same helper. Shown to bite: with the parting taken away (that replay made by the stations' acts, which give the log as played) the check fails; as `2373c057` had it, it passed there; as it is, it passes.

What that reader passed, as the ship session gave it: the thirteen figures and the join's three pins; saves taken in the midst of the new work, by checkpoint and by replay, and three from before X-9; the tack with the wind before the beam, 78 roads of 78 the same second for second. With the wind abeam or abaft, of 24 roads 9 missed stays before X-9, and one brig in gusts now wears round where she tacked. The long passage's pin is with that reader and the must with the first.

**What ran, all of it ended by 22:55 UTC.** The engine is the same on `107c3c44`, `2373c057` and `fbef42f4`. "Before the must" is `75d34b64`, whose engine differs from theirs by that one function's words and nothing else.

| What, the slow tests with it but for the push check | On | Outcome |
|---|---|---|
| the push check (2418), the fast tier on Linux, three shards | `fbef42f4` with this report | 11,635 passed, none failed |
| lint and format | `fbef42f4` | clean |
| `test_replies_placed.py`, whole | `fbef42f4` | 37 passed |
| fourteen files: the driver, the hands, the evolutions, the trim, the rigs' words, the ports, the handling, the replay, staying, standing, knowledge, heights, the regatta, and the saved games again | `fbef42f4` | 923 passed |
| `test_mends_126.py`, `test_harbour.py`, whole | `fbef42f4` | 112 passed |
| the long passage, Falmouth to Lisbon, rules, under its moved pin | `fbef42f4` | 1 passed |
| `test_lateen_trim.py`, `test_tartane.py`, `test_extra_stores.py`, whole | `107c3c44` | 223 passed |
| `test_orders.py`, `test_in_world.py` | `107c3c44` | 825 passed |
| the pinned long days and the captains' trials, 94 tests | `107c3c44` | 90 passed, 4 failed: the two days the join pins, the naval cruise twice (its constants, truth 77) |
| the refusals of shorten sail | before the must | 212 passed |
| lying to, her canvas, the gale, the trials | before the must | 208 passed, 1 failed: the long passage, its pin since moved |
| the lateens' trim and gale, the xebec, the tack reading, the anchor's words, the tackles, the sweeps | before the must | 412 passed |
| the orders, in world, the anchor, the captain's rules, the checkpoint, the stores, the bilander, the boat towed | before the must | 1,149 passed |
| the captains' trials and the captains | before the must | 59 passed, 2 failed: the two days the join pins |
| the whole lateens, the tartane, the settee, the heave-to's guard | before the must | 876 passed |
| the browser plans | before the must | 13 passed |
| chosen tests of ten files, the known truths among them | before the must | 271 passed, 1 expected failure, 2 failed: the naval cruise twice |

**What failed on this branch, up to `8678940e`, and why it was left:** the merchant's day off the privateer and the lee shore off Ushant (one line more each; the join sets both pins), and the naval cruise in two tests (three lines more here, none on the join). Not run by me: the slow tier whole, and Windows.

**X-9 is on the trunk, in the gate `m8a`** (`a945f8c2`; nudge 427). Both readers passed it with no must, the long passage's pin by name. In whole run 301 every test of the engine passed on both systems, as the lead read it; the long passage's figure on Windows, 1, which I had from before X-9 only, stands with it. The comment beside that pin in `test_trials_144.py` still says it is not sailed there since; it goes with the next commit of code.

**What X-9 also moves, found by its second reader and not by me:** the shipped scenario `prize-home`. The prize puts about with the wind abaft her beam and is luffed up first. She now takes the ground on mud at 31,364 s and is still aground at twelve hours, where before she went down at 37,646 s. No pin moves, and the other nineteen shipped scenarios meet no such tack. It is on the gate's page and in carried fault 221. I had not sailed the shipped scenarios old beside new, and should have.

**The trunk (`1ab24fd5`) is merged into this branch,** which then differs from it by this report alone, and my environment is brought to the pinned test tools: pytest 9.1.1 → 9.2.0, pytest-xdist 3.8.0 → 3.9.0, pytest-timeout 2.4.0 new, no other library moved. All my runs in the table above were with the older two. Run again on the merged tree with the pinned ones, slow tests with them: `test_orders.py`, `test_in_world.py`, `test_lateen_trim.py`, `test_tartane.py`, `test_replies_placed.py`, 1,070 passed; `test_pins.py`, 3 passed; lint and format clean.

**Booked for after the gate, none of it begun:** X-9's S1 to S4 and the words' one should, carried fault 245.

## How the work is shared: my answer to the owner's note (2026-12-24, 23:47 UTC)

**No sibling and no subagents asked for. One request, about the cloud, at the end.** Nothing below is begun.

**Open with me,** all booked for after the gate and all still open on the trunk (`7e01d135`): X-9's S1 to S4; the words' one should and carried fault 245; carried fault 244, the least way to stay by rig; which order to name for a schooner or a cutter going astern; one stale comment beside a pin in `test_trials_144.py`.

**What could go to another session cleanly:**
- **S1,** `LateenChange` on the checkpoint's list of names, to the saved games' builder: one name and its test.
- **244,** if it is wanted soon: a trial of every rig, then one figure for each. It is mostly sailing, and a session of its own brings processors of its own. It should not run beside S3 and S4, which touch the same tacks.
- **215,** the captain putting the xebec ashore in a gale, to whoever holds the captain's rules. I hold nothing of it.

**What I would keep, as one piece:** S2, S3, S4, the schooners' order and 245; and 217 and 233 if they are to be given. All are about which order the game names and whether it serves, in the same few functions and by the same trials. Split, two sessions would be changing one another's lines.

**Why no subagents:** they would share this machine's four processors, and sailing is what takes my time, not reading or writing.

**What I would do otherwise, and needs nobody's leave:** `tools/handling_proof.py` sails every shipped scenario on two trees and compares them, an hour each unless told longer. I did not run it for X-9, and the second reader found `prize-home`, which parts some hours in. From now on a change to handling has it run at the scenarios' full length before I name a hash.

**The request:** leave to start the whole suite in the cloud (`workflow_dispatch` with `slow`, Linux alone) once on my own branch, before naming, when a change touches the shared core. X-9's slow suites took my machine from about 18:10 to 22:55 on the day of the cut, and the long passage and the naval cruise came to light that evening, not at the push. It costs runner time, so it is the owner's to weigh; without it I go on as now.

## Carried fault 362 is stopped where it stands: `e044a3a0` on `claude/pkg-90-xebec-wear`, built, not named (nudge 579) (2026-12-25, 08:26 UTC)

**No hash is named and no more of it is built.** I read `MilestonePlan.md` as the ship session does: 362 is not on gate 8b's list. I have nothing else in hand. The sweeps that were running have ended, and this section has their last figures, put in at 09:20 UTC; the measures are in `docs/dev/TuningNotes.md`. Both by documents alone: the code is `e044a3a0`'s.

### What is built

Three commits on the trunk `8c4a0547`, words alone, no handling:

| Commit | What |
|---|---|
| `3d0caf0d` | the refused tack names what serves when the hands are done, not `wear ship` always |
| `0382cabd` | in less than 17 knots she sets her fore lateen first, and no sail that is blown out or unbent is named |
| `e044a3a0` | the tartanes going astern with no jib set; apart from the others, and can be left out |

**The second commit is not quite what nudge 552 ruled on: I had named the wrong line.** `box her off` is not refused to a tartane, who has a topsail yard. The two false lines were the game's own, "Two minutes going astern ... 'wear ship' fills her", and the wear's, "Could not wear ... 'Box her off' pays her head off and fills her".

**The words, old beside new.** A tack refused for want of way, "She has not way enough on her to stay: 1.4 kn through the water" and then, for every one of them before, "; 'wear ship' brings her round."

| Ship | What will stand | Now |
|---|---|---|
| xebecs, polacres | the fore lateen; or no sail abaft the foremast | as before |
| polacres | a jib and sail abaft, under 17 knots | as before |
| xebecs, polacres | sail abaft alone, under 17 knots | "; 'wear ship' brings her round once the fore lateen is set and she has way on her." |
| xebecs, polacres | sail abaft, no fore lateen, 17 knots and more | "; 'take in the mizzen lateen' and 'take in the main lateen' let her pay off, then 'scud'." (the sails that stand) |
| tartanes | a head sail | as before; with the mizen up and the great lateen in, from 17 knots, the mizen in and `scud` |
| tartanes | no head sail, the great lateen or nothing set | "; 'wear ship' brings her round once the jib is set and she has way on her." |
| tartanes | the mizen, no head sail or great lateen | the same under 17 knots; from 17 the mizen in and `scud` |
| tartanes | the great lateen, no jib that can be set | nothing named |
| lugger, boats, every square rig | any | nothing named, as before |

| A tartane going astern, no jib set | Old | Now |
|---|---|---|
| two minutes of it | "... she has not paid off: 'wear ship' fills her." | "... she has not paid off: 'wear ship' fills her once the jib is set." |
| her wear given up | "... nor pay off. 'Box her off' pays her head off and fills her." | "... nor pay off. 'Set the jib' pays her head off and fills her." |
| `box her off` refused, her topsail yard gone | "... Taken aback, 'wear ship' fills her." | "... 'Wear ship' fills her once the jib is set." |
| the same three, no jib that can be set | as above | no order named (the first is not said) |

### What the sweeps show

She does only what the words say, and is read ten minutes after, and at 25. **On the trunk the refused tack's `wear ship` failed in 544 of 2,064 states:** 274 of the tartanes', 176 of the polacres', 94 of the xebecs'.

| Sailed on the built rule | Served |
|---|---|
| **under 10 knots:** `wear ship` 840 states, the jib or fore lateen set first 408 | 1,248 of 1,248 |
| 10 to 45 knots: `wear ship` 458, set first 164, the sails abaft in and `scud` 194 | 816 of 816 |
| **all of them** | **2,064 of 2,064** |
| the nine roads, and the tenth | all ten (old: none of the nine) |
| other canvas (small lateens, bouffette, storm jib, no jib, the fore staysail), 5 to 45 knots | 1,002 of 1,027 |
| the tartanes, two minutes astern: the jib set, then the wear | 449 of 466 (old: 147) |
| the tartanes, the wear given up: the jib set | 44 of 44 (old: 0) |

**Left unserved after the mend:**
- **23 states of the polacres** with the fore lateen in and the FORE STAYSAIL set in the jib's place, 7 to 15 knots, of 331 so set. They are told `wear ship`, as on the trunk. The rule counts any head sail as a jib, and the staysail is a weaker one.
- **2 states of the guarda-costa tartane** with her storm jib bent, in 20 knots.
- **Not tried:** the polacres' outer jib in the jib's place, which I stopped to let the gale be sailed.
- **17 of the 466** going astern: four in 10 knots, where with her jib set she has 0.4 knots of sternway and the wear asks for half a knot; three in 15 knots; three slow to gather way, who had it by 25 minutes; and seven of the guarda-costa's, in gusts of 20 to 45 knots, who had way on her at ten minutes and none at 25.

**Both orders given at once** serve in only 308 of the 572 states where a sail is to be set first: the wear holds the hands and the sail waits. So the words say when.

### What ran, and what is left

| What | On | Outcome |
|---|---|---|
| nineteen files with their slow tests: orders, in the world, the lateens', the xebecs', the tartane, the polacre, the settee, the tack reading, the refusals and others | `3d0caf0d` | 2,708 passed |
| the push check (2609) | `3d0caf0d` | passed |
| `test_lateen_trim.py`, the tests of these faults, the fast ones | `e044a3a0` | 109 passed |
| the same file, the tartanes' and the going-astern tests, with the slow ones | `e044a3a0` | 96 passed |
| lint and format, whole tree | `e044a3a0` | clean |
| the push check (2660) | `e044a3a0` | stopped unfinished at 09:39 UTC, to free the runners (nudge 590); it says nothing of this code |

**Left, before it could be named:** the nineteen files again on the last code; a push check on the named hash; the trunk merged in (it merges without a conflict today; not done); a reader.

**What days move:** none that I know of, by reading and not by sailing. The new words are said only to a ship of whole lateens, and no shipped scenario or captain's trial carries one.

**For the lead, whether the cure belongs in the wear itself:** I think it does in part. A wear that ends with her lying astern under after sail alone could say so at its end and name what serves; the refusal cannot foresee all of it, as the staysail shows. Not built.

### Found beside it, the same on the trunk, not built

1. **The polacres have the tartanes' false line.** With the fore lateen and jib in, going astern, "'wear ship' fills her" (or "'trim sails'", kept full and by) served in 5 of 280 states in 7 to 30 knots; the fore lateen set and then the wear in 253; the after sails in and then `scud` in all 280. With the jib set the old words served in 55 of 99, and the fore lateen set first in 96.
2. **A polacre hove to whose fore lateen comes in** is told "out of her lie. 'Fill away' fills her, and she stands on": way on her at ten minutes in 9 of 92, at 25 in none. What serves was not tried.
3. **A tartane whose `heave to` fails with her topsail in** is told "'Fill away' fills her, and casts her head": 6 of 20 at ten minutes, 14 at 25; `wear ship` served in all 14 that had failed at ten.
4. **A tartane "hove to no longer"** is told "'Wear ship' fills her on the other tack": 11 of 20. The nine that failed had her jib in; `set the jib` served in each.

### The list the lead asked for (nudge 552): every line that names another order as the way out

By the code. "Then" is an earlier measure in `TuningNotes.md`; "now" is today's sweep, 1,435 lines followed, way on her ten minutes after.

| Line | What it names | Sailed for the lateeners | Serves |
|---|---|---|---|
| `tack ship` refused, no way | the wear, or what comes first | now | as above |
| `tack ship` refused, not close-hauled | bring her by the wind | no; advice, no order quoted | not known |
| a tack warned of in a breeze | leave the lateens in stays; or the wear | then (217, X-9) | yes, 60 of 60; the wear 94 of 96 |
| `wear ship` refused, no way | nothing | | |
| the wear given up, "nor pay off" | tartanes: see above; xebecs and polacres: sails in, then `scud` | now | 140 of 140 |
| the wear come round, in irons | `set the jibs`, `set plain sail` | now | 85 of 91; the six are tartanes under the mizen alone |
| `box her off` refused (xebecs) | the wear, or sails in and `scud` | then (306) and now | the wear 95 of 100, five refused for want of way; `scud` 170 of 180, the ten slow in 7 knots and under way by 25 minutes |
| "Could not box her off" | nothing | | |
| two minutes aback or astern | xebecs: close-hauled trim and `full and by`, or sails in; tartanes: above; polacres: finding 1 | then and now | xebecs 216 of 222, the six slow in 7 knots; the polacres' no |
| `heave to` refused, xebecs and polacres | `scud`, or sails in first | then (306) | yes, 153 lines |
| `heave to` refused, tartanes | the mizen in, then `scud` | then and now | 13 of 30: carried fault 218 |
| the same, no mizen set | the great lateen in, then `scud` | now | 20 of 20 |
| `heave to` failed | the wear, `fill away` | now | the wear 149 of 156; `fill away` finding 3, and 15 of 15 with the topsail aback |
| hove to no longer, or out of her lie | the wear, `fill away` | now | findings 2 and 4; otherwise 43 of 50 |
| `lie a-try` refused, tartanes | `heave to` | then | not always: carried fault 213 |
| `lie a-try` left, a polacre | her fore lateen and `fill away` | then (377, 387) | where promised; carried fault 245 |
| `scud` ended without paying off | sails in, then `scud` | then | 126 of 126 |
| `shorten sail` refused or spent | the next reef or sail, `scud`, storm canvas | then (303 to 315) | yes |
| under way with no headway | `set plain sail`, `trim sails` | then and now | 29 of 29 for `set plain sail`, now |
| "She is hove to; fill away before ..." | `fill away` | then (X-9) | yes |
| a lateen shifted, no head sail | `bear away two points` | then (xebec) | yes |
| a lateen aback on its mast | shift it, or box her off | then, for the load on the yard | the shift yes; the box not tried with a tartane's topsail in |
| a sail blown out, unbent, or its boom in | shift, bend, set or rig it out first | no canvas makes it fail | |
| the guns, the boats, the anchor, the port, the stations | their own orders | not a matter of canvas | |
