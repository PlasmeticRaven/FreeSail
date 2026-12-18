# Triage of the owner's notes 36 to 53 and eleven saves (17 December 2026)

A reader's triage for the lead, in the shape of the triage of 10 December beside it. Nothing was mended. Paths are from TRUNK (859a4317) unless marked PILOT. "Read" means traced in the code without running it; "shown" means seen in a save's own record or in a replay. Paths that begin `/tmp/` are the reader's scratch and are not in the repository.

## The heaviest findings, first

1. **The Speedwell's grounding on the Stags was sailed into by her own standing order and slept through.** The officer of the watch's own order "every half watch shape a course for six miles south of the Lizard" had no next mark. At 22:02 she was a mile past the point, the order turned her back, she was worn round and lay full and by on the larboard tack heading north, straight at the Lizard, for two hours. The officer stood by for "eight bells, the change of the watch, a light seen, or an urgent event". The lookout's "The land about the Lizard close aboard ... nine cables" and "seven cables" were said at routine severity and woke nobody. She struck at 00:00:01, one tick after the officer was woken by eight bells. (§3 a; replay on PILOT.)
2. **A passenger seated by the director was "in the boat" for the rest of the voyage.** Robert Dawley came back from Hugh Town at 06:04 on the first morning, and every move he tried was refused with "wait until you are aboard" for at least sixty hours (to tick 230,588), while his readings put him in the cabin or on the quarterdeck. The boat looks its passengers up by their id with a function that finds people by their name words, so a passenger made by the scenario (id `author_robert_dawley`) is never landed and never brought back aboard, silently. (§3 b, note 47; shown by replay with his record followed.)
3. **A captain at far detail who turns in never wakes of himself.** The Busy's captain turned in at 00:00 on 16 May and was never sampled again in the twenty-six hours to the save's end. The far hull's second has no needs, so "you woke, rested" never comes. (Note 45.)
4. **The player's word to a seated captain, spoken aboard his ship as a visitor, is only overheard.** It never wakes him; four words over fifteen minutes went unanswered until his glass came round. (Note 42.)
5. **An enemy seat is still served the player's chart** (the Folie à Deux's model captain read the Sherbourne's chart and position at 12:46 in the model captain's cutter). The 10 December note 18 is not mended on the trunk; its mend is planned inside package 135's seats' step.
6. **Aground, she could lay out and heave short her kedge, but never weigh it, nor let go an anchor**: "she is aground", every time (note 46). The master's line promised she would float on the flood; she struck near high water and never floated. Her officer waited "until afloat" through two tides.
7. **Two rules captains under fire neither fought, fled nor struck.** The French 64 under false British colours answered every hail "The Active of Liverpool ... in ballast" and never fired a gun through twelve minutes of broadsides. An American merchant schooner, neutral, kept shaping her passage course for forty minutes under fire. The trunk (package 136 merged) is the same for the 64. (§3 c.)
8. **A struck ship is fired into.** On PILOT the marines killed 57 of the 64's people after she struck, and six more after possession was taken. On the trunk the small arms are held, but a gun fired by name still fires at her. (§3 c.)
9. **"Shaking" is read in a single second.** It drove the model captain's cutter a point and a half off her best course for an afternoon (note 49).
10. **A station's order act keeps only the echo of the order, never the game's answer.** So a save cannot show whether an order was refused, queued or done without a replay, and the long saves with stations cannot be replayed cheaply. Two of the frigate cruise's mistakes (a wear thought done, a letter thought delivered) cannot be settled for that reason. (§3 g, §6.)
11. **The owner's thought, tested (§6):** of eighteen serious mistakes by stations, eight came from what the ship said (untrue, stale, missing or too keen) and three from when she said it; four were the model's own reasoning, all small; three are unclear. Every loss began with what was served or when. None began with a model overlooking a truth it had been given.
12. **Package 138 is not on the trunk.** This reader's task named it merged. At 859a4317 `origin/claude/pkg-138` is not an ancestor of the trunk, and its row in `docs/dev/M7-WorkPackages.md` says the second pass is at the gate. Packages 136, 147 step 1b and the engine's anchor words are merged.

The rest is in §1 to §6. Every one of the eleven saves loads on its own tree.

---

## 0. The trees, the saves and how they were read

**Rules stamps.** Every one of the eleven new saves (and `m8-merchant-schooner.json`, which is byte for byte the one VOYAGE.md read) carries `build: {name: m7, rules: be70ab6ac5279da5}`. That is the stamp of the pilot's tree as first built, 6f763af5. I recomputed the stamp from git objects for every commit of `origin/claude/pkg-90-webgl-pilot` after it (`/tmp/.../owner-saves-dec17-reader/tools/stamp_git.py`, copied from the earlier reader). Every commit up to the branch's head, **0227eee4** (11 December), gives be70ab6ac5279da5. Between 6f763af5 and 0227eee4 only four documents changed (`git diff --stat`): nothing in `freesail/`, `data/` or `client/`. So whether or not the owner rebuilt the play folder after 10 December, the game, the data and the viewer the owner played were PILOT's (`/tmp/.../pilot-tree`, 6f763af5) to the byte. No other tree was needed and no worktree was made. None of the `pkg-135-*` branches contains 6f763af5.

**What a save holds.** As on 10 December: the inputs (the owner's orders and words, the driver's lines), the station acts (each model's notes, orders, stand-bys and the wake line it was given), the agents' journals per hull, the world orders, and the standing orders. It does not hold the game's log, and **a station's order act holds only the echo of its order ("By the captain: sending the launch ..."), never the game's answer**. So whether an order was refused, or what the lookout said, comes only from a replay. Each save was dumped as data with `python3 -I` (`tools/dump.py` into `dumps/*.txt`, each line with its tick and ship's time).

**The trunk against PILOT for the faults found.** The files that carry this triage's faults are byte-identical on PILOT and TRUNK: `orders/stations.py`, `world/orders.py`, `world/needs.py`, `world/books.py`, `world/dealings.py`, `world/ground.py`, `agents/tools.py`, `agents/local.py`, `agents/mcp_server.py`, `agents/director.py`, `api/readings.py`, `orders/fight.py`, `evolutions/fight_scripts.py`, `combat/guns.py`, `core/clock.py`, `world/reckoning.py`, `ui/harbour.py`, `client/map.js` and `data/ships/frigate-36.yaml`. `world/crews.py` differs by four lines (package 136's `between_looks`), `world/lookout.py` by package 136's new lines (the severity rule cited in §3 a is the same line, 527, in both), `agents/harness.py` by package 136's turn marks. So what the saves show of the game, the trunk still does, unless said otherwise.

**The saves.** Ship's time starts at the scenario's hour; a tick is a second.

| Save | Ticks (game hours) | Ship, waters | Stations seated, and by what door | How it ends |
|---|---|---|---|---|
| `cutter-out-of-l-orient-at-santander` | 0 to 696,969 (193.6 h) | a merchant cutter, free; L'Orient, Palais (Belle-Île), across the Bay to Santander | officer of the watch from 547,922 (152 h) by **the local runner** (a small local model); no director | moored in Santander road by both bowers; the officer turned in at 696,697 |
| `m8-74-vs-64-encounter` | 0 to 66,249 (18.4 h) | a seventy-four, 49°51'N 5°12'W (south of the Lizard), against a sixty-four | none (rules captains only) | the 64 taken, 409 prisoners landed at Falmouth (60,360); at anchor |
| `m8-frigate-cruise-1` | 0 to 293,833 (81.6 h) | the 36-gun frigate Amazon, Plymouth Sound to the Brest blockade | director by the API door from tick 7 (re-seated 193,079 after the model server failed); from 219,357 the Busy's captain and from 253,578 the Cygnet's, seated by the director through the API door | the earlier state of cruise 2 |
| `m8-frigate-cruise-2` | 0 to 417,766 (116 h) | the same game, continued | as cruise 1; the Busy's and the Cygnet's captains reseated by the player with other models (294,246 to 294,257); the lugger's captain (business-36) from 415,036 | escorting a taken lugger west towards Ushant |
| `m8-merchant-schooner-scilly-aground` | 0 to 139,724 (38.8 h) | the topsail schooner Speedwell, St Mary's Road to sea for Plymouth | officer of the watch by the API door from tick 0; no director | aground forward on the Stags, at the Lizard, since 00:00 on 22 June (see §3 a) |
| `m8-model-captain-cutter` | 0 to 49,153 (13.7 h) | the cutter Sherbourne, off Coverack, "a model captain of a cutter"; the player at **the director's station** | captain from 0, officer of the watch from 367, Mr Pascoe (a passenger made in the scenario) from 4,163 to 5,332, the privateer Folie à Deux's captain (ship-24) from 16,196, all by the API door | standing back towards her station south of the Lizard |
| `m8-robert-dawley-stuck` | 0 to 10,448 (2.9 h) | the Speedwell again, St Mary's Road | director, Robert Dawley (a passenger "voice" seated by the director), officer of the watch and lookout, all by the API door | Dawley "in the boat" |
| `m8-robert-dawley-voyage-end` | 0 to 292,231 (81.2 h) | the same game continued, Scilly towards Camariñas | as above; Dawley stood down at 291,989 when the model server stopped serving his model | at sea north-west of Finisterre |
| `m8-three-decker-encounter` | 0 to 70,506 (19.6 h) | a three-decker, 49°51'N 5°12'W, against a three-decker | none | the enemy struck (10,020) and sank (11,238); jury-rigged, steering NE |
| `prince-de-neufchatel-boarding-action` | 0 to 63,648 (17.7 h) | the hermaphrodite brig Prince de Neufchâtel, off the Downs, 51°07'N 1°19'E | none | a schooner boarded and taken (58,289 to 58,383); hove to |
| `privateer-schooner-anchored-in-roscoff` | 0 to 90,009 (25 h) | the privateer schooner Couronne, road of the Isle of Bas off Roscoff | officer of the watch and master from 0, director from 1, all by the API door; the master stood down by the captain at 266 and seated again at 316 | still at anchor where she was let go at tick 0 |

