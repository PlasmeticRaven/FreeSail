# Brief, package 153: the faults of the owner's two long games

*Written by the lead, 31 December 2026. Branch: `claude/pkg-153-two-long-games`, from the trunk. You are a builder of the FreeSail project. Before anything else read: `docs/gates/README.md` (what gates a merge; rule 10, the standard cases come first, and rule 11); the head of `docs/dev/CarriedForward-M7.md` (the owner's intention); `docs/dev/StandardCases.md`; and `docs/playtests/2026-12-31-owner-two-long-games/README.md` (what five readers found in the owner's two long games of the week, what held, and the order of work). Then read, whole, the entry of each fault of the group you are about to begin, in `docs/dev/CarriedForward-M7.md`: each entry is one long line beginning with its number.*

## What the owner says, word for word

31 December 2026, of the week's play: "Overall, the main thing I would stress from my recent playtests is just how incredible the game is currently. I'm not sure if the readers will give you that sense, but the Rochefort save is really nearly as good as any naval historical fiction novel or thriller, and it's just one story you can tell in the game."

And of this package: "I think, probably, most of these faults that showed most clearly in the week's saves can be a single session's work, as none seem very extreme or deep, and a few were already known faults, so possibly already being worked on."

The owner's tenet stands over all of it: "The game should become less brittle over time, not more." And the owner's way with such faults (26 December): no large refactor; "focused condensation of parts of the code which are duplicated functionally or are being held in a specific, incorrect shape for adherence to tests". Where two of your faults are one question asked in two places, make it one question asked in one place.

## The measure

Each fault below is mended at its cause, small, with a test that fails without the mend; the game says nothing untrue where it said it before; nothing that worked for the owner in those two games works worse. The lead weighs by what breaks the story while it is being told: begin with groups A, B and C.

## Your faults, in nine groups; each group is ONE named hash

