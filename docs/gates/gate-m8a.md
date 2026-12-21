# Gate M8a: the new view, the Western Channel's land, and the lateen ships

**Verdict:** Pending.

**State of this page: written ahead of the cut.** The lead began it on 21 December 2026, at the owner's word that evening ("Make sure as the gate is cut that you have a reasonably comprehensive gate document with it, in the same shape of the older ones we used, so that everything you want me to directly check is listed, as well as recommended further testing avenues, and all the rulings wanted from me on it or tangential to the gate"). **The build is not cut yet.** Where a line below says *(at the cut)*, the lead fills it from the build as cut, and strikes this paragraph when it has. Until then the page says what the gate will ask, not what a build holds.

**What this gate is.** The first gate of milestone 8. The owner set it on 12 December: "I think the next section I would like to have a gate at will be when the viewer is up to the pilot spec, with some portion of the new coast heights elsewhere than Cartagena, and Package 90 in so I may sail the Xebec, Polacre, and Tartane. There I can judge and playtest a bit, and it seems like a good point to check in at." It is a check-in on three things that change how the game looks and what can be sailed in it, not the close of a milestone.

## The gate's shape, as the owner settled it

1. **Three things stand on the trunk together** (12 December, above): the ship's view drawn by WebGL at the pilot's standard (the plan's steps through 9); the land's heights built for a coast besides Cartagena's and drawn by that view (the Western Channel: Falmouth, Plymouth, Dartmouth, the Scillies, Ushant, Brest, Roscoff and the Isle of Bas); and package 90 in, so that the xebec, the polacre and the tartane can be sailed.
2. **Carried fault 137 is mended in the build:** in a gale the game's own words lead a player to the order that shortens a lateen ship further. The owner let the polacre join the trunk with it on 18 December on that condition: "Agreed, she may merge, and the fix may be noted for before the next gate."
3. **The owner judges the land by eye,** the channel of Bas above all, and the view as a whole once, at this gate and not step by step (the owner's exception of 18 December for the view's steps).
4. **Its name:** milestone 8a. The owner, 19 December: "are we in M8 technically now? Probably should say we are for clarity, but would this gate be something like M8a, or an M7 gate?"; and on 21 December, "the full m8a gate we agreed on".
5. **A proper cut** (the owner, 19 December: "we'll get it properly cut early next week"): the build named `m8a`, the branch `gates/m8a`, the tag `gate-m8a` and the release's zip, as the earlier gates were cut. "Clean" is the lead's to show: lint clean, and the whole suite green in the cloud on the cut tree itself, on Linux and on Windows.
6. **The verdict,** proposed by the lead in the last gate's three forms, the owner's to change: *passed* (the work goes on from here); *passed, with a list* (what the owner names is mended first); *not yet* (what the owner names is mended and the failed steps played again).

**Start:** Python 3.11 or newer (`py`); the gate zip from the release `gate-m8a` extracted to a fresh folder (or the branch `gates/m8a`); then `py -m freesail`. The harbour opens in the browser; the clock is held until you say `go`. *(At the cut: how the new view is opened, whether it is the page's own or still asked for in the page's address, and the key that turns it.)* **Saves made before this build are another build's:** the game says which build wrote one and does not promise its replay, so begin the gate's games afresh. That includes the saves of 19 to 21 December from the provisional build and from the outside reviewer's experimental version.

## What is new since you last played (the provisional build, 19 to 21 December), and where to see it

*(At the cut each line is marked "in the build" with its merge, or moved to "Not in this build" below. As of 21 December, 23:00 UTC, only the first is merged.)*

- **A ship already lying in her port's anchorage is not sent to sea and back** (package 134, merged 21 December): a ship whose intent is the port she lies in lets go where she is, where the road is deep enough for her; where it is not, she is still sent out (carried fault 135's remainder).
- **The two crashes of your notes 3 and 10 are mended** (carried fault 161): the chart was read by the clock and by the view's coast at once. At anchor in Roscoff with the view open, and aground off Bas kedging off, are the two places you met it.
- **The lateen ships are led to their shortest sail by the game's own words** (carried fault 137; the words' follow-up): `reduce sail` chooses the next lateen each time; a refusal names an order she can carry out as she then stands; hove to, the sail she lies by is kept and said; `heave to` names `scud` where her lateens are furled; `set the storm canvas` names the shift that serves. For today's other ships: the storm sails' refusals name the shift (the frigate's storm mizzen, the schooner's, the cutter's and the brig's trysails and storm jibs), and the bilander's "topmast staysails" are understood.
- **The xebec** (package 90): her two files; `get under way` now hoists her lateens once she has paid off, where on the provisional build she drifted astern under no sail.
- **A lateen ship's orders for the wind bring her to the wind** (carried fault 160; your note on the xebec missing stays): `full and by` and `trim for close hauled` left her about a hundred degrees off the wind, from where she missed stays 15 times in 16; a tack ordered from well off the wind now brings her up first, or is refused in words that say why.
- **A sail is named only as your deck has made her out** (the sails' keys, carried fault 127): "a merchant brig, deep laden" until a hail, the private signal or a consort's pendant gives her name. **`follow` is out of normal play**; it comes back for a trial by starting the game with `--follow`, and stays for the director and for a world where you have no ship.
- **The Western Channel's chart corrected under the land:** the soundings taken from the period's sheets were built too deep and are brought to their datum (carried fault 130), so some roads hold less than they did: the road of Bas at Bellin's three brasses, the frigate and larger lying in the deeper channel west of it; the road of Aix cut piece by piece at its own soundings, the 74 and the three-decker berthed at Rochefort in 8.7 m; four named marks and the old high ground drawn (the chart's steps 2b-i, 4 and 2b-ii).
- **The view** (package 135, steps 3 to 9): the true sun and the hour's light; the coast with its heights; ships placed as they truly are; a seat's picture drawn by the same view; and from your notes of 21 December: the land held still (note 1), a lateen's reef drawn (note 4), another ship's colours coming down at sunset said so and waking no one (note 7).
- **The outside agent's door:** a session's leftovers ended when it ends, and the doors closed however the game is stopped; a model's withdrawal taken at once, never held behind an open wait (carried fault 169); the reasoning effort set for each door, medium unless you say otherwise.
- **A saved game with stations aboard** loads and replays to its own end with its journals in the right hands (package 138, carried fault 148).
- **A pilot's boat goes to the ship that asked for her** (your note 13; carried faults 163 and 177): the boat, a letter and a convoy each belong to the ship whose errand they are on; `decline the pilot` says whose boat she is.