No save came with a checkpoint beside it, so fault 123 (a checkpoint refused once a ship has opened her shot plugs) could not be met in the owner's material, and no replay of mine wrote or read one.

**Every save loads.** Each replay below was run through the game's own loader on PILOT and ran to the tick asked without an error.

---

## 1. Notes 36 to 53

### Note 36: the first turn after a handover with a local model is very slow
- **What it is:** a cost of the local runner, very likely not of the owner's setup alone.
- **Evidence (shown, the save's driver lines), `cutter-out-of-l-orient-at-santander`:** the only save with a station on the local runner. The clock is held at 1x for "120 real seconds" six times in the officer's 41 game hours. Three of them are a first turn: at 548,040 the first sample after seating ("(the start)"); at 608,185 the first turn after the handover note of 606,246; at 691,290 the first turn after the handover note of 690,971. The other three are a captain's word (553,365), an urgent pilot's warning (657,238) and one other glass.
- **Where it lives (read, not measured):** `freesail/agents/local.py:68-80` and `:800-815`. At a handover the conversation is rebuilt: the brief, then the handover note "folded in after it", then the latest turns, with the oldest left out. Everything after the brief is new text to the local server, so whatever it kept of the last request's opening cannot be reused and it reads the whole context again before it writes a word. A model behind the API door pays the same in money, not in minutes. The transcript's `served_tokens` per sample would measure it; I did not run that count.
- **Known already?** Carried fault 83 (the local runner counts a picture by its text) is the nearest; this is not carried.
- **Size:** a measurement first (the request's size and the time to its first word, before and after a fold), then perhaps keeping the head of the conversation unchanged across a fold. A day's package at most; it touches only the local door.

### Note 37: the director's truth serves every port's prices whatever is asked, and the director wants tools to watch the world
- **What it is:** a fault of size (the prices) and a missing feature (watching freely).
- **Evidence (shown):** the directors' journals cite whole-world reads: `m8-frigate-cruise-2` at 30 ("Beyond the horizon: British Falmouth convoy under Snake about 60 mi SE; Brest blockade ...") and `privateer-schooner-anchored-in-roscoff` at 2456 and 18661. The asked-for lookups work: `m8-robert-dawley-stuck` at 1029, "truth(ports=St Mary's) ... prices kelp5 saltfish20 ...", one port.
- **Where it lives (read):** `freesail/agents/tools.py:517-562 truth`. The lookups `ports`, `grounds`, `systems`, `at` return alone, and `R.truth_ports` (`freesail/api/readings.py:4636`) takes one port by name. But the whole truth, with or without `within`, always carries every port's market and every port's news: `readings.py:4598-4616` (`markets` and `news`) are not cut by `within`, which only cuts ships and people. So "only the ships within ten miles" still costs every price list of the world.
- **The tools asked for:** following any ship, a chart of the truth, a truth read about a ship or a point. None is built: the director's chart tool is the player's chart (its brief says so). The `at` lookup gives one point's depth only.
- **Known already?** Yes, in part: "The rest of package 51: the director's chart, the truth drawn; the director's focus, and the ships' logs by kind and by a range of ticks", placed in `docs/dev/CarriedForward-M7.md` §9 with "the world that moves and the career". The markets in every read is not carried.
- **Size:** the markets and news left out of a `within` read (or a `markets` lookup of its own): a line or two and a test. The watching tools: package 51's rest, a design question for the owner on when.

### Note 38: books drafted on the cutter do not appear in the ship's papers
- **What it is:** a real fault of two roads, not the scenario: a drafted book and the ship's papers are two different shelves, and the "read" verb knows only one.
- **Evidence (shown), `cutter-out-of-l-orient-at-santander`:** 21,308 `draft a book "Manifest from Palais": Buy 6 tons of canvas; Buy 2 tons of brandy`; 21,685 `give the book "Manifest from Palais" to the boat`; 28,360 `write a note "Manifest Palais Southbound": "Purchased 6 tons ..."`. A week later the officer (seated at 547,922) is asked whether it saw the manifest drafted "in the ship's papers". It read the cargo manifest instead (553,295 `read the manifest`) and said yes (553,511). Asked again by title, it owned it had not (553,648). At 553,812 `read the note "Manifest Palais Southbound"` was refused: "no note of that name". The owner then tested `draft a note` and `draft a book` (553,839; 554,226).
- **Where it lives (read):** `write a note`, `draft a note` and `write a manifest` are synonyms of `draft a book` (`data/vocabulary.yaml` about line 1210). A drafted book is kept on the World (`freesail/world/books.py:133 books_of`) and served by the library under the topic **books** (`freesail/agents/tools.py:2880 _books_topic`), read by `show the book "<title>"`. "The ship's papers" is another topic (`tools.py:2838 _papers_topic`): the keepers' pages (the log, the stores, the price list) and nothing drafted. `read the note ...` is package 100's verb for a thing in someone's keeping (a letter), and a drafted note is no thing, so it is refused. Nothing points from one shelf to the other. The same in the Robert Dawley saves: Dawley's "Dawley notebook" and "Hosking letter" (459, 10,925) were drafted "for the ship's papers", in his words, and went to the books.
- **Known already?** No. Note 33 (burn a drafted book) is beside it in package 143's list.
- **Size:** small: the drafted books listed in the papers' topic (or under it), and `read` finding a drafted book by title. A day's package with 143.

### Note 39: stern chasers, and moving guns to empty ports
- **What it is:** a missing feature.
- **Evidence:** bow chasers are used and work: `prince-de-neufchatel-boarding-action` 56,436 to 57,226 ("fire the starboard bow chaser", "Fire the bow chasers", eight times); `m8-74-vs-64-encounter` 9,353; `m8-frigate-cruise-2` 414,686 to 415,049. No save tries a stern chaser.
- **Where it lives (read):** the gun words know a stern place (`freesail/orders/gunnery.py:1203-1206`, "stern"), and the arcs one (`freesail/combat/guns.py:127 ARC_CHASER_DEG`, ahead or astern). But no ship file has a gun with `place: stern` (a search of `data/ships/*.yaml` finds none), though the brig's and the merchant brig's files keep "the sheet's two stern ports" as ports (`data/ships/brig.yaml:124`). No order moves a gun from its port to another.
- **Known already?** No.
- **Size:** the stern chasers are data per ship (which ships carried them, and from which ports) plus the gun's arc. Shifting a gun (tackles, time, hands, the port it leaves empty) is a system: a design question for the owner first.

### Note 40: rules captains seldom set their staysails between the masts
- **What it is:** a gap in the rules captains' sail plan.
- **Evidence:** not shown by a save. The encounter saves hold no log of the enemy's sails, and I did not draw the enemy's sails in my replays.
- **Where it lives (read):** a rules captain sets sail by the file's groups (`freesail/world/captains.py:305-318 SAIL_KINDS`; "plain sail", "all sail"). The frigate's "plain sail" (`data/ships/frigate-36.yaml:2213-2225`) has no staysail between the masts; "all sail" has only the main staysail. The file has a group "staysails between the masts" (from line 2147) that no captain's rule names. The 74's, the three-decker's and the 64's groups are the same in shape.
- **Known already?** It belongs to the rules captains' pass (note 17).
- **Size:** a rule in the captains' sail plan (close-hauled and reaching, set them; before the wind or in a blow, take them in), with today's twenty ships proven unmoved where it should not touch them. Moves long-day pins.

### Note 41: the small arms can be served out but not stowed
- **What it is:** a missing order.
- **Evidence:** `prince-de-neufchatel-boarding-action` 57,558 "serve out the small arms", then only "small arms hold your fire" (58,217); `m8-74-vs-64-encounter` 8,877.
- **Where it lives (read):** `freesail/orders/fight.py:39-53 FIGHT_VERBS` has `serve out the small arms` and nothing back. `freesail/evolutions/fight_scripts.py:138` sets `musketry_of(ship).served = True`, and nothing in the code sets it false again. `secure the guns` and `pipe down` do not touch it.
- **Known already?** No.
- **Size:** a line's worth: `return the small arms` (`stow the small arms`, `stand down the small-arms men`) as an evolution, the arms back to the chests, a test. A day's package with others.

### Note 42: "say to the captain" aboard a ship whose captain the director seated did not wake him
- **What it is:** a fault.
- **Evidence (shown), `m8-frigate-cruise-2`:** the Cygnet's captain (business-22) seated by the director at 253,578. At 268,876 he stood by "until the boat alongside, or a hail, or a report, or a glass". The player went across in the boat (269,075 "send the boat to the Cygnet with the captain") and at 269,576 said "Say to Captain Hudson Good morning to you, are you the captain, sir? ...", then "Say Did you hear my last word, sir?" (269,848), "Say to the captain Sir?" (269,859) and "Say to the captain Can you hear me, sir?" (270,025). None woke him. He woke only at his glass, 270,676 (19 minutes later), and wrote at 270,714: "Captain Bowen is on my quarterdeck and has hailed me four times without an answer — my stand-by swallowed his words." Nor did the director's `say as Mr Jenkins` (Hudson's own first lieutenant) at 269,888 wake him. The director was told "it reached the ship the player is aboard (the Cygnet)"; the player wrote at 269,970 that it showed nowhere. That is note 1 of 10 December, still on the trunk.
- **Where it lives (read):** the player aboard another ship is a visitor. `say to the captain` goes to `_visitor_to_the_captain` (`freesail/orders/stations.py:684-721`, reached from `:799`), which only calls `h.hear(line)` on the stations in earshot (`:718-719`). `hear` (`freesail/agents/harness.py:4748`) carries the words in the next sample, "no sample forced". On his own ship the same words go through `put_word` (`harness.py:4907-4954`), which adds a word and wakes the station. That is why it "usually" wakes. The `person.spoke` line the visitor's road writes has no `heard_by`, so no stand-by for "a word on deck" catches it either (`harness.py:1799-1812`).
- **Known already?** No. It belongs with package 139 (waking and telling; booked, not launched) and with 140 (one person across ships).
- **Size:** a few lines: the visitor's word to the captain put as a word (`add_word`, "a word from Captain Bowen, a visitor") as a captive's is not, with a test. Small. It touches a model's seat (it wakes it).

### Note 43: say what a light is
- **What it is:** a design choice written into the code, now asked to change.
- **Evidence (shown):** the Speedwell's officer at 54,634 (`m8-merchant-schooner-scilly-aground`): "A light sighted ENE on the larboard bow — I'll note it". The frigate cruise's captains: "a light abeam to starboard, bearing ESE" (321,675), and the Cygnet's captain working out that two steady lights are "Ushant's and another" (324,023).
- **Where it lives (read):** `freesail/world/lookout.py:11` ("A light at night is 'a light': the lookout does not know whose it is, though the reading's data names it for the master and the tests") and `:1546` (`f"A light {relative}, bearing {point}."`). The line's data names the light; the words do not.
- **Known already?** No.
- **Size:** a design question for the owner (what a lookout may tell of a light: its height, steady or flashing or revolving, its colour, a ship's lantern by its height and motion), then small: the words from the chart's light's own character (the chart's lights carry `lit_in`) and from a ship's lights. It touches what every seat is served.

### Note 44: a floor of waking for every station but the director
- **What it is:** a design ruling, much of it booked.
- **Evidence (shown):** the Speedwell's officer stood by at 20:15 "until eight bells, or the change of the watch, or a light seen, or an urgent event" and slept nearly four hours while she was worn round and sailed onto the Lizard (§3 a). In the Roscoff save the officer's own stand-bys name a long list ("the turn of the tide, or a strain warning, or the anchor dragging, or aground, or a word on deck, or an urgent event, or a sighting ...", 1,800). The model chose the list; nothing kept a floor under it.
- **Where it lives (read):** a station's policy is "every glass and on notable and urgent events" (each save's `agents[].station.policy`). A stand-by names its own events and replaces that. Urgent always wakes. A notable line wakes a stand-by only if named, except "a notable event that speaks of danger" to a station with the deck (`harness.py:1836-1841` `_danger_in`). A signal read is already notable (`lookout.py:1035`). Gunfire seen from another ship: package 136 added "guns run out" between the lookout's looks (`crews.py:435-438` on the trunk); a fight between two others on every crewed log is package 139's.
- **Known already?** **Yes: package 139, waking and telling** (booked 10 December, not launched): "a floor of events that every stand-by keeps whatever the model names ... The owner's principle: 'a false-alarm wake is better than a slept-through event.'" Note 44 adds two things to it: notable events as the default floor, switchable off only with a warning, and a signal read.
- **Size:** package 139's. The owner's wording should go into its brief as it stands.

### Note 45: captains at far detail sleep forever once turned in
- **What it is:** a fault.
- **Evidence (shown), `m8-frigate-cruise-2`:** the Busy's captain (business-23), at far detail, handed the deck to his book and "Turned in below, in the cabin, asleep until called" at 324,026 (00:00, 16 May). He is never sampled again to the save's end at 417,766, twenty-six game hours. The Cygnet's captain did the same at 381,606 and slept to the end. The player at 417,587: "both the captain of the Cygnet and the Busy have been asleep for quite some time, perhaps worth trying to wake them". The director's `say as` to their lieutenants at 417,591 was the only call.
- **Where it lives (read):** a sleeper's stand-by ends when he is called, at an urgent line, or "when he wakes rested" (`harness.py:405-421`). The only place "rested" is given is the needs keeper's look (`freesail/world/needs.py:426-429`, `holder.wake_rested()`), ticked once a minute by `World._tick_needs` (`freesail/core/world.py:2653`, `:2724-2735`) for a hull that is awake. A hull at far detail runs `far_tick` instead (`freesail/world/crews.py:386-455`). It ticks the lookout, the dealings, the people's moves, the bells and the stations, **but not the needs**. So a far captain asleep below never wakes rested, and nothing urgent reaches a ship alone at far detail. The model captain's cutter shows the far detail's other edges: the Folie à Deux's captain found "the book unloaded itself when she went to far detail" (16,864), standing orders and a noon sight refused "while she sleeps at far detail" (25,225; 26,761).
- **Known already?** No.
- **Size:** small: the needs ticked for a far hull's stationed people (or at least the sleeper's fatigue and his waking), with a test of a far captain who turns in and wakes. It wakes seats, so it is under package 139's eye.