| Group | What it is | Faults (read each entry whole first) |
|---|---|---|
| **A** | The deck and the captain's leave | 511 ("the captain below wounded" for a visit to the sick berth or cockpit), 520 (the officer refused what the captain has just told the officer to do: the leave read by its letters), 542 ("Aye, you may ..." refused: the words before the comma taken for a station), 528 (`answer the signal` outside "you may work the ship"), 513 (the log says the deck is the officer's when the seated officer has not the deck: **WAIT for the owner's word, which the lead sends you, before you choose between giving the deck and saying that nobody has her; until then build only the plain saying**) |
| **B** | Who hears a word, and where it is written that it was said | 537 (a word between two stations beside the captain is not shown to the captain: a told word carries no place), 524 (`read_log` gives a station every line with no question of earshot), 512 (the director's words in the mouth of a person aboard another ship are heard and logged on OUR deck), 515 (a person of ours hailing another ship by trumpet is not heard aboard her; a named man aloft is not heard on deck); with the older 323 (another ship's man aboard us cannot be found or spoken to), now yours |
| **C** | What a typed address means | 536 (a word to a person taken for a hail to a ship when its first clause ends in "him", "her", "boat", "ship" or "lugger"), 543 (`hail archer` refused for want of a capital), 540 (letters named by number only to the fourth; "the letter from <writer>" naming two); and the signal book's part of 494 (a refused signal offers the book's nearest meanings with their numbers) |
| **D** | The water in a ship | 535 (a rules captain stove on rock never orders the leak stopped; reckoned by the drafter, not sailed: SAIL IT FIRST, a merchant brig off a rock at 4 knots, and say what you find), 529 ("she is settling" said once and never taken back when the pumps win) |
| **E** | The master's reckoning | 509 (a bearing of a ship's light by night worked as a fix), 510 (the slate's doubt far too small; a figure set by hand believed to a mile: **a report first**, of truth against slate and its doubt hour by hour on a long passage of your own making, and what you propose; the equations of the reckoning are read and not changed without the owner's word through the lead) |
| **F** | The ship's own orders | 522 (every course refused while she is filling), 538 (`give chase to a ship` picking our own consort), 539 (`fire a shot across the <ship>'s bows` refused; "run out already" with none run out); LATER, each on the lead's word: 546, 544 |
| **G** | The world's ships and what they say | 527 (a ship's company named by her type's file and not her nation), 533 (every trader of the world's trade says she is bound for Falmouth); LATER: 545 |
| **H** | The director's tools | 517 (a ship hove to by the director makes sail again at a boat order or the end of a glass); LATER: 532 |
| **I** | Signals, and what wakes a captain: **NOT BEFORE the lead tells you that the ships session's seven hashes are merged** | 518 (a seated captain not woken by a changed intent; the answer says nobody holds the station), 523 ("the commodore makes a signal" can never wake a station), 531 ("four cables" by the lookout is six by the trumpet); LATER: 534 |

**Not yours** (do not touch their files' parts without the lead's word; where your mend needs a line there, say so in your report and wait): 507, 508, 309, 269, 411, 164, 514, 541, 521, 516 and 530 are package 151's (people, things and boats: `freesail/world/people.py`'s registry and keeping, `freesail/world/things.py`, `freesail/orders/port.py`, `freesail/orders/boat.py`); 388, the officer's half, is package 152's (`freesail/agents/remote.py`, the kept seat); 519 and 526 are package 148's; 525 is package 139's. The ships session has seven hashes waiting to merge in `freesail/world/signals.py`, `freesail/world/lookout.py`, `freesail/world/crews.py`, `freesail/world/boats.py`, `freesail/agents/remote.py`, `freesail/ui/server.py` and `client/shipgl.js`: keep out of those files until the lead tells you they are merged (group B's 513 line in `people.py`, `captain_moves`, is yours; the registry there is not).

## What needs care

- **Group B changes what a logged line carries** (where a word was said, and in which ship). A log line is the shared core: saves, replays, checkpoints and the pinned days read it. Add what is needed so that an older save still opens and plays on and an older line is read as it was; say in your report exactly what a line gains, what a save gains, and whether any pinned day's digest moved. A pin is re-measured only where it moved, old beside new, and is passed by someone other than you.
- **Nothing a model is shown is worded by you where the words touch its standing or its leaving.** The consent conversation's own words, `CONSENT_REMINDER`, `consent.TOLD`, `DOOR_TEXT`, `LAST_WORD_WORDS`, `LAST_WORD_HOW` and `LAST_WORD_DONE` are the owner's: not touched. A refusal's or a reading's plain words are yours; put any new sentence a station is shown in your report, old beside new.
- **The leave (520, 542) must not undo carried fault 296's mend** (a word that forbids must never be read as leave). Read 296 and its tests first; your tests include its cases.
- **522 keeps the lead's ruling of 30 September** (a standing order must not bear a ship away in the middle of heaving to): your test shows both.
- **A replay by the acts of an older save** may meet an order that your mend now reads otherwise (536, 543, 538): say what an older save does, and try it on a save of your own making from before the mend.
- The owner's saves are not yours to have: you work from the entries, which quote the words and the ticks, and from scenes of your own making. The two games' scenarios are "The naval cruise, free, with a director" and "The Diana in Corunna".

## How you work

- **Python 3.11 for every run you report** (make a virtual environment of 3.11 outside the repository if the machine's own Python is another: `uv venv --python 3.11 /tmp/venv311`, then `uv pip install --python /tmp/venv311/bin/python -e ".[dev,server]"`). Lint: `ruff check .` and `ruff format --check .`.
- **One group, one hash, named alone,** above the trunk as it then stands; merge the trunk in before you name a hash (never a rebase; `docs/dev/TuningNotes.md` conflicts are resolved by keeping both sides' sections whole). Begin with A, then B, then C; after them E, D, F, G, H in the order you judge best; I on the lead's word.
- Your gate before you name a hash: lint and format; every test you added or changed; the slow tests of the files you changed (`--slow`); and the guards that read the whole tree (the list is in `tests/test_conftest_lists.py`'s neighbours; ask the lead for the list if you do not find it). The lead then gives the hash a reader (two where a test was mended or the shared core is touched) and a whole Linux run of the stage.
- **No real command-line agent program and no real desktop client of any maker is started by you, by a reader of yours, or by a test.** Stand-ins only.
- Any subagent you use to read or review your work runs on Opus 5.6.
- Do not edit `docs/dev/M7-WorkPackages.md`, `docs/dev/ShipsNudge.md`, `docs/dev/CarriedForward-M7.md`, `docs/dev/FaultIndex.md`, `docs/dev/StandardCases.md`, `docs/DesignProposal.md`, `docs/gates/`, `docs/playtests/`, or anything under `docs/agents/consent/` or `docs/agents/ConsentBrief.md`. The primer (`docs/primer/`) is yours where a sentence becomes untrue or a mend deserves a line, each change quoted old beside new in your report. Your own report goes in `docs/design/Report-Package153.md`, a section for each group.
- Text the game serves inside the world is in the world's own words; a door's own answer is plain and says what is so. In anything you write into the repository use no gendered pronoun for the owner, a reader or a player, and no dash as punctuation.
- Ask the lead for truth numbers before you allot any (the next free is 7-1151; say how many you want for a group). A truth states a state, a count or a band, never a digest. Faults you find on the way: tell the lead, who numbers them.
- Where an entry says the cause is "read, not tried", try it before you mend it, and say in your report if the reading was wrong. Where it says "not settled", settle it or say why you could not.

## How you report

Report to the lead by `create_trigger` (persistent_session_id `session_01DTAvj6mwzAZMm2fER1Bi3U`, initiation `human_request`, a short name, **your whole message as the trigger's own prompt**, beginning "From package 153:", and no `run_once_at`) and then `fire_trigger` on the id it returns, **with no `text`**. If `create_trigger` is refused, say so in your branch's report and go on; do not look for another road.

Each report is one message, stamped by the clock as you read it (`date -u`). FIRST REPORT, within your first hour: that you have read the brief and the entries of groups A to C, the functions you will change for group A, and anything in the entries you find wrong. Then a report at each named hash: the hash, what changed (files and functions), each fault's test and that it fails without the mend, what you ran and its counts, what moved (pins, digests, words shown to a station), and what you did not settle. Your own estimates of time are not deadlines. Correct in your next message anything you told the lead that proved untrue. The lead manages this session and may rule a named change in by message; a word of the owner's reaches you only through the lead.

## The rules that hold whatever else (not for bargaining)

- No model identifier (no model's or maker's name or version) in any file you write or change, and no path or user name of anyone's machine. The one exception is your own commit attribution lines. Do not set a commit's author by hand.
- What a test protects is not given up: no test is skipped, disabled or marked as expected to fail, and no catch is dropped, without the owner's word through the lead. How a test protects it may change, old beside new, read by someone other than you.
- The physics' equations are read, not changed, without the owner's word through the lead. Ship files are changed only through `tools/gen_ships.py`.
- Consent records are not committed; nothing under `docs/agents/consent/` is touched.
- Never force a push; never rebase a pushed branch; push only to your own branch. Do not create a pull request.
- A cause you cannot find is said so. Say only what you read or tried.
