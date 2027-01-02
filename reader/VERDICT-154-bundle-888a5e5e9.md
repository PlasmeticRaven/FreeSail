NOT YET: one must, by the brief's own words, and it is the trunk's fault too: a mark the fog has hidden is given her true name, and her damage is told

Package 154's bundle, `888a5e5e94ec2583f2efaf3c55c7691809f0ab74`, its delta above 7a24aaada. Player B, 2 January 2027. Played by orders (`reader/play/land/`, `reader/play/fog/`), beside the trunk aa2c68df7. Stand-ins only. **Nothing I played is worse than on the trunk.**

## The must: the guns tell of a ship our deck cannot see (`fogfight.py`, and `fight.py` in the same fog)
Case 10's fog, visibility a cable. She is "a brig-sloop of war" in every line while she is in sight, and nobody aboard has heard her name.
- At 600 "The brig-sloop of war ... is out of sight." **At 615: "Renard opens fire on us at 2 cables."** From then on "Seven shot at **Renard**: six struck her ... Her larboard fore topmast studdingsail boom came down."
- At anchor, 1.4 cables off, where `the strangers` says "no sail in sight", `the guns` says "engaged on both sides at Renard", and we are told "Her spanker gaff came down". When she shows again: "Renard has struck her colours!"

So the fog tells us her name. The bundle's own rule is that a hidden ship does not answer to a name nobody aboard has heard.

**Cause, as I read it:** `combat/action.py`, `_words_for(world, target_id, vessel.name)`. When the lookout has no sail of hers, the words fall back to her true name.

**How to weigh it.** The trunk says the same, line for line. I hold it a must only because the brief says "so is anything told of a ship that was not earned". The bundle also lengthens it, since our guns now go on past her striking. If you count only what the bundle makes or makes worse, this is a should and the verdict is PASS. The name is the plain half; whether hits and falling spars may be told at a cable and a half in fog is yours to rule.

## What holds
- **Rain, both ways (`in-the-rain.py`).** Rain where she is: she goes from our list at once at 1.7 miles, and she does not see us. Rain over us: the ship in clear air no longer sees us; on the trunk she did throughout.
- **Fights by day, in a mile's visibility, at dusk and at night, she in sight (`fight.py`).** The same shots and the same second of striking as the trunk; told within the minute. A shot under false colours: by day the Dane at 1.6 miles and the Yankee beyond five mark us. At dusk and by night only the enemy does.
- **Struck unseen (`fogfight.py`).** She strikes at 10:19, and our guns go on. We are told at 10:53, as she shows, and `take possession` is then taken. The trunk told it through the fog at once. This is as the builder's first words say.
- **The mark behind a head (`headfight.py`).** The guns are silent till she opens clear of the land, then fire again at the same mark. The trunk fired some fourteen minutes through Pendennis.
- **A prize asked after (`prize-in.py`).** Behind Pendennis by day, and 1.4 miles off by night: "parted, out of sight". The trunk gave bearing and miles through the land.
- **The Active (`asked.py name`).** "The Active is out of sight." to a hail and to a boat, with the merchant Active in sight. It is true, and the changed test's new answer is true in play. `the bearing of the Active` and `make out the Active` answer of the brig in sight.
- **A ship never seen, asked for by name (`unseen.py`).** Nothing is given away; the trunk told her distance and pulled to her true place.
- **A boat to a ship shut in (`asked.py boat`).** `pull for the brig`: she pulls for "where she was last seen, bearing SW by S".
- **A signal to a consort in her own mile of rain (`signal-in-rain.py`).** She neither reads nor answers; the seventy-four in clear air does, and we are told of that one only.
- **Saves.** One in the middle of each: the prize by day and by night, struck unseen in fog, struck by night, the mark behind the head, the Active, the boat under way, the signal flying. Opened by checkpoint, by transcript and by acts and played on: the same.
- **Tests:** `test_each_her_own_sky.py` and `test_sail_by_name.py`, 84 passed; five slow ones were left out.

## Shoulds, a line each
1. `the squadron` still says "Active (a mile and a half out of her station)" of a consort shut in. The trunk says it too; it is small, but it also is a distance not earned.
2. `send the boat to the brig with Mr Pearce`, the brig shut in and last seen SW by S: "No ship in sight or on this sea answers to 'brig'". Untrue beside `pull for the brig`, which is taken. The report lists this case as left.
3. Our own prize, out of sight: a hail or a boat to her by name is answered "Nothing in sight answers to 'renard'". "The Renard is out of sight." would be the consort's answer.
4. The boat pulling for a hidden ship says "The mark is lost sight of; lying on the oars" in the minute the ship ends her voyage unseen, so the boat learns of it. The trunk does the same.

## Not played
"Shut in behind the land" said of a prize (mine was never in sight first, so she was only "out of sight"); the guns' mark going into a squall of her own; a boat coming to the place where a ship was last seen; the rain scene saved in its middle; a witness behind a head; far ships fighting one another; the captor of a struck ship he cannot see. Not run: the slow tests, the pinned days, the whole suite.