## The walk: what I ask you to check directly

Once each, in any order, over as many sittings as you like; anything else you play counts as well. Write down every surprise, fault or not.

1. **The view, as a whole.** Any game by day, then through sunset into the night. Your own ship and the others stand where they truly are; the light follows the sun; nothing on the page errs. *This is your one judgement of the view: is it at the pilot's standard?*
2. **Falmouth by eye.** Stand in from the bay past St Anthony's head and Pendennis into Carrick Road, by the land alone as far as you care to, and anchor. The hills are where the chart has the land; the land does not jiggle or morph as she moves (your note 1).
3. **The channel of Bas by eye.** Stand in to Roscoff's road from the west and from the north-east. A small vessel anchors in the road at Bellin's three brasses; a frigate is told the road will not take her and finds her berth in the deeper water west of it. *You ruled the depth on 19 December ("We may keep Bellin's depth there"): is the road as you meant it?*
4. **One more of the Channel's ports of your choosing** (Plymouth, Dartmouth, St Mary's, Brest by the Goulet), the same way.
5. **The polacre in a gale.** Close-hauled in 35 knots: `reduce sail` again and again, giving each order the game's words name, until she is under her last sail; then `heave to` or `scud` as the words offer. *Every order the words name is one she then carries out.*
6. **The tartane,** the same in 30 knots, and a tack in a fresh breeze: the warning at "ready about" names `leave the lateens in stays`.
7. **The xebec.** `get under way` from an anchorage: she pays off and hoists her lateens. `full and by`: she comes to the wind. `tack` from close-hauled, and once from a broad reach. In a gale, as step 5, to her small lateens.
8. **The two crashes.** The tartane at anchor in Roscoff with the view open, the clock run at speed for some hours; and a ship put aground off Bas and kedged off. No error in the console.
9. **A sail not yet named.** With a stranger in sight: she is named as the lookout makes her out, in the log, the chart, the view and every reading, until you hail her. `let fly the jib sheet` and `hoist the union jack` are carried out whatever ships are on the sea. `follow` is refused in words that name no ship.
10. **Save, close the browser, and take the game up again** from the harbour, with a model seated if you have one to hand.
11. **A model seated through the outside door** (if you use it): it is asked, takes its station and stands by; stood down from the harbour it leaves, and when the game is closed (the page, then Ctrl-C in its window) none of its programs is left running.

