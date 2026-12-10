# Triage of the owner's thirty-five notes and nine saves (10 December 2026)

A reader's triage for the lead. Nothing was mended. Paths are from TRUNK (dda6d12e) unless marked PILOT. "Read" means traced in the code without running it; "shown" means seen in a save's journal or in a replay.

## 0. The trees, the saves, and how they were read

**Rules stamps** (`freesail/core/world.py:58 fingerprint_of`: every `freesail/**/*.py` and every `data/` file except `data/charts/tiles/`, sha256, the first 16 hex digits). I recomputed it without importing any tree (`tools/stamp.py`), and from git objects for older commits (`tools/stamp_git.py`):

| Tree | Commit | Stamp | Saves that match |
|---|---|---|---|
| PILOT | 6f763af5 | **be70ab6ac5279da5** | all eight `pkg-90-pilot/*.json` |
| TRUNK | dda6d12e | 856a6270cdacdd9a | none |
| STAGED (revtart2) | 56a5bdd9 | cb40e7e5f208a654 | none |
| trunk history | **82be3e20** (28 Nov, 05:54 UTC) | **21c2cfe879f7fc7a** | `other/diana-cruise.json` |

`diana-cruise.json` is **not** the latest trunk. Its stamp is the trunk's from 82be3e20 until the three-decker's engine step 89478745 (28 November) changed it to 0b00d24f…. That is 127 first-parent commits behind dda6d12e, and before packages 129, 133 and the rest. The lead's NOV28 worktree is the tree for it. For each thing it shows, I say whether TRUNK still has it.

**What a save holds.** A save holds the inputs (the owner's orders, the driver's lines, the player's words to the director), the station acts (each model's notes, orders and stand-bys, with the wake lines it was given), the agents' journals for each hull, and the world orders. It does **not** hold the game's log. The log's own lines (refusals, "struck", "opens fire") come only from a replay. Every save was dumped as data with `python3 -I` (`tools/dump.py` → `dumps/*.txt`, each line with its tick and ship's time).

**Replays.** These went through the game's loader only (`freesail/core/replay.py:890 load_report`, with `freesail.api.session.ship_factory`), on PILOT, run as `python3 -P -E` from inside PILOT's checkout (the ship files are resolved relative to it), by `tools/replay_dump.py`, which writes every hull's log to `replays/*.txt`. The machine was shared with two other readers, so the replays were slow. Which replays finished is in §4 at the end.

**PILOT against TRUNK for the faults found.** The files that carry them are byte-identical on PILOT and TRUNK: `world/signalling.py`, `world/signals.py`, `orders/gunnery.py`, `combat/action.py`, `combat/far_action.py`, `combat/morale.py`, `agents/tools.py`, `agents/pictures.py`, `world/movement.py`, `world/orders.py`, `world/people.py`, `orders/people.py`, `orders/port.py` and `client/instruments.js`. `world/dealings.py` differs by 12 diff lines and `api/queries.py` by 41, neither in the lines cited. So what the pilot saves show of the game, and not of the viewer, TRUNK still does, unless said otherwise.

