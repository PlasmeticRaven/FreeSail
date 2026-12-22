# Package 149: who is hurt by a shot, and double shot made real

**State: written by the lead on 21 December 2026 (22:55 UTC) and launched the same evening on the owner's leave of that evening ("starting up to 3 backlog packages if they fit within the work already going or agreed upon and do not infringe the gate clearly, on your judgement"). It mends carried faults 155 and 156 of `docs/dev/CarriedForward-M7.md`, on which the owner has spoken. It merges after the gate of milestone 8a, not before.**

You are the builder of one package of FreeSail, a text-first simulation of the age of sail (Python 3.11, the package `freesail`, a browser client under `client/`). The lead of the project wrote this brief and gates your work; the owner of the project decides what is the owner's. Read first: carried faults 155 and 156 in `docs/dev/CarriedForward-M7.md` (section 4), whole; `freesail/combat/hits.py`, whole; `freesail/orders/gunnery.py` where a charge is chosen and named; `freesail/ship/parts.py` where a gun is loaded; `docs/primer/22-an-action.md` and `docs/primer/25-water-wounds-and-the-fight-on-deck.md`. Your branch is `claude/pkg-149`, cut from the trunk `claude/dreamy-darwin-d77nty` as you find it.

## What this is

Two things the owner met in play and asked for.

**1. Who is hurt.** The owner, 19 December: "Some of the balancing for people taking hits, as well as the effects of each different ammo type, as I notice the captain dying fairly frequently, which is fine if realistic, but not if it's probably being overrepresented." The lead read the cause (fault 155): of the men hurt by a hit on the after deck a fifth are given to "the quarterdeck's people", and the man is then the first fit one of a list that is the ship's officers by seniority, so the captain takes the first such hit in every action, the first lieutenant the second, and so down; the helmsmen and quartermasters the rule's own comment names are not in the list, and the surgeon, purser, gunner and carpenter, who fight below, are. The owner's word on the mend, the same night, whole: **"As for the casualties, certainly, they shouldn't be taken in a fixed list, but spread, and, ideally, relevant at least somewhat to the aim and the position of the person, i.e., shots to the rigging and across the deck would kill people and crew on the deck, shots to the hull and between wind and water would kill people and crew below deck."**

**2. Double shot.** The owner, the same night: **"Double shot is claimed in the shot types, but loading it appears to not be actually implemented."** Confirmed (fault 156): `load with double shot` is taken, and `double shot the guns`, which the vocabulary lists as a way of saying it, is answered "Load with round shot". A double-shotted gun takes two shot from the locker and its hit on a ship fought at full detail is resolved exactly as one round shot's; the words for what was fired call it round shot. Only a far vessel's coarse sum counts its weight twice. It costs shot and gives nothing where the player fights.

The measure the owner holds every such piece to: true to the sea, and good enough to play by. This is not a rebalancing of the fight. It is one rule of who is hurt made true, and one charge made to do what the period knew it to do.

## What stands today (read by the lead on the trunk; confirm each before you build on it)

- `_casualties` in `freesail/combat/hits.py`: the number hurt is drawn about a mean (`MEN_HURT_HULL` 1.5, `MEN_HURT_DECK` 1.0, `MEN_HURT_RIGGING` 0.15 a hit, scaled by the shot, times `GRAPE_FACTOR` 3.0 for grape); the men are taken from the gun crews nearest the strike along the hull first, then the powder, the trimmers, the helm and the marines **in the order of those lists**, the first fit man each time; on the after quarter of the deck `QUARTERDECK_SHARE` (0.2) of them go to `crew.by_station[Station.QUARTERDECK]`, again the first fit one; `KILLED_SHARE` (0.3) of the hurt are killed, whatever struck them and wherever.
- The quarterdeck's share is drawn on the world's "health" stream and not on the gunnery's, so that a shot's own sequence runs as packages 70 and 71 left it. **Keep that property:** nothing you add draws on the gunnery's stream.
- The comment's own yardstick: a frigate's quarterdeck in close action "lost its captain or a lieutenant in a good third of the recorded actions". Find where that figure comes from, or say that you cannot.
- `resolve_shot` reads the charge only for chain and for grape. `Charge.DOUBLE` exists, is loaded from the locker two shot a gun, and is named "double shot" in one table of `freesail/orders/gunnery.py`.

## Your scope, and it does not grow