## Further avenues, if you have the time

- **The world's own ships in the Channel.** Let a passage run for a day at speed with the map open and watch the far ships: do the traders bound for Dartmouth, Roscoff and Morlaix arrive? (Carried fault 170: the game's planner refuses about one passage in five to a Western Channel port; what a refused ship does is being measured.)
- **The tide at Roscoff.** Try to let go in the road on a day of springs and on a day of neaps: the master refuses on more days than the true tide warrants (carried fault 154).
- **A fight under the land,** Falmouth bay or the Iroise: the lookout's sightings of the marks with the land raised; a chase round a headland.
- **The lateen ships at their limits:** a gybe in a fresh breeze; the lateens shifted in stays against left; a tack in a seaway; the tartane's sweeps.
- **The pace on your machine** with the new view open, at 60 times and above, near the land and in the open sea.
- **A model officer of the watch on a night passage** on this build, for a measure to set beside package 139's when it lands (what woke it, and how often).
- **Another ship's pilot** (your note 13): have a model captain on another ship ask for a pilot while you lie near. *Not mended in this build unless the list below says so.*
- **The launch** (your note 16), as you played it on the 20th: the same trips, for a list of what is still wrong, before the boats' work is briefed.

## Known before you start (nothing here is mended)

*(At the cut: brought up to the build. Each is a carried fault of `docs/dev/CarriedForward-M7.md`, section 4, by its number.)*

- **The world's ships and the planner:** one passage in five to a Western Channel port refused as crossing the land (170); rounding a headland the planner can go to and fro between two marks (168); a ship on her anchorage's own mark, where the road is shoal for her, is still sent to sea and back (135); a refused let-go leaves a ship rounded to with no way on (153); the master's tide over-reckons the fall (154).
- **Who an action is about** (the outside reviewer's proposal, your word of 21 December): another ship's pilot comes to you (163, your note 13); a hired waterman may never arrive (174); sleep, food and drink refused aboard another ship (172, your note 17); the command can pass to an officer who is ashore (173); a man made "in the boat" is put in the cabin (165); one prompt counted as every ship's captain (164).
- **The boats:** an officer alone in his own ship's launch cannot command her, and nine wrong lines of the launch (167, your note 16).
- **The fight:** the quarterdeck's hurt are taken by seniority, the captain first (155), and double shot does nothing of its own (156): package 149 is building both and is not in this build.
- **Waking a model** (package 139, building, not in this build): a model sleeps through gunfire in sight and a signal seen; a wait for "a report" by the station that would make it never ends; the wake names the whole stand-by and not what came; a grounding wakes at every touch.
- **Names:** a real name not yet learned can be told from a made-up one by the form of the refusal in several orders (175); a boat just hoisted out sees no sail for up to a minute (176).
- **The tests on Windows:** three download tests are skipped there by your word ("Allow, then fix", 159).
- **From the earlier lists,** still so: `give chase` sets one course and does not follow; a game with a model seated loads by replay; leeway under reduced sail shrinks where the sources have it grow.

**Not in this build** *(at the cut)*: sight cut off by the land (package 78a, your note 20); the sails' fine control and each state of a sail drawn (78b, your note 12); the land's shelter of wind and sea (your note 19); the heights of any coast but the Western Channel's and Cartagena's; marks and dangers drawn as models.

## Rulings wanted of you

**On the gate itself**
1. **The verdict,** in one of the three forms above, with your list.
2. **The view's default.** Is the new view now the page's own, the old one kept behind a switch or dropped? And for a model's seat (your note 9): is its picture the new view by default?
3. **The road of Bas and the road of Aix as built:** the depths are the sheets'; say if either sits wrong in play.
4. **A lateen's reef in the view:** drawn parallel to the foot, as the engine reefs her, or oblique, as the period did, if the two differ to your eye *(at the cut: with the two pictures, if the builder found they differ)*.

**Rulings the lead made while you were away, yours to overturn**
5. **One test's goal moved off the rocks** (the capture tests' frigate was bound for a point in under five metres south of Béniguet; moved five miles into open water).
6. **`follow` returned by a switch on the command line (`--follow`), not as a scenario option,** so that it is written into no saved game.
7. **The sunset colours' line** says the hour and wakes no one.
8. **St Malo's three-decker** has no berth, by the sheet's own road; **the five shoal patches at Cádiz and Algeciras** are cut by the rule of Aix in a chart step of their own after this gate.
9. **A thirteenth scene for package 139** (a ship aground wakes at the first touch and at a change, not at each touch), from your polacre's save.
10. **Two backlog packages launched on your leave of 21 December:** 139 (the floor of waking) and 149 (who is hurt by a shot; double shot).
11. **The planner's refusals (carried fault 170) split in two:** before the gate, the two guards (a far ship told a passage the planner cannot find no longer sails over the land, and the game's own captain no longer runs her ashore on a line he has said crosses the land: he brings her to and asks for a course); after the gate, the search that finds the way round, because it changes which trade the world draws in every region and every pinned day must be re-read. **The pilots (your note 13) are built before the gate** as one piece with the letters and with a convoy that followed whichever ship was watched (carried faults 163 and 177).
12. **Brest's mooring in the Penfeld, which your yes of 18 December moved, stands in a hole of the modern chart:** four fathoms in a block of 108 metres by 72, with one metre in the river round it and one metre on the way in from the Bay. The proposal I put to you did not say so, because nobody had measured it; a reader did on 21 December. Little turns on it in play today (no ship is sent there, and the old point was no better), but a 74 lying there would take the ground as she swung. The lead's ruling: the point stays where your yes put it; the port's file and the report say what the water is; no ship is told there are four fathoms to lie in; and the cure is the chart's, in its pass over the harbours: the Penfeld given the water the period's plans show, joined to the Bay, since it was the port and held the fleet. *(At the cut: whether a period plan carries soundings in the river. If none does, the choice is yours: leave it a boat's berth, or move the mooring to joined water south of the castle.)*