### Note 46: the kedge laid out, hove short and weighed again and again while aground; an anchor let go aground; a tow
- **What it is:** missing features, and one refusal to check.
- **Evidence (shown), `m8-merchant-schooner-scilly-aground`:** aground on the Stags at 68,401 (§3 a). The officer: "lay out a kedge to the S" (68,429), "heave in the kedge to twenty fathoms" (69,864), "Kedge comes home — she lies too hard on the rock" (70,476). The captain: "Weigh the kedge" (97,451), "Heave short the kedge" (97,457), "heave short the kedge" (126,017), "weigh the kedge" (126,319), "back the kedge" (132,570), "weigh the kedge" (133,218). The officer at 126,005: "She did not float at high water".
- **What the game answered (shown by the whole replay on PILOT):**
  - Laying out and heaving in worked. "The kedge let go from the long-boat ninety fathoms to the S" (69,626), after "'Lay out the kedge' will follow 'heave the log', which the hands are still at" (68,430). Then "The kedge comes home along the ground: she lies too hard on for it to heave her off, and must wait for more water" (70,290).
  - **Heaving short works, every time:** 97,457 ("Hove short on the kedge: twenty-four fathoms"), 126,017, 133,224.
  - **Weighing is refused aground, every time:** "Order not carried out ('Weigh the kedge'): she is aground" (97,451; 126,319; 133,218); also "weigh anchor" (132,557) and "weigh the stream" (133,208). So a kedge once laid cannot be weighed and laid out again in a better direction while she is aground, which is exactly what a ship on the ground does.
  - **Letting go an anchor is refused aground:** "let go the small bower" (98,547) and "let go the stream" (126,325): "she is aground".
  - **"back the kedge"** is not understood ("There is no such part as the kedge in this ship", 132,570), though "back the anchor" backs the kedge with the stream anchor (132,575 to 132,859). "unback the anchor" is not an order (133,201).
  - The headsails and yards laid aback to work her off were taken (132,094; 135,725). She never moved: aground at every sample to the end.
- **Where it lives:** the refusals "she is aground" are the anchor road's; I did not trace their line (package 134 is rewriting it). The engine's anchor words (package 90, merged) gave "back the anchor". Towing off, by her own boats or another ship, is not built.
- **Known already?** Package 134 is the place for weighing and laying out a kedge again aground, and for letting go an anchor aground. Towing is new.
- **Size:** the refusals are lines in package 134's road plus tests (lay out, heave in, weigh, lay out again, aground); "back the kedge" a word. Towing is a system of its own (boats, a hawser, another ship): a design question.

### Note 47: a boat sent ashore with a person made in the scenario brings him back stuck "in the boat"
- **What it is:** a fault that loses a seat's whole game.
- **Evidence (shown):** `m8-robert-dawley-stuck` and `m8-robert-dawley-voyage-end` (the same game; the stuck save is its first 10,448 ticks). At 1,143 "Send the boat ashore with Robert Dawley". The boat came back at 3,884 ("The boat alongside"). From then on Dawley's every move was refused: "come aboard", "go to the quarterdeck", "go ashore" (3,905; 5,496-5,497), "You are in the boat; wait until you are aboard" (`freesail/world/movement.py:694`), "hire a waterman" (11,783), even "go below" after he had slept in the cabin (38,773: "readings say aboard in cabin, header still 'in the boat'"). His stand-bys read "Turned in below, in the boat, asleep until called" to the last (230,588). He was in the boat, by the movement rule, for sixty-four game hours, the whole voyage. The captain hoisted the boat out and in (5,595; 6,093), sent the boat "for robert dawley" (6,625) and "the yawl ashore with robert dawley" (10,394-10,411); nothing freed him.
- **Where it lives (shown by replay with his record followed, and read):** the boat's phases look up each passenger by `world.people.find(pid)` with his *id* (`freesail/world/dealings.py:3159-3161`, `:3185`, `:3215`, `:3243`), but `People.find` (`freesail/world/people.py:1158-1186`) finds by *words* (a role, a surname, a name). Dawley's id `author_robert_dawley` is none of these, so he was never named in the boat, never landed, never put back aboard, and the boat's list was emptied with him still "in the boat". Details in §3 b. The same on the trunk.
- **Known already?** Near note 27 of 10 December (a visiting officer "lost" aboard with no person) and package 140 (one person across ships). Not this case.
- **Size:** small: the boat's lookups by id (five places), with a test of a scenario's passenger sent ashore and back. It should go first: it loses a seat's whole game, and nothing the player can type frees him.

