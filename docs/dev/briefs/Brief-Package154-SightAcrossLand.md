# Brief, package 154: sight across land, the ships (package 78a's first step)

*Written by the lead, 31 December 2026. Branch: `claude/pkg-154-sight-across-land`, from the trunk. You are a builder of the FreeSail project. Before anything else read: `docs/gates/README.md` (what gates a merge; rules 10 and 11); the head of `docs/dev/CarriedForward-M7.md` (the owner's intention); and the chart session's page, which is the ground of this package and is NOT on the trunk: `git fetch origin claude/charts-kit` and read `docs/design/Page-SightAcrossLand.md` at commit 1e596725e, whole, with its scripts under `kit/sight/` (they measure; they are not the game's code and are not copied into it).*

## What the owner says, word for word

31 December 2026: "I think that the package for sight-over-land can be seriously considered once we have terrain to LOS-check against, though we do want to keep performance in mind at scale."

"Just some thoughts, but we can probably get away with using the lowest-detail terrain for LOS-checking, and "block" stand-ins for mast height and general hull dimensions, unless there's a performative way to do more complex LOS-checking with the full terrain and models."

And, on being shown the chart session's measures: **"Yes, I'm interested in starting it, but I do want to make sure that this system integrates cleanly with, or replaces parts cleanly of, the current sighting system, rather than duplicating here."**

The owner's tenet: "The game should become less brittle over time, not more." And the owner's way (26 December): no large refactor; "focused condensation of parts of the code which are duplicated functionally". THIS PACKAGE IS FIRST A CONDENSATION AND ONLY THEN A NEW QUESTION: there is to be ONE rule in the game for whether one ship sees another, and the land's question is asked inside it and nowhere else.

## The measure

1. Whether a ship is seen by another is decided in ONE function, which every asker uses: the lookout, a far captain's own look, the glass, and whatever else asks today (you find them all and list them).
2. That function asks whether land stands between, where the land's heights are built, by the road the page measured: coarse levels of greatest heights clear the line, and the fine ground is read only where the coarse stands in the way. It answers what the page's one walk gives: she is seen whole, her topsails show over the land, or she is hidden.
3. Where no heights are built, LAND HIDES NOTHING, exactly as today (the lead's ruling, 31 December). Today that is every region but the western Channel and Cartagena's harbour; the Strait is being built.
4. With no land under the line the answer is today's, to the last ship: the horizon is `geo.horizon_nm` still, and no pinned day moves that has no land between two ships.
5. It costs little at scale, and you SHOW it: the page's figures (about 55,000 instructions a line; 200 ships about the Lizard in 96 ms a ship's minute) are a reader's measures on scripts; yours are of the game.
6. The player, and every model at a station, is told the truth of it in the world's own words: a sail that goes behind a head is no longer in sight, and is not said to have vanished or been lost.

## What is known (read each yourself; write nothing from memory)

From the page, section 2: nothing in the game asks today whether land stands between. A ship is seen within the horizon that the eye and her masthead give, within the visibility, and within a mile at night. The rule is asked in `freesail/world/ships.py`, `Vessels.strangers_of` (what each far captain sees, once a ship's minute) and `Vessels.in_sight` (what a lookout sees of other ships): **the same rule twice**; in `freesail/world/chart.py`, `Chart.in_sight` (the marks, the land and the lights: NOT this step); and in `freesail/world/orders.py`, `_horizon` (whether a ship put into the world by order would have been seen). The eye is `lookout.height_of_eye`; how high a ship stands is `lookout.rig_head` (the lookouts' fourteen heights are on the trunk since 26 December).

From the page, sections 3 to 6: the walk; the tide's height taken off the ground (heights stand on the chart's datum, ships on the tide); the coarser levels made from a tile when a line first needs it, in memory, no file and no build step; what the three-second ground misses (22 of the western Channel's 26 rocks above water have no cell: leave them out in this step); the figures at scale.

## The steps, in this order; each is a hash of its own

**Step 0, a first report before anything is built** (a section of `docs/design/Report-Package154.md` and a message to the lead, within your first two hours): (a) EVERY place in the game that decides or reads whether a ship is seen, heard of, or in sight, by reading and by search, not from the page alone: the lookout's reports and words, the glass, the far captains' look, `orders._horizon`, the stand-by events ("a sail sighted", "a signal seen"), hails and signals where they judge by sight or by distance of their own, a squadron's relays, the chase and the engagement, the director's `truth`, the view's own drawing of other ships, what a save holds of what was in sight. For each: does it go through the one rule today, will it after step 1, and should the land's question reach it in step 2. (b) Your design of the ONE function: its name, what it takes and what it answers, and which of today's functions become calls of it or go. (c) What the lookout says, and what a station is shown, when a sail passes behind land and when she opens again: PROPOSE THE WORDS, old lines beside new; any new sentence a player or a model is shown goes to the lead before it is committed. (d) What a rules captain does whose chase, consort or flagship goes behind a head: say what today's code would do with a ship suddenly not in sight (give up the chase? lose station? stop reading signals?) and propose the least rule that is true to the sea (a captain stands on for where she was last seen and looks for her to open). The lead rules (c) and (d) before step 2 is built. (e) What an older save does: a game saved with ships in sight that the new rule hides; a replay by the acts of a game played before.

**Step 1, the condensation, with NO change of behaviour:** `strangers_of` and `in_sight` (and any third you find) ask one function. Every test passes as it stands and NO pinned day moves: say so with the digests old beside new for the pinned days you ran. This hash is small and is named alone; it merges before step 2 is finished.

**Step 2, the land between two ships,** inside that one function: the walk, the coarse levels in memory, the tide, the three answers. Where the reader of the heights answers "land, no height built", the land hides nothing. Tests of your own making on the western Channel, where the heights are whole: two ships either side of a high head (hidden); the same with one standing off till her topsails show over it; the same head at low water and at high water where it matters; two ships with open water between (as today); a region with no heights (as today); night (the mile's rule stands first). The pinned days that move are named one by one, old beside new, with why (which ship behind which land at which tick); a pin is re-measured only where it moved and is passed by someone other than you.

**Step 3, the cost shown:** a measure in the game itself, kept as a test or a tool that can be run again: a scene of 200 ships about the Lizard, a ship's hour, the time and the instructions of the looking before step 2 and after; and the whole of one long pinned day before and after. Say what a line costs and how many are asked a ship's minute. If the looking after step 2 costs more than half as much again as before in the 200-ship scene, say so and stop for the lead's word.

**Not in this package:** the marks, the land and the lights a lookout sees (`Chart.in_sight`): that is the second step of 78a and wants the owner's word of its own, for it moves most of the western Channel's pinned days. The rocks and islets smaller than a cell. The heights' files and the chart's reader of them (`freesail/world/chart.py`'s heights; `data/charts/`): the chart session's; where you need a function of the reader that is not there (the greatest height of a tile at a coarser level), say so in step 0 and the lead agrees the line with the chart session. The view's drawing.

## Ground you share

- `freesail/world/ships.py` and `freesail/world/lookout.py` are the ships session's ground. It has hashes waiting to merge this week in `freesail/world/lookout.py` (the sail said in the lookout's own words: `sail_said`, `_answers_kind`), `freesail/world/signals.py`, `freesail/world/crews.py` and `freesail/world/boats.py`: keep out of those functions and files until the lead tells you they are merged; your step 1 is in `ships.py`'s two functions, which they do not touch by the lead's reading: confirm it in step 0 by reading the branches `claude/ships-glass` and `claude/ships-night-signals`.
- Package 153 (the faults of the owner's two long games) works in `freesail/world/lookout.py` (`sail_said`: a chase picking our own consort, fault 538) later in its order, and package 151 in boats and people: say in each report which functions you changed.

## How you work

- **Python 3.11 for every run you report** (a virtual environment of 3.11 outside the repository if the machine's own Python is another: `uv venv --python 3.11 /tmp/venv311`, then `uv pip install --python /tmp/venv311/bin/python -e ".[dev,server]"`). Lint: `ruff check .` and `ruff format --check .`.
- One step, one hash, named alone, above the trunk as it then stands; merge the trunk in before you name a hash (never a rebase; `docs/dev/TuningNotes.md` conflicts are resolved by keeping both sides' sections whole).
- Your gate before you name a hash: lint and format; every test you added or changed; the slow tests of the files you changed (`--slow`); the pinned days (say which you ran); the guards that read the whole tree (ask the lead for the list if you do not find it). The lead then gives the hash two readers (the sighting rule is the shared core) and a whole Linux run of its stage.
- **The physics' equations are read, not changed:** the horizon's rule (`geo.horizon_nm`) stays as it is. What you add is a question of geometry against the chart's heights.
- No real command-line agent program and no real desktop client of any maker is started by you, by a reader of yours, or by a test. Any subagent you use to read or review your work runs on the model your launch message names.
- Do not edit `docs/dev/M7-WorkPackages.md`, `docs/dev/ShipsNudge.md`, `docs/dev/CarriedForward-M7.md`, `docs/dev/FaultIndex.md`, `docs/dev/StandardCases.md`, `docs/DesignProposal.md`, `docs/gates/`, `docs/playtests/`, or anything under `docs/agents/consent/` or `docs/agents/ConsentBrief.md`. The primer is yours where a sentence becomes untrue or the new rule deserves a paragraph (what a headland does to a lookout), each change quoted old beside new in your report.
- Text the game serves inside the world is in the world's own words. In anything you write into the repository use no gendered pronoun for the owner, a reader or a player, and no dash as punctuation.
- Ask the lead for truth numbers before you allot any (say how many you want for a step). A truth states a state, a count or a band, never a digest. Faults you find on the way: tell the lead, who numbers them.

## How you report

Report to the lead by `create_trigger` (persistent_session_id `session_01DTAvj6mwzAZMm2fER1Bi3U`, initiation `human_request`, a short name, **your whole message as the trigger's own prompt**, beginning "From package 154:", and no `run_once_at`) and then `fire_trigger` on the id it returns, **with no `text`**. If `create_trigger` is refused, say so in your branch's report and go on; do not look for another road.

Each report is one message, stamped by the clock as you read it (`date -u`). FIRST MESSAGE within your first half hour: that you have read the brief and the page, and when step 0's report will come. Then step 0's report; then a report at each named hash: the hash, the files and functions changed, each test and that it fails without the change, what you ran and its counts, what moved, what you did not settle. Your own estimates of time are not deadlines. Correct in your next message anything you told the lead that proved untrue. A word of the owner's reaches you only through the lead.

## The rules that hold whatever else (not for bargaining)

- No model identifier (no model's or maker's name or version) in any file you write or change, and no path or user name of anyone's machine. The one exception is your own commit attribution lines. Do not set a commit's author by hand.
- What a test protects is not given up: no test is skipped, disabled or marked as expected to fail, and no catch is dropped, without the owner's word through the lead. How a test protects it may change, old beside new, read by someone other than you.
- Ship files are changed only through `tools/gen_ships.py`. The chart's data files are not changed by you.
- Never force a push; never rebase a pushed branch; push only to your own branch. Do not create a pull request.
- A cause you cannot find is said so. Say only what you read or tried.