**Beside the gate, waiting on your word**
13. **The tests, stage 2:** the dearest two hundred tests rewritten to prove the same with less sailing. The lead's advice: decide now that the gate is cut. The measure: about 220 tests are six tenths of the suite's 25 processor-hours.
14. **The heights more widely:** the order of the next regions, with the chart session's measure of a region's cost *(at the cut: the proposal in a few lines)*.
15. **The stand-in marks and dangers,** as a small pilot of Opus 5.6's drawing: the package in a few lines *(at the cut)*.
16. **The backlog:** the list of what the lead would strike, close or fold together *(at the cut: from the sweep)*.
17. **The boats** as "the standard of any usage of a boat in the game" (your note 16): whether the older boat that is no hull goes altogether, and the order of that work.
18. **The director's own stand-bys** (your note 14): which events, and whether the floor of waking has a director's version.
19. **Things to buy at the ports that sold them** (note 18) and **the land's shelter** (note 19): each proposed in a few lines when you want them.
20. **A gold standard for a fleet action** (note 6): the scenes, made together as the earlier ones were.
21. **The outside reviewer's proposal:** its ninth and tenth changes (what is kept of distant ships and people; the director's powers named), held by your word; and the words it suggests for a station's brief on a command that goes on through quiet watches, which are yours to judge.
22. **The names the harbour shows:** its list of captains names every ship with a captain of her own, seen or not. The harbour is yours as owner; say if it should be keyed as the game's pages are.
23. **Whether ships at sea wear their colours by the hour at all:** the question of source booked on 11 December, still unread.
24. **Package 149's first findings** *(at the cut, if it has reported)*: where each person stands in action, the shares at which men fall, and double shot's figures. No rate at which men fall is moved without your word.

## What the checks said

*(At the cut.)* The whole suite on the cut tree, both systems, with its counts and every skip by file and reason; the nightly runs since stage 1 was adopted on 18 December (`docs/dev/NightlyRuns.md`) and what they caught that a merge's gate had not; the figures of this gate for the comparison you asked for: hashes merged, whole runs, readers' runs.

## What to report back

Your verdict and your list; for each step of the walk, whether you played it and what you saw; every surprise, on the form in `docs/playtests/README.md`; your saves, as before, which stay with the lead and are not put in the repository.
