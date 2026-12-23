# Package 150: the sea aboard every crewed ship

**State: written by the lead on 23 December 2026 (about 04:00 UTC) and launched the same hour on the owner's word of that hour. It mends carried fault 267 of `docs/dev/CarriedForward-M7.md`. The gate of milestone 8a is cut and the owner is playing it; this merges onto the trunk after it, when it has passed its own gate.**

You are the builder of one package of FreeSail, a text-first simulation of the age of sail (Python 3.11, the package `freesail`, a browser client under `client/`). The lead of the project wrote this brief and gates your work; the owner of the project decides what is the owner's. Read first, each whole: carried faults 267 and 260 in `docs/dev/CarriedForward-M7.md` (section 4); in `docs/design/Design-OneWorld.md`, sections 1.3, 1.7, 2.1 and 2.2, finding 5 and finding 6 of section 5.1, and "Step 6" under "As built"; `_crew_scenario` in `freesail/world/crews.py`; in `freesail/core/world.py`, where a World makes its sea and its motion (`keeps_sea`), `_tick_sea`, `_tick_motion` and the tick over the hulls; `freesail/world/hulls.py`; `freesail/world/sea.py` and `freesail/physics/motion.py` (read, not changed); `docs/gates/README.md`, "What gates a merge, a night and a gate"; and the head of `docs/dev/CarriedForward-M7.md`, the owner's intention.

## What this is

**The sea unsteadies only the player's first ship.** Every other crewed ship is made with no sea (`sea=False` in `_crew_scenario`), so she has no sea of her own and no motion: no roll, no heave, no sea's resistance, and her guns are scattered by nothing where the player's are scattered by the sea. The design that made one world of many hulls wrote it down as a thing to mend (finding 5: "The hull's own sea and motion at her place (2.2) mend it at step 6") and as built left it "the owner's knob". Found again on 23 December, in the owner's first play of the gate: at the end of that fight the hit rule's firer had sea 0 and roll 0 for the consort, the captor and the schooner, and a sea for the player's ship alone.

**The owner's word, 23 December, word for word.** Asked by the lead "Should every other crewed ship feel the sea as yours does (roll, heave, unsteadied guns)?": **"Give all ships the sea"**. And a minute after: **"And, with that, it is alright if it changes how the other ships fight, as it brings the playing field more level as it should be, and pinned days would be better for it."**

So: **one rule for every ship.** A crewed ship has her own sea, raised by her own wind at her own place, and her own motion on it, and everything that reads a sea or a motion acts for her exactly as it acts for the player's first ship. No ship is spared the sea and none is given a kinder one. The measure the owner holds every piece to: true to the sea, and good enough to play by. And the tenet: the game should become less brittle over time, not more.