**1. Who is hurt, by where the shot struck and by lot.**
- **By lot.** Among the people who are where the shot struck, the man hurt is drawn by lot (on the health's stream), never the first of a list. Near the strike along the hull is still likelier than far: propose the weight and say why.
- **By where it struck.** A shot in the rigging or across the deck hurts those who are on deck and aloft: the upper deck's gun crews, the sail trimmers, the marines, the men at the wheel and the con, the officers whose post in action is the deck, the topmen where the hit is aloft. A shot in the hull or between wind and water hurts those who are below: a covered gun deck's crews, the powder's men, and low in her the people of the cockpit, the magazine's passages and the carpenter's walk. A ship with no covered gun deck (the cutter, the schooner, the brig) has her guns' crews on deck: say for each of the ship files how "below" is read, from the ship's own facts and not by her name.
- **Where each person stands in action** comes from what the game already holds (the quarter bill in `ship.extra["quarters"]`, the stations of `freesail/crew/model.py`, the persons and their places) and from the period's quarter bills. Propose the table (who is on deck, who below, who aloft, at quarters and not at quarters) **with its sources** in your first report, before building. The officers who fight below (the surgeon and his mates, the purser, the gunner in the magazine, the carpenter) are not on the quarterdeck in action; the helmsmen and quartermasters are.
- **The shares are kept unless the sources move them.** `QUARTERDECK_SHARE`, `KILLED_SHARE` and the three means stand as they are in this step. If your reading of the sources says one of them is wrong, say so with the source and the figure you would put, and do not change it: the rate at which men fall is the owner's to move.
- **What is hurt beside men is not yours:** the guns dismounted, the spars, the hull's damage stay as they are.

**2. What each kind of shot does to men, measured and told; changed only where this brief says.** A table in your report of what round shot, double shot, grape, and chain or bar do today, to men and to the ship, at pistol shot, at two cables and at long range, by the code's own figures and by a scripted action of a few hundred rounds for each. Beside it, what the sources say each did. Where they differ, propose; build nothing of it but double shot (below) and the pick (above).

**3. Double shot made real.**
- **Read first, then propose, then build.** What a second ball did in the period's own accounts and tables: its reach and how fast it fell off, its scatter, what it did to a hull and to men at close quarters, whether it slowed the loading, when it was ordered and when forbidden (an old or honeycombed gun, long range), and the limit some services set (not beyond so many yards). Sources of the period or built on them (Douglas's naval gunnery, Beauchant's naval gunner, Congreve on the mounting of naval ordnance, the Admiralty's instructions for exercise, and the modern works that print their tables), each cited by page. **Your first report proposes the figures and the lead rules on them before you build.**
- **Built in the fight's own code** (`freesail/combat/`): a double-shotted gun's two balls resolved as two, with the reach, the scatter and the striking force your proposal gives, at full detail and in the far model's coarse sum alike, so that a ship fought near and the same ship fought far do not disagree in kind. **Nothing under `freesail/physics/` changes;** if the mend cannot be made without it, stop and report.
- **The words:** `double shot the guns` loads double shot; what was fired is called double shot wherever the round is named (the log, the reading of the guns, a model's tool results); the refusal where the locker cannot give two a gun says so. Served words are in the world's own voice.
- **The game's own captains:** say what the rules captain does with double shot today (the lead believes nothing) and propose, do not build, when he should order it.

**Not yours:** boarding and its casualties; the surgeon's work and the health keeper's states after the hit; morale and striking; splinters as a model of their own; any ship file; the sails' keys; package 139's waking; any change of a rate at which men fall or a ship is hurt beyond double shot. If something outside this scope blocks you, or the scope proves larger than it reads, stop and report it.

## The count, before and after (this is how the owner sees it)

On the trunk and on your hash, over the same scripted actions at fixed seeds (say sixty actions of a frigate against a frigate at two cables for thirty minutes, and sixty of a cutter against a privateer at one cable; propose your own if these are poor), with no model seated:
- how often the captain is hurt and how often killed; the same for each lieutenant, the master, the men at the wheel, and for the officers who fight below;
- the men hurt in all, the killed, and where they stood, by the kind of hit;
- for double shot against round at pistol shot, at one cable and at three: hits, men hurt, the hull's hurt, the rounds fired in the time.
In the report as tables, old beside new. The total of men hurt and killed should not move by the pick alone: show that it does not, or say why it does.

## The gate

By the owner's rules of 18 December (`docs/gates/README.md`, "What gates a merge, a night and a gate"). **Yours:** lint and format clean; the tests you add or change; the slow tests of the code you change, named with what you left out; your push check green; no whole tier. **This is the shared core** (who lives and dies in every fight; what a save of a fight holds), so the lead stages it and it has the cloud's whole run there, both systems, and two readers, your own independent reader counting as one where its findings are in the report and taken.

- **Every pinned fight and pinned day that moves, old beside new, with what moved it.** A pin is re-measured only where it moved and is passed by someone other than you. Expect many to move in who is hurt and few in the count: say which is which.
- **The gunnery's stream is untouched** where no gun is double-shotted: show it by a fight's rounds, hit for hit, on the trunk and on your hash.
- **Each new rule fails with its mend taken out:** a table in your report, by a changed copy for each (the lot; on deck and below; the second ball; the one wording).
- **Saves and replay:** a game saved on the trunk in the middle of a fight loads on your hash and says what its load's own words say; a fight played on your hash, saved, loaded, saved again and loaded again is the same fight.
- **Declare first, in your report, every difference in what a player, a director or a model's seat is served** against the trunk: every new or changed line with its words.
- A section "what was measured on which tree".

## How the tests are written

- A test does not check a rule with the function that chose the answer: it reads the log, the sample, the door's answer or the clock's rate by itself.
- No test asserts on the wall clock, sleeps to wait for something, or loops without a bound; a wait is for the effect itself.
- No test and no probe seats or questions a real model, or reaches the network.
- The slow mark is given in `tests/conftest.py`'s lists, never by a decorator in a test file.

## How you work

- **Python 3.11 for every run you report** (say which interpreter you used). Lint: `python3 -m ruff check .` and `python3 -m ruff format --check .`. Run tests from the repository's own folder.
- A first report **before building**, short: the table of where each person stands in action, with its sources; the weight of the lot along the hull; how "below" is read for each ship file; the figures you propose for double shot, each with its source by page; the yardstick's source or that you found none; anything in this brief the code contradicts. The lead answers with one list.
- **The cloud's queue is the gate's this week.** A push starts a check of six jobs that stands in that queue. Push when you have a state worth keeping, and not oftener than you need; say in each report which hash is the one you name.
- **Merge the trunk in before you report a hash** (never a rebase). `docs/dev/TuningNotes.md` conflicts are resolved by keeping both sides' sections whole.
- Any subagent you use to read or review your work runs on the tier the lead's launch message names.
- Do not edit `docs/dev/M7-WorkPackages.md`, `docs/dev/ShipsNudge.md`, `docs/dev/CarriedForward-M7.md`, `docs/DesignProposal.md`, `docs/gates/`, or anything under `docs/agents/consent/` or `docs/agents/ConsentBrief.md`. The primer's chapters on an action and on wounds (22 and 25) are yours to bring up to what you build.
- Text the game serves inside the world is in the world's own words; a door's own answer is plain and says what is so.
- In anything you write into the repository, use no gendered pronoun for the owner or for a reader. A ship is "she".

## How you report

Report to the lead by `create_trigger` (persistent_session_id `session_01DTAvj6mwzAZMm2fER1Bi3U`, initiation `human_request`, a short name, **your whole message as the trigger's own prompt**, beginning "From package 149:", and no `run_once_at`) and then `fire_trigger` on the id it returns, **with no `text`**. If `create_trigger` is refused, say so in your branch's report and go on; do not look for another road.

Each report is one message. **The lead gates the hash you have reported, never one you have merely pushed.** Your own estimates of time are not deadlines. Correct in your next message anything you told the lead that proved untrue. The lead manages this session and may rule a named change in by message.

## The rules that hold whatever else (not for bargaining)

- No model identifier (no model's or maker's name or version) in any file you write or change. The one exception is your own commit attribution lines. Do not set a commit's author by hand.
- What a test protects is not given up: no test is skipped, disabled or marked as expected to fail, and no catch is dropped, without the owner's word through the lead. How a test protects it may change, old beside new, read by someone other than you.
- Nothing under `freesail/physics/` changes. No ship file changes.
- API keys, tokens and sign-ins never in the repository, a save or a log. A held station in a test is the scripted fake's.
- Push only to your own branch. Never push to the trunk or another session's branch, never force-push, never rebase a pushed branch. Do not open a pull request. You start, re-run or cancel no workflow on any branch but your own.
- If your session refuses an edit or a command, you do not work round it and you ask no other session to do it for you: you report it.
- If something outside this scope blocks you, or the scope proves larger than it reads, stop and report it: do not rule on it yourself.
