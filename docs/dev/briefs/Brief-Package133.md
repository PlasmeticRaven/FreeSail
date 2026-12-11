# Package 133: the handling of today's ships (ten carried faults)

You are the builder of one package of FreeSail (a deterministic, ticked, text-first age-of-sail simulation in Python 3.11). The repository is checked out at the trunk, `claude/dreamy-darwin-d77nty`. You work on the branch `claude/pkg-133` and push only there. The lead (`session_01DTAvj6mwzAZMm2fER1Bi3U`) gates what you report. The owner approved this package on 2026-12-03 ("Agreed on Fable for the handling package, and approved for launch when ready.").

## What this is

Ten faults in how the ships already in the game are handled: what the watch does with an order, what the log says of it, and what an order is refused. Each was found in passing by a builder or a reader of another package; most were measured once and none has been looked into. What is written here is what was seen, not a diagnosis. They are listed in `docs/dev/CarriedForward-M7.md`, section 4, and the numbers below are that list's: read each entry there whole before you begin, with the reports it names (`docs/design/Report-Package90-Engine.md`, `docs/design/Report-Package125.md`, the ships' reports under `docs/design/`).

**The log is the game:** a player reads nothing else. A ship that does not do what a seaman would take the order to mean, a line that is untrue, an order refused that the deck would understand: each is a fault of the game.

The ten, in two kinds.