**Added by the lead on 23 December, 06:31 UTC, on the owner's further word.** The first report showed that nine shipped scenarios keep no sea at all, for the player's ship either (a sea is made only where the weather's systems drive the wind with no script, or the file says so). Asked whether those should be given one, the owner said, word for word: **"Yes, let's make the sea a standard element for scenarios, and for every hull."** So the scope gains one piece, as its own commit after the sea for every hull: **every scenario keeps a sea.** Say in the report what raises it where the wind is scripted; whether a file may still say it keeps none, and for what (a test's quiet water, never a shipped game); and for each of the nine shipped scenarios, the player's own ship's day old beside new, sailed to its end. The lead's one list of 05:57 and its answers of 06:20 and 06:31 stand with this (her wind when followed first and alone; her sea at her making; the boats' swamping behind a switch, off; the far sum; older checkpoints).

## What stands today (read by the lead and by the ships session on the gate's code; confirm each before you build on it)

- `World.__init__` makes `self.sea` and `self.motion` only where the scenario keeps a sea; `_crew_scenario` says `sea=False` for every crewed ship but the first, so on her hull both are None.
- `_tick_sea`, once a minute, raises the sea by the wind's ten-minute mean and writes a line when its words change; `_tick_motion`, every tick, moves the motion toward what the sea gives on her heading and writes a line when its words have changed and held. The ship's physics, strain and crew read the motion through `ship.extra["motion"]`.
- Read by, at least: `freesail/physics/integrate.py` (resistance in a head sea), `freesail/physics/strain.py`, `freesail/crew/hands.py` (the hands' pace), `freesail/combat/` (the firer's roll and the hit rule's steadiness; `ports.py`), `freesail/world/water.py`, `freesail/world/boats.py`, `freesail/evolutions/runner.py`, `freesail/standing/rules.py`, `freesail/world/weather.py`, `freesail/api/readings.py`, `freesail/api/queries.py`, `freesail/api/viewer_sea.py`, `freesail/api/viewer_ships.py`, `freesail/core/checkpoint_names.py`. **Find every reader yourself and list them in your first report:** each is a place where another ship's conduct will now change, or a place that assumed there was one sea.
- The first hull's sea stops when she is lost: in the owner's save she foundered at 07:19 and her sea stood there with the clock at 09:54.
- What the arithmetic of the hit rule says it is worth (the ships session's figures, not a fight sailed both ways): the share of her hits a ship with the sea keeps is 0.83 at point blank in a sea of 0.7 m, 0.71 at 1.5 m and 0.51 at 2.5 m; in a head sea her resistance is up by a fiftieth, a tenth and a fifth; hands aloft take up to twice as long at 2.5 m beam-on.

## Your scope, and it does not grow

**1. Every crewed hull has her own sea and her own motion.** Made when she is crewed, advanced each tick as the first hull's are, by the same functions and no second copy of the rule; read by everything that reads the first hull's. The followed ship is not special, and a ship does not lose her sea when another ship is lost.

**2. The sea she wakes to is the sea that is there.** A sea takes hours to rise. A ship crewed a mile from the player's in a sea of two metres must not begin on a flat calm that grows under her for the first hours of a fight. Propose in your first report how her sea is given at the moment she is crewed (the sea her own wind's history would have raised there; the sea of a hull beside her; another way) and why it is true and the same on a replay; and what her motion is at that moment. The same for a ship that sleeps and wakes again.

**3. Nothing under `freesail/physics/` changes, and no ship file.** The equations are read, not changed: this package gives the other ships the equations the player's ship already sails by. If the mend cannot be made without changing one, stop and report.

**4. The words and the readings aboard her.** A station aboard another ship is now told of her sea and her motion as the player is of the first ship's: the sea's words, the motion's words, her roll and heave, and the log's lines when they change. **Declare each in your report with its words.** Nothing a station must not know comes by it (her own sea is hers to know; another ship's roll is not, beyond what the eye would see). A line written into every crewed ship's log each time the sea's words change may wake seats: say what it wakes, and by which rule of waking, and propose if it is too much.

**5. The game's own captains.** Say what the rules captain and the far brain do today about the sea when they fight (the lead believes nothing: they have never had one) and what now changes in their conduct by the sea alone. Propose, do not build, anything they should learn (firing on the roll, declining long shots in a seaway).

**6. A ship fought near and the same ship fought far do not disagree in kind.** Say what the far model's coarse sum does about the sea today. If the near ship is now unsteadied and the far one is not, propose the least that makes them agree in kind, and build it only on the lead's word after your first report.

**7. Saves, checkpoints and replay.** Each crewed hull's sea and motion are in the checkpoint and come back as they were; a game played on your hash, saved, loaded, saved again and loaded again is the same game; a save of the trunk's loads on your hash and says what the loader's own words say of another build's save (its replay is not promised, and your hash is another build by the rule the loader already has: confirm that it says so and that nothing must be added for it).

**8. The pace.** Measure what a crewed hull's sea and motion cost each tick, with one, three and (under the scenario's flag that keeps every stationed ship at full detail) more crewed ships, at the speeds the owner plays at, old beside new. If it costs more than a few parts in a hundred, say so before you go on.

**Not yours:** the sky and the visibility at another ship's own place (finding 6: say in your first report what it would take, and build none of it); the view's page and `freesail/api/viewer_sea.py` beyond what must change for the game to run (the view's builder is giving the followed ship a borrowed sea for the picture, carried fault 260; **say in your report what the picture should read once your hash is in,** so that the borrowed sea gives way to her own); the hit rule's figures, the hands' rates, the strain's limits or any rate at which a ship is hurt or slowed (they stand as they are: only who is subject to them changes); the glass, the stations' list, the officer in a prize (carried faults 255, 257, 258: the owner has not spoken); any door; any ship file. If something outside this scope blocks you, or the scope proves larger than it reads, stop and report it.

## The count, before and after (this is how the owner sees it)

On the trunk and on your hash, at fixed seeds, with no model seated:
- **A fight in three seas.** The same two ships (say a brig against a brig, and a frigate against a privateer; propose your own if these are poor), sixty actions of thirty minutes each at two cables, in seas of about 0.7 m, 1.5 m and 2.5 m: for each side, rounds fired, hits, the hull's hurt and the men hurt. Old beside new. On the trunk one side is unsteadied and the other is not; on your hash both are: show it.
- **A consort in a head sea:** a crewed ship beating to windward for four hours beside the player's in each of the three seas: the distance each makes good, old beside new.
- **Hands aloft:** the time a crewed ship takes to reef topsails in each sea, old beside new.
In the report as tables.

**Added by the lead on 23 December, 04:03 UTC, at the ships session's suggestion: the shipped scenarios sailed, old beside new.** Every shipped scenario that puts a second crewed ship on the sea (a prize, a convoy, a squadron, a consort, a chase) is sailed to its end on the trunk and on your hash, and your report says in plain words how each ends on each: who arrives, who is left behind, who takes the ground. A count and a pinned day can both pass while a shipped scenario ends on the mud; only sailing it shows that. A ship that must now beat or keep station with the sea against her is where to look first. `prize-home` already ends with the prize aground on the trunk (carried fault 221): that is the old side's state and no fault of yours, but say whether yours ends the same.

**And the owner's rule of the same hour: your first report is where you stop.** Minutes after this package was launched the owner ruled that no new package goes forward until the gate's verdict. You write the first report and build nothing until the lead tells you the owner has said to go on.

## The gate

By the owner's rules of 18 December (`docs/gates/README.md`). **Yours:** lint and format clean; the tests you add or change; the slow tests of the code you change, named with what you left out; your push check green; no whole tier. **This is the shared core** (the time advance, the shared world's state, saves and replay, how every other ship sails and fights), so the lead stages it and it has the cloud's whole run there, on both systems, and two readers.

- **Every pinned fight and pinned day that moves, old beside new, with the one cause that moved it.** The owner expects them to move and has said so; that is leave for a pin to move by the sea coming aboard another ship, and for nothing else. A pin is re-measured only where it moved and is passed by someone other than you. **A pinned day with no second crewed ship in it must not move at all:** show a handful that do not, line for line.
- **Tell the lead the count of moved pins before you write them in,** if it is more than a handful.
- **Each new rule fails with its mend taken out:** a table in your report, by a changed copy for each (a crewed ship with no sea; a sea begun flat; a motion not advanced; a second ship's sea stopped when the first is lost; a sea not saved).
- **The player's own ship, alone on the sea, is as she was:** her log and her dynamics line for line over a pinned day, on the trunk and on your hash.
- **Declare first, in your report, every difference in what a player, a director or a model's seat is served** against the trunk: every new or changed line with its words.
- A section "what was measured on which tree".

## How the tests are written

- A test does not check a rule with the function that chose the answer: it reads the log, the sample, the door's answer or the ship's own state by itself.
- No test asserts on the wall clock, sleeps to wait for something, or loops without a bound; a wait is for the effect itself.
- No test and no probe seats or questions a real model, starts a command-line agent program of any maker, or reaches the network.
- The slow mark is given in `tests/conftest.py`'s lists, never by a decorator in a test file.
- A truth states a state, a count or a band, never a digest. Ask the lead for truth numbers before you allot any.

## How you work

- **Python 3.11 for every run you report** (say which interpreter you used). Lint: `python3 -m ruff check .` and `python3 -m ruff format --check .`. Run tests from the repository's own folder.
- **A first report before building,** short: every reader of a sea or a motion, and what changes at each; how a ship's sea is given at the moment she is crewed, and why it replays; the words a station aboard her is newly served; what the game's captains and the far model do about the sea today; what finding 6 would take; the cost you expect each tick; which pinned days have a second crewed ship in them; anything in this brief the code contradicts. The lead answers with one list.
- **The cloud's queue is busy this week.** A push starts a check of several jobs that stands in that queue. Push when you have a state worth keeping, and not oftener than you need; say in each report which hash is the one you name.
- **Merge the trunk in before you report a hash** (never a rebase). `docs/dev/TuningNotes.md` conflicts are resolved by keeping both sides' sections whole.
- Any subagent you use to read or review your work runs on the tier the lead's launch message names.
- Do not edit `docs/dev/M7-WorkPackages.md`, `docs/dev/ShipsNudge.md`, `docs/dev/CarriedForward-M7.md`, `docs/DesignProposal.md`, `docs/gates/`, or anything under `docs/agents/consent/` or `docs/agents/ConsentBrief.md`. `docs/design/Design-OneWorld.md` is yours to bring up to what you build, in a dated section of its own; the primer's chapters that speak of the sea and of an action are yours where a sentence becomes untrue. Your own account goes in `docs/design/Report-Package150.md`.
- Text the game serves inside the world is in the world's own words; a door's own answer is plain and says what is so.
- In anything you write into the repository, use no gendered pronoun for the owner or for a reader. A ship is "she".

## How you report

Report to the lead by `create_trigger` (persistent_session_id `session_01DTAvj6mwzAZMm2fER1Bi3U`, initiation `human_request`, a short name, **your whole message as the trigger's own prompt**, beginning "From package 150:", and no `run_once_at`) and then `fire_trigger` on the id it returns, **with no `text`**. If `create_trigger` is refused, say so in your branch's report and go on; do not look for another road.

Each report is one message. **The lead gates the hash you have reported, never one you have merely pushed.** Your own estimates of time are not deadlines. Correct in your next message anything you told the lead that proved untrue. The lead manages this session and may rule a named change in by message.

**Added by the lead on 23 December, 06:53 UTC: the boats' form, the owner's choice.** The owner, word for word, about 06:50 UTC: "Agreed, B is reasonable, but we should account for losses in heavy seas: a crew should still be given the opportunity to move into the boat, or be moved into it with the stationed people preferred and by seniority to capacity when the ship goes down, and, if possible, we should consider whether multiple boats can be created from a ship to represent each actual boat it has."

So the boats' commit of this package is **form B, built, with the switch on once it is gated**: no boat is manned or sent in a sea above her weather, and the refusal says why in the game's own words; a boat already away when the sea gets up is warned in the ship's log and her own, urgently, and has a stated number of minutes to come alongside before she is lost; one that stays out past the warning is lost as the rule has it. Three things beside it:

- **Leave the way out open.** B's refusal must be written so that a later order to leave a ship that is going down can man a boat in any sea: one named place where the refusal is decided, with its reason, and a test that the place is the only one. Do not build the leaving of a ship.
- **Not in this package:** leaving a ship that goes down (the stationed people first, then by seniority, to each boat's number), and a boat on the sea for each boat a ship really carries. Both are a boats' package of their own, to be put before the owner. Report what you meet in the code that bears on them (how many of a ship's boats may be hulls at once; which boats have no file; what happens to a ship's people today when she founders), as findings and not as work.
- **The number of minutes and the words of the warning** are yours to propose in your report with what you tried; the lead rules them in or carries them to the owner.

## The rules that hold whatever else (not for bargaining)

- No model identifier (no model's or maker's name or version) in any file you write or change. The one exception is your own commit attribution lines. Do not set a commit's author by hand.
- What a test protects is not given up: no test is skipped, disabled or marked as expected to fail, and no catch is dropped, without the owner's word through the lead. How a test protects it may change, old beside new, read by someone other than you.
- Nothing under `freesail/physics/` changes. No ship file changes.
- API keys, tokens and sign-ins never in the repository, a save or a log. A held station in a test is the scripted fake's.
- Push only to your own branch, `claude/pkg-150`. Never push to the trunk or another session's branch, never force-push, never rebase a pushed branch. Do not open a pull request. You start, re-run or cancel no workflow on any branch but your own, and you never start the downloads workflow by hand.
- If your session refuses an edit or a command, you do not work round it and you ask no other session to do it for you: you report it.
- If something outside this scope blocks you, or the scope proves larger than it reads, stop and report it: do not rule on it yourself.
