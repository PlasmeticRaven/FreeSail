# Triage of the owner's twenty notes and four saves (21 December 2026)

*Written for the lead by a reader on 21 December 2026 and placed here by the lead the same evening, as the reader wrote it but for this paragraph, the heading of section 4 and section 5, which are the lead's. The saves, and the reader's scripts, dumps and replays named below, are kept with the lead and are not in the repository; lines quoted from a save are the game's own or were typed in play. The owner's notes themselves are in `README.md` beside this file, word for word.*

A reader's triage for the lead. Nothing was mended. Paths and line numbers are from the BUILD PLAYED (f9af62e7, the provisional build, worktree `wtprov`, whose tree is the same as a9dff042) unless marked TRUNK (2351e89e) or EXP (the outside reviewer's experimental version, d0b0029b). "Shown" means seen in a save read as data or in a replay; "read" means traced in the code without running it.

## 0. The trees, the saves, and how they were read

**Rules stamps** (`freesail/core/world.py:60 fingerprint_of`: every `freesail/**/*.py` and every `data/` file except `data/charts/tiles/` and the heights' `.npz`, sha256, the first 16 hex digits), recomputed without importing any tree (`stamp.py`, from the working tree or from git objects):

| Tree | Commit | Stamp | Saves that match |
|---|---|---|---|
| BUILD PLAYED (trial-5) | f9af62e7 (= a9dff042, d6ab328d, 9b56b437, 10294cb8, and EXP's base 51bf785a) | **8bfb01d181a72498** | `tartane-merchant-anchored-in-roscoff.json` |
| EXP, first carry ("stable coast, chart concurrency and harbour session") | **4c7007dc** | **e4e80708675c9697** | `m8a-xebec-brig-action.json`, `m8a-xebec-privateer-in-brest-4.json` |
| EXP, second carry and its report | e981c107, d0b0029b (and b66bd23b) | 07f7b8f1e8af1dcd | none |
| EXP's reviews 1 to 3 | d22bbf41, b20b305c, 31bc4ad5 | e2f791a1e200ee8d | none |
| TRUNK | 2351e89e | 1a46531a409751cf | none |
| other | trial-6 3895142c, pkg-148-outside-door bc51b7ce; the build played with review 3's coast patch applied | 2c03ee0c…, c8a316ec…, e449ebba… | none |
| ? | none found | **bd0870a57fe1154c** | `m8a-polacre-privateer-in-roscoff-5.json` |

- **Two of the four saves were made on the experimental version, not on the build as published:** the xebec's action and the xebec off Brest were made on 4c7007dc, the first of EXP's two carries (the Brest save's own lines say where it ran: "Saved to saves/m8a-xebec-privateer-in-brest-3.json", under a folder named for the trial's "stable coast"). The pilot fixes of e981c107 were **not** in the tree that made them.
- **The polacre's stamp matches no tree I found.** I checked every tree in the table; a search of all 617 commits on every branch since 12 December was begun and stopped as too slow, so it is not proven that none matches. Its saves were written under the default saves folder, as the tartane's (on the build played) were. It may be the build played or EXP with local edits. Nothing below rests on replaying it.
- All four were made on Windows with Python 3.12.

| Save | Tree | Ticks | Ship's time | What is in it |
|---|---|---|---|---|
| tartane-merchant-anchored-in-roscoff | BUILD PLAYED | 214 234 | 12 to 14 March 1805 | the player and a seated officer of the watch (API door); Falmouth to Roscoff, anchored there |
| m8a-polacre-privateer-in-roscoff-5 | none found | 59 169 | 12 May, 05:00 to 21:26 | the director (an API seating to 17:10, then the outside program by the MCP door to the end), the officer, a broker; two other crewed hulls with model captains (Twende Brødre, Bom Jesus); the Morlaix pilots' boat as a hull |
| m8a-xebec-brig-action | 4c7007dc | 33 737 | 12 June, 05:00 to 14:22 | three model captains by MCP (the Reina, Robin, Lynx); the player's xebec; no sunset in it |
| m8a-xebec-privateer-in-brest-4 | 4c7007dc | 124 533 | 12 June 05:00 to 13 June 15:35 | the director (API door), the officer (Mr Pardo), Vengeur's captain and officer, Hirondelle's captain; the launch as a hull; the Brest pilot's cutter |

**What a save holds and what it does not.** A save holds the inputs, the station acts (notes, orders, stand-bys with the words they were woken by), each seated station's transcript of tool calls, the agents' journals, the world orders, and each hull's log *marks* (counts and digests). It does **not** hold the log. All four were dumped as data with `python3 -I` (`dump.py`, `tr.py`, `standbys.py`, `wholewake.py`; outputs in `dumps/`). The wake lines in the acts quote the log line that woke a station, which is how most lines below are shown without a replay.

**Replays.** One save was replayed, the Brest save, on its own tree 4c7007dc (`trees/exp4c`: its `freesail/`, `docs/`, `client/` from git, `data/` the build's, identical to it), through `freesail.core.replay` with `freesail.api.session.ship_factory`, started as `python3 -P -E -B` from inside the tree, to tick 56 100, twice (`replay_dump.py` for every hull's log; `replay_boats.py` for the launch's own log, which is not folded into the ship's log at hoist-in when a line is a refusal). **The loader's own words on it:** "Its replay parted from the game as it was played between Forenoon watch (08:22), tick 12154, and Forenoon watch (08:22), tick 12171 ... It was made on another system (Windows, Python 3.12; this is Linux, Python 3.11)". The line counts nevertheless agree with the save's marks: the Liebre's 735 at 18 000, 1 372/1 373 at 36 000, 2 174 at 54 000; the Vengeur's 1 477 and the Hirondelle's 489 at 36 000; and every refusal quoted from the replay below is of an order the save's own transcript holds at the same tick, with the station's own note confirming it. By 54 000 the Liebre's state has truly parted (in the replay she has two knots of way and refuses the boat at 54 233 to 54 427, where in the play the boat went: the Vengeur's officer sees it coming at 54 491). Lines after about 54 000 from the replay are not used.

**The known material, read before triage.** `docs/dev/CarriedForward-M7.md` faults 140 to 168 and section 5; the packages' table of `docs/dev/M7-WorkPackages.md` (78a, 78b, 99, 128, 135, 139 to 148); `docs/dev/briefs/Brief-Package139-Floor.md` by its record; EXP's `docs/reviews/outside/2026-12-21-stations-trial.md` and `git diff f9af62e7 d0b0029b`.

**EXP's own new tests, run** (cheap; `exp_tests.log`): `test_pilot_client.py` (3), `test_station_identity.py` (11), `test_concurrent_chart.py` (4) and `test_stable_coast.py` (3 of 4) pass on d0b0029b here; `test_stable_coast.py::test_maker_keeps_the_stationed_choice` fails on a browser wait (Playwright timeout selecting an option in the harbour's maker), which may be this machine's.

---

## 1. The twenty notes

### Note 1: the land jiggles or morphs in the view, with time
- **What it is:** a fault of the view: the coast is resampled at points that move with the ship, so the same land is drawn a little differently as she moves.
- **Evidence:** no save shows it (a save carries no picture).
- **Where it lives (read):** `freesail/api/viewer_coast.py:202 coast_from` lays its grid in metres north and east of *her* place (`lat0, lon0`) at every ask, with the east scale `kx = cos(lat0)` taken afresh (line 206) and each sample at `lat0 + north/M_PER_DEG, lon0 + east/kx` (line 224): every sample point moves with her, so heights are read at new points each time. The view's (the ships session's, package 135 step 7). Not on TRUNK (no `viewer_coast.py`).
- **Already known?** Not as a fault of its own in the records I read; fault 161 names the same reader for the race.
- **EXP:** 4c7007dc's "stable coast grid": `grid_anchor` keeps one tangent plane until its east scale is out by two parts in a thousand, and `CoastGrid` keeps the samples by grid index and rolls them (`/api/coast?stable=1`, `freesail/ui/server.py`; `client/shipgl.js`). It looks whole for the jiggle; its own account leaves "the viewer's grid offsets can reveal some motion". Its three tests of it pass here. Note also it adds view state kept between asks, which fault 161's lock must cover (EXP locks it).
- **Size:** a small hash of the view's, with EXP's as the candidate; through the gate as a seventh "must" kin of 161's view half.

### Note 2: what "a report" and "the boat's report" are
- **Answered, confirmed** (`freesail/world/reports.py` lines 1 to 30): "a report" is `report.made`, the **rules'** officer of the watch's word sent down a minute later to the captain below; "the boat's report" is `report.boat`, the coxswain's report of a boat manned as a hull at the quay of a port where one of her company is ashore. The stand-by words are `freesail/api/readings.py:3283-3285`.
- **Evidence:** no save holds a wake by either; no stand-by in the four saves ended with "a report" or "the boat's report" (the log itself is not in a save, so a line that woke nobody cannot be seen). **What the saves do show:** the reason the owner never saw one. The rules' officer writes nothing "while a model or the player holds his station" (`reports.py`, module notes), so **a model officer of the watch standing by for "a report" waits on a line its own seating forbids**. The tartane's officer did so in 32 of its 36 stand-bys (e.g. 72 566: "the change of the watch, or a wind shift, or a report, or the captain called"); the polacre's director waited for "the boat's report" eleven times from 192 to 5 266 while no one of the company was ashore with a boat at a quay. Nothing refuses such a wait, though the brief says "a wait that cannot come is refused when you ask it".
- **Where it lives:** the harness's stand-by parse (`freesail/agents/harness.py`, the event specs of `readings.py`); the engine's report writer.
- **Already known?** Package 139's floor brief has "the stand-by saying truly what will end it", which covers it in spirit; the impossibility for the officer's own station is not written down that I found.
- **EXP:** no change.
- **Size:** a small hash with 139 (refuse, or say plainly, a wait for a report by the station that would make it).

### Note 3: the crash at anchor in Roscoff (the tartane)
- Carried fault 161 (the chart's tile cache read by the clock's thread and the view's coast reader at once); mended at the gate as the lead's 10350184 from EXP's repair. EXP holds the same repair (4c7007dc, `freesail/world/chart.py`, `viewer_coast.py`); its four concurrency tests pass here.

### Note 4: visible reefs for lateens in the new view
- **What it is:** a want of the view: a reefed lateen is drawn whole.
- **Evidence:** no save shows it. The xebec's lateens have no reef bands (`data/ships/xebec.yaml:200, 212, 224`, "her small lateen is shifted for it"; the game refuses "Reef the foresail, one reef" with "The fore lateen has no reef bands", shown in the Brest replay at 13 130); the tartane's and the polacre's have one band (`tartane.yaml:179, 191, 211`, `polacre.yaml:215, 227`).
- **Where it lives (read):** `client/projection.js:667 lateenCorners` takes no reef; only the depth estimate for a lug or lateen (about line 2012) is scaled by `reefFraction`. The view's (ships session).
- **Already known?** Not found in the records.
- **EXP:** no change.
- **Size:** small, the view only; for the tartane and polacre now, the xebec has none to draw. A question for the owner only if the band should be drawn as the period's oblique reef or the engine's reef parallel to the foot (`polacre.yaml:210` notes the difference).

### Note 5: are the tests unit tests; the principles behind the suite
- **What it is:** a question for an explainer, not a fault.
- **Evidence:** none in a save.
- **Where it lives:** `tests/` and the suite's rules in `docs/dev/M7-WorkPackages.md` (package 128's census, the tiers, the "truths" and pins); EXP's `docs/reviews/outside/2026-12-18-test-suite.md` and `2026-12-18-testing-procedure.md` are an outside reading of the same.
- **Already known?** Package 128 (the test suite) is the record of the suite's shape; no explainer for the owner exists that I found.
- **Size:** the lead's to write (a page); a question for the owner then on what to change at stage 2.

### Note 6: a gold standard for a fleet action
- **What it is:** a standard for the owner and the lead to set: two lines of four that can hold the line, by every mix of seats, breaking only for a real reason.
- **Evidence:** no save shows a fleet action (the action save is one Spanish xebec and her prize against two British: three model captains by MCP).
- **Already known?** CarriedForward §5: "the rules captains' pass (note 17, the convoy and the line of note 13 ...)" and "Note 28, a gold standard: agreed with the owner to be made together"; package 72 (the squadron).
- **Size:** a design question and a set of scenes, with the rules captains' pass. Nothing to mend from this note alone.

### Note 7: a ship hauling down her colours at sunset reads as struck
- **What it is:** a fault of words: the line for another ship's colours coming down by the hour is the period's own phrase for surrender, and does not say "sunset".
- **Evidence (shown):** no case in the action save, which ends at 14:22 the same morning, with no sunset. **The Brest save has it at sunset, tick 54 060 (20:01):** the director, the Liebre's officer and the Vengeur's officer were each woken by the line **"The Brest pilot's cutter hauls down her colours."** (wake lines in the save's acts at 54 060 and 54 070, e.g. "A notable event: The Brest pilot's cutter hauls down her colours. (one of: a wind shift, or the turn of the tide, or a glass, or a notable event)"). The replay gives the same tick in the cutter's log: "The frigate hauls down her colours." and "The xebec of war hauls down her colours." (`colours.changed`, notable). Each ship's own line, a few seconds earlier, is "The colours hauled down at sunset." (`colours.hour`, routine; 54 033 to 54 036).
- **What tells it from a strike in the log:** the kind (`colours.changed` against `action.enemy_struck`), the severity (notable against urgent) and the words: a strike is "<the ship> has struck her colours!" (`freesail/combat/action.py:596`) or "The <name> strikes her colours to us." (`combat/far_action.py:390`), and the lookout writes no `colours.changed` line for colours struck (`freesail/world/lookout.py:866`, "the strike is the action's own line"). A model reading words alone sees "hauls down her colours" in either case, and nothing says the sun has set.
- **Where it lives (read):** `freesail/world/lookout.py:846 _colours_changed`, line 868 `f"{who} hauls down her colours."`; the hour's rule in `freesail/world/signals.py:1482 colours_by_the_hour` (a ship at quarters keeps hers flying, line 1503, so a ship *in* action does not haul down by the hour; one merely in sight does). The lookout's (engine). TRUNK has the same line (`lookout.py:868`) but not the sunset rule (view step 3).
- **Already known?** CarriedForward §5, "When a ship shows her colours at sea: a question of source": the hours are the lead's ruling, doubted, to be read against Perrin and the Regulations.
- **EXP:** no change.
- **Size:** a line (say why when it is the hour's: "... hauls down her colours, the sun being set", and keep "hauls down" for an order). The larger question, whether ships at sea wear colours by the hour at all, is the owner's with the source reading already booked.

### Note 8: first impressions of the land, visual pilotage at Falmouth and Bas
- Praise; nothing to place. The polacre save shows how much the eye was doing: 30 207, "I am steering by true visual bearings, and the chart is only as good as the fixes and account".

### Note 9: should the ship view tool give models the WebGL view on trial-5?
- **Answer (read): no, not yet.** In the build played a station's `ship_view` is drawn by the server's painter (`freesail/ui/painter.py`, module notes; package 135 step 2) in a headless browser on `client/painter.html`, which draws with `projection.js` and `shipview.js`, today's view, not `shipgl.js`. The lead's plan has the seat's picture by WebGL at step 9 ("step 9 draws a seat's picture by the WebGL view", `M7-WorkPackages.md`, near line 14 564; "the model's picture; the owner's word on the default asked after step 9", near 14 105). The build is at step 7 of 9 (`PROVISIONAL.md`).
- **EXP:** no change.
- **Size:** none; an answer to give, and the owner's word on the default is already owed after step 9.

### Note 10: the crash aground off Bas (the polacre)
- Carried fault 161 again (the same `Level.tile` race in the clock's thread). Mended at the gate; EXP holds the repair.

### Note 11: the clock's compression returned after a sample, except on an urgent event
- **What it is:** a rule of the driver, already designed.
- **Evidence:** the saves show the easing it would return: 358 `driver.eased` lines across them (e.g. the tartane at 37 780, "Compression eased to 1x: Taken aback ..."; the Brest save at 27 879, "Compression eased to 1x: the officer of the watch, of the liebre, aboard the the liebre's launch is sampled.").
- **Already known?** CarriedForward §5: "The clock's compression after a station's sample", the six rules the owner agreed ("Agreed entirely on your caveats"), and the owner's word that package 139 should carry it; in `Brief-Package139-Floor.md`.
- **EXP:** no change to the easing (its `tools/playtest_pace.py` and `playtest_clock.py` only measure).
- **Size:** in package 139 as briefed. The note's "all samples closed if several are open" is rule (3); "except on an urgent event on any stationed ship" is rule (1), widened to any ship: a small question for the owner (the urgent line of *another* hull eases the clock today only if it is on the followed log).

### Note 12: loosing sail against setting sail; the states of a sail, for the order words and the view
- **What it is:** a want of fine control, for 78b.
- **Evidence:** none; the engine already has the states: `freesail/ship/parts.py:134 SailState` (furled, in the gear, loosed, sheeted, set, goose-winged), and loosing is a phase of setting (`freesail/evolutions/scripts.py:9210`, `loose_sails_to_dry`), but no order of the player's stops at "loosed" and the view draws a set sail or a furled one with a halfway hoist (`client/projection.js:106`).
- **Already known?** Package 78b, fine control of the sails (booked 2026-11-10, to be briefed at the owner's word).
- **Size:** a part of 78b; the view's half with it. The owner to say whether it widens 78b's list or waits.

### Note 13: a distant ship's pilot comes to the player instead
- **What it is:** a fault of the ports and boats: a pilot's boat called by another crewed hull runs to, and keeps company with, the player's ship.
- **Evidence (shown), the polacre save, twice:**
  - **Who asked:** the model captain of the **Twende Brødre** (business-2), at Morlaix: "take the pilot" at 99 (05:01), and again at 5 153, 8 319; "hail the pilot boat: put the pilot aboard" at 5 144; a standing order 'the pilot boards', belayed at 11 070.
  - **Where the boat went:** to the player's polacre in the road of Bas. The player's officer, 4 295 (06:11): "The Morlaix pilots' boat is standing towards us, seven cables, so Coat the pilot may be in her directly"; 5 169 (06:26): "the Morlaix pilots' boat is within a cable and I've hailed her twice by trumpet; she gives her name and 'from Morlaix, in ballast' and no more"; 19 856 (10:30): "the Morlaix pilots' boat right ahead a cable off".
  - **What the asking ship's log said** (as her captain read it): 1 173 (05:19) "Pilot boat: out of sight at 05:17 on the starboard quarter; still said to be keeping company to put him aboard"; 9 187 (07:33) "she has kept company since 05:02 and hailed at 05:46 that she could not board us at 6 knots"; 10 387 (07:53) "Pilot boat of Morlaix still 'keeping company to put him aboard' but has not yet come within reach". So her log carried the boat's hails and the words "keeping company" while the boat itself was with the polacre.
  - **The player then took that pilot:** "Accept the pilot" at 21 312; at 22 624 the officer: "Mr Cabioch the pilot is aboard"; 23 944 the director: "Cabioch has gone ashore with £3 paid". At 21 670 the player asked the director "Can you send off this morlaix pilot boat that is keeping station with me?"; the director's world order at 21 681: `ship "the Morlaix pilots' boat": running home to Morlaix`.
  - **Second time:** the model captain of **Bom Jesus** (business-26) asked: 35 638 "The pilot boat is keeping company and we have hailed her for a pilot"; "take the pilot" at 35 763, 37 144, 38 506, 38 676. The boat was again with the polacre: the officer, 41 895, "Morlaix pilots' boat a cable on the larboard bow"; the player's word, 43 794: "Morlaix pilot is keeping company with me again"; the director, 43 814: "The Morlaix boat has remained alongside even after I gave her an explicit home goal"; at 43 902 the director gave her an intent "bound for 48 42 N 3 51 W" (Bom Jesus's place); at 46 511 "The Morlaix boat went out of sight at 17:34".
  - **The Brest save shows the same** (shown in the replay, counts agreeing): the Hirondelle's model captain (business-22) ordered "take the pilot aboard" at 39 780; the Liebre's lookout, 39 960, "The Brest pilot's cutter on the starboard quarter stands towards us"; the Liebre's officer, 42 542, "the Brest pilot's cutter, which has lain off our starboard quarter this hour past, now bears down on us". The player's "Decline the pilot" at 40 684 was refused: "There is no pilot to decline: no pilot's boat is in sight." (the pilot was another hull's, so the player could neither take nor wave off the boat that was keeping company).
- **Where it lives (read):** `freesail/world/ships.py:1225 Vessel._ship_target`, "the player's own hull (whichever is followed)" unless she carries a letter for another hull: `return players.position if players is not None else world.position`; and `ships.py:1178 _keep_company`, `target = world.position`, the player's ship whoever asked. The cutter is launched by the asking hull's `Dealings._launch_cutter` (`freesail/world/dealings.py:346`) with nothing naming the client. TRUNK the same (`ships.py:1149, 1197`). The ports' and boats'.
- **Already known?** Carried fault 163 (a letter by a cutter given to the player's ship) names "the pilot's boat (the owner's note 13), as one root", asked of package 134's builder. Package 142 (ports: the yard and the pilot) is booked.
- **EXP:** e981c107 (not in the tree the Brest save was made on): `Vessel.pilot_client`, set from the launching hull, and `_ship_target` and `_keep_company` read that hull and never fall back to the player (`ships.py` diff); distinct cutter and pilot ids per hull (`Dealings._pilot_serial`). Its three tests pass here. **Partial:** it mends the boat's course; it does not touch the letter's fallback of fault 163 in the same function, nor what the player's own `accept`/`decline the pilot` may take (the polacre's player took the other hull's pilot by "Accept the pilot").
- **Size:** a small hash for the course (EXP's as the candidate), with fault 163's letter in the same function; the prompt's reach over another hull's pilot a line more.

### Note 14: stand-bys of the director's own: world events, events by hull, seats
- **What it is:** a want of the director's vocabulary.
- **Evidence (shown):** the director has only the ship's words, and so falls back on "a notable event": in the Brest save the director (API door) named "a notable event" in 352 of its 420 stand-bys and was woken by one 311 times; its median wait was 37 seconds of game time (`dumps/brest4.director.standbys.txt`). In the polacre the director stood by "until a watch" or "a message".
- **Where it lives (read):** the director's harness matches its stand-by against its own World's log by the ship's event list (`freesail/agents/harness.py:1799 _matched_in`, `freesail/api/readings.py` `_event` specs); there is no event of another hull's, of a seat stood down or admitted, or of the world (a system appended, a port's news). The director's (harness).
- **Already known?** `docs/dev/briefs/Proposal-WhatTheShipTellsAStation.md` and package 139's floor brief, which excludes the director from the floor ("the floor under every stand-by but the director's"). The director's own words are not booked that I found.
- **Size:** a package of its own or a part of 139's second step; a design question for the owner on which events (seat stood down, a hull's urgent line, a fight anywhere, a stranger made out by any ship).

### Note 15: was the outside program's director interrupted, or did it end its waits itself?
- **Answer (shown), the polacre save, the director's second seating** (the outside program by the MCP door, the game files' "Codex" door, from 43 857, 17:10:57, after the first seating stood down on its server's credit at 43 815). **Eight stand-bys; none was ended by a game event chosen by the game against the director's words, none by a limit, none by the director's own act:**

| # | Began (tick, time) | Waited for | Ended | Lasted (game) | Why it ended |
|---|---|---|---|---|---|
| 1 | 43 863, 17:11:03 | a watch (to 58 263) | 43 895 | 32 s | a word for the director: the player's at 43 894 ("If you did not get my last message, you might send the Morlaix pilot boat away") |
| 2 | 43 903, 17:11:43 | a watch | 46 509 | 2 606 s (43 min) | the player's word at 46 508: "Is your stand-by tool call being reset frequently?" |
| 3 | 46 512, 17:55:12 | a watch | 46 533 | 21 s | the player's word at 46 532: "Is your client polling by your volition, or automatically?" |
| 4 | 46 536, 17:55:36 | a watch | 46 575 | 39 s | the player's word at 46 574 |
| 5 | 46 578, 17:56:18 | a watch, or a sail within hail, or a message | 49 706 | 3 128 s (52 min) | a word for the director from the game: the Twende Brødre's model captain spoke to her unheld mate Mr Kuhn, and the director is told so it may answer as him (49 705); it did, as Mr Kuhn, at 49 707 |
| 6 | 49 710, 18:48:30 | the same | 58 967 | 9 257 s (2 h 34 min) | the player's word at 58 966 ("It seems possible that the captain of Bom Jesus is stuck asleep below") |
| 7 | 58 974, 21:22:54 | a watch, or a message, or a word on deck | 59 021 | 47 s | the player's word at 59 020 |
| 8 | 59 027, 21:23:47 | a watch, or a message | (59 166) | 139 s | the MCP bridge ended the session; the save at 59 169 |

  The gaps between stand-bys were the director's own turns, 2 to 8 seconds of game time each, in which it answered the player or gave a world order. Its answers to the player, in the save: 46 511 "No. I made one standby call for a watch; it stayed open until your message just now, 43 minutes of ship time later. My client polls the same pending call while it waits, which may look like repeated calls, but it does not reset the standby."; 46 535 "By my action: the tool call runs in a background execution cell, and I explicitly call a wait tool to check that same cell."
- **What the save can show:** every stand-by the game held, its words, and the line that ended it; the game held each of these for as long as nothing named came. **What it cannot show:** real time; the outside program's own checks of its pending call (they are not tool calls the harness receives, and nothing of them is saved); whether a held call returned "still waiting" after 240 real minutes and was re-issued (none was needed by the ticks, but real time is not kept). The transcript's `seq` gaps (1145 to 1160, 1190 to 1259) are the other stations' turns in the one shared count, not polls. So: in the game, its waits were not interrupted; what the owner saw at the door was the program checking its own execution cell, by its own account, which the game neither caused nor can see.
- **For contrast, the first seating of the polacre** (API door, 1 to 43 815): 101 stand-bys, ended 36 times by an urgent line (the groundings, below), 26 by a word for the director, the rest by its own named events. **And the Brest director** (API door, another seating): 420 stand-bys, 311 ended by "a notable event" it had itself named (note 14).
- **Where it lives:** the MCP door's brief and hold (`freesail/agents/codex.py`, `freesail/agents/mcp_server.py`; the door note the save keeps: "the call is held open until your next turn and returns it, for up to 240 minutes"). The harness's and the doors'.
- **Already known?** Package 148 (the outside agent's door); fault 157 (the door's reasoning effort).
- **EXP:** 4c7007dc and e981c107 ask the program to wait quietly ("No periodic progress reports or minute-by-minute checks are needed ... request yield_time_ms of 14400000"), allow reads beside a pending wait, and add `resume_stand_by`. That is beside the game's waking (which had no fault here) and aimed at what the owner saw; its own account: "The quiet-wait wording cannot enforce client timing."
- **Size:** an answer to give now; the quiet-wait wording a line for package 148's builder to judge.

### Note 16: the physical launch, the officer's authority in her, and the small errors
- **What it is:** a design that works, with one fault of authority (carried fault 167) and a dozen wrong lines.
- **Evidence (shown), the Brest save.** The trips: the player to the Vengeur and back with Mr Pardo (26 305 to 29 002, 12:18 to 13:03); **Mr Pardo alone in command of the launch for the Hirondelle (29 287 to 33 984, 13:08 to 14:26)**; the player to the Vengeur (38 681, 15:44) and back (39 659, 16:00); to the Vengeur for the night (54 427, 20:07; not in the faithful part of the replay); back at 81 026 (not replayed). Every order below is in the save's transcript at its tick; the words of each refusal are the replay's (`replays/brest4.boats.txt`), on the launch's own log, which the ship's log does not receive at hoist-in (`freesail/world/boats.py:897-906` folds no routine refusal).
  - **The refusals of the officer in the boat** (the station named "officer of the watch, of the liebre, aboard the the liebre's launch", bound at 27 537 as "a passenger's station"):
    1. 29 300 `give way`: "The officer of the watch, of the liebre, aboard the the liebre's launch may not give way without the captain: level 1 is beyond the station." (`pull for the Hirondelle` at 29 394 then passed only as the captain's told word: "at the captain's word: pulling for the hirondelle")
    2. 30 960 `easy all`: the same words.
    3. 30 966 `lie on your oars`: the same.
    4. 30 970 `easy all` with a danger named (a lee shore four cables off): "... may not easy all without the captain: level 1 is beyond the station. The officer's own word to avoid a danger opens the helm, heaving to and letting go an anchor, and nothing else."
    5. 31 101 `pull for the Liebre` and 31 104 `come alongside the Liebre`: "may not ... without the captain: level 1 is beyond the station".
    6. 31 171 `back water`: "There is no such part as the water in this ship. ('back' was understood.)" (a boat's order the grammar does not know)
    7. 31 174 `let go the anchor`: "no anchoring ground here: seven fathoms, and the grapnel's twenty fathoms of cable give less than three times the depth" (a true refusal)
    8. 31 175 `let go the grapnel`: "There is no such part as the grapnel in this ship." (the line before called it the grapnel)
    9. 31 309 `helm a-lee` (the one order the danger rule says it opens): "may not helm a-lee without the captain: a visitor aboard another ship gives no order of her deck, and none of his own ship's from there" (the visitor's refusal, in his own ship's boat)
    10. 31 312 `come aboard`: "She carries no boat: the ship's file lists none." (meant: take me back aboard my ship)
    The officer's own words, 31 316: "I cannot ease her, back her ..."; 31 495: "We cannot work the boat ourselves and no word has come." The player, 31 445: "This is an emergency, tell Mr Pardo on the liebre's launch ...". The director could not reach him (31 452, "Refused by the rule of reach"; 31 460, "the launch afloat holds nobody"; 31 466, its truth put Pardo "again on Liebre's deck") and at 31 700 gave the launch's rules captain the order (`ship "the Liebre's launch": order come alongside the Hirondelle`), which she obeyed. The player's own "you have the deck", "you have general authority", "you may drop anchor" at 31 355 to 31 382 were refused: "There is no officer of the watch at the station; a model's door seats one first" (Pardo's station was in the boat).
  - **The wrong lines of the trips:**
    11. "the the": "Captain Lorente went aboard the the Liebre's launch." and "The command devolves on Mr Cuevas, the captain aboard the the Liebre's launch." (26 305, 26 306); "The drivers follow Captain Lorente aboard the the Liebre's launch" (every boarding); the visiting station's name in every line of the officer's.
    12. The launch answers a hail as a merchantman: "Answered a xebec of war's hail: 'The the Liebre's launch of Nantes, from Nantes, in ballast.'" (13:09, 14:21, 14:22, 14:23, in the Liebre's log at 33 984).
    13. The officer in the boat is "on the quarterdeck": "The officer of the watch, of the liebre, aboard the the liebre's launch (Mr Pardo), on the quarterdeck: ..." (every word of his, 27 543 onward).
    14. "the master came on deck, the day's work done." in the launch (28 140), and "her captain Mr Lawson in command (on passage)" at each manning (the coxswain as her rules captain).
    15. The captain's word to his officer sitting in the boat at the same station: "The captain to the officer of the watch: I think we're doing it! (nobody holds the station; the words are kept in its journal for whoever takes it)" (27 576).
    16. Across ships, unnamed: "Order not carried out ('say to Mr Pardo Mr Pardo?'): Mr Pardo is on the quarterdeck, and you are on the quarterdeck: he is out of hail." (25 664, 26 291; Pardo on the Vengeur's, the player on the Liebre's).
    17. The natural phrase refused: "'go to the Vengeur by boat': 'vengeur by boat' is no place aboard" (26 172); "'go to the vengeur': 'vengeur' is no place aboard" (26 302).
    18. The player cannot name the ship's own boat in sight: "'the glass on a boat': Nothing in sight answers to 'a boat'" (29 319) and "'hail a boat ...': A hail is the lookout's, from the masthead, unless it names a sail" (29 377, 29 385), the launch a cable off.
    19. Every hail from the Vengeur to the launch is urgent ("A frigate, within hail, hails us: 'Captain Lorente — Vengeur. You are heartily welcome ...'", 26 989), so a welcome wakes every station as a danger would.
- **Where it lives (read):** the visitor's domain given to a person moved into a boat (`freesail/agents/agent.py:849 VISITOR_DOMAIN_WORDS`, `_VISITOR`); the passenger's binding in the boat; the boat's orders in the grammar (`back water`, `grapnel`); the hail's answer from her papers; the article in the hull's name (`hull_name` and the station's title). The ports' and boats', with the harness's binding.
- **Already known?** **Carried fault 167** is the authority (with the same refusal words) and the owner's sentence; placed "with the boats' work after the gate". Fault 133 (a man in a boat served the deck of the hull), package 140 (one person across ships), fault 165 (a person "in the boat" put in the cabin). The wrong lines 11 to 19 are not carried that I found.
- **EXP:** e981c107 carries the riders' home companies through a crossing (`BoatState.riders`, `collecting`) and the passengers' returns; its account: "Boat command and broader identity changes remain open." Beside the point for the authority; partial for identity.
- **Size:** the authority is a package (the boat's commander given the boat's domain, by `Design-BoatAndPersonAboard.md`); the lines 11 to 19 a small hash after it, most a line each. The owner's ask that this be "the standard of any usage of a boat" is a design question: whether the systemic boat goes.

### Note 17: sleep refused while aboard another ship as the player captain
- **What it is:** a fault: the player at the prompt aboard another ship is not a person who may eat, drink or sleep there.
- **Evidence (shown, in part):** the Brest save: the player went to the Vengeur by the launch at 54 427 to 54 431 (her officer at 54 491: "a boat is standing up to us from the Liebre"; her captain at 55 087: "Captain Lorente, welcome aboard"); then **"go to the gunroom" at 55 916 and "sleep" at 55 917 (20:31)**. The refusal's words are not in a save and the replay had parted by then, so the line is **read**, not shown.
- **The line, by the code:** "Order not carried out ('sleep'): At the prompt you are the owner, not the captain, while a model holds the captain's station or you are seated at another: eating, drinking and sleeping are a person's own, at his station."
- **The code that refuses (read):** the order runs on the followed hull, the Vengeur (`freesail/orders/needs.py:43 execute`, `world_of(ship)`; `needs` is a field of each hull, `freesail/world/hulls.py:135`); `NeedsKeeper.person_of("captain")` (`freesail/world/needs.py:510`) finds no person at the prompt there, since `stationed(prompt=True)` (`needs.py:204`) counts the player at the prompt only where no model holds the captain's station (`needs.py:240`) and a model holds the Vengeur's; it raises at `needs.py:523-527`. It never asks `knowledge.players_visitor` (`freesail/world/knowledge.py:977`), which the movement's prompt person does use (`freesail/world/movement.py:208`). TRUNK the same. The engine's (needs), with the stations' identity.
- **Already known?** Not as such; kin of fault 164 (one prompt counted as every ship's captain), its mirror; with package 140.
- **EXP:** no change (`world/needs.py` and `orders/needs.py` untouched).
- **Size:** a small hash: `person_of` takes the player's visitor first, as `movement.py:208` does; a test of sleep, eat and drink aboard a consort whose captain is a model.

### Note 18: instruments to buy at the ports that sold them; boats, refits
- **What it is:** a new feature.
- **Evidence:** none; the instruments are the scenario's (`instrument: octant`, `chronometer`, `glass` in each save's scenario).
- **Already known?** Not found in the records. The economy's home is package 92's career study and the ports.
- **Size:** a design question for the owner, then a package of the ports' (with a source pass for which ports sold chronometers).

### Note 19: the coast's shelter of the wind and the sea
- **What it is:** a want of the weather and the sea near land.
- **Evidence:** none in a save to show it (the polacre's broker at anchor in the road of Bas and the tartane at Roscoff ride in the open sea's wind and sea).
- **Where it lives (read):** `freesail/world/sea.py` raises the sea from the wind's record alone, with no fetch and no shore; the chart's own note "the field there knows no shore" (`freesail/world/chart.py:823`). The weather's and the chart's.
- **Already known?** Not booked that I found.
- **Size:** a design question (how far a block's land shelters, by the chart's land mask or by named harbours with a source) and a package after it.

### Note 20: sighting and marks by line of sight across land
- **Already known:** package 78a, sight across land (booked 2026-11-10, to be briefed at the owner's word). No save shows a mark seen through land; none was looked for in the replay.
- **Size:** 78a.

---

## 2. What else the saves show (the gravest first)

1. **The command devolved on an officer who was ashore** (the tartane, shown): the officer went ashore at 185 370 ("go ashore"); at 200 532 he was woken by "The deck, given by the command devolving on him", and wrote at 200 544: "I am ashore at Roscoff on the quay since 09:13. The command has devolved on me - the captain (Mr Hervé) is in the boat". The ship at anchor was commanded from the quay. Read: `freesail/world/reports.py:716 _senior` returns the first held officer's station without asking where he is; only the rules' persons are checked `_aboard_here` (line 737). The engine's; with package 141 or 140.
2. **A wake names the whole stand-by and not what came** (shown in every save): when the first condition of a stand-by is the one that comes, the reason is the whole list, e.g. the tartane at 82 800: "the change of the watch, or a wind shift, or a report, or the captain called (one of: the change of the watch, or a wind shift, or a report, or the captain called)". 104 of 505 wakes in the polacre, 39 of 195 in the action, 147 of 1 783 off Brest, 8 of 35 in the tartane (`wholewake.py`). `freesail/agents/harness.py:1631`: `woke = part.words`, and the first part's words are the stand-by's own whole words. A line; with package 139 ("the stand-by saying truly what will end it").
3. **An officer's wait ashore with no bound lasted four hours** (the tartane, shown): stood by at 185 377 "until a message, or a letter, or the boat's report", with `bound: null`, through the noon's eight bells, until 200 532 (4 h 12 min). Every other event wait in the save carries `bound: "eight bells"`. The harness's; with 139.
4. **The groundings' urgent line woke every station at each touch** (the polacre, shown): 72 wakes by "She has taken the ground forward/aft/amidships, on sand: one fathom and a half of water by the chart ..." between 21 865 and 41 482, many at half a knot or "at no way" while she was being kedged off (e.g. 32 436, "she struck at no way, heeling 1 degrees, the tide rising"). With 139's "an ongoing thing wakes once and then at a change".
5. **A model officer waits for "a report"** that its own seat forbids (note 2): the tartane's officer in 32 of 36 stand-bys; the owner's word at 203 427: "Mr Lecoq, you seem to be sleeping. Please check your stand by conditions".
6. **The Hirondelle's master counted as held by the player at the prompt** (Brest, shown): the director at 31 579, "Refused by the rule of reach: say as Mr Pennec: ... (Mr Pennec is the captain's, held by the player at the prompt: his words are his holder's own" — carried fault 164, shown in play, at the worst moment (the rescue).
7. **The director's truth puts the officer in the wrong place** (Brest, shown): 31 466, "Mr Pardo is again on Liebre's deck (people row, where_am_i = aboard the Liebre on the deck), while the launch remains 'manned and away'"; 31 460, "the launch afloat holds nobody". Identity across hulls: package 140; EXP's identity work bears on it (its account: open).
8. **A hired waterman never arrived** (the polacre, shown): the director, 5 762: "The waterman is now more than ten minutes beyond his estimate and has produced no arrival event"; it moved the broker aboard by hand at 5 773. EXP's e981c107 changes exactly this lookup (`freesail/world/dealings.py`, the waterman's job finds its person by id in his home company, "Different ships can have the same post id"). With fault 165 and package 140.
9. **The director's waits woke every half minute by its own words** (Brest, shown; note 14): 311 wakes by "a notable event", median 37 s.
10. **The director's channel cannot hail** (Brest, 31 616): "The director's channel has no hail form: 'hail:...' is refused as no world order, and 'ship "Hirondelle": order hail the boat...' is refused as a word on a deck". The director's world orders.
11. **A spare yard cannot be demanded** (the polacre, 8 302): "The order language takes no demand for a loose yard — only a topmast (8 hours off), cordage, water, provisions." The ports' (the yard; package 142).
12. **The xebec's lateens refused a reef, in the officer's own words, without the way to shorten** (Brest, 13 322 and the replay at 13 130/13 138): "The fore lateen has no reef bands; it is set whole or not at all." The words do not say "shift the small lateen", which is how she shortens. A line; ships session.
13. **The polacre's stamp matches no tree** (above): a save that cannot be said to be of any build cannot be replayed with confidence; worth asking the owner what that folder held.
14. **The Brest save parts on replay at 08:22 of its first morning on its own tree**, by the loader's words "made on another system (Windows, Python 3.12; this is Linux, Python 3.11)". Carried faults 74, 77 and 148's kin; for package 138.

## 3. A proposed grouping

**Already placed, to tell the owner where they went:**
- Notes 3 and 10: carried fault 161, mended at the gate (10350184).
- Note 16's authority: carried fault 167, with the boats' work after the gate; the wrong lines 11 to 19 to go with it as a small hash.
- Note 13: carried fault 163's root (the cutter's target), asked of package 134's builder; EXP's `pilot_client` as the candidate for the course; package 142 for the rest.
- Note 11: the six agreed rules in package 139's brief.
- Note 12: package 78b. Note 20: package 78a.
- Note 6: the gold standard with the rules captains' pass (CarriedForward §5).
- Note 7: the colours' hours already a booked question of source; the line itself a small hash.

**New and small (a line or a small hash each):**
- Note 17 (the visitor's needs), with package 140 or on its own.
- Note 2's consequence and findings 2 and 3 (a wait that cannot come, the whole list said as the reason, an unbounded wait ashore): package 139's first step.
- Note 1: EXP's stable coast grid, through the ships session as a part of the view's sevenths musts.
- Note 4: the lateen's reef drawn (the ships session).
- Finding 1 (command devolved on an officer ashore): the engine's, small, with 141.
- Finding 12 (the lateen's refusal saying the shift): a line.

**Questions for the owner:**
- Note 14: which events the director should be able to wait for, and whether the floor (139) should have a director's version.
- Note 16: whether the physical boat should replace the systemic boat everywhere.
- Note 18: instruments, boats and refits for sale: whether, and the economy's home.
- Note 19: how much shelter the land gives, and from what source.
- Note 7: whether ships at sea wear colours by the hour at all (with the Perrin reading already booked).
- Note 5: an explainer of the suite's principles, then what to change at stage 2.
- Note 9: the default view after step 9, already owed.
- Note 11's widening: an urgent line on *another* stationed ship easing the clock.
- Which tree made the polacre's save.

**Answers to give now:** note 2 (above), note 9 (not yet: step 9), note 15 (the game did not interrupt; the program checked its own cell), note 8 (thanks).

## 4. Files kept with the lead (not in the repository)

`stamp.py` (stamps of a tree or a commit), `dump.py`, `tr.py`, `standbys.py`, `wholewake.py`, `keys.py`, `kinds.py`, `hullkeys.py`, `peek.py` (reading the saves as data with `python3 -I`); `dumps/*.txt` (each save's acts, inputs and journals with tick and ship's time; `*.tr.txt` each seated station's calls; the directors' stand-by tables); `replay_dump.py`, `replay_boats.py` and `replays/` (the Brest replay on 4c7007dc to tick 56 100: every hull's log, the launch's own log, the loader's parting words); `trees/exp4c` and `trees/expd0` (4c7007dc and d0b0029b from git, `data/` linked to the build's); `exp_tests.log` (EXP's new tests). The saves were read where they lie and not copied.

## 5. The lead's placing of each note and finding (21 December 2026, 22:02 UTC)

Numbers are the carried faults of `docs/dev/CarriedForward-M7.md`, section 4. "The gate" is milestone 8a's. Nothing is launched by being placed here.

**Answered to the owner the same evening:** note 2 (what the two reports are, and why none was ever seen); note 5 (the suite is mostly not unit tests: measured from the timing table, 42 in a hundred tests run in under half a second and cost under one hundredth of the whole, and some 220 tests are six tenths of it; the kinds and the principles as told, for the decision on stage 2 after the gate); note 8; note 9 (not yet: a seat's picture is the old view until the view's step 9, and the default is the owner's word after it); note 15 (the game interrupted none of the eight waits).

**Mended at the gate:** notes 3 and 10, carried fault 161 (the lead's hash 10350184, two readings in, waiting on its whole run).

**Before the gate, with the hands already at work:**
- Note 1, the coast drawn on a grid that moves with her: the view's, with the outside reviewer's stable grid as data (the ships session, asked 21 December).
- Note 4, a lateen's reef drawn: the view's (the ships session).
- Note 7, another ship's colours coming down by the hour: the hour's rule came with the view's step 3 and is not on the trunk, so its mend goes with the view's last step. Ruled by the lead: the lookout's line says the hour ("... hauls down her colours at sunset") and is a routine line, not a notable one that wakes a station; colours hauled down for any other cause stay as they are. Whether ships at sea wear colours by the hour at all stays the booked question of source.
- Note 13, the pilot's boat: carried fault 163's root, with package 134's builder. The evidence here (the boat's course in `_ship_target` and `_keep_company`; the player able to take another ship's pilot by "Accept the pilot" and unable to decline one that kept company) goes to that builder with the outside reviewer's `pilot_client` as data.
- Finding 12, the xebec's refusal of a reef not saying how she shortens: a line, the ships session.
- Finding 8, a hired waterman who never arrived: **carried fault 174**, with the same piece of package 134's builder (the same file and root).

**New carried faults, small, the engine's:**
- Note 17, sleep refused aboard another ship: **carried fault 172**.
- Finding 1, the command devolved on an officer who was ashore: **carried fault 173**.

**With package 139 (the floor of waking), held until after the gate by the owner's word:** note 11, with the owner's own widening in the note ("except on an urgent event on any stationed ship") taken as direction; note 2's consequence and finding 5 (a wait for a report that the waiting station's own seat forbids); finding 2 (the wake names the whole stand-by and not the condition that came); finding 3 (an event wait with no bound, four hours ashore); finding 4 (one grounding woke stations 72 times); finding 9 and note 14 (the director's own stand-bys: events of the world, events by hull, a seat stood down, as the owner's note names them); carried fault 166.

**After the gate:** note 16 (the boats: carried fault 167 for the authority, the wrong lines 11 to 19 listed above as a small hash with it, and the owner's direction in the note that the physical boat be "the standard of any usage of a boat in the game"); note 12 (package 78b); note 20 (package 78a); note 6 (the gold standard, with the rules captains' pass); notes 18 and 19 (things to buy at the ports that sold them; the land's shelter of wind and sea): new features of the owner's, to be proposed as packages in a few lines each; finding 7 (the director's truth of where a person is: the stations' identity, with the outside reviewer's seventh change, whose design is agreed first); finding 10 (the director's channel has no hail); finding 11 (a spare yard cannot be demanded: package 142, the ports' yard).

**Carried faults this triage shows in play:** 164 (finding 6: the director kept from speaking as the Hirondelle's master during the rescue); 163 (note 13); 167 (note 16).

**For package 138's builder, as data:** finding 14, the Brest save parting from its own tree on replay at tick 12 154 to 12 171, a save made on another system.

**Asked of the owner, and answered (21 December, about 22:05 UTC):** finding 13, which build made the polacre's save (its stamp matches no tree the reader tried). The owner: "The polacre was likely on a partial version of the experimental build, with only the shore fixes." A build that was never committed anywhere, which is why no tree matches; nothing in this triage rests on replaying that save, so no finding changes. The two xebec saves are of the experimental version's first carry (4c7007dc), as section 0 has it, and the tartane's of the build as published.