**What a ship does** (each of these changes how today's ships behave, so each moves pins):

- **(27) From rest, `set plain sail` and a course alone leave her yards unbraced for it.** The merchant brig from a standstill heading 000, 045 and 315 with the wind north at 12 kn is 34 to 62 degrees off the course given after twenty minutes, at 1 to 1.7 kn, until `trim sails` or `brace sharp up` is ordered.
- **(29) A course given dead before the wind in a shifting wind can be lost.** From rest heading 292 with the wind three degrees east of north, seed 7 and the default gusts, `steer south` is read as a course across the wind by the stern; a wear is ordered and refused for want of way, the helm stays "Steady, full and by", and south is never steered again. Of six gusty seeds two never reach south in 1,500 s. With 27 it is why a ship started from rest by two orders alone can sit aback.
- **(30) A tack's time does not grow with a ship's size as it should.** The three-decker of 4,440 tons goes about in 258 to 293 s where the 74 takes 237 to 258; Luce gives a first-rate five to ten minutes. No setting of her file that holds her helm reaches it. **The limit on this one is the owner's:** if the cause proves to lie in a physics equation, you stop and report it, and build nothing there (see the rules below).
- **(32) `heave to` given before the main topsail is set lays the fore topsail aback alone and she pays off.** Some ten minutes after `set plain sail` a small watch has the fore topsail set and not yet the main; in 30 kn the corvette then fails to heave to in 22 of 24 tries, where settled under plain sail she heaves to in 16 of 16.
- **(37) One `trim sails` given while a ship gathers way after a tack leaves her slower than none.** Her sheets and yards are trimmed once to the wind as it then lies, the wind draws ahead as she gathers way, and nothing hauls them again: the brig is 0.23 to 0.43 kn slower a quarter hour on, the frigate 0.25 to 0.47. (The entry couples it with "the tack's check (36)". **Fault 36 is closed by the owner's word, no change:** `tack ship` stays refused to a ship that is not close-hauled by her sheets. Do not touch it.)
- **(42) `ease` and `check` on a sheet pick the lee sheet even where the sail is held by the weather one.** The cutter hove to, her fore staysail aback on the larboard sheet, answers `ease the foresail sheet` with "Order not carried out ...: The starboard fore staysail sheet is already eased right off." The order should act on the sheet that holds the sail, on every ship. (The ships' engine once made that change for every ship undeclared and was sent back to limit it to a lateen's cast; read that code first, in `freesail/evolutions/` and the engine's report, and build the general rule beside it without changing what a lateen hull does.)

**What is said, or refused** (words; these should move few pins):

- **(31) Three small lines where a kept jib meets `lie a-try` with `box her off` given,** and with them package 125's own finding that the runner queues an all-hands tack behind the watch's work of setting sail. The take-in of the kept jib waits behind `lie a-try`, the jib standing past its dire line some twelve minutes; the strain line still says "take in the jib" when that order is already given; once she lies a-try the queued take-in says "The jib is in the gear; there is nothing to take in."
- **(34) A ship's boat got under way from her grapnel under her jib alone is told "haul aft the main sheet":** the five boats' words, untrue where no mainsail is set.
- **(39) Words of the gun deck, on today's two-deckers:** `run out the lower deck guns` and `run out the main deck guns` are refused "There is no such part as the lower deck guns in this ship"; `fire the quarterdeck` and `fire the forecastle` are refused where `fire the quarterdeck guns` is obeyed; `shut the lower ports` is no order of the game; a far man-of-war that is hailed answers "... in ballast"; and `trim sails` at a game's first tick is refused "There is no wind to trim to". (Noted with it and NOT yours: the 74 and the three-decker carrying away a topgallant yard under plain sail on a reach in 30 kn.)
- **(43) The world order's refusal of a place on the land names the nearest water's point wrongly:** `orders._on_the_land` takes the first word of the heading's words, so "SE by E" reads "SE" and "W by S" reads "W".

## Your scope, and it does not grow

For each of the ten: reproduce it on a committed ship by the orders a player gives; find the cause; mend it at the cause. Where two prove to be one cause, say so and mend it once. Where a fault as written here proves not to be a fault (the ship does what a seaman would expect, by a source), say so with the source and mend nothing.

**Not in scope:**
- any physics equation (see the rules);
- any ship's file, and so any ship's tuning: a ship is not made to pass by changing her figures;
- what a lateen hull does. The lateen rules (`all_lateen`, a lateen's cast, the tréou, a lateen hull's heaving to and way out) are the ships' session's, in flight this week. Your mends are for square-rigged and fore-and-aft ships as they are on the trunk; where a mend of yours would also change a lateen hull's behaviour, hold it out of the lateen's road and say so in your report;
- the anchor and a ship at her cable (package 134, another builder's, after you);
- the test suite's harness and its old tests (package 128, in flight: see "Other work" below);
- fault 36 (closed), the moment of the haul in a tack (package 125, merged), gunnery beyond the words named in (39).

**A new order is a larger thing than a word.** If (39)'s `shut the lower ports`, or any other of the ten, can only be mended by a new evolution, say so in the ground report with what it would take, and wait for the lead's word on that one.

## The steps

**Step 0, a ground report in ONE message, within your first hours.** For each of the ten:
- the exact orders, ship, wind and seed that reproduce it on the trunk, with the lines of the log as they came and the figures you measured (one you cannot reproduce is reported so, with what you tried);
- the cause as you read it, by file and function;
- the mend you propose, and for the six that change what a ship does, **what a seaman of the time would have done and on what source** (author, year, page), since these are choices of handling and the lead rules on them, taking to the owner what is the owner's;
- how many pinned tests it would move, by your best count, and whether any recorded passage or shipped scenario's log would change.

**Then: build the four of words (31, 34, 39, 43) without waiting. For the six that change what a ship does (27, 29, 30, 32, 37, 42), wait for the lead's word on your proposals before you build them**; it will come as one message. Use the wait to build the four.

**Step 1, the build, reported as ONE hash.** New truths are numbered **7-810 to 7-829**; use no other number. Each new truth fails with its mend taken out: show it, by a changed copy of the game for each (a table in your report: the copy, the truth that catches it).

## How the tests are written (the test suite's census found these in older tests; do not add to them)

- A test does not check a rule with the function that chose the answer: it reads the ship's state or the log by itself.
- No test asserts on the wall clock, sleeps to wait for something, or loops without a bound.
- A band has its source or its measure beside it (old beside new where it moved), and is no wider than the measure needs.
- Truths pin states, counts and bands, not digests of worlds.
- The slow mark is given in `tests/conftest.py`'s lists, never by a decorator in a test file.

## This package's gate is of today's ships

It changes what ships already in the game do, so it is gated on them:

- **For everything that moves, the old beside the new, measured, with the reason,** in `docs/dev/TuningNotes.md` under your package's heading, ship by ship where the ships differ. Every moved pin is passed by a reader other than you, told to check that nothing was weakened.
- **For everything else, proof that it does not move:** the same orders run on the trunk and on your hash over every ship file, the logs and the ships' states compared. The ships' engine's reports describe such harnesses (orders swept over ships and states, served runs, boat errands); build your own or adapt them, and commit the tool you use under `tools/` so that the lead's reader can run it.
- **The shipped scenarios:** every scenario under `data/scenarios/` run as it begins, trunk beside hash, and every line of a player's log that differs listed in your report with its reason. A game left to the game's own captain is part of this: the captain gives these orders too.
- **Declare every difference in what a player or a model's seat is served yourself, first, in your report. An undeclared one holds the hash.** The lead's reader will sweep the ship files old beside new in light airs and in gales, through the orders and through games left to the game's captain.
- Every ship file on the trunk when you merge it in for your report is yours to cover, new ships among them (a first-rate and a tartane are expected to join this week or next; the tartane is a lateen hull, see above).

## How you work

- **Python 3.11 for every run you report** (the container's default `python3` may be newer: make a 3.11 environment and say which you used). Lint with the project's pinned linter: `python3 -m ruff check .` and `python3 -m ruff format --check .`. The fast tier: `python3 -m pytest -n 4 -q -p no:cacheprovider`. The slow tier adds `--slow -m "not pace"`.
- **Before you report your hash, the fast tier WHOLE and the slow tier WHOLE have passed on that hash,** with the counts and the times in your report. A tracked background task here is limited to two hours, and the fast tier takes about ninety minutes on four workers: run long tiers in shards (`FREESAIL_SHARD=i/n` in the environment; the shards' union is the whole, which a collect-only shows) as tracked background tasks, never with a limit they cannot meet, never as `cmd &`. A time limit you set yourself is not a limit of your container. Commit your results' tables as you go, so that a restart of your container costs you nothing.
- Six tests are known to fail now and then by the clock or by their order, and are another package's to mend: truth 7-284; in `tests/test_mcp_server.py` "a say that waits in vain", "a held call sends progress" and "a continued stand-by shows since when"; `tests/test_replay.py`'s fingerprint timed under half a second; and two of `tests/test_pictures.py` by order. If one fails in a whole run, run it alone five times and say what you saw; do not mend it. Any other failure is yours to explain.
- **Merge the trunk in before you report** (`git fetch origin claude/dreamy-darwin-d77nty && git merge --no-edit FETCH_HEAD`; never a rebase), and again if the lead's gathered list asks it. If the merge conflicts in a file you did not mean to change, keep both sides' sections whole and check for conflict markers before you commit (`grep -n '^<<<<<<<\|^>>>>>>>' -r docs tests freesail`). `docs/dev/TuningNotes.md` conflicts are resolved by keeping both sides' sections whole. A generated file is regenerated by its tool, never merged by hand.
- **Other work landing on the trunk while you build:** package 128's second step (the suite's harness: `tests/conftest.py`, the workflows, a timing table, the slow marks moved out of seventeen test files; after it the shards are cut by measured time and `pytest --slow -m every_hull` runs the tests over every ship file) and then its third (old tests mended: expect changes across `tests/`); the ships' session (`freesail/evolutions/scripts.py` in its lateen parts, `tests/test_lateen_whole.py`, ship files, the tables of `tests/test_laid_afloat.py` and the ships' counts in the documents). You share `freesail/evolutions/scripts.py` and `docs/dev/TuningNotes.md` with the ships' engine: keep your changes out of its lateen branches.
- Any subagent you use to read or review your work runs on the tier the lead's launch message names. Every pin you move is passed by a reader other than you: say who read each.
- Your design and report go in `docs/design/Report-Package133.md`. Do not edit `docs/dev/M7-WorkPackages.md` (the lead writes the record), `docs/dev/ShipsNudge.md`, `docs/dev/CarriedForward-M7.md`, `docs/DesignProposal.md`, or anything under `docs/agents/consent/` or `docs/agents/ConsentBrief.md`.
- Text the game serves is in the world's own words, as a seaman of 1800 would say or be told it: no package numbers, no design talk, nothing a player could not have been told on a quarterdeck. Period sources are cited by author, year and page; their text is not copied. A figure with no source is marked JUDGEMENT where it is defined, with its ground.
- In anything you write into the repository, use no gendered pronoun for the owner or for a reader ("the owner's", "the reader"). A ship is "she".

## How you report

Report to the lead by `create_trigger` (persistent_session_id `session_01DTAvj6mwzAZMm2fER1Bi3U`, initiation `human_request`, a short name, **your whole message as the trigger's own prompt**, beginning "From package 133:", and no `run_once_at`) and then `fire_trigger` on the id it returns, **with no `text`**. If `create_trigger` fails once with a passing error, try it again.

Each report is one message. The build report gives ONE hash with: what you built for each of the ten and why; the counts and the times of both tiers whole on that hash; every pin that moved, old beside new, and who read it; every difference in what a player or a seat is served, by ship and by scenario; the changed copies and the truths that catch them; what you found and did not mend. **The lead gates the hash you have reported, never one you have merely pushed.** A few passes are fine where the work needs them; each is one gathered list from the lead. Your own estimates of time are not deadlines. The lead's rulings come to you as a message in this session; where a choice is the owner's, the lead takes it to the owner.

## The rules that hold whatever else (not for bargaining)

- No model identifier (no model's or maker's name or version) in any file you write or change: code, tests, data, documents, commit bodies. The one exception is your own commit attribution lines. Do not set a commit's author by hand.
- Never skip, disable, quarantine or weaken a test. A pin is re-measured only where it moved, old beside new, with the reason in `docs/dev/TuningNotes.md`, and is passed by someone other than the one who moved it.
- **Physics equations are read, not changed: nothing under `freesail/physics/` changes in this package.** If a fault's cause is there (fault 30 may be), stop on that fault, report what you found with the equation and its source, and go on with the others. Ship files only through `tools/gen_ships.py` (run without `-P`), and none is changed here. A generated file is regenerated by its tool, never edited by hand.
- API keys never in the repository, a save or a log. You seat and question no real model: a held station is the scripted fake's.
- Push only to your own branch. Never push to the trunk or another session's branch, never force-push, never rebase a pushed branch. Do not open a pull request. You start, re-run or cancel no workflow on any branch but your own; the push check on your own branch runs by itself, and a later push cancels a running one.
- If something outside this scope blocks you, or the scope proves larger than it reads, stop and report it: do not rule on it yourself.
