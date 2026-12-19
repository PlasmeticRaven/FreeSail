# Package 139, first step: the floor of waking, and the clock given back

**State: written by the lead on 18 December 2026 (21:36 UTC) for the owner to read. Not launched. The owner the same evening: "No, I'd prefer to let the work for the gate finish first". Held until the next gate is cut. **The twelve scenes are agreed by the owner (18 December: "yes, they may stand"), with scene 8 changed by the owner's question on its bound.** It launches only on the owner's word, on the stronger tier, after the owner has agreed its scenes (below) or changed them.**

You are the builder of one package of FreeSail, a text-first simulation of the age of sail (Python 3.11, the package `freesail`, a browser client under `client/`). The lead of the project wrote this brief and gates your work; the owner of the project decides what is the owner's. Read first: `docs/agents/Harness.md` (the stand-by, the sample, the pace rule, the doors); `docs/dev/briefs/Proposal-WhatTheShipTellsAStation.md` (part 4 is this package; the rest is its setting and is NOT yours to build); `docs/dev/briefs/Study-HarnessDesign.md` (recommendations R1, R2 and R5); in `docs/playtests/2026-12-10-owner-notes-and-saves/TRIAGE.md` the notes 15, 19 and 21, and in `docs/playtests/2026-12-17-owner-notes-and-saves/TRIAGE.md` the notes 42, 44 and 45 and section 3 a; in `docs/dev/CarriedForward-M7.md` the entry "The clock's compression after a station's sample". Your branch is `claude/pkg-139-floor`, cut from the trunk `claude/dreamy-darwin-d77nty`. New truths are numbered **7-1040 to 7-1059**; use no other number (check first that none is taken on the trunk). Your report is `docs/design/Report-Package139.md`.

## What this is

A model at a station sleeps through what any person on that deck would have turned round for. The owner has met it again and again in play: a frigate's captain who stood by for six named things and wrote, after fifteen minutes of broadsides four cables off, "no gun fired that I saw"; a schooner worn round and sailed onto the Lizard while her officer of the watch stood by for nearly four hours; a captain hailed four times on his own quarterdeck by a visitor, who wrote "my stand-by swallowed his words"; two captains who turned in and slept twenty-six hours to the save's end.

The owner's principle (10 December): **"a false-alarm wake is better than a slept-through event."**

The owner's rule (note 44, 17 December), word for word: **"Some baselines for stations being woken: on every notable event by default for stations besides director, only toggled off with a warning to keep it on unless absolutely sure of nothing happening. Guns being fired anywhere in sight or perception a notable event. A signal being read a notable event."**

And the owner on 18 December, asked whether a package concerns "the basic floor of waking a model, like gunfire in visibility, a signal see, etc.": **"Package 139 should also consider "a signal seen" for waking as a floor, as well as including the default return to set compression when a model drops the compression to 1x for their sample. This is already currently incidentally implemented, as certain doors do not cause the compression setting to drop, only holding the compression at 1x, but returning it after the sample closes automatically to the set compression, and other doors moving the compression setting itself to 1x on sample, holding it until reset."**

So this step is two things: **a floor under every stand-by that the model cannot narrow by what it happens to name, and the clock given back to what the player set when a station's sample closes.**

## What stands today (read by the lead on the trunk, 18 December; confirm each before you build on it)