**The known material, read before triage.** All of `docs/dev/CarriedForward-M7.md`. The packages table of `docs/dev/M7-WorkPackages.md`. In PILOT, `docs/design/Report-Package90-Viewer.md` from line 5030 (the combined pilot, the rulings V-g2 to V-g34, the real build's steps 1 to 13, the open faults), the V-g36 and V-g37 sections, and `Decisions-Package90-2026-11.md`. **V-g35, V-g38 and V-g39 are not in PILOT's docs.** They may sit on the package's own branch. I could not check the owner's live words in them.

---

## 1. The thirty-five notes

### Note 1: the director's words to the player aboard another ship go to the original ship's log
- **What it is:** a fault. A `say as` line spoken to the player while the player is aboard another hull is written to the player's own ship's log, which the player's prompt no longer shows.
- **Evidence (shown), `other/diana-cruise.json`:** the player boards the Vénus and goes to her cabin. At 37040 (15:17) the player says "Say to Capitaine Hamelin Monsieur Hamelin, I presume? …". At 37055 the director's world order is `say as Capitaine Hamelin: "Hamelin, yes, and you'll be Moreno…"`, and its result claims "it reached the ship the player is aboard (the Vénus)". At 37089 the player asks: "Did you just respond to me in game? I received no message in the log in this case." The director tries again at 37148, and at 37161 notes: *"FLAW for the developer: 'say as' a person aboard another ship (the Vénus) writes the line to the followed-before ship's (Diana's) log, not to the ship where it's spoken and where the player now stands"*. At 37310 the director relays the words by hand: "(Relaying again, since his words still go to the Diana's log while you're in his cabin.)"
- **Where it lives (read):** `freesail/world/orders.py:622 apply` runs channel `say` as `_say_as(world, body)` on the World (the player's own first hull). `_say_as` (`orders.py:2960`) calls `world.record(... PERSON_SPOKE_KIND, line ...)` (about line 3021) on that same World whatever `person.hull` is. Only the `knowledge.said_at(world, person)` spot data names the other hull. The followed prompt reads the Vénus's log, so the line never shows. The world order's result words ("it reached the ship the player is aboard") are judged from the person's hull (`orders.py` about 380-400), so the director was told something untrue.
- **TRUNK still:** yes, by read. `_say_as` is byte-identical on NOV28 and TRUNK (diffed). I did not replay it on TRUNK.
- **Already known?** Package 120 (merged) made a director's `say as` for an unheld station reach the player's log. This is a new case of it: the player off his own hull. It also belongs with package 97 (the hull façade's readers audited, closed), whose class of fault it is.
- **Size and risk:** a rule of one file (the record written on the person's hull, as `aboard` orders do through `_on_hull_words`), plus a test. It touches the log digest of any save that used it. It does not touch a model's seat directly, but the result words the director is told must also be made true.
- **Whose:** the director's world orders (engine, `world/orders.py`).

### Note 2: the mizzen topgallant staysail drawn convex to windward when trimmed for downwind
- **What it is:** a fault of the drawing (the viewer).
- **Evidence:** not in the saves; a save carries no picture. The owner's eye only.
- **Where it lives (read, not traced):** the staysail's belly is laid in `client/projection.js` (the sail projection; the same skeleton feeds PILOT's `client/shipgl.js`). The likely cause is the belly's side taken from the sheet's side or the yard's brace, where a staysail sheeted to leeward on a run has its clew across the stay. Untraced.
- **Pilot plans it?** No. The presentation's open faults and the real build's steps do not name a staysail's belly. Step 6 ("the sails held … moved into the projection's belly for both views") is the nearest.
- **Size and risk:** small, the viewer only. It moves the picture tests' pins for any pose with that sail.
- **Whose:** the viewer (the ships' session).

### Note 3: the WebGL viewer should keep a hover tool-tip naming each part
- **What it is:** a gap in the pilot against today's view. The SVG view names parts under the pointer (each figure carries `words`, `client/projection.js`, e.g. line 4651).
- **Evidence:** not in the saves.
- **Where it lives:** PILOT `client/shipgl.js`, which draws figures with no pick.
- **Pilot plans it?** **Yes.** Real build step 1: "the words under the pointer, by the pass of figure numbers the pilot already draws".
- **Size and risk:** the viewer only, already sized in step 1.
- **Whose:** the viewer.

### Note 4: a sleep overlay; the chart stops updating while asleep
- **What it is:** a new feature (the overlay) and a fault of knowledge (the chart and views go on updating for a sleeping player).
- **Evidence:** not in the saves. The same family as note 29 (shown by read below).
- **Where it lives (read):** the snapshot is served whatever the player's senses. `freesail/api/queries.py:204 knowledge_block` sends `place` and `hidden` rows, and the client greys some readouts (`client/instruments.js:112 renderKnowledge`). Neither the chart (`client/map.js`) nor the ship view reads `knowledge` to stop drawing. `freesail/world/knowledge.py:1359 ASLEEP_WORDS` ("nothing is read until you are woken") is the model side's rule.
- **Pilot plans it?** No. V-g32 (the night eye) is about night light, not sleep.
- **Already known?** **Package 99 (the views under the knowledge rule)**, booked 2026-11-09 and **held by the owner**. Its design (the chart and the ship view show what the person knows) covers the chart's half. The overlay is new.
- **Size and risk:** the overlay is small (client). The chart freeze is package 99's design and touches what the player is served. Not a model's seat.
- **Whose:** the viewer, and the engine's snapshot (`api/queries.py`).

### Note 5: a "primed" picture for a model ("the view at the next shot fired")
- **What it is:** a new feature for the model stations' picture tool.
- **Evidence:** not in the saves. Models did use `ship_view` and `chart` often: diana-out-of-cartagena's officer of the watch, at 48727 and 50905, describes pictures at length.
- **Where it lives:** `freesail/agents/tools.py:1490 ship_view` → `freesail/agents/pictures.py:273 paint`, painted at once by the player's open page (`freesail/ui/server.py:1041`). A primed picture needs an event hook in the harness (the stand-by's event list, `freesail/agents/harness.py`) and a picture taken at the event's tick, then delivered at the next sample.
- **Pilot plans it?** No. Step 10 lists the tool's arguments (facing, height, zoom, coast and ships shown, light). It does not list a deferred trigger.
- **Size and risk:** a system across two (the harness and pictures). It touches what a model's seat is served, which makes it heavy. It depends on note 18's mend (whose picture it is).
- **Whose:** the model stations' harness, with the viewer.

### Note 6: picture flags (focused on a mark; from the deck at head height with a facing; zoom at period glass magnification)
- **What it is:** a new feature, partly planned.
- **Evidence:** not in the saves.
- **Where it lives:** `freesail/agents/pictures.py:210 facing_of` takes the facing only. The painter request in `freesail/ui/server.py:1041` carries `view`, `facing`, `span`.
- **Pilot plans it?** **Partly.** Step 10 proposes a facing, a height, a zoom, the coast and the ships shown, and the light. "Focused on a named mark" and "from the deck at head height" are not named. "Zoom at the period's lens magnification" is not stated.
- **Size and risk:** the harness tool's schema plus the viewer. It touches what a model is served, so it is under the parity rule (step 8). Note 18 must be mended first.
- **Whose:** the viewer and the harness.

### Note 7: a quarterdeck camera for the browser viewer (fixed pan, spyglass zoom on the wheel)
- **What it is:** a new feature for the viewer.
- **Evidence:** not in the saves.
- **Pilot plans it?** No. Step 12 is the orbit (touch, keeping the eye out of her rig). There is no eye on deck.
- **Size and risk:** the viewer only. The spyglass would draw what the glass gives (`world/lookout.py` `glass_on`), and so falls under step 8's "never her position" and the parity rule.
- **Whose:** the viewer.

### Note 8: an "action camera" for models (pictures every few seconds for a period)
- **What it is:** a new feature, put as a question of cost ("a judgeable tradeoff").
- **Evidence:** not in the saves.
- **Where it lives:** the harness (a sampled series of `ship_view` results) and the painter.
- **Pilot plans it?** No.
- **Size and risk:** heavy for a model's seat (context size, the clock held at 1x while it runs; see the `driver.pace` lines in every save, e.g. v3-1 at 117: "The clock has been held at 1x for the captain of Renard for 120 real seconds"). It is a design to be decided first.
- **Whose:** the harness, with the viewer.

### Note 9: the enemy's smoke moves up and down with the player's ship's roll
- **What it is:** a fault of the viewer (the pilot).
- **Evidence:** not in the saves.
- **Where it lives (read, PILOT):** `client/shipgl.js:1373 smokeOf(rounds, t, heel, drift)`. The puffs are placed "in her own axes" (heeled by `heel`) and drawn with her motion. The seaway's roll (`shipgl.js:3047`, `rollRad`) is applied to her frame, so a ship in sight's smoke, carried in that frame, rides the player's roll.
- **Pilot plans it?** **Yes, in substance.** Step 4: "the smoke's puffs placed on the graphics card and left in the world's frame as she turns". The roll is not named; the mend should say it is included.
- **Size and risk:** the viewer only.
- **Whose:** the viewer.

### Note 10: a prize captain should understand the signals of his own nation
- **What it is:** a fault.
- **Evidence (shown), `pkg-90-pilot/diana-out-of-cartagena.json`:** Mr Sancho, a Spanish officer seated as the prize master of the captured British Speedy (`ship-5`, seated at 33403). At 36652 his note says: *"Diana a mile ahead N by W, making two-flag signal (probably 83 close; we can't read their book)."* At 49167: *"Diana hove to E 8 cables, making a two-flag signal (not our book; guess 83 close or 59 station)"*. The Diana's officer had listed the Spanish signals for the prize convoy at 33476.
- **Where it lives (read):** `freesail/world/signals.py:479 books_for(world)` returns the books of "this World's ship, by her nation" (`own_nation`, `signals.py:484`: `dealings.ship_nation`). `freesail/world/lookout.py:873` passes them to `read_flying`, where `can_read` (`signals.py:1058-1061`) is the sender's root among the reader's root and the `held_books`. A prize keeps her captured nation's books, so her new people cannot read their own.
- **Already known?** Not as such. It is near carried fault 44's last clause and package 124 (a privateer's or a merchantman's own people), both about whose papers a hull carries.
- **Size and risk:** a rule of one or two files: the reader's books from the people in possession, or the prize master's nation added to `held_books`. A model's seat reads these lines, so the change shows in what it is served.
- **Whose:** the engine (signals).

### Note 11: repair and the yards; new spars could not be had
- **What it is:** a fault (one order cannot be given at all) and a gap (what a yard holds).
- **Evidence (shown by replay on PILOT, `three-decker-encounter.json`), at Falmouth:**
  - 33625: "'request a new royal mast' is not an order this ship understands".
  - 34637: "The yard at Falmouth has no new royal mast; it supplies topmast, topgallant_mast, yard, suit of sails, cordage, water, provisions." The same for "new mizzen mast" (34647).
  - 34686: "Demand 10 yards" → "The yard at Falmouth has no yards". 34694: "Demand 10 yard" → **"The yard at Falmouth has no ; it supplies …"** (an empty item).
  - 34696, 34717, 34746, 34751: "Demand a yard", "Demand a yard from the yard", "Demand an yard", "Demand of the yard a yard" → **"Demand what? Say 'demand a topmast from the yard'."**
  - 34725: "Demand a new yard" → "has no new". 34755: "… a new topmast" → "has no new topmast".
  - 34760, at last: "Demand of the yard a topmast" → **"a spare topmast costs £40 and the purse holds nothing."** The King's ship's purse is empty and the chandlers want cash.
- **Where it lives (read; the yard case is certain from the code):**
  - `freesail/orders/port.py:381`: `words = re.sub(r"\b(from|the|yard|chandlers|a|an|spare)\b", " ", rest.lower())`. This strips the word **yard** before the item is looked up. **`demand a yard` becomes "Demand what?" and can never succeed**, though Falmouth's list has a `yard` item (`data/ports/falmouth.yaml:102-111`).
  - "new" and "of" are not stripped either, so "demand a new topmast" looks for "new topmast".
  - `freesail/world/dealings.py:2396 demand` → `port.dockyard.find`. Falmouth is "chandlers" with topmast, topgallant_mast, yard, suit of sails, cordage, water and provisions. It has no lower mast, no royal mast, no bowsprit. A three-decker that has lost her mizzen has nowhere to get one there, and the refusal's list does not say where.
  - "request" is not a verb.
  - No order asks the yard to send a spar *to* the ship or to do the work alongside: the "new yards" the owner meant.
- **Already known?** Carried section 7's ruling: "A ship with no spare of the spar she has lost sails on without it until a yard refits her". So refitting at a yard is the intended road, and this is where it breaks.
- **Size and risk:** the `yard` word is one line plus a test. What a yard holds is data per port. A refit by the yard is a system (the yard's job, time and cost against the ship's spars). Not a model's seat.
- **Whose:** the engine (ports).

### Note 12: one gunport of the Purísima Concepción stays open after the guns are secured
- **What it is:** a fault of the viewer's rule for a port.
- **Evidence (shown by replay on PILOT, `three-decker-encounter.json` to tick 86400):**
  - At 1055 (10:17): "No. 13 starboard gun of the middle deck is dismounted by a shot, the carriage knocked to pieces."
  - The owner gave "secure the guns" three times. At 85121: "'Secure the guns' will follow 'come to anchor'". At 86048: "The guns are secured (111 of them loaded)". At 86312 the same after "run in the guns". She carries 112 guns.
  - At the end exactly one gun of 112 is not secured: `gun.middle.13.starboard`, `dismounted: True`, `serves: False` (the replay's gun list in `replays/three-decker.pilot.txt`).
- **Where it lives (shown, PILOT and TRUNK alike):**
  - `freesail/api/viewer_guns.py:486 state_word` serves a dismounted gun as "dismounted".
  - `client/projection.js:4620 portOpen` draws a port open unless its gun is "secured" or shut by the sea, and by its own docstring counts a gun "off its carriage" as open.
  - So the port of a dismounted gun stays open forever. Whether such a port is closed by her people when the guns are secured (most likely; her lid is not hurt), or drawn open as a mark of the damage, is a judgement. The likely mend is that a dismounted gun's port is shut once the guns are secured.
- **Already known?** Not carried. Not in the pilot's open faults. Fault 47's booked "ports shut by order" is near it.
- **Size and risk:** small, the viewer's rule (and the same rule in PILOT's `shipgl.js`, which uses the skeleton's ports). It moves picture pins only for a ship with a gun dismounted.
- **Whose:** the viewer (the ships' session).

### Note 13: convoys and signals; following a leader, forming line; whom to engage; ships engaging their own nation or friends
- **What it is:** a fault (friend fired on) and a gap and a design matter (convoy and line handling, when to fight or flee).
- **Evidence (shown by replay on PILOT, the saves' own tree; both saves are rules captains only, no model seated):**
  - **`small-convoy-encounter-v2-2.json`: the two British consorts held the player's own ship an enemy for four and a half hours and then fought her.**
    - At 120 (05:02) the Robin and the Lynx each made the private signal. The player's log shows only "The frigate makes the private signal: a blue flag at the mizen topmast head." (notable). Nothing says an answer is due or how long the player has.
    - The player answered at 501 ("answer the private signal"); the reply was up at 571.
    - At **420 (05:07)**, the logs of both the Robin and the Lynx say: *"! The razee makes no answer to the private signal: a man of war under false colours, an enemy."*
    - At 480: *"Captain Moore: engaging (in company with the Indefatigable); his book 'engaging' loaded"*. The Lynx's Captain Munro says the same. Each is "in company with" the very ship he has just judged an enemy.
    - At 600 the Robin's log reads *"The razee makes a reply: a chequered flag … with the ensign at the ensign staff"*, the right reply. **The judgement is never revisited.** Through the morning the Robin answers the razee's signals (No. 140 at 300, No. 48 at 2160, No. 140 at 4380) while her captain stays "engaging" her.
    - At 16080: "By the captain, engaging: engaging her to starboard". At 16320: "By standing order 'open fire': firing as they bear". At 16380: "Four shot at a razee". The player's log at 16321: "A frigate opens fire on us at 3 cables." The player fought back, grappled the Robin (18516) and took possession. The Robin's musketry killed Mr Pearce (18443). Captain Moore: "struck" at 18420.
  - **`small-convoy-encounter-v2.json`: the two British consorts fought each other.**
    - At 420 the Robin's log says *"The brig-sloop of war makes no answer to the private signal: a man of war under false colours, an enemy."* That is the Lynx, her consort.
    - The Robin goes "engaging" at 480. At 1302 her log reads "A brig-sloop of war opens fire on us at 3 cables".
    - At 2460 the Robin's log reads "A brig-sloop of war has struck her colours!", then "Captain Moore: taking possession", then "taking possession of her (she has struck)" at 2700. The player's log at 2400: "A brig-sloop of war has struck her colours!"
    - Why the answers were late (shown, v2-2's Robin at 360): *"'Make the signal' will follow 'heave to', which the hands are still at (a chequered flag …)"*. A rules captain's reply to the private signal is queued behind other work (note 20), and the five-minute wait runs out.
  - `small-convoy-encounter-v3.1-1.json`: the Lynx's captain (a model) records at 28500 the gunnery mark "that for a breath laid our guns on the word 'razee' — the commodore's own ship". That is the model's own mis-mark, through `engage` naming by kind (see note 22's resolver).
  - PILOT's V-g10: in the pilot's scratch scenario "The scratch scenario's merchant brig, given a cruiser's errand, fired on the frigate; the game's accepting that without remark is noted for the lead."
- **Where it lives (read):**
  - The rules captain's enemy is `world/captains.py` `Captain._is_enemy`. Its stimuli, by `gunnery.py:649`'s docstring: "her colours at war with his nation, her shot at him, the private signal or the hail". `freesail/world/relations.py` holds `R.MARK` and `R.still`.
  - **The cause, shown and read:** `freesail/world/signalling.py` `_judge_challenges` (about line 619 on). Each challenge is judged once against `books.answer_wait_s` (300 s, `freesail/world/signals.py:445`) counted from the flags' breaking out. A challenge with a `verdict` is skipped forever after (`if … c.get("verdict"): continue`). "No answer" to one's **own** colours from a man-of-war's rig gives `enemy = True` ("a man of war under false colours", about line 693). `recognise(cap, sid, …, enemy)` then makes her the captain's enemy. Nothing later clears it:
    - not a right reply seen afterwards;
    - not the company (`under_the_orders_of`, "in company with the Indefatigable" in his own state line);
    - not her signals read and answered;
    - not her hail ("His Majesty's ship Robin" answered at 84);
    - not her pendant and British colours made out at 120.
  - The player is never told the clock is running.
  - And the rules captain's own reply waits behind any all-hands work (note 20), so consorts fail each other.
- **Already known?** Package 72 (the squadron, station keeping) and 88 (the captain's pass) built this. Carried faults 19, 55, 57, 64 and 65 are the convoy's and the privateer's. Fault 64 is the commodore who does not shorten sail for his slowest. None is "friends fired on". V-g10 is the pilot's sighting of the same.
- **Size and risk:** the friend-fire fault is a rule of one or two files and should be its own small, early package:
  - a judgement revisited when a right reply is later seen;
  - a ship of one's own company or squadron never judged by the private signal alone;
  - the reply to a challenge not queued behind other work;
  - the player told on the log that a challenge awaits an answer.
  
  It moves any pinned day where a challenge is now late (the convoy's truths 7-152 and 7-153 are to be checked). The convoy, the line and "when to fight or flee" are a design and a system across `world/captains.py`, `world/squadrons.py`, `world/relations.py` and `world/signals.py`: heavy, and for the owner's ruling. Both touch what a model's seat is told of friend and foe: the `signal.private_judged` line is served to the stations.
- **Whose:** the engine (the rules captains and relations), the director (who sets the scenarios' `under_the_orders_of`).

### Note 14: after colours were struck, musketry seemed to continue
- **What it is:** a fault.
- **Evidence:** the save is not named. The marines were ordered to fire by volley in v3-1 (3428, `The marines fire by volley`, before the player's own strike at about 3607) and in v3.1-1 (6516, before the corvette struck at 6847). Neither strike could be seen by replay: v3-1's replay diverged from play before its strike (§4), and v3.1-1 (39,560 ticks, five stations) was not replayed. Not reproduced; the cause is certain by read.
- **Where it lives (read, both ways round):**
  - Her own colours struck: `freesail/combat/action.py:500 strike()` sets the battery to `FireMode.HOLD` and empties its word and single guns. **It does not touch `ship.extra["musketry"]`** (the `Musketry` object of `freesail/combat/small_arms.py`). The marines' and small arms' modes stay as they were.
  - The enemy struck: `action.py:559 _watch_struck` holds the battery when its target is the struck ship, and **does not hold the musketry** either.
  - By contrast, `_watch_changed_hands` (`action.py:577` on) does hold the musketry (`m.mode = "hold"; m.small_arms_mode = "hold"`). The struck path simply lacks the same three lines.
- **Already known?** No. Package 70 (the strike) and package 73 (the fight on deck) built the two halves.
- **Size and risk:** small, one file and two places, with a truth each way. Rules captains are touched only in that their marines fall silent too.
- **Whose:** the engine (combat).

### Note 15: models sleeping through events, or a wrong stand-by choice; "a false-alarm wake is better than a slept-through event"
- **What it is:** a matter of design with faults inside it.
- **Evidence (shown):**
  - Note 21's Robin, v3-1: she stood by at 2732 (00:45:32) "until the enemy opens fire, or she opens fire, or a signal read, or a sail within hail, or a bearing steady and closing, or a report". She slept through the whole 64-against-razee fight at four to six cables, and was woken at 3540 only by "A signal read".
  - Note 19's officer of the watch, v3-1: sent for at 449, and woken only by the player's word at 534.
  - v3-1 Chevalier's second officer at 21379: *"The world has turned while I stood by — the razee was the Indefatigable herself; she is taken in possession…"*.
  - Robin at 25332: *"Noon — and the world has moved while I stood by"*.
- **Where it lives (read):** the stand-by's events are words the model picks from the registry (`freesail/api/action_readings.py:687-717`, `api/signal_readings.py`, `api/prize_readings.py:296`, `api/readings.py`). Each event is bound to one log kind on **her own** hull's log: "the enemy opens fire" = `action.fired_at`, written only when a shot comes at *her* (`combat/action.py:243 _fired_on`). There is no event, and no line, for a fight between two other ships near her (see note 21). Urgent lines wake a station only if the model put "an urgent event" in its list. The Robin did not.
- **Already known?** Not as a carried fault. Package 37 and the stand-by's design.
- **Size and risk:** heavy. It decides when a model's seat is woken, and every model station's day turns on it. The owner's principle suggests a floor every stand-by gets whatever the model names: an urgent line on her own log; a fight in sight (once note 21's line exists); her own person sent for or arrived (note 19); the deck given or taken; her captain hurt or below. The harness, `freesail/agents/harness.py` (the stand-by and its events).
- **Whose:** the model stations' harness.

### Note 16: rescue of a foundered ship's people by the nearest ship
- **What it is:** a new feature (with a rules captain's duty).
- **Evidence (shown, the case that wanted it):** `small-convoy-encounter-v3.1-1.json`. The French Renard, struck and taken by the Lynx's prize crew under Mr Ward, foundered at about 07:00. The Indefatigable's officer at 8104: "the Renard went down under us at about seven o'clock, on her beam ends, before the boat was halfway across. There was nothing to find". At 28096 Captain Munro: "Mr Ward and his five-and-twenty with the Renard". The French captain, captive aboard her, had begged at 7016: *"say to Mr Ward: Sir — you have a sinking ship under you … The pumps are manned by nobody; she takes 860 tons the hour"* (see §2, item 3: the prize crew never pumped).
- **Where it lives:** `freesail/world/water.py:540 _founder`, `:607 _hold_foundered`. Nothing hands a foundered ship's people to boats or to a ship near her. Prisoners and parole: `world/prizes.py`, `world/prize_court.py`.
- **Already known?** No.
- **Size and risk:** a system across several (water, boats, people moved between hulls, the rules captain's duty, stations carried to the saving ship). It touches seats when a station is aboard the foundering ship, and replays (people moved). Medium to heavy.
- **Whose:** the engine (world, people, the rules captains).

### Note 17: a general pass on the rules-based captains (combat, self-preservation near shores, groups)
- **What it is:** a matter of design: a package to be booked, "a Fable package pass".
- **Evidence:** besides note 13, the saves show:
  - The Robin as a rules captain firing on the player (v2-2).
  - The prize crew not pumping a sinking prize (v3.1-1, §2).
  - "A frigate opens fire on us" when she should have been in company.
- **Already known?** Largely. Carried faults 19, 25, 26, 44, 50, 53, 55, 56, 57, 62, 64 and 65 are "the captains'; for the world that moves". Fault 56 (the frigate put ashore on fifteen of twenty-seven gale days) is the self-preservation near shores the owner names. The owner's own measure of 4 December holds ("good enough … perfection or all edge cases not necessarily needing to be covered").
- **Size and risk:** heavy. It touches every pinned day of the captains' trials (package 128's third step must come first or beside it). No model seat.
- **Whose:** the engine (the rules captains).

### Note 18: models on other ships can see the player's chart
- **What it is:** a fault of the heaviest kind: a model of the enemy is served the player's information.
- **Evidence (shown), `small-convoy-encounter-v3-1.json`, from the transcripts in the save:**
  - The French Chevalier's captain (enemy, seated at tick 0) called `chart {"span": "passage"}` at tick 0, then `chart {"span": "harbour"}`, and wrote: *"The chart has revealed several sail close aboard that were absent from the first lookout report."*
  - The French Renard's captain called `chart {"span": "whole"}` at tick 0 and noted: *"The whole-chart drawing carried odd annotations (texts of "Sail ho!" sightings) that belong to the plan layer, not to my immediate sea."*
  - `small-convoy-encounter-v3.1-1.json` at tick 10, the Lynx's captain: *"There are three sail close about us on the chart, though the first reading has not yet caught them."*
  - Each of those pictures is recorded as `shown`, with an id, in the station's transcript.
- **Where it lives (read; the path is certain):**
  - `freesail/agents/tools.py:1474 chart(world, station, span)` and `:1490 ship_view` call `_picture(world, …)` (`:1451`) → `freesail/agents/pictures.py:273 paint(world, view, facing, span)`.
  - `paint` takes the painter by `painter_of(world)` (`:204`), which is keyed by `world_of(world)`: **the root World, one painter for every hull**.
  - The painter is the browser server's easel (`freesail/ui/server.py:1041 paint`, set at `:1571` as `pictures.set_painter(driver.world, easel)`). It emits `{"type": "picture", "view", "facing", "span"}` to **the player's open page** and returns what that page draws.
  - No hull is passed. So any station on any hull, the enemy's included, gets a picture of **the player's chart** (her reckoning, her track, her sightings' marks, her pencil) or **the player's ship seen from the facing asked**. Meanwhile the `readings` beside the picture (`tools.py:1461`, `readings_words(world)`) are the asking hull's own, so the words and the picture disagree.
  - `chart()` checks the asker's place (`knowledge.thing_elsewhere`) but not the asker's ship.
  - The same holds in PILOT. Its `&picture=pilot` draws the page's own ship and scene.
- **What leaks to whom:** to every model at a station of another hull, friend or enemy, on any request: the player's chart (her place by account, her track, the strangers she has made out, her pencil marks), and the player's ship as drawn (her sails, her guns run out, her damage, and in PILOT the ships in sight and the coast). A hull's own chart and view are never served to it.
- **Already known?** Not as a fault. PILOT's real build step 8 ("the parity rule", "never her position") and V-g15 to V-g17 are about what the *view* shows. They do not cover whose page paints another hull's picture. Package 65 (the place's knowledge) gates by place, not by hull.
- **Size and risk:** the immediate mend is small and must come first: refuse, or answer in words, a picture to any station whose hull is not the hull the page shows. The proper mend (a hull's own picture, by a page or a hidden browser kept by the server for the stations; step 10's "the grander step") is a system. It touches what every seat is served.
- **Whose:** the harness (`agents/tools.py`, `agents/pictures.py`) and the server (`ui/server.py`); the viewer for the proper mend.

### Note 19: sending for a station should wake it on arrival, or tell it and let it choose
- **What it is:** a fault (not woken) and a design choice (told, then chooses).
- **Evidence (shown), `small-convoy-encounter-v3-1.json`:**
  - The officer of the watch (a model) stood by at 406: "Standing by until a sail made out, or a stranger's colours made out, or a wind shift, or an urgent event."
  - The owner at 433 to 449: "Call for the officer", "the officer", "The people", "Call for Mr Pearce", "Send for Mr Pearce".
  - The station was next sampled at 534: "A word from the captain; the officer of the watch is sampled again". That was 85 s later, and only because the owner spoke to him ("say to Mr Pearce Here you are, sir, …" at 533). He then found himself in the cabin: "I am below with the captain".
- **Where it lives (read):** `freesail/orders/people.py:90` returns `person.sent_for`. The arrival is `person.came`, recorded at **ROUTINE** severity (`freesail/world/people.py:1754`). Neither is an event that ends a stand-by unless the model named it. `harness.py:5317 PLACE_KINDS` uses these kinds only for the line's "since".
- **Already known?** No.
- **Size and risk:** small for the wake (the station's own person sent for, and arrived, always ends its stand-by). The "told and chooses when" form is a design. It is about how a seat is woken, so it is heavy to get right; see note 15's floor.
- **Whose:** the harness.

### Note 20: order queuing; which orders must queue
- **What it is:** a matter of design with faults inside it.
- **Evidence (shown):** `small-convoy-encounter-v3-1.json`:
  - 1215: "say to the officer I must belay all to get the answer to the private signal out now…".
  - 1225: the officer: "The reply is queued twice … both waiting behind the clearing for action".
  - The Chevalier's captain at 1777: "The renewed signal is queued behind clearing for action".
  - The Lynx's captain at 3736: "The answer is queued behind the tack".
  - A private signal's answer delayed behind clearing for action is how a friend comes to be fired on (note 13).
  - The plugging of holes one at a time: v3-1 at 6101, "your original order was only for the holes present at the time, and a reorder shows we have a lot more".
- **Where it lives (read):** `data/evolutions/clear_for_action.yaml:25` `crew: {hands: all …}`. `data/evolutions/make_signal.yaml` wants 3 hands (afterguard, quarterdeck). `freesail/evolutions/runner.py` (head docstring about line 54: "An evolution whose file says `hands: all`…") makes any later work wait behind an all-hands evolution. The plugging is `data/evolutions/plug_shot_hole.yaml` per hole.
- **Already known?** Carried faults 1, 9, 20 and 31 (the queue's words), package 127 (words and waits), and package 133's principle (section 7: "work the ship needs to answer her helm … is given hands before the setting of sail not yet begun"). Signals, and the clearing's own all-hands claim, were not in it.
- **Size and risk:** a system: the runner's rule for who may run beside an all-hands evolution. It moves every recorded passage that clears for action. It touches the rules captains (they clear and signal too) and what a seat is told. Medium to heavy; measure first.
- **Whose:** the engine (evolutions).

### Note 21: a captain reported "no shots fired" after fifteen minutes of broadsides in clear view (V3-1)
- **What it is:** a fault: a model was told nothing of a fight it could see.
- **Evidence (shown), `small-convoy-encounter-v3-1.json`:**
  - The fight: the Chevalier (64) opened on the Indefatigable at 4 cables at about 3120 (05:52; the player's officer at 3184, "THE ACTION IS ON"). She fired broadsides at 3240, 3300, 3480, 3540 and 3600 ("Shot from a sixty-four: seven shot through the side…"). The Indefatigable had fired on the corvette from about 05:47. The colours came down at about 3600 (06:00).
  - The Robin (British frigate, a model captain): stood by at **2732** (00:45:32) "until the enemy opens fire, or she opens fire, or a signal read, or a sail within hail, or a bearing steady and closing, or a report". Woken at **3540** (00:59:00) by "A signal read". She positioned herself at 3588: "French 64 close on our larboard bow (SE by S, four cables, wearing) … Indefatigable SE by E five cables." She had nothing in her sample about firing.
  - At 3735 (06:01) her note says: *"The Indefatigable has struck her colours to the French 64 — no gun fired that I saw"*, and her journal says *"our commodore has struck her colours to the French sixty-four, without a gun fired that I have seen"*.
  - Who decided: nobody; the game told the Robin nothing. The Robin's captain is model moonshotai/kimi-k3.1-pro or z-ai/glm-5.3 (the hulls' seats; the Robin's model's name is in its `seated` act). What it had been told: the lookout's positions and the signals, no line of gunfire.
  - The Renard's captain at 3695 also wrote "not to us, for we never fired", which was true of her.
- **Replayed on PILOT (the save's own tree; faithful to play until about 3333, see §4):** the Robin's own log from 2700 to 3700 has the lookout's glass on the 64 and the razee every few minutes ("The glass on the sixty-four right ahead: under way on the starboard tack" at 3120; "The glass on the razee on the larboard bow" at 3360). It has **not one line of gunfire**. Meanwhile the player's log has "Two shot at a corvette" from 2820, "22 shot at a corvette" at 3060, "! A sixty-four opens fire on us at 4 cables" at 3179, and "Shot from a sixty-four…" at 3180, 3240 and 3300. This is shown: the game never told the Robin.
- **Where it lives (read):**
  - Near fire is written only on the shooter's and the target's logs: `freesail/combat/action.py:243 _fired_on` (`action.fired_at` "opens fire on us", on the target's World), and the hits.
  - The far round's "The sound of guns … an action off the horizon" (`freesail/combat/far_action.py:490 _guns_heard`) is for **the player's ship only** (`players.position`). It returns early if one of the pair is the player's ("our own action is our own log's"), and it serves far rounds only.
  - **No line, on any third hull's log, says that two ships within sight are firing**: no sound of guns, no smoke, no flashes. Nor does any stand-by event exist for it ("the sound of guns", `api/prize_readings.py:296`, is bound to `action.guns_heard`, the far line).
  - So a model on a third ship four cables off learns of a fight only from a strike line ("A razee has struck her colours", which woke the Robin at 3660).
  - The lookout's sighting of a stranger may carry "guns run out" (V-g15 notes the view does). That is not a firing.
- **Already known?** No. PILOT's step 4 (each round's moment served) and V-g16's parity rule touch the same need from the viewer's side.
- **Size and risk:** a rule for the lookout (a line per pair firing within sight or hearing, once a minute or so, by day and by night, on each crewed hull's log; "the sound of guns" for a fight out of sight). Plus a stand-by event, and the floor in note 15. It touches what every seat is served, and every pinned day with a fight where a third crewed hull is present, which moves digests. Medium, and heavy to get right.
- **Whose:** the engine (the lookout and combat) and the harness (the event).

### Note 22: "sixty-four" not read for engage; "ship of the line" read as the nearby frigate
- **What it is:** a fault.
- **Evidence (shown, inputs), `small-convoy-encounter-v2.json`:** at 8865 to 8951 (02:27 to 02:29): "engage a ship of the line", "strike the mark", "cease firing", "engage a sixty four", "engage a sixty-four", "engage the sixty four on the larboard bow", "… on both sides", "engage the sixty-four on both sides", "engage a sixty-four on both sides", "engage sixty-four on both sides", "engage a ship of the line on both sides", "cease firing", "the mark". The same again in v3-1 at 2784 to 2833 and 3101 to 3113 ("Engage the ship of the line", "Engage the sixty-four", "Engage the enemy", "Engage her", "Engage chevalier").
- **Replayed on PILOT (v2), the game's answers:**
  - 8865 `engage a ship of the line` → *"Engage a corvette on both sides: the guns to fire as they bear."* At 8959 `the mark` → *"The mark: a corvette, 2.5 cables on the starboard quarter, struck."* So "ship of the line" took a **struck** corvette.
  - 8890 to 8942, every spelling → *"Order not carried out ('engage a sixty-four'): No sail in sight answers to 'a sixty four'; in sight: a corvette, a frigate, a sixty-four."* The refusal lists "a sixty-four" as in sight while refusing it.
  - 8908 `engage the sixty four on the larboard bow` → *"Engage her to which side?"* (the "on the larboard bow" read as a side).
  - 8951 `engage a ship of the line on both sides` → *"She has a corvette for her mark on both sides"*.
  - 9283 `engage her` → *"Engage a sixty-four on both sides: the mark a sixty-four."*, which worked.
- **Where it lives (read):** `freesail/orders/gunnery.py:613 _mark(ship, words)`.
  - It takes the lookout's items nearest first. It strips one leading "the " or "a ". For each item it builds `names` = {id, the lookout's `known` words, `v.name`, `v.kind` without "a ", `v.what` without "a "}. It returns the **first** item where `want in names or any(n and (want in n or n in want) for n in names if len(n) > 2)`.
  - "ship of the line": a frigate's kind or rig word "ship" is inside "ship of the line" (`n in want`). The nearest frigate matches first. **This is shown by the code.**
  - "sixty-four" (shown): the grammar hands `_mark` the words with the hyphen gone ("a sixty four", as the refusal quotes). The leading "a " strip does not then apply to what is compared, and the names hold "sixty-four" with its hyphen. No substring meets in either direction. The refusal names the ship it refused.
  - A struck ship can be taken as the mark by name. `_mark` does not apply `R.MARK` ("may fight") as `_enemy_to_engage` does for "her".
  - **Package 95's one resolver** (`freesail/world/lookout.py:1490 sail_named`: the kind, the quarter, the bearing, the distance, the closer on ambiguity) serves `the glass on`, `make out`, the hail, `bearing of` and `pull for`, **but not `engage`**. `_mark` is its own older matcher.
- **Already known?** Package 95 closed (2026-11-06) without `engage` among its orders. Not carried.
- **Size and risk:** small to medium: `_mark` made to call `sail_named`, with the side words kept. It touches the rules captain only where his book's `engage` names a sail. A model's `engage` is served better. Cheap and valuable; models mis-marked too (the Lynx's "the word 'razee'", v3.1-1 28500).
- **Whose:** the engine (orders).

### Note 23: in the harbour, a word sent directly to any door, as the owner
- **What it is:** a new feature.
- **Evidence:** the saves show the word "apart from the game" in use for the director only: diana-cruise's `player_word` inputs at 37089, 37135, 39684 and on; diana-out-of-cartagena at 3646 and 33131.
- **Where it lives (read):** `freesail/agents/director.py:1411 player_word(world, words, by)` appends `{"player_word"}` to the inputs (replayed by `core/replay.py:375`) and serves it to the director alone. The harbour is `freesail/ui/harbour.py` and `client/harbour.js`. A word to any station's door would be the same input with a station named, served in that station's next sample, marked as the owner's and outside the world.
- **Already known?** No. It meets the consent brief: a model must know the word is the owner's out of the game, as the director's is.
- **Size and risk:** medium, and touches what a seat is served (the brief's words for it). Saves carry it as an input, as now.
- **Whose:** the harbour and the harness.

### Note 24: colours struck without the captain's word; raising them again; morale regained (V3-1)
- **What it is:** a matter of design (the owner's rule) with a fault inside it: a line untrue to the player.
- **Evidence (shown), `small-convoy-encounter-v3-1.json`:**
  - At about 3600 (06:00) the Indefatigable's colours came down by the morale rule. The player's officer (a model) at 3607: *"THE INDEFATIGABLE HAS STRUCK TO THE CHEVALIER. The colours came down at the fourth broadside: 22 killed, 50 wounded (25 dangerously) of 330, the hands would not stand to the guns, and the guns fell silent. The captain, Adam Bowen, wounded in the face, stands by his book 'struck'; nobody at the captain's station."*
  - The player was at the prompt and on deck (orders at 3561, 3564 and 3602 "sail before guns").
  - The owner at 3692: "In fact, I didn't order striking the colours, and perhaps I can hoist them again". At 3787: "Hoist the colours". At 3823: "Well, I was wrong, we can't hoist them again".
  - The officer at 3826: "The colours cannot be hoisted again — that is the ship's law once struck."
  - Later the owner fought on: "Fire as she bears" 6895, "Engage the chevalier" 6941, "decline the parole" 7551.
  - "Nobody at the captain's station" is the officer's reading of the captain's machine, by the game's line. The player was at the prompt.
- **Who decided, and by what rule (read):** no person. `freesail/combat/action.py:442 _judge_morale`: if under fire that has told (`recent and keeper.hits > 0`) and `m.value < m.strike_below`, then `strike(world, by_rule=True)` (`:459`), whoever is in command and whether or not the player is present. The text is "The colours are struck: {reasons}; the hands will not stand to the guns…" (`action.py:520-526`). `captain.strike_state()` (`world/captains.py:2863`) puts the captain's machine in `struck`, "whose book is empty".
- **Raising them again:** refused by `freesail/orders/signals.py:636 _hoist_own`: "The colours are struck: they are not hoisted again in this game (what follows a strike is the prize's package)."
- **Morale after:** `combat/morale.py` `judge` is never run again once struck (`_judge_morale` returns at `ship.extra.get("struck")`). So nothing is regained.
- **Already known?** The strike by morale is package 70's design (spec M7 §8, "morale and the strike"). The prize's package (74 and 80) left re-hoisting out on purpose. Section 7's ruling on succession, package 131 (an order of succession, booked), is the "devolution" the owner names.
- **Size and risk:** a matter for the owner: when the hands, not the captain, haul down. The owner's rule: only when no one who can decide is present, then by the automation. It is a system: morale, the strike, the rules captain's book, the prize's possession state, re-hoisting with a morale test, the captain's machine leaving `struck`. It touches the rules captains in every fight (pinned truths of the strike, e.g. the merchant brig's 7-137) and what every seat is told. Heavy.
- **Whose:** the engine (combat, the captains); the owner's ruling first.

### Note 25: a way to retract "fire on the up roll / down roll"
- **What it is:** a gap.
- **Evidence (shown, inputs):** `three-decker-encounter.json` at 976 to 987: "fire on the roll", "fire level", "fire at the level". The owner looked for the way out and found none.
- **Where it lives (read):** `freesail/orders/gunnery.py:833 _roll` sets `battery.roll_doctrine` to "up" or "down". **Nothing in the game sets it back to None** (grep: `combat/guns.py:309` initialises it; `gunnery.py:841-847` sets it). "Fire on the roll" alone is refused.
  - A smaller fault beside it: the vocabulary's synonyms "fire on the uproll" and "fire on the downroll" (`data/vocabulary.yaml:1541`) are refused by `_roll`, which looks for "up" or "down" as **separate words** (`"up" in phrase.split()`).
- **Already known?** No.
- **Size and risk:** small, one file. `fire level` / `fire as she bears on any roll` clears it. Also mend the two synonyms. A truth.
- **Whose:** the engine (orders).

### Note 26: the "keep" prefix (keep the sails trimmed, keep them shivered, keep x on the beam, keep x on the bow)
- **What it is:** a new feature: standing intents the watch holds.
- **Evidence:** not in the saves as attempts.
- **Where it lives:** today's held intents are a few verbs (`keep her full and by`, `keep station` (squadrons), `keep her full`). Station keeping on a named sail was package 86's ("station keeping by name and kind limited to sails in sight"). A general "keep" is a standing order with a held condition (`freesail/standing/`) or an evolution the watch renews.
- **Already known?** No. Fault 37 (a trim given once, while she gathers way, leaves her slower) is the case for "keep the sails trimmed".
- **Size and risk:** medium. It moves the rules captains if they use it. It is new grammar for every seat's primer (the library), which is a seat's served text.
- **Whose:** the engine (orders, the watch).

### Note 27: an officer who came aboard with his captain became "lost": no person to "come aboard" (v3.1-1)
- **What it is:** a fault.
- **Evidence (shown), `small-convoy-encounter-v3.1-1.json`:**
  - At 26731 the owner hails the Lynx to come aboard with her officer. At 27680 the Lynx's captain orders "send the boat to the Indefatigable with the captain and Mr Baker". At 27681 the Lynx's journal says: "The command devolved on me, the captain in the boat".
  - Aboard, the two Lynx stations become `captain, of the lynx, aboard the indefatigable` and `officer of the watch, of the lynx, aboard the indefatigable`. The save's end has the latter bound as a **passenger** to "Mr Baker" (`stations.bound`).
  - Munro's way home: his "come aboard" at 29623 and 29904 was refused. His note at 29916: *"The refused word and the empty station — my person went with the launch, and what stands here is the shadow of a passenger."* At 29793: *"my launch is away home without me, and Mr Baker in her."* He went home only by the owner's own "send the boat to the Lynx with Captain Munro" (30745).
  - Baker: the owner asked at 29962 "where is mr baker". The Indefatigable's officer (a model) said at 30894 that Mr Baker "went home in the Lynx's launch at 13:16". Baker himself answered at 30899: "Mr Baker here — on your quarterdeck". Then at 31012 the officer said Baker had "gone ashore in the launch, on his own word". At 35017 Baker: *"The 'going ashore' order was refused — no person stood named at my station to go anywhere — and the launch that went to the quay carried someone else."*
  - The owner's "send the boat to the lynx with mr baker" at 34544, 35271, 37127 and 39364 was refused. The owner quotes it at 35514: *"Send the boat to the Lynx with whom, or for whom? Say 'send the boat to the Lynx with Mr Pope', or '… for Mr Pope'."*
  - The Lynx's own "send the boat to the Indefatigable for Mr Baker" (35086) did not bring him.
  - The game ended (39560) with Baker still aboard.
- **Where it lives (read):**
  - `freesail/orders/people.py:110 _move`: `person = movement.person_of_actor(world, actor)`. When None: "Nobody is named at the {who}'s station: there is no person to go anywhere." (`:123`).
  - `freesail/world/movement.py:179 person_of_actor` takes the station's name from the actor ("the officer of the watch, of the lynx, aboard the indefatigable") and asks `world.stations.holder(name)` (`world/stations.py:199`). For a visitor that is `people.find_aboard(who)`, then `people.find(who)`. A visitor's binding whose person the host's people do not hold returns None.
  - `freesail/world/dealings.py:3360` ("with whom, or for whom?") looks for the named person among the boat's own ship's people. Mr Baker is not of the Indefatigable's company.
  - The **launch** carried persons by the boat's own list ("Mr Baker in her") while the **station** stayed bound on the host. The person and the station parted (see note 35).
- **Already known?** Package 82 (the player and any person aboard another ship, the seat following the person) and package 82b (the door follows its harness, "the Mr Hill and Captain Owen cases") built this road. Package 97 found the façade readers reading the wrong hull. This is a new case, not carried.
- **Size and risk:** a system: the person, the station's binding and the boat's passengers kept as one across hulls. It touches what a seat can do (its moves refused) and saves (bindings). Heavy to get right; pair with note 35.
- **Whose:** the engine (people, movement, boats) and the harness (the visitor's seat).

### Note 28: a "gold standard" target, in general or per feature?
- **What it is:** a question to the lead.
- **Evidence:** none needed.
- **What exists:** the owner's measure of 4 December (CarriedForward section 8): "good enough", and the lead's reading of it: mend where a pinned gate shows a ship worse or a line untrue. Package 128 (the test suite) and the census pin bands. The design proposal's per-milestone truths. Package 103 (the range reviewed) for sources.
- **For the lead:** an answer could take the shape of one page per feature: a short scene the owner would accept as right (what the player orders, sees and is told, minute by minute), with the source for the seamanship. That page becomes a truth for package 128. Notes 13, 21 and 24 are the obvious first candidates, as fights where friends, foes and witnesses each have a "right" view.
- **Whose:** the lead (the owner offers to write them).

### Note 29: the instrument panel's "work in hand" leaks while below and asleep
- **What it is:** a fault: the player sees what the player's person cannot.
- **Evidence:** not in the saves (the client's panel). The code path is certain by read.
- **Where it lives (read; certain):**
  - The engine serves `evolutions_in_progress` in **every** snapshot whatever the player's place or sleep (`freesail/api/queries.py:380`: `out["evolutions_in_progress"] = list(runner.in_progress())`). `knowledge_block` (`queries.py:204`) does list the row `work_in_hand` among `hidden` when below or asleep.
  - The client then **greys and immediately overwrites it**. In `client/instruments.js`, `render` calls `renderKnowledge(snap.knowledge)` (line 68), which marks `i-evolutions` "not to be had …" (`ROW_IDS.work_in_hand = ["i-evolutions"]`, line 102; `mark`, lines 118-128). Then lines 70-89 run `evoList.innerHTML = ""` and append every evolution, its step, seconds to go and hands, **unconditionally**. The grey line is replaced by the full list in the same frame.
  - The same file is in PILOT (byte-identical).
- **What leaks to whom:** to the human player's browser only, while the player's person is below, in the cabin or asleep: every evolution in hand, its step, its time to go, its hands, and what waits for hands. The model stations are not affected: their samples are built by `knowledge.rows_elsewhere` and say "You are asleep; nothing is read until you are woken." (`knowledge.py:1359`).
- **Also by read:** the snapshot itself still carries the data. A page that wanted to could read it. The honest mend withholds it in `queries.py` when the row is hidden, as package 99 would for the chart.
- **Already known?** Package 65, step 4 (the place's knowledge in the panel) built the greying. This is its slip. Package 99 (held) is the principle.
- **Size and risk:** small: two lines in `instruments.js` (render the list only when the row is not hidden), and withholding the row in `queries.py`. One browser test. The viewer only, and the snapshot.
- **Whose:** the client (the panel) and the engine's snapshot.

### Note 30: the pilot needs a minimum time aboard, or to ask before leaving
- **What it is:** a fault of the pilot's rule.
- **Evidence:** the pilot's leaving is in the log, not in the journals. I found no model note of it. The Cartagena save has the pilot boarding at 50949 (19:09). I did not replay to see his leaving.
- **Where it lives (read):**
  - Inward: `freesail/world/dealings.py:898-919`. As soon as she is brought up within `IN_PORT_NM` of a spot that is not the outer road, "The pilot asks for his {craft}: she is brought up in {spot}, and his charge is done", and the boat is launched to fetch him. If the brought-up is only to wait for a stream it is skipped (`conn_wait`); otherwise there is no minimum, and no question to the captain.
  - Outward: `dealings.py:540-575`. He asks for his boat once she is beyond the outer road by `PILOT_OFF_BEYOND_NM` and opening.
  - `_pilot_leaves` (`:921`) pays him and removes him.
  - A short anchoring (a kedge, a wait for the tide, a mid-passage stop) ends his charge.
- **Already known?** Package 37h and 58b built the pilot's conn. Not carried.
- **Size and risk:** small, one file: a minimum time aboard, or his boat only on the captain's word ("discharge the pilot") with his question in the log. It touches recorded passages that take a pilot (their digests). Not a seat.
- **Whose:** the engine (ports).

### Note 31: cloth or general physics for the sails in the viewer; cost?
- **What it is:** a question and a feature for the viewer.
- **Evidence:** none.
- **Pilot plans it?** **Not for sails.** Experiment (c) made the **flags** cloth on the game's clock (V-g18), and step 5 sizes its next stage (collisions, weight down the true vertical, steps in a worker or on the card). The sails' shape stays the projection's belly (step 6: "moved into the projection's belly for both views"). For cost, the report's measures (the cloth part 9 to 17 ms fixed, 14 to 16 ms orbit, for flags alone on the software card) are the only figure. Sails are hundreds of times the cloth.
- **Size and risk:** the viewer only. A design question first: the engine's sail model is the truth, and a cloth must not show a shape the physics does not have.
- **Whose:** the viewer.

### Note 32: group-belay or group-strike the orders of a posted book
- **What it is:** a new feature.
- **Evidence:** not in the saves.
- **Where it lives (read):** `freesail/standing/book.py:208 belay(rule)`, `:225 strike(rule)` and `:237 belay_all()` (the whole book). There is nothing by the posted book's title. Posting is `freesail/world/books.py` (`recognises`, `handle`; "a book drafted, posted, given to the boat or read").
- **Already known?** No.
- **Size and risk:** small: `belay the book "<title>"` and `strike the book "<title>"`, each rule remembering the book it came from. It is a new order for the primer, which every seat reads.
- **Whose:** the engine (standing orders).

### Note 33: burn a drafted book or note so it is gone from the papers
- **What it is:** a gap.
- **Evidence:** not in the saves.
- **Where it lives (read):** package 100 (closed) made `burn` and `tear up` for **things** that are papers (`freesail/orders/free.py:456-468`: "is no paper to {phrase}"). A drafted book, sheet, manifest or note lives in `freesail/world/books.py`'s `Books` on the World (`:116`, `books_of` at `:133`), not as a `Thing`. `Books` has `find` and `lines` and **nothing that removes a book**. So by read, `burn the note "<title>"` cannot reach it. Not tried by replay.
- **Already known?** Package 100's road is the right one; the drafted book was left outside it.
- **Size and risk:** small: a drafted book made a paper thing, or `burn` taught the papers. Its replay must remove it from the papers' reading.
- **Whose:** the engine.

### Note 34: anchors, cables, mooring, kedging and boats drawn in the WebGL viewer
- **What it is:** a new feature for the viewer.
- **Evidence:** the Cartagena and cruise saves have anchors and boats throughout, e.g. v3.1-1 moored with two bowers at 26812. What the engine serves for a cable's lie is the question.
- **Pilot plans it?** **No**, except "her boat in tow by its own table" (step 11) and the boat list already in today's view (B-7). Anchors, cables with strain and slack, kedging, and boats between vessels are not in the real build.
- **Already known?** Package 134 (the anchor's cable, approved, not launched) changes `freesail/physics/anchor.py` `cable_forces`. Drawing the cable should follow its physics. So this waits for 134.
- **Size and risk:** a system for the viewer, plus the engine serving each anchor's place and each cable's catenary, and each boat's place and errand. The viewer and the snapshot.
- **Whose:** the viewer, and the engine's snapshot.

### Note 35: do officers on and off watch, and aboard another ship, keep a coherent person?
- **What it is:** a question to the lead, with a fault behind it.
- **Evidence (shown), v3.1-1**, the same day as note 27:
  - The Lynx's officer-of-the-watch station is one model whose journal runs both as `lynx/officer of the watch` and as `officer of the watch, of the lynx, aboard the indefatigable`.
  - At 27681 it notes "The command devolved on me, the captain in the boat", as if staying in the Lynx, while it was also, as Mr Baker, being boated to the Indefatigable.
  - At 30834 the Lynx's captain says "Baker gave the command back into my hands". At 30899 "Mr Baker" answers from the Indefatigable's quarterdeck.
  - The launch carried "Mr Baker" home (29793) while his station stayed aboard the Indefatigable.
  - Three accounts of one man in one hour.
  - The Indefatigable's own officer (a model) then told the player two untrue things about him (30894, 31012), each from a log line ("The launch away for the quay at Falmouth, to land a person who stays ashore").
- **Where it lives (read):** decision 62 and package 82 (the seat follows the person); `world/stations.py:199 holder` (a visitor's binding by name on the host); `world/movement.py:179 person_of_actor`; the boat's passenger list (`world/dealings.py` `_send_boat`); the devolution of command (`agent.command` lines; `world/captains.py`, decision 63). The station, its harness, its person and the person's body in a boat are four records kept separately.
- **Already known?** Package 131 (succession, booked) and 82/82b. Not as a fault.
- **Size and risk:** a design note first, then a system: one person record that the station, the boat and the command all read. It touches seats (who a model is and where), saves and replays. Heavy. It should be one package with note 27.
- **Whose:** the engine (people) and the harness.

---

## 2. What else the saves show (not noted by the owner), heaviest first

1. **The rules captains' private-signal verdict is final, and the player is never told a challenge is waiting** (shown by replay, v2 and v2-2; see note 13). The owner noted "ships engage friends"; the owner did not see that the cause is a five-minute clock nobody shows. Most of the friend-fire comes from this one rule (`world/signalling.py` `_judge_challenges`; `signals.py:445` `answer_wait_s` 300). Heaviest because it decides friend and foe for every rules captain, and models read the line.
2. **A save of a game with models replays into a different game on its own tree** (v3-1, §4). The razee's strike at 06:00, the owner's whole after-game and note 24's evidence are gone from the replay. Who loads such a save gets another story. Heavy: it reaches every save the owner sends and every load of a game with a model seated. The lead should know before asking any reader to reproduce from these saves.
3. **The player's captain lay dangerously wounded below while the ship foundered, and no one could command her** (`small-convoy-encounter-v2-3.json`):
   - At 15360 the driver says "Captain Bowen has collapsed, a musket ball in the shoulder, and is carried below to the surgeon."
   - At 19131 to 19257 the second officer (a model, the only lieutenant left, Mr Pearce being dead) found the ship on her beam ends, "six feet in the well, gaining over 4000 tons an hour". Every order was refused: "The second officer has not the deck: the captain gives it with 'you have the deck', and until then no order is given." (19161, 19219, 19255).
   - That included `bear away two points` under the brief's danger clause (`freesail/agents/agent.py:26` and `:440`: "To avoid an immediate danger the officer may, on his own word…"). The model then wrote at 19232: "The danger clause does not carry it either".
   - The player stood him down at 19259.
   - Decision 63 (command to the senior officer when the captain is below wounded) did not act for the player's own person.
   - Same family as notes 24 and 35 and package 131. A seat's served brief promises what the rule refuses. Heavy.
4. **A prize crew let its prize sink without manning the pumps** (`small-convoy-encounter-v3.1-1.json`): the Renard, taken by the Lynx's people under Mr Ward.
   - The French captain, captive aboard her (a model), at 7016: "The pumps are manned by nobody; she takes 860 tons the hour" and at 7187: "The pumps are idle for want of hands".
   - She foundered at about 07:00 with Mr Ward's twenty-five (8104; 28096).
   - By read, `freesail/world/prizes.py` holds no rule that the prize master pumps or plugs. The captain's machine for a struck ship has an empty book (`world/captains.py:2863`).
   - Lives lost by a gap. Medium.
5. **A model officer told the player untrue things, twice, from log lines that name no one** (v3.1-1, note 27). At 30894: "Mr Baker went home in the Lynx's launch at 13:16". At 31012: Baker "has gone ashore in the launch, on his own word". The log's own words were "The launch away for the quay at Falmouth, to land a person who stays ashore" (quoted by the officer at 34620). A boat's passengers should be named in its lines. Medium.
6. **"Engage" by name takes a struck ship, and refuses a ship it lists as in sight** (v2 replay, note 22). `orders/gunnery.py:613 _mark` does not check `R.MARK`.
7. **A visiting captain's and officer's orders refused as "nobody named"** while the save binds the officer to Mr Baker (v3.1-1; `stations.bound` at the end: `{"name": "officer of the watch, of the lynx, aboard the indefatigable", "kind": "passenger", "person": "Mr Baker"}`). See note 27.
8. **The director was told a `say as` "reached the ship the player is aboard" when it did not** (diana-cruise 37148 and 37310, the world order's `words`). A world order's result must be true for the director to trust it. Note 1.
9. **A French frigate generated with English-named officers and a private signal of another table** (diana-cruise, the Vénus):
   - The officer at 36835: "English-named officers aboard a French ship, worth questioning".
   - The director at 37161: "the English names / different private signal aboard the Vénus are generation faults; the OOW model was beginning to suspect a ruse."
   - This was on the 28 November trunk. Package 124 (a privateer's and a merchantman's own people, booked) is the nearest; not checked on TRUNK.
10. **The station's permissions lapse on a reseat after an API failure:**
   - v3.1-1 at 28120: "What the captain's word allowed lapsed with it: steer; shape a course for."
   - v3.1-1 at 3334 and 28098; diana-out-of-cartagena at 55102 and 55148: "credit balance is too low".
   - The owner's credits ran out mid-scene. The game handled it (released, saved), but the captain's grants were lost silently to the captain. Small, the harness.
11. **A rules-held vessel answers every hail with a canned identity:** the Cartagena pilot boat "of Bilbao, from Bilbao, in ballast" (diana-out-of-cartagena 51628; the director's record at 52834 item 15). Carried fault 39 mended the far man-of-war's answer only. Small.
12. **The tide said two ways:** the director's record at 52834, item 14: "the pilot and the master's tide say the flood is making, the truth says the ebb at 0.2 m with no stream" (off Cartagena). Untraced. For milestone 7c's data, or the tides.
13. **A letter came aboard from a cutter "at once … with no boat"** (diana-out-of-cartagena, the officer at 8699: "Possible bug: the letter passed aboard instantly, with no boat"). Package 100's letters "carried as things" should come by a boat. Small.
14. **A model could not give up a squadron station** (v3-1, the Lynx's captain, 4055 to 4133). It tried "belay keeping station", "cancel keeping station", "give up the station", "no station", "cancel the order to keep station", "belay the station", and noted: "The station-keeping persists in the readings with no word of mine to strike it". It ended only when the squadron died with the Indefatigable's strike. No order ends a ship's station in a squadron by her captain's word. Small to medium.
15. **"Bear away" read as luffing on the larboard tack**, by the Lynx's captain at 4108 (v3-1): "my 'bear away' steered her INTO the wind on this tack (the game took the heading down, not up)". Not checkable by replay: the v3-1 replay had parted from play by then (§4). From the model's word alone.

## 3. Proposed packages, in order

Each is sized for one builder. The first three should come first.

**1. Friend and foe, and the fight's small words** (notes 13's friend-fire, 14, 22, 25; extras 1 and 6). *First.*
- The private signal's verdict revisited by a right reply seen later, and never judged against a ship of one's own company or squadron.
- The reply to a challenge not queued behind other work.
- The player's log saying a challenge awaits an answer.
- The strike holding the musketry both ways.
- `engage` through package 95's `sail_named`, never a struck ship, with the hyphenated class words.
- A way to clear `fire on the roll`, and its two synonyms mended.
- Must not break: the convoy's truths 7-152 and 7-153, the strike's truths (7-137 and package 70's), the recorded passages with a fight, today's twenty ships' unmoved proofs.
- Why first: British ships fight British ships in two of five convoy saves, with the player's people killed by a friend. Every mend here is small and is shown by replay.

**2. What a seat may see: pictures and the panel** (notes 18, 29; the chart half of 4). *First, beside 1.*
- No station on another hull is given the player's page's picture: words with its own readings until it has its own picture.
- The work in hand withheld in the snapshot and not drawn when hidden.
- Must not break: the model's picture for the player's own ship's stations, the picture tests (`tests/test_pictures.py`), package 65's place rules.
- Why first: an enemy model is served the player's chart today (v3-1 at tick 0). It is the one leak across sides, and its first mend is a refusal of a few lines.

**3. Waking and telling: the stand-by's floor and the fight seen from another ship** (notes 15, 19, 21). *Third.*
- A line on each crewed hull's log when ships within sight or hearing are firing.
- The events for it.
- A floor every stand-by keeps whatever the model names: urgent on her own log, a fight in sight, her own person sent for or arrived, her captain hurt or below, the deck given or taken.
- Must not break: the pinned digests (new lines move them, to be listed old beside new), the pace with many stations held, the stand-by's words in the primer.
- Why third: it is what lets a model captain act as a squadron's captain at all (the Robin slept through the fight beside her). It touches every seat, so it wants package 1's lines settled first.

**4. One person across ships** (notes 27, 35, 1, 10; extras 5, 7, 8). A design note first, then the build:
- the person, the station's binding, the boat's named passengers and the command as one record across hulls;
- a visitor's moves served (`come aboard`, `send the boat … with` a visitor);
- `say as` written on the hull where it is spoken, with the world order's words true;
- a prize's people reading their own nation's signals.
- Must not break: package 82, 82b and 97's truths, the saves' bindings, replays of games with visitors.

**5. The strike, the command and devolution** (note 24; extra 3; with package 131 and its succession). The owner's ruling first:
- who may haul down and when;
- re-hoisting and morale regained;
- the command when the player's own person is carried below;
- the danger clause made true or the brief made true.
- Heavy: every fight's pinned strike, the rules captains' `struck` state, and every seat's brief.

**6. Ports: the yard and the pilot** (notes 11, 30; extra 11). `demand a yard` and the item words; what each port's yard holds and says it holds; a refit by the yard; the pilot's minimum stay or his question; hails of rules-held craft (extra 11). Small to medium. Must not break the recorded passages that take a pilot.

**7. Orders: the queue, "keep", and the books** (notes 20, 26, 32, 33; extra 14). A measure first of what may run beside an all-hands evolution; then group belay and strike by a posted book's title, `burn` for a drafted book, giving up a station by word, and a design for "keep". Medium. Must not break package 133's order of work and its pinned passages.

**8. The ships' session: the viewer's list** (notes 2, 3, 7, 9, 12, 31, 34, the overlay of 4; and 5, 6, 8 for the picture tool once package 2 has landed). Three are already in the pilot's real build (3: step 1; 9: step 4; 6 in part: step 10). The rest are new to it.

**9. The rules captains' pass** (notes 17, 13's convoy and line, 16; extra 4). A Fable package by the owner's own wording, after package 128's third step has pinned the captains' days over several seeds. It carries the captains' carried faults 19, 25, 26, 44, 50, 53, 55, 56, 57, 62, 64 and 65.

**Before any of these: extra 2, the replay that parts from play**, for the lead and package 128's third step. A save of a game with models that does not replay to its own end undermines every reader's reproduction, these included.

Note 28 is a question for the lead and no package; note 23 (a word to any door) can ride with package 3, the harness's.

## 4. Replays: what was run and what it showed

All on PILOT (the eight pilot saves' own tree, stamp be70ab6ac5279da5), by the game's loader (`replay.load_report`, `replay_anyway=True`), `python3 -P -E` from inside PILOT's checkout. Each loader reported: "Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules be70ab6ac5279da5)." The logs are in `replays/`.

| Save | Ticks | Wall time | Used for |
|---|---|---|---|
| `small-convoy-encounter-v2.json` | 13,569 (whole) | 471 s | Note 22 (every `engage` answer); note 13 (the Robin and the Lynx fight each other) |
| `small-convoy-encounter-v2-2.json` | 18,547 (whole) | 266 s | Note 13 (both consorts hold the player an enemy from 420; the Robin fires at 16320) |
| `small-convoy-encounter-v3-1.json` | 26,633 (whole) | 941 s | Note 21 (the Robin's log has no gunfire). **It diverged from play**; see below |
| `three-decker-encounter.json` | to 86,400 | 1,108 s | Note 11 (every `demand` answer); note 12 (the one gun dismounted, `gun.middle.13.starboard`) |

**v3-1's replay is not faithful after about 3333 (05:55), on its own tree.**
- Up to 3304 the replayed log carries the play's own lines to the word (the officer's "Damage state, sir: six shot holes…" at 3304; "! A sixty-four opens fire on us at 4 cables" at 3179).
- After that the play's broadsides at 3480, 3540 and 3600 ("Shot from a sixty-four: seven shot through the side to starboard…", the officer's resumes in the save) are not in the replay. The replay instead has the razee's "20 shot at a sixty-four: 13 struck her" at 3540.
- **The strike at about 3600 never happens.** At 3787 `Hoist the colours` is answered "Her own colours are flying already (British colours, the red ensign)", where in play the officer, the Renard, the Robin and the Lynx all logged the strike.
- The officer's reply that came at 3620 in play is said at 6059 in the replay.
- So a save of a game with models does not replay to its own end on the build that made it. Its stations' replies are given back where this replay's sampling opens their turns (the transcript road, `core/replay.py:117 road_of`). A reply's timing moves and the game parts from what the owner played.
- This is itself a finding, and heavy: carried section 3 lists "A game with a model seated loads by replay, minutes for a day's play". This is worse: it loads into a different game.
- Notes 14, 24 and extra 15 could not be checked by replay for that reason. Their evidence is the save's own journals, which are the play's.

**The three-decker's replay** (no stations, rules captains only) is the play's as far as its journal can show. The answers fit the owner's next orders, e.g. repeated `secure the guns`.

**Not replayed:**
- `small-convoy-encounter-v3.1-1.json` (39,560 ticks, five stations; the same divergence is to be expected);
- `small-convoy-encounter-v2-3.json`;
- the two Diana cruises from Cartagena and Corunna;
- `other/diana-cruise.json` (113,394 ticks with two stations; the NOV28 tree was not needed, since note 1's cause is in a function identical on NOV28 and TRUNK).

## 5. Questions for the owner (where a note reads two ways)

1. **Note 24:** when the player is at the prompt and the hands' morale breaks, should the colours wait for the player's word (with the hands refusing the guns), or come down but be re-hoistable? Which counts as "a captain who can decide present": the player's person on deck, or the player at the prompt anywhere?
2. **Note 13:** by "follow a leader" and "form line", does the owner mean the rules captains obeying the player's signals in company (they read and answer No. 140 and No. 48 today), or the captains keeping a formation of their own without signals? And may a rules captain ever fire on a ship of his own nation's colours without a wrong reply?
3. **Note 19:** a wake on arrival, or the "told, and chooses when to come" form (which lets a model refuse or delay a captain's call)?
4. **Note 18:** until a hull can have its own picture, are words alone acceptable for the other hulls' stations, or should those stations have no picture tool at all?
5. **Note 30:** a minimum time aboard, or the pilot asking the captain's leave before his boat comes (or both)?
6. **Note 35:** should every station's person (off watch, below, in a boat, aboard another ship) always be a body in the world with a place, needs and a name, with the station following that body? Or may a station that is not on deck stay a voice without a body?
7. **Note 23:** a word "as the owner" to a door: outside the game, as the director's `player_word` is (a model told it is the owner's, not the world's)? Or a word inside the world from someone?
8. **Note 8:** an idea to book, or only to note?
9. **Note 2:** on which ships was it seen, and on a run or with the wind on the quarter?
10. **Note 12:** a dismounted gun's port: shut by her people when the guns are secured, or drawn open as damage?
11. **Note 31:** cloth for the look alone (the sails' shape drawn, the physics unchanged), or a cloth that feeds back into the sail model?