### Note 48: a click on the chart gives the place and the charted depth
- **What it is:** a missing feature of the page.
- **Where it lives (read):** `client/map.js:369-420`: a click with no pencil tool in hand does nothing. The code already turns a pixel into a place (`self.placeAt(x, y)`, used by the pencil). The charted depth wants a small query of the server. A model's equivalent: the director's `truth(at=...)` gives a point's depth by the chart (`tools.py` about line 1925), and no ship's station has one.
- **Known already?** Not carried. Package 99's ruling (the views under the knowledge rule) governs it: a click gives what the chart the ship carries says, never the truth.
- **Size:** small for the page (the place); the depth by the ship's own chart is a query and a test; for a model a reading `the depth by the chart at <place>`. A day's package.

### Note 49: models see a square sail shaking for a moment when full and by, and bear away too far
- **What it is:** a fault of the reading (too keen), with a model's over-reaction on top.
- **Evidence (shown), `m8-model-captain-cutter`:** from 25,230 to 36,621 the captain and the officer fight the "shaking" on every board. 27,795 "she was pinched"; 28,143 "square sail and topsail shaking — no gain"; 28,149 the captain's rule to the officer, "if the apparent wind comes forward of 47 degrees or a square sail shakes, bear her away a point on your own word"; then the officer bore away again at 28,153, 30,621, 32,585, 32,780 and 34,774. The cutter would not lay better than NW by N on a WSW wind, and she slid "up-Channel toward Plymouth" (34,785). The player, at Mr Pascoe's seat, told them to take in the square sail and brace the topsail sharp up (36,012). At 36,621: "she now lays NW (310°) ... where she would not lay past NW by N before". In `cutter-out-of-l-orient-at-santander` the officer met the same in calms (548,189: "every sail shaking").
- **Where it lives (read):** `freesail/api/readings.py:915-955 sail_reading`. "Shaking" is decided at each look as `awa < luff` (`:948`), the apparent wind's angle at that second against the sail's luff angle, with no time over which it must hold. In a seaway and with the helm working, the apparent wind swings by a few degrees, so a sail set close to its luff reads "shaking" one second and not the next. The event "a sail shaking" (`readings.py:3272`, `sail.shivering`) is the physics' own flag and is not what the models saw.
- **Known already?** No.
- **Size:** small: "shaking" read over a short span (most of the last half minute), or "shaking at times" and "shaking" told apart. It moves what every seat is served and some pinned readings. A day's package.

### Note 50: the command-line agent for more flexible seating
- **What it is:** a design question and a door's settings, not a fault of the game.
- **Where it lives (read):** the game's door for a model is an ordinary MCP server (`freesail/agents/mcp_server.py`). Any client that speaks it can seat a station, and the game does not care which. How seats are added (by editing a client's configuration and restarting it, or by starting a session) is the client's. The time a call may be held is already a setting of the game's door: `--wait` / `MCP_WAIT_S`, fifty seconds by default because "the desktop and ... clients cut a call [after sixty] whatever the progress", and up to four real hours (`mcp_server.py:38-50`, `WAIT_CEILING_MAX_S = 14400.0` at about line 200). Progress notices go every fifteen seconds (`PROGRESS_EVERY_S`). So the owner's finding (a client's tool timeout can be raised) needs only the client's own setting and `--wait` raised to match. The game needs no change to benefit, and the stand-bys would need refreshing far less often.
- **Known already?** The owner's news of 17 December is carried (`CarriedForward-M7.md`, "A second maker's agents at the game"). `docs/dev/LocalSessions.md` and `docs/agents/Harness.md` describe the door's configuration.
- **Size:** a page of the guide (how to seat from a command-line client, with `--wait` raised) and a trial by the owner. No code.

### Note 51: is the game's clock a chronometer?
- **What it is:** a design gap, as the owner suspects.
- **Where it lives (read):** the ship's time is `start + tick` seconds (`freesail/core/clock.py:26-27`), exact, and the same wherever she sails: a perfect watch kept on the scenario's start, shown in every header and every sample ("Morning watch (05:01)"). The navigation models a chronometer apart (`freesail/world/reckoning.py:5106-5447`: "There is no chronometer aboard: the longitude is by account, and by lunar"; its error and its winding), and the sights use that. But anyone who reads the header against a sun sight has a perfect chronometer of the starting meridian, and the ship's day does not shift with her longitude.
- **Evidence:** the long passages do lunars and time sights (`cutter-out-of-l-orient-at-santander` 365,682 "observe the sun for the longitude", 415,787 "take a lunar"; the Roscoff master's lunar at 74,018). No save shows a model using the header's time for a longitude, but nothing would stop it.
- **Known already?** No.
- **Size:** a design question for the owner: should the shown time be the ship's own (apparent time by her account, set at noon), with the true time only on a chronometer she carries? A medium change; it touches every seat's header and the pinned logs.

### Note 52: an enemy's or an unseen ship's stations hidden by default
- **What it is:** a gap of knowledge (what the player is shown).
- **Evidence:** `m8-frigate-cruise-2` at 417,587: the player knows the far Busy's and Cygnet's captains "have been asleep for quite some time". The stations table shows it.
- **Where it lives (read):** `freesail/ui/harbour.py:1162 stations` lists every station held on every hull with its door and its last line, for the player's page.
- **Known already?** Package 99 (the views under the knowledge rule; held by the owner) in spirit; not carried as such.
- **Size:** small: the table shows another hull's stations only when the player asks for the owner's view (as the owner, not as the player in the world), with a warning. A design question first: is the stations table the owner's (outside the world) or the player's (inside)?

### Note 53: news that travels and is traded
- **What it is:** a feature of the world that moves.
- **Where it lives (read):** today news is a port's list (`port.news`, served whole in the director's truth, `readings.py:4598-4616`) and the quay's rumours (`business.rumour`, brought off by the boat, `freesail/world/dealings.py:3270-3280`). Nothing carries news from port to port by ships, dates it, or lets it be bought, sold or false.
- **Known already?** It belongs to "the world that moves and the career" (`CarriedForward-M7.md` §9).
- **Size:** a design question for the owner, after the world that moves.

---

## 2. Notes 1 to 35: where the new saves add evidence