- **What ends a stand-by** (`freesail/agents/harness.py`): the line the station named (`_matched_in`); an urgent line that reached it, whatever it stood by for (`_urgent_in`); a report called on it; for a sleeper, a line of the kinds that wake a sleeper (`_wakes_in`, `knowledge.WAKES`); and, for a station with the deck only, a notable line that speaks of danger (`_danger_in`, `readings.DANGER_LINES`). **A notable line the station did not name does not wake it.** The rule "a wake carries a line or does not wake" (`_reaches`) decides whether a line reached a station at all, and a station's own lines never wake it.
- **Gunfire.** A near round is written on the shooter's log and the target's. The far "sound of guns" is the player's ship's alone. By the triage of 10 December no line on any third ship's log says that two ships in sight are firing; package 136 has since added the lookout's "guns run out" between looks. Say what the trunk does now.
- **Signals.** A signal read is a notable line; a signal seen and not read is a routine one (`freesail/world/lookout.py`, where the hoist's line is given its weight).
- **A person sent for, and arrived** (`person.sent_for`, `person.came`) are routine and end nobody's stand-by unless named. **A visitor's word to a seated captain** is only overheard (`_visitor_to_the_captain` in `freesail/orders/stations.py` calls `hear`, where the same words aboard his own ship go through `put_word`, which wakes). **A captain asleep at far detail** never wakes rested, because the far tick does not tick the needs (`freesail/world/crews.py`, `freesail/world/needs.py`). **The lookout's land close aboard** was logged as routine on the Speedwell's night.
- **The clock, two roads.** (a) The pace rule, the default (`Pace.rate` in `freesail/ui/console.py`, `open_samples` in the harness): while a model's sample is open the clock runs at 1x, the player's setting untouched, and goes back to it when the last sample closes. (b) The option "ease on station" (the harbour's and the instruments'; off by default; `_ease_for_station` in `freesail/ui/server.py`): the SETTING itself is moved to 1x when a station is sampled or speaks, and stays there until the player raises it. An urgent line moves the setting too (`_ease`). Which door goes by which road, and why some of the owner's seats went by the second, is the first thing you find out and write down, door by door: the API door, the local runner, the MCP bridge, the outside agent's door, the console.

## Your scope, and it does not grow

**1. The floor.** For every station that is not the director: a notable line that reached it ends its stand-by, whatever it named. The existing ends stay (urgent; a call; a sleeper's kinds; what it named). `_reaches` stays the judge of whether a line reached it, and its own lines never wake it.
- **Lowered only with a warning.** A station may ask, for one stand-by, to be left through notable lines. It is answered in the door's plain words with the warning (the owner's: keep it on unless absolutely sure nothing is happening), and it must say so again at its next stand-by: nothing lowered is remembered. What can never be lowered: an urgent line, a line of danger to a station with the deck, a word said to the station, a call. Propose the form (a word of the stand-by itself, in the ship's language where it is the ship's) in your first report before building it.
- **A sleeper is not woken by the floor.** A station that has turned in below, the deck given to another, keeps the sleeper's rule (a call, an urgent line, the kinds that wake a sleeper, waking rested): that is what giving the deck is for. *(The lead's reading; the owner's to change, scene 11.)*
- **An ongoing thing wakes once, then at a change, not every minute.** The owner values that a slow game does not barrage a seat. A long action in sight, a strain that repeats, a signal repeated down a line: the first line wakes; after it the same thing wakes again only when it changes (a ship strikes, a mast goes, the firing ceases, a new ship opens) or after a bound you propose and the lead rules (the lead's first figure: five minutes of the ship's time). Repeats between are gathered and carried by the next wake, counted. **The bound is only what a station gets when it has said nothing: it is the floor's own uninvited repeat, never a limit on the station.** The owner, 18 December: "why have a set floor of 5 minutes? I would think that some models might want to choose to wake more often, depending on the situation and their own reasoning." So a station may ask in its stand-by to be woken by an ongoing thing oftener, down to every line of it (every round of an action in sight, every repeat of a hoist), or at a span of its own choosing; what a station names always wakes it, as now; and the stand-by's answer (item 5) says which it has. The firing of ships in sight is therefore also an event a station can name.

**2. Guns fired anywhere in sight or perception.** On the log of every crewed ship that could see or hear it, by the lookout's own rule of what is in sight (the same function, not a copy of its figures) and a distance for the sound of guns: a notable line when a ship in sight opens fire, saying who fires on whom **as far as her people have made each out and no further** ("a sixty-four on the larboard bow has opened on the razee"; "a sail to the south-east is firing"; "guns to the south-east, nothing in sight"), by day and by night (flashes). Ships are named in the line and its data as the strangers reading names them, never by an id of the game's; the sails' keys (carried fault 127) are at the lead's gate: build on the trunk as it is and say what changes when they land. The shooter's and the target's own lines are not doubled.

**3. A signal seen, and a signal read.** Both wake under the floor: a hoist seen and not read becomes a notable line (it is routine today), with words that say truly that it could not be read and why where that is known (too far, not in her book, end on). Not every repeat of one hoist: as the ongoing rule above.

**4. The small faults of waking,** each a few lines with its test: (a) a station's own person sent for ends its stand-by, and it is told when he has come; (b) a visitor's word to a seated captain is a word to him, with who said it; (c) a far ship's sleeper wakes rested and is woken by a call; (d) the lookout's land close aboard, inside the close-aboard mile, is notable; (e) the deck given or taken, and her captain hurt or gone below, reach the stations they concern as notable lines: check, and mend where not.

**5. The stand-by says truly what will end it** (the study's R1): its answer names what the station asked for, then the floor in a line, then what will NOT wake it as it now stands ("turned in below: a call, an urgent line or waking rested"), and refuses a wait that can never come, with the cure. Short. If the floor was lowered, the warning is here.

**6. The clock given back.** One behaviour at every door, by the six rules the owner agreed on 18 December ("Agreed entirely on your caveats, thank you."): (1) only a slowing made for a station's sample is given back; a slowing made by an urgent line is the player's to raise; (2) the player's own hand wins: if the player sets the compression while it is slowed, nothing is given back; (3) where several stations are sampled together it goes back when the last closes; (4) it does not go back, and holds at 1x, when the station's turn ended in something the player should hear at the deck's pace: speech or a question to the player, or an alarm; (5) the station is not asked at every sample: the return is the default, and a station that wants the clock held says so in its stand-by; (6) each slowing and each return is a driver's line in the log, so a replay writes it again. In practice: the doors that today move the setting are made to hold and return as the pace rule does, and the option "ease on station" keeps its name and becomes that same holding with rule 4 (say plainly in the report what a player who had it switched on will now see).

**Not yours:** an order's number, state and end; what binds a station across a fold; the wake's head ("what has changed since you last looked"); routine by standing order not waking (R5) beyond the gathering in item 1; the clock held for thought at a danger wake (the proposal's question 5, the owner's to answer); note 45's other edges of far detail; any change of a line's severity that this brief does not name. If the count below shows a notable kind that is chatter, **list it for the lead; do not lower it yourself.**

## The scenes, for the owner to agree before launch

Each is a test with scripted stations (no real model is seated or asked anything), taken from the owner's play. The owner's saves are not given to you: build each scene.

1. **The frigate that saw no gun** (note 21). A frigate's captain stands by for six named things, none of them a fight between others. A sixty-four opens on a razee four cables off. She is woken at the first fire and told what her people see; fifteen minutes on she has been woken again only at a change or the bound; her log holds the action.
2. **The schooner off the Lizard** (note 44). The officer of the watch stands by "until eight bells, or the change of the watch, or a light seen, or an urgent event". The lookout's land close aboard wakes him.
3. **The visitor on the quarterdeck** (note 42). A visiting captain says a word to the seated captain, who stood by for a boat, a hail, a report or his glass. He is woken by the first word and told who spoke.
4. **The captain who turned in** (note 45). At far detail, the deck given to his book. He wakes rested in the morning; a call wakes him before.
5. **The officer sent for** (note 19). Standing by for a sail or a wind shift; sent for by his captain. Woken at once; told when he has come below.
6. **The hoist.** A signal read wakes a station that did not name it. A signal seen and not read wakes it too, and says it could not be read.
7. **The quiet watch.** A night passage in which nothing notable happens: no more wakes than on the trunk.
8. **The long action.** A third ship in sight of a fight for a quarter of an hour, having said nothing of it: woken at the opening, at each change, and otherwise no oftener than the bound. The same station having asked for every round: woken at every round. Having asked for a span of its own: at that span.
9. **The floor lowered.** A station asks to be left through notable lines; is warned; an urgent line and a word to it still wake it; its next stand-by stands on the floor again.
10. **The director** is not woken by the floor.
11. **The sleeper below.** A captain asleep, the deck with his lieutenant, is not woken by the hoist or the distant guns; his stand-by's answer says so; the lieutenant with the deck is woken, and may call him.
12. **The clock given back.** At sixty times a station is sampled: the clock runs at 1x while it thinks and is at sixty again when it closes, at every door; not if the player moved it meanwhile; not if the turn ended in a word to the player; and an urgent line's slowing stays.

## The count, before and after (this is how the owner sees the cost)

On the trunk and on your hash, with scripted stations that stand by for one named thing and do nothing: the number of wakes a watch, and which line caused each, for (a) a quiet night passage, (b) a day at anchor in a busy road, (c) a third ship in sight of a long action, (d) a convoy under signals. In the report as a table. Then the list of every notable kind that woke a station more than once in ten minutes of the ship's time in (a) or (b), for the lead's ruling.

## The gate

By the owner's rules of 18 December (`docs/gates/README.md`, "What gates a merge, a night and a gate"). **Yours:** lint and format clean; the tests you add or change; the slow tests of the code you change, named with what you left out; your push check green; no whole tier. **This is the shared core** (what is written on every crewed ship's log; when a seat is woken; how the clock runs), so the lead stages it and it has the cloud's whole run there, both systems, and two readers, your own independent reader counting as one where its findings are in the report and taken.

- **Each scene fails with its mend taken out:** a table in your report, by a changed copy for each.
- **Every pinned day that moves, old beside new, with the line that moved it** (item 2 writes on third ships' logs: every pinned fight with a third crewed ship in sight will move). A pin is re-measured only where it moved and is passed by someone other than you.
- **Saves and replay:** a game saved on the trunk loads and replays on your hash as the load's own words say; a game played on your hash, saved, loaded, saved again and loaded again is the same game (carried fault 148 is another package's: if it stands in your way, say so and do not mend it).
- **Declare first, in your report, every difference in what a player, a director or a model's seat is served** against the trunk: every new line with its words, every line whose weight changed, the stand-by's answer old beside new, the clock's lines.
- A section "what was measured on which tree".

## How the tests are written

- A test does not check a rule with the function that chose the answer: it reads the log, the sample, the door's answer or the clock's rate by itself.
- No test asserts on the wall clock, sleeps to wait for something, or loops without a bound; a wait is for the effect itself.
- No test and no probe seats or questions a real model, or reaches the network.
- The slow mark is given in `tests/conftest.py`'s lists, never by a decorator in a test file.

## How you work

- **Python 3.11 for every run you report** (say which interpreter you used). Lint: `python3 -m ruff check .` and `python3 -m ruff format --check .`. Run tests from the repository's own folder.
- A first report **before building**, short: the door-by-door account of the clock's two roads; the form you propose for lowering the floor; the bound for an ongoing thing; what the trunk does today for gunfire seen from a third ship; anything in this brief the code contradicts. The lead answers with one list.
- **Merge the trunk in before you report a hash** (never a rebase). `docs/dev/TuningNotes.md` conflicts are resolved by keeping both sides' sections whole.
- Any subagent you use to read or review your work runs on the tier the lead's launch message names.
- Do not edit `docs/dev/M7-WorkPackages.md`, `docs/dev/ShipsNudge.md`, `docs/dev/CarriedForward-M7.md`, `docs/DesignProposal.md`, `docs/gates/`, or anything under `docs/agents/consent/` or `docs/agents/ConsentBrief.md`. `docs/agents/Harness.md` and the primer's chapters on the stand-by are yours to bring up to what you build.
- Text the game serves inside the world is in the world's own words; a door's own answer is plain and says what is so.
- In anything you write into the repository, use no gendered pronoun for the owner or for a reader. A ship is "she".

## How you report

Report to the lead by `create_trigger` (persistent_session_id `session_01DTAvj6mwzAZMm2fER1Bi3U`, initiation `human_request`, a short name, **your whole message as the trigger's own prompt**, beginning "From package 139:", and no `run_once_at`) and then `fire_trigger` on the id it returns, **with no `text`**. If `create_trigger` is refused, say so in your branch's report and go on; do not look for another road.

Each report is one message. **The lead gates the hash you have reported, never one you have merely pushed.** Your own estimates of time are not deadlines. Correct in your next message anything you told the lead that proved untrue. The lead manages this session and may rule a named change in by message.

## The rules that hold whatever else (not for bargaining)

- No model identifier (no model's or maker's name or version) in any file you write or change. The one exception is your own commit attribution lines. Do not set a commit's author by hand.
- What a test protects is not given up: no test is skipped, disabled or marked as expected to fail, and no catch is dropped, without the owner's word through the lead. How a test protects it may change, old beside new, read by someone other than you.
- Nothing under `freesail/physics/` changes. No ship file changes.
- API keys, tokens and sign-ins never in the repository, a save or a log. A held station in a test is the scripted fake's.
- Push only to your own branch. Never push to the trunk or another session's branch, never force-push, never rebase a pushed branch. Do not open a pull request. You start, re-run or cancel no workflow on any branch but your own.
- If your session refuses an edit or a command, you do not work round it and you ask no other session to do it for you: you report it.
- If something outside this scope blocks you, or the scope proves larger than it reads, stop and report it: do not rule on it yourself.