- **Note 1 (a `say as` aboard another ship goes to the wrong log): still.** `m8-frigate-cruise-2` 269,888: the director's `say as Mr Jenkins` (the Cygnet's lieutenant, the player standing on her deck) returned "it reached the ship the player is aboard (the Cygnet)". The player at 269,970: "that word might only have gone to the log of the Amazon ... it doesn't show here". In the Roscoff save (9,446) the director's correction by `say as` a man ashore was "heard only ashore, not aboard", which is right, but the director had expected the player to hear it.
- **Note 15, 19, 21 (waking): worse in effect.** The Speedwell was put on the rocks while her officer slept through a wear and two sightings of the land close aboard (§3 a). The Cygnet's captain was not woken by the player's word (note 42). Two far captains never woke (note 45). All of it is package 139's (booked, not launched).
- **Note 18 (a seat on another hull is served the player's chart): still, and now shown with an enemy.** `m8-model-captain-cutter` 28,001, the privateer Folie à Deux's model captain: "The chart by account puts the ship at 49°48'N 4°02'W — not the 49°59'N 4°43'W of the readings". That is the player's Sherbourne's account, drawn for the enemy's captain. At 29,733 the player, speaking `say as Mr Bradley`, told him "you are receiving the enemy's chart". The captain then had a man who is in nobody's muster put under guard (30,632 to 30,780). The mend is placed in package 135's seats' step (package 137's row) and is not on the trunk.
- **Note 20 (the queue): shown where it matters most.** Aground and stove at 68,401, the officer's "lay out a kedge" was answered "'Lay out the kedge' will follow 'heave the log', which the hands are still at" (68,430, replay). The kedge was let go at 69,626, twenty minutes later. The Cygnet's captain was misled by a queued wear (§6).
- **Note 27 and 35 (a person across ships and boats): worse.** Robert Dawley was lost "in the boat" for the whole voyage (note 47, §3 b). In the Roscoff save the officer wrote at 4,010: "the readings' 'people' and 'where am I' lag the log ... the readings still put [the captain] in the boat", after the long-boat was alongside and the captain in a waterman's boat.
- **Note 33 (books): beside note 38.** The drafted books and the papers are two shelves (note 38).
- **Note 16 (rescue after a foundering):** the enemy three-decker went down at 11,238 in `m8-three-decker-encounter`, "her people are in the water and her boats" (replay). At 11,280 she was "out of sight", and the log says nothing more of her people: nobody picked them up, and no line put it to the player. Still as on 10 December.
- **Notes 13, 14, 22, 25 (friend and foe; musketry after a strike; `engage` by name; the roll): see §3 c.** In short: on PILOT the marines kept firing into the 64 after she struck and after possession was taken (`m8-74-vs-64-encounter` 9,660; 9,720), and a broadside by order went into her after the strike (9,611). On the trunk the musketry is held, but a gun fired by name still fires at a struck ship. `engage her` with no enemy in sight is refused and `engage a schooner` / `engage a ship` is taken, as package 136 means. "Fire on the down roll" was replaced by "fire as she bears" without trouble (`prince-de-neufchatel-boarding-action` 57,261 to 57,285).

---

## 3. What else the eleven saves show, heaviest first

### a. The Speedwell on the Stags (`m8-merchant-schooner-scilly-aground`; replayed whole on PILOT)

**Where she took the ground.** At 68,401 (00:00:01 on 22 June) at **49.9499 N, 5.2195 W, about 1.1 km west-south-west of Lizard Point**, not at Scilly. The save's name is the voyage's start. Replay line: "She has taken the ground forward, on the Stags (rock): one fathom and a half of water by the chart, and she draws 11 feet; she struck at two knots, heeling 0 degrees, the tide falling." The data: `"bottom": "the Stags (rock)", "where": "forward", "depth_m": 2.36, "rock": true`, tide 4.36 m.

**What the chart she sails by says there.** The depth tiles give **20.9 m** under her centre (`chart.depth_at` at that tick). She struck a charted *danger*, the Stags, a rock feature that `Chart.danger_under` tests beside the tiles (`freesail/world/ground.py:161-166`), whose water was 2.36 m at that tide. So the chart is right that a rock is there and the tiles alone would not have shown it. **This is not one of carried fault 122's harbour patches** (Pendennis, Drake's Island, the Garrison of St Mary's, Recouvrance), nor near one. The nearest of them is the Garrison of St Mary's, which she left safely by Crow Sound with a pilot aboard. The four drowned landmarks did not touch this voyage. The depth under her in St Mary's Road and Crow Sound was read by the officer from the chart and the lead (`dumps/...scilly-aground.txt` 18,487: "Sounding 6fm (3.5 chart) loose sand").

**What she was told before it, and what was true.** All from the replay's log, which carries the play's own lines (the officer's notes at the same ticks agree):
- 32,557: the officer's own standing order: "every half watch then shape a course for six miles south of the Lizard". It had no next mark, though the captain's night orders (52,071) were "keep her shaping for the offing of the Lizard, then towards a second mark off the Eddystone and Plymouth".
- 54,933 (20:15): the officer stood by "until eight bells, or the change of the watch, or a light seen, or an urgent event". It had already seen the Lizard light at 54,634, so "a light seen" would not come again for it.
- 61,357 (22:02): the standing order fired: "Shaped a course for six miles south of the Lizard: NW by W by account, a mile. Allowing the flood ... steer WNW to make it good ... WNW (287°) lies too near the wind to be laid; she is worn round". She had passed the point. The order turned her back for it.
- 61,631: "Wore ship; braced sharp up on the larboard tack, heading NW by N (330°), full and by." From then she lay full and by, her head coming round to N (TRK 66,000: heading 001°), for two hours, closing the Lizard. That is carried fault 84's kind: a course shaped too near the wind kept full and by on one tack, said once.
- 67,800 (23:50): "The land about the Lizard close aboard on the starboard bow, bearing NE by N, distant nine cables." 68,040: "The Lizard bearing NE by N, distant seven cables." **Both at routine severity.** By `freesail/world/lookout.py:525-533` a sighting is notable only if it is a danger, a sail, or the first landfall. "Close aboard" land is not. The Stags were not sighted at all (night, haze).
- 68,400: eight bells woke the officer. 68,401: she struck. 68,640, after the grounding, the first notable line about the Lizard: "The Lizard bearing NE, steady and closing: distant five cables."
- The officer's first note after waking (68,408, from the save): "We've wore onto the larboard tack heading N by E ... with the Lizard five cables NE by N on the starboard bow and a light there. The six-mile offing is made good." It never saw its own ship's state between 20:15 and 00:00.

**After.** The pumps held the leak (30 tons an hour against 10½). The kedge was laid 90 fathoms to the south. The master's line at 68,401 said "she will not float before the flood, and the master makes it a quarter past one in the afternoon". She did not float then, nor at all: aground at every sample to the save's end, 19.4 hours later. She had struck near high water on a falling tide (4.36 m), and the next high water was only 4.43 m (TRK 113,400). The officer stood by "until afloat" through two tides, on the master's word. The orders that met the ground are under note 46.

**What it means.** Three things lost the ship, each small: an order that shapes for a point already passed and lies full and by toward the land; land close aboard at night said at routine severity; a stand-by that let the model leave out the deck's danger. The third is package 139's floor; the second is one line (`lookout.py:527`: land within the "close aboard" mile notable, as a danger is); the first is fault 84 with a safeguard: a shaped course that would wear her toward land within some miles should say so at notable severity.

### b. Robert Dawley in the boat (`m8-robert-dawley-stuck`, replayed whole on PILOT with his person's record followed; `m8-robert-dawley-voyage-end` read as data)

**What was stuck.** The person record of a passenger made by the scenario, id `author_robert_dawley`, role "author". The replay's probe (`replays/dawley_stuck.pilot.txt`):
- 1,144: `aboard=False where=boat hull=None`; the boat's people `['author_robert_dawley']`.
- 2,059, the boat "landed at the quay at Hugh Town": he is still `where=boat`. He was never landed.
- 3,884, the boat back and the price list written up: the boat's people emptied, and he is still `aboard=False where=boat` to the end.
- The boat's line at 1,463 reads "The long-boat away for the quay at Hugh Town, for the prices and what news there is", with no "with Robert Dawley".

**Why (read, the cause certain from the code and the probe).** The boat's phases look each passenger up by **`world.people.find(pid)`** with his *id* (`freesail/world/dealings.py:3159-3161` "away", `:3185` "ashore", `:3215` "returning", `:3243` back alongside, which sets `aboard = True` and writes "came aboard from the boat"). But `People.find` (`freesail/world/people.py:1158-1186`) finds a person by *words*: a role, a surname or a name. `_words("author_robert_dawley")` is "author robert dawley", which is no role, no surname ("dawley") and no name ("robert dawley"). So every lookup returns None and the code skips him without a word. He is never named in the boat, never landed, never put back aboard, and the boat's list is cleared with him still in it. Why it works for others I did not trace: the captain's id is "captain", which `find` answers, and I did not read how the company's ids are made; a person whose id is not his own words is lost this way. The same lookup by id is in `dealings.py:3032`, `:3070-3072`, `:3883` and `:3898`. Identical on the trunk.

**What did not get him off.** Every road the game has refuses a person "in the boat": `movement.py:694` "wait until you are aboard"; "send for robert dawley" ("he cannot be sent for", 4,233); "send the yawl ashore with robert dawley" ("Robert Dawley is in the boat", 10,411); "hire a waterman" (11,783 in the voyage save). Hoisting the boat out and in (5,595; 6,093) does nothing. His readings meanwhile put him in the cabin or on the quarterdeck (38,773, "header still 'in the boat'"), so his model was told two places at once. He drafted, ate, drank and slept "in the boat" (10,586) for sixty-four game hours.

**Size:** a line in each place: the boat's lookups by id (a `by_id`), with a test of a passenger made by the scenario sent ashore and back. Small, and it should come first: it loses a seated person's whole game.

### c. Who fired on whom, and under what colours (the two encounters and the boarding action; replayed whole on PILOT; the 74 against the 64 also replayed on the TRUNK to tick 10,400)

None of the three has a station; the rules captains alone fight the other side.

**`m8-74-vs-64-encounter`: the player's 74 Bellerophon against the French 64 Renard (Captain Webster), a rules captain under false British colours.**
- The 64 answered every private signal "with a guess: a flag we hope will pass" (540, 2,520, 4,800). Every hail, whatever was asked ("What ship is that?", "hoist your true colours", "Why do you not make the correct private signal?"), she answered **"The Active of Liverpool, from Liverpool for Falmouth, in ballast"**, or "She makes no answer but sail". A two-decker of 64 guns gave a merchantman's canned identity, ten times (5,247 to 6,524). That is the 10 December triage's extra 11 (a rules-held vessel's canned answer) in its worst form, and near carried fault 102.
- From 5,340 to 9,540 her captain's state turned "evading" and "on passage" every sixty seconds, each turn loading its book again (the 64's log, about seventy lines).
- **The player fired first**, at 8,828 ("A seventy-four opens fire on us at a cable"), after an hour of wrong replies. That is the player's right. **The 64 never fired a gun** in the whole action. She did not clear for action, run out or answer, and struck at 9,600 after twelve minutes of broadsides.
- **After the strike** the player's "fire the starboard broadside" (9,611) and "engage the ship on both sides" (9,621: "She has a sixty-four for her mark on both sides") were taken. At 9,660: "41 shot at a sixty-four: 36 struck her" and "The marines fire by volley ... 57 of her people seen to fall". At 9,720, **after possession was taken (9,689)**: "The marines fire the small arms at will ... six of her people seen to fall". That is note 14 of 10 December, here with a ship taken.
- **On the trunk** (package 136 merged): the same opening. The 64 still guesses the reply, still answers "The Active of Liverpool ... in ballast", and still never fires. The 74 still fires first (8,822). The flip of state every minute is gone from her log. She strikes sooner (9,060, "the hands will not stand to the guns"), and from there the trunk's replay parts from the play, so the owner's later orders meet another game. No musketry is logged after the strike on the trunk. But the owner's named forecastle guns (9,367; 9,371) still fire into the struck ship ("Two shot at a sixty-four: two struck her", 9,420). So 136 has held the small arms, but a gun fired by name is not held at a strike.

**`m8-three-decker-encounter`: the player's (British-held) Purísima Concepción against a French three-decker.** The stranger showed British colours (120). At the player's private signal (526) she shifted to French colours (540), made a reply (720), and **opened fire first, at 7 cables** (815). That is honest, as package 136 would have it. She struck at 10,020. "Take possession of her" was refused: "The Renard lies 1.4 miles off, beyond a boat's pull" (10,034). **She went down at 11,238**, twenty minutes after striking: "her people are in the water and her boats". At 11,280 she is "out of sight", and nothing more is said of her company in the water. No rule picks them up, and no line asks the player to (note 16 of 10 December, the rules captains' pass).

**`prince-de-neufchatel-boarding-action`: the player's hermaphrodite brig under British colours against an American merchant schooner.**
- At 55,545 the schooner, a rules captain (Mr Ridgely), answered the hail truly: "The Rising Sun of Boston, from Boston for Falmouth, in ballast", under American colours. **She was neutral.**
- "Engage her on both sides" was refused, "There is no enemy in sight to engage" (55,636). "Engage a schooner on both sides" was taken (55,646), and the player opened fire (55,920 on).
- The schooner never fired, never hove to, never ran. Her captain held his course "by the rule of the road ... we stand on" (55,620) and kept shaping his leg under fire (57,060, "By standing order 'the leg': shaping a course ...") while reeving shot-away lines and plugging holes for forty minutes. A merchant in ballast fired on at a cable's length goes on as if at peace.
- Her captain's "repel boarders" was refused by the game: "The company is not at quarters: 'beat to quarters' first" (58,320). She was carried by boarding at 58,349; Mr Gist was killed by a musket ball. "A topsail schooner has changed hands: the small arms hold their fire" (58,350): the musketry was held at the moment of carrying, unlike in the 74's case.
- She was sent "for Portsmouth" as a prize, with 30 of her people taken aboard the brig. Whether a neutral in ballast is good prize, and whether a court will say so, is not asked by the game (the prize court is package 74's road).
- **Against package 136's standard** ("a rules-based captain never fires first on a ship that shows his own nation's colours; doubt makes him wary, only a hostile act makes him fight"): in all three the rules captains fired first only once, honestly (the French three-decker). But two rules captains under fire **did not fight back or flee**: the 64 and the merchant schooner. 136's standard covers who may fire first, not what a rules captain does when fired on. That belongs to the rules captains' pass, and should be a scene of its standard: a warship under false colours, found out and fired on, fights or runs; a merchant fired on heaves to and strikes, or runs.

### d. The privateer at anchor off Roscoff (`privateer-schooner-anchored-in-roscoff`, read as data)

**How she came to anchor.** The scenario lets go her best bower at tick 0 in the road of the Isle of Bas, "fixed 48° 44' N, 4° 01' W, good to a cable". At 27: "The best bower is down in eight fathoms with forty fathoms veered out, five times the depth; the log warns that on that scope she will swing within a cable of the land to the NW by N". At 107, "Brought up by the best bower in eight fathoms with forty fathoms of cable out ... the strain on it slight". Sand, "good holding" by the master (165). Her draught is 11 ft. The master's low water leaves "four fathoms and a half ... twenty-seven feet" (12,618).

**Whether she held.** She held, on forty fathoms, for the whole twenty-five hours. But she **ranged about her anchor** with the wind against the tide, as carried fault 92 (package 134's builder) describes. At 10:56 (21,382): "she is making sternway, her head W 276, the land about Pointe de Pergueridre close aboard abeam to larboard, S by E, two cables, and the strain on the cable risen to 0.08". At 11:06 (21,984): "her head NNE, SE by E, W, NNW and now E by N in half an hour". At 13:00 (28,804): "her head S by E, the land about Pointe de Pergueridre right ahead, SSE, a cable". At 00:30 (66,641): "She has ridden through the ebb without a drag ... her head from SW by W to NE by E, always within her forty fathoms." So she swung through the full circle a cable from the land on two sides, and never dragged. For package 134: a scenario's own anchorage puts a ship on five to one a cable from two shores, and the circling of fault 92 brings her stern within that cable at each turn. Both officers and the master warned of it at tick 27 and 156, and none was ever ordered to shorten in or moor.

### e. Stations that slept through what they should have been woken for, or woke and misread it

The owner's principle: a false-alarm wake is better than a slept-through event. In the order of harm:
1. **The Speedwell's officer, 20:15 to 00:00, the ship worn round and standing onto the Lizard** (§3 a). Its stand-by left out the danger; the two land lines were routine.
2. **The Busy's and the Cygnet's captains asleep below at far detail** for 26 and 10 hours, never woken rested (note 45).
3. **The Cygnet's captain not woken by the player's word on his deck** (note 42).
4. **The Speedwell's officer waited "until afloat" through two tides** (68,431 to the end) on the master's line "she will not float before the flood, and the master makes it a quarter past one". She did not float. The line was a promise the ground could not keep (§3 a).
5. **Robert Dawley's long sleeps "in the boat"** (to 79,109 seconds between wakes, 150,362 to 229,471). He was a passenger and nothing was at stake for him, but his wakes were "a notable event" 98 times, many of which carried nothing for a passenger.
6. **The Cygnet's captain misread a queued wear as done** (273,244, §6), and the work in hand did not tell it otherwise.

Counts of wakes, from the station acts (`tools/wakes.py`, `dumps/wakes.txt`). "Woke and gave no order" counts wakes after which the station gave no order before standing by again (a word said is not counted as an order, so it overstates the idle wakes somewhat). It is not counted for the directors, whose world orders are not station acts.

| Save, station | Wakes | Woke and gave no order | Longest between wakes | What it was |
|---|---|---|---|---|
| Speedwell (Scilly), officer of the watch | 157 | 49 | 14,397 s (82,803 to 97,200) | aground, waiting "until afloat" |
| the same, while she sailed onto the Lizard | | | 13,467 s (54,933 to 68,400) | **in danger, slept through** |
| Robert Dawley voyage, officer of the watch | 332 | 243 | 16,255 s | turned in below |
| Robert Dawley voyage, Dawley | 192 | 140 | 79,109 s | stuck "in the boat" |
| Robert Dawley voyage, lookout | 74 | 48 | 14,398 s | |
| Model captain's cutter, captain | 80 | 39 | 3,577 s | |
| Model captain's cutter, officer of the watch | 60 | 14 | 7,219 s | |
| Model captain's cutter, Folie à Deux's captain | 65 | 38 | 600 s | woken every five to ten minutes by its own choice |
| Frigate cruise, the Busy's captain | 86 | 28 | **93,740 s to the save's end** (324,026 to 417,766) | asleep below at far detail |
| Frigate cruise, the Cygnet's captain | 63 | 31 | **36,160 s to the save's end** (381,606 to 417,766) | asleep below at far detail |
| Roscoff, officer of the watch | 130 | 53 | 5,775 s | turned in |
| Roscoff, master | 75 | 54 | 9,401 s | 45 of its wakes were "a word on deck" |
| Cutter to Santander, officer (local runner) | 74 | 63 | 14,393 s | at anchor |

The Robert Dawley officer's 137 wakes on "a notable event" with 243 wakes giving no order, and the Roscoff master's 45 wakes on "a word on deck", are the other side of the principle: wakes that cost a sample and change nothing. They are cheap beside a ship lost.

### f. The viewer and the pictures models asked for

- **A model asked for a picture and was told it does not see.** Roscoff 25,220: the officer, asked by the captain what it made of "the view", described the ship from the starboard quarter. At 25,288 it said plainly: "No, sir, I must be plain with you: I do not see a picture as you do. What I had was the ship's view put into words for me". The view a station is served is words on this door. That should be said to the player, or the picture served, at the view's gate.
- **A model read the player's chart as its own** (the Folie à Deux, §2, note 18). It is the one leak across sides, and the seats' step of package 135 is where it is mended.
- **The charts were read and used well when they were the ship's own.** The Speedwell's officer read the harbour chart and the coast chart at St Mary's (4,275; 4,286) and named every mark and danger right. The Folie à Deux's captain drew the chart at 32,190 and 46,297 and read the "grey oval of doubt" about his account. The chart is doing its work for a model.
- **No save shows the WebGL view itself**, since a save carries no picture. The owner's notes on the view this week (43's lights, 48's click, 52's table) are in §1.

### g. What would lose a player's game

- **Every save loads.** The five replayed whole or in part ran without error on PILOT; the other six each loaded through `load_report` to tick 600 on PILOT (16 to 44 seconds each), the loader saying "The save is this build's (m7, rules be70ab6ac5279da5)" (`replays/load_check.txt`).
- **A seated person can be lost for the game** "in the boat" (§3 b). Nothing the player can type frees him.
- **A ship that has struck can be fired into by name** (§3 c), on the trunk too.
- **An order answered as taken may not be done**, and the save cannot show it. A station's order act keeps the echo ("By the captain: sending the launch to the Busy with the letter for Captain Penrose", four times, 272,572 to 272,576), never the game's answer. The Cygnet's captain then believed for hours that his letter had gone. The director found at 294,476 that it "is still in Captain Hudson's keeping". Without the answers in the save, no reader can tell whether the game refused, queued or lost the order without a replay. For a save of 417,766 ticks with five stations, that replay is an hour or more. Recommendation: keep the game's answer to each station order in its act.
- **Package 138 is not merged** (the twelfth of the heaviest findings). The saves with stations here were replayed on PILOT by the transcript road and, where checked against the save's own acts (the Speedwell's officer's notes, Dawley's), the replay carried the play's lines. I did not test whether the long saves with stations (the frigate cruise, the Dawley voyage) follow the play to their ends.

---

## 4. A proposed grouping

**Work already in hand or booked, which these items join:**
- **Package 139, waking and telling** (booked 10 December, not launched): notes 42, 44 and 45; §3 a's routine land line made notable within the close-aboard mile; §3 e's list. Add the owner's note 44 wording to its brief as it stands. Note 42's mend and note 45's mend are each a few lines and could go first, alone, as a small hash under 139's name.
- **Package 140, one person across ships** (booked): note 47 and §3 b. Its first step should be the boat's lookups by id, which is a line in each place and should not wait for 140's design.
- **Package 134, the anchor's road and cable** (in hand): note 46's kedge used again and again while aground (weigh and let go refused "she is aground"; "back the kedge" not understood), and §3 d (a scenario's anchorage on five to one a cable from two shores; fault 92's circling).
- **Package 135, the view, its seats' step** (in hand): note 18 shown with an enemy (§2), and §3 f.
- **The rest of package 51, the director's tools** (placed with the world that moves): note 37. The markets and news left out of a `within` read is a line that can go now.
- **The rules captains' pass** (booked; the stronger tier): note 40; §3 c's rules captains under fire who neither fight nor flee nor strike; the 64's merchant's answer to every hail; §3 c's foundered crew left in the water (note 16).
- **Package 143, orders: the queue, "keep", the books** (booked): note 38 (the two shelves), note 41 (stow the small arms), and the queue's answers (§6, fault 124's kind).
- **Package 128 step 3 and the suite** (in hand): nothing new, but the readers' cost of replays is in §5.

**Small mends that could ride together (a day's package, "the small words of 17 December"):**
1. The boat's lookups of its passengers by id (`dealings.py`), with a test of a scenario passenger sent ashore and back (§3 b). **First.**
2. The visitor's word to the captain wakes him (`stations.py:684-721`) (note 42).
3. A far hull's needs ticked so a sleeper wakes rested (`crews.py:386-455`) (note 45).
4. Land within the close-aboard mile said at notable severity (`lookout.py:527`) (§3 a).
5. "Shaking" read over a short span, not one second (`readings.py:948`) (note 49).
6. `return the small arms` (note 41).
7. The drafted books shown in the ship's papers and found by `read` (note 38).
8. The markets and news left out of a `within` truth (note 37).
9. A gun fired by name refused at a struck ship (§3 c, the trunk).
10. Each station order's act keeps the game's answer, not only its echo (§3 g).

**Design questions only the owner can answer** (each with the reader's recommendation):
1. **Note 43:** what may a lookout tell of a light at night: its kind (a lighthouse by its height and character, a ship's lantern by its height and motion), or only what the period's eye could? *Recommendation: the chart's light by its character (fixed, revolving, flashing) and its height of light, and a ship's light as "a light low on the water, moving"; never the light's name.*
2. **Note 51:** should the ship's time shown everywhere be her own apparent time by her account, with Greenwich time only on a chronometer she carries? *Recommendation: yes, but as a package of its own after the view's gate; it moves every header and every pinned log.*
3. **Note 52:** is the stations table (every hull's stations and their last lines) the owner's view outside the world, or the player's inside it? *Recommendation: the owner's, shown only on asking, with another hull's lines hidden until asked.*
4. **Note 39:** should guns be shifted between ports by order (tackles, time and hands), or should stern chasers simply be carried where the ship carried them? *Recommendation: stern chasers as data first; shifting a gun later, with the gun drill.*
5. **Note 46:** towing a ship off the ground (by her boats, or by another ship): now, or with the rules captains' pass where a consort must do it? *Recommendation: her own boats with a kedge are package 134's; towing by another ship waits for the convoy work.*
6. **§3 c:** when a rules captain under false colours is found out and fired on, should he fight, run or strike at once; and should a merchant fired on heave to and strike? *Recommendation: a warship fights or runs by her force against the enemy's; a merchant heaves to and strikes at the first shot that hits, unless a privateer's papers or a letter of marque say otherwise.*
7. **§3 c:** should the game ask whether a neutral in ballast taken by a privateer is good prize (the prize court's question), or leave it to the player's conscience? *Recommendation: let the taking stand, and let the prize court refuse it and the owner of the privateer pay damages, when the court is built.*
8. **Note 50:** should the guide teach seating from a command-line client, with the call time raised (`--wait`), as a supported way? *Recommendation: yes, a page and the owner's trial; no code.*

**What bears on the owner's next gate** (the view at the pilot's standard; a second coast's heights; the xebec, polacre and tartane sailable):
- **The view:** note 18's leak (§2) and §3 f, through package 135's seats' step; note 48's click and note 52's table are the page's. Note 43 (the lights' words) touches what the view's night will show. Nothing here blocks the view's standard.
- **A second coast's heights:** §3 a shows that the chart's dangers (a rock feature) and the depth tiles are two layers, and a ship can strike a charted rock where the tiles read 20.9 m. Whoever draws the heights and dangers for the view should draw the Stags. Carried fault 122's patches did not touch any of these voyages (§3 a).
- **The xebec, polacre and tartane:** nothing in these saves.

---

## 5. Replays: what was run and what it showed

All through the game's own loader (`freesail.core.replay`, `check_replay` with `replay_anyway`, then `replay`), as `python3 -P -E` from inside the tree's checkout, with the tree put first on `sys.path` and `freesail.__file__` printed at the start of each run (every log begins with it). The tools are `/tmp/.../owner-saves-dec17-reader/tools/replay_track.py` (every hull's log, and her true position, the chart's depth and the ground sampled from a tick), `replay_person.py` (one person's record followed), and `load_check.py` (each save loaded to tick 600). The logs are in `/tmp/.../owner-saves-dec17-reader/replays/`. One process at a time, under `nice`. Each PILOT replay reported: "Replayed from its journal: there is no checkpoint beside the save. The save is this build's (m7, rules be70ab6ac5279da5)."

| Save | Tree | To tick | Wall time | Road | Used for | Followed the save? |
|---|---|---|---|---|---|---|
| `m8-merchant-schooner-scilly-aground` | PILOT | 70,000 | 375 s | transcript | the grounding, its place, what was said before it | yes: the officer's acts in the save (68,408 queries, 68,418 pumps, 68,422 report) fall in the replayed log at their ticks and fit it |
| the same | PILOT | 139,724 (end) | 651 s | transcript | note 46's every answer; whether she floated | yes, to its end, by the same check (the officer's reports of the kedge, the swing and the fog are the log's) |
| `m8-robert-dawley-stuck` | PILOT | 10,448 (end) | about 90 s | transcript | Dawley's person record at every change | yes: Dawley's acts ("come aboard" refused, etc.) are answered as he wrote |
| `prince-de-neufchatel-boarding-action` | PILOT | 63,648 (end) | 266 s | no stations | who fired, under what colours; the boarding | no stations: the inputs alone, faithful |
| `m8-74-vs-64-encounter` | PILOT | 66,249 (end) | 308 s | no stations | the same | faithful |
| the same | TRUNK (859a4317, worktree `trees/trunk`, rules 96d392e93f19597c) | 10,400 | 90 s | no stations | what package 136 changes | **parts from the play at 9,060**, where the 64 strikes earlier under the trunk's rules; the loader said so ("the log may differ from the one that was watched") |
| `m8-three-decker-encounter` | PILOT | 70,506 (end) | 213 s | no stations | colours, who fired, the foundering | faithful |
| the six others (the cutter to Santander, both frigate cruises, the model captain's cutter, the Dawley voyage, Roscoff) | PILOT | 600 | 16 to 44 s each | as the save says | that each loads | all six loaded, no error |

**Not replayed:** the two frigate cruises (293,833 and 417,766 ticks with up to five stations), the Dawley voyage to its end (292,231), the cutter to Santander (696,969), the model captain's cutter and the Roscoff save past tick 600. Their findings are from the save's own record, and §6 says where that leaves a doubt (the game's answers to station orders are not in the record).

No checkpoint came with any save, and no replay wrote or read one: fault 123 was not met.

---

## 6. Is it the model, or what the ship told it? The owner's thought tested

The owner's thought: "the primary thing holding back models from their full potential in game is the attention mechanism and specific design decisions in the stand-by and harness that sometimes obfuscate the game reality enough to cause disastrous confusion and mistakes outside the general reasoning of the model."

For each serious mistake or loss by a station in the saves with the most at stake (the model captain's cutter, the frigate cruise, the Robert Dawley, the Speedwell aground; the 74 against the 64 had no station and is left out), I set (1) what the station was told when it woke, against (2) what was true by the save's record or a replay, and asked (3) whether the difference explains the mistake.

| # | Save, station, tick | (1) Told on waking | (2) True | (3) Explained by |
|---|---|---|---|---|
| 1 | Speedwell, officer, 54,933 to 68,401: **she sailed onto the Lizard** | nothing between 20:15 and 00:00 (its own stand-by: eight bells, change of watch, a light seen, urgent); woken at 68,400 by "Eight bells" | worn round at 22:02 by its own standing order, full and by toward the land for two hours; "land about the Lizard close aboard ... nine cables" at 23:50, routine | **when** (slept through; the land line routine), with its own order's want of a next mark as the first cause |
| 2 | Speedwell, officer, 68,431 to the end: **waited for a flood that could not float her** | "she will not float before the flood, and the master makes it a quarter past one in the afternoon by the epitome" | she struck near high water; the next high water was 7 cm higher; she never floated | **what** (a promise the ground could not keep) |
| 3 | Speedwell, officer, 68,429: the kedge | "By the officer of the watch: laying out a kedge to the s." | "'Lay out the kedge' will follow 'heave the log', which the hands are still at" (68,430); let go 69,626 | **what** (fault 124's kind: the answer says it is doing what is waiting); no harm done here |
| 4 | Robert Dawley, 3,884 to the end: **"in the boat" for sixty-four hours** | movement refused "You are in the boat; wait until you are aboard", while his readings said "aboard in cabin" or "quarterdeck" | the boat had lost him (§3 b) | **what** (untrue, and contradictory). He reasoned well, tried every road and reported each refusal exactly |
| 5 | Frigate cruise, the Cygnet's captain, 269,576 to 270,676: **four words from a visiting captain unanswered** | nothing; woken by "A glass" at 270,676 | the player stood on his deck speaking to him | **when** (the word never woke him, note 42). His own words: "my stand-by swallowed his words" |
| 6 | Frigate cruise, the Busy's and the Cygnet's captains: **asleep at far detail to the end** | nothing for 26 and 10 hours | a blockade going on around them; the director told them their orders waited (417,591) | **when** (never woken rested at far detail, note 45) |
| 7 | Frigate cruise, the Cygnet's captain, 273,244: **belayed a wear he needed, believing she had worn** | his order's echo "By the captain: steering w by n", then woken by "Ten minutes have passed" | she had not worn; "she still stands SE by E at one knot" toward La Helle with a three-knot ebb (273,850) | **unclear, likely what**: the game's answer to "steer W by N" is not in the save; the work in hand did not show the queued wear as the one that would turn her |
| 8 | Frigate cruise, the Cygnet's captain, 272,572 to 294,465: **believed his letter delivered** | echoes "sending the launch to the Busy with the letter" (four times) and "giving the letter to mr jackson" | the letter "is still in Captain Hudson's keeping" (the director's truth at 294,476) | **unclear**: the answers are not in the save; no replay |
| 9 | Frigate cruise, the Cygnet's captain, 272,572 to 272,612: the long signal | "The state shows no signal in work ... the telegraph queue has dropped out of the reading" | "the long telegraphic signal has started bending on after all: sixty-one hoists" (272,612) | **what** (the work in hand did not show what waited: fault 124's second half) |
| 10 | Model captain's cutter, captain, 4,886 to 4,915: **taken aback chasing a sail** | "Her sails lifting, the wind 78° on the starboard bow: the yards are not trimmed for this course; trim for close hauled, or keep her away" | it ordered "brace up and trim for close hauled" as the line advised; she was taken aback 30 s later | **unclear**: it did what the ship's line told it; it then called it "my fault", but the line's advice and the time the braces took (not in the save) are as much the cause |
| 11 | Model captain's cutter, captain, 25,230 to 25,255: **taken aback at noon** | "Noon, or eight bells", the noon sight | it ordered "brace sharp up; steer S by W; bring her by the wind" with 9 kn of wind on a WSW wind | **own reasoning** (it wrote: "she will not hold closer than about 55°") |
| 12 | Model captain's cutter, captain and officer, 27,795 to 36,621: **could not lay her course; slid up-Channel** | "square sail and topsail shaking" at every look, a reading of one second (note 49) | she laid a point and a half higher with the square sail in (36,621) | **what** (a reading too keen), and the model's rule built on it |
| 13 | Model captain's cutter, captain, 28,540: bore away for a "quartering wind" that was a bowline | the wind backed to SW by W | geometry | **own reasoning**, caught by itself 15 seconds later |
| 14 | Model captain's cutter, captain, 21,616: **fifty miles east of its station** | a stranger to chase | its station was south of the Lizard | **own reasoning** (the passenger's word set it right) |
| 15 | Model captain's cutter, the Folie à Deux's captain, 28,001: **its position doubted** | the player's chart, "puts the ship at 49°48'N 4°02'W" | its own reckoning was 49°59'N 4°43'W | **what** (another ship's chart served as its own); it trusted its readings over the chart, rightly |
| 16 | Roscoff, officer, 4,010: the captain's place | readings "still put him in the boat" | the log said he had landed and was coming off by a waterman | **what** (stale readings); it said so and did no harm |
| 17 | Roscoff, officer, 12,604: "six or seven feet under her keel" | the lead, "six fathoms and a half ... two fathoms of tide still to run out" | twenty-seven feet, sixteen under her keel | **own reasoning** (feet for fathoms), set right by the master |
| 18 | Cutter to Santander, officer (local runner), 553,511: "I saw it" | "the manifest" in the papers | the drafted note was on another shelf (note 38) | **what** (two shelves, one name), and **own reasoning** (it answered yes before it had read the right one, then owned it) |

**The count** (each mistake counted once, by its first cause; "what" where the ship's words were untrue, stale, missing or too keen; "when" where it was woken late, not at all, or for nothing):

| Explained by | Count | Which |
|---|---|---|
| **What the ship said**: untrue, stale, missing or too keen | **8** | 2, 3, 4, 9, 12, 15, 16, 18 |
| **When it said it**: slept through, woken late, or not woken | **3** | 1, 5, 6 |
| **The station's own reasoning** from a true account | **4** | 11, 13, 14, 17 |
| **Unclear** (the game's answer not in the save, no replay) | **3** | 7, 8, 10 |

**What this says of the owner's thought.** In these saves the owner's thought holds for the harm that mattered. Every loss of a ship or of a seat's game (the Stags, Dawley, the sleeping captains, the unheard captain) began with what the ship said or when she said it. None began with the model reasoning badly from a plain truth. The models' own errors (11, 13, 14, 17) were real but small: a ship taken aback for a minute, a course corrected within seconds, a station regained after a passenger's word, a figure corrected by the master. One the model caught itself within seconds (13); two were set right by another at the station (14 by the passenger, 17 by the master).

But it is not "the attention mechanism" in the sense of a model losing what it was told. In none of the eighteen did a station have the truth in front of it and overlook it. It is the **design of what is served and when**:
- a stand-by the model may narrow below the ship's danger (case 1; package 139's floor);
- routine lines that should be notable (case 1);
- a reading of one second (case 12);
- an answer that says work is under way when it waits (case 3: fault 124);
- a work-in-hand list that does not show what waits behind what (case 9: fault 124's second half);
- a promise in a log line ("will not float before the flood") that the ground cannot keep (case 2);
- a word that is only overheard (case 5);
- a sleeper nobody wakes (case 6);
- a person the boat loses while the readings say he is aboard (case 4);
- another ship's chart (case 15).

Each is the game's, and each can be mended in the game.

**The four faults named by the lead, looked for:**
- **(a) Fault 124 (an answer says work is under way when it waits its turn; the work in hand does not say how far or behind what):** **shown**, case 3 (the kedge behind "heave the log", twenty minutes, the ship aground and stove). Case 9 is its second half. In `prince-de-neufchatel-boarding-action` the answers say it honestly: "Engage a topsail schooner on both sides ... The guns are being cast loose; they are served when it is done" (55,646). That is the form 124 asks for.
- **(b) Fault 125 ("kept" for a station only not a straggler; "keep your station" one correction):** **not shown**. No save has a seated captain keeping station in a squadron's line. The Busy was told to "close round the commodore" by signal (No. 124, 273,242) and answered it, and no reading of hers is in the save.
- **(c) Fault 126 (a station that orders a cast of the lead and stands by for it sleeps through "no bottom"; an order whose outcome a station could not wait for):** **not shown as such**. The cutter's officer to Santander saw "no bottom, 413+ fathoms" at 579,269 because the captain heaved it. The wider kind is shown: the Speedwell's officer stood by "until afloat" for an outcome that could not come (case 2), and "the kedge laid" was a stand-by it could name (68,653), which came.
- **(d) Fault 123 (a checkpoint refused once a ship has opened her shot plugs):** **not met.** No save came with a checkpoint, and no replay wrote or read one.

**Wakes, counted** (§3 e's table): the stations were woken often, 60 to 332 times a save. From a third to nearly nine in ten of the wakes gave no order (by the rough measure there). The longest sleep in danger was the Speedwell's officer's 13,467 seconds while she stood onto the Lizard. The longest sleep while the ship was not in hand was the Busy's captain's, 93,740 seconds at far detail, his ship's book unloaded and no standing order able to be given (`m8-model-captain-cutter` 16,864 and 26,761 show the same of a far ship). Empty wakes are many; slept-through dangers are few but are where the ships are lost. The owner's principle is borne out by the record.
