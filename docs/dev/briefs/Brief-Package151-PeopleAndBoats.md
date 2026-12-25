# Package 151: people and boats

**State: written by the lead on 24 December 2026 for a new builder session, on the owner's leave of that evening ("Yes, you may start the builder session for the people-and-boats package, and I would start it on Fable as it is wide-reaching enough."). Not launched until carried faults 303 (the crossed boats) and 318 (the dead seat) are merged, since it builds on both. The gate of milestone 8a is passed; this is the first package after it.**

You are the builder of one package of FreeSail, a text-first simulation of the age of sail (Python 3.11, the package `freesail`, a browser client under `client/`). The lead of the project wrote this brief and gates your work; the owner plays the game, is no programmer, and rules on what the game is. You build on your own branch, in steps, and each step is named to the lead and read by others before it merges.

## What this is

The owner played a squadron of seven ships with a model at every captain's station, and people were carried off in the wrong boats, landed in the wrong ships, left where nobody could find or fetch them, and one station was lost for hours. The owner's words, which are this package's standard (all of them, with the notes they come from, are in `docs/playtests/2026-12-24-owner-gate-notes/README.md`; read that file first, whole):

- "No person should ever be "lost" to the code or "stuck" with no recourse by a word or order in game, as a baseline expectation."
- "I think it's reasonable that no one giving an order like "send the boat to the <ship> for Mr X" or "send the boat to the <ship> with the captain" and the like should be punished for it with confusing and inconsistent movement and behavior. It's not an edge case to say that a person should have agency enough to know and control whether they go somewhere in a boat or not."
- "we generally strive to let stations choose their own actions rather than being forced around by the code ... no order to perform an undesirable and irrevocable action to a station, where possible."
- On a captain sending a held officer: "I am inclined to allow the officer to decide when they are held, as I like to encourage agency and choice rather than just "a voice in an automaton"."
- On prisoners: "Stations should not be stood down when taken prisoner. Durability of people and stations."
- On boats and the sea (23 December): "Agreed, B is reasonable, but we should account for losses in heavy seas: a crew should still be given the opportunity to move into the boat, or be moved into it with the stationed people preferred and by seniority to capacity when the ship goes down, and, if possible, we should consider whether multiple boats can be created from a ship to represent each actual boat it has."

The lead's draft for the owner, which the owner has read, is `docs/dev/briefs/Draft-Package151-PeopleAndBoats.md`: its standard and its six steps are this brief's. The two readers' triage of the squadron's game, with every order and answer quoted, is in the same playtest folder (`TRIAGE.md`, and the account of the commodore's station). **The owner's saves are not in the repository and are not given to you: make each scene yourself from those accounts.**

## The standard

1. Every person is in one ship or one boat at every moment, and everything that speaks of him says which. Nobody is ever in no ship and no boat.
2. A plain boat order does what it says to the person it names. A ship's name means that ship in every boat order, whoever gives it. The answer says who goes, in which boat, and when she is due back.
3. A held station (a player's or a model's) goes nowhere by another's order without knowing it and without its own word: it is told at once who orders it and where; the boat waits; it goes by its own word or declines; if it does not answer in a stated time the boat goes without it and says so. The game's own people go as ordered.
4. A station stays with its person, in a boat, as a visitor, as a prisoner, after a stand-down abroad; it can always be taken again and always has a word that brings it home.
5. Every errand is a real boat: each boat a ship carries can be a hull on the water.

## The steps (each a hash of its own, named to the lead; do not begin a step before the lead has answered the report of the one before)

**Step 1, people and places.** One record of where each person is, read by the lists, `say to`, `send for`, the director's `person:` and the log, each saying which ship. A host can find, speak to and send home anyone aboard her, a visitor who holds no station among them. The log's "came aboard from" names the boat's own ship. A backstop that finds a person in no ship and no boat and says so loudly, in the log and to the owner; it is a guard and should never fire. **Prisoners (carried fault 257):** a station is not stood down when its ship is taken; its person goes aboard the captor as a prisoner and keeps the seat, sees and hears what a prisoner would, may speak, and gives no orders; say how he is exchanged or released today and what word brings him home. The words of carried faults 319 and 320 (a model told its station "may be taken again" when only the owner can start that; a hail to a ship with nobody at her deck answered by silence): find first whose words each is; **none of the consent conversation's words is yours to change, and say so in the report if one of them is theirs.**

**Step 2, the boat's orders.** One grammar, each order answered in words that say what will happen: `send the boat to <ship> with <persons>`; `... for <persons>`; `recall the boat`; `go to the boat` and `go aboard <ship>` for oneself; `the boats`, to see what is away, with whom and when it is due. A ship's own name is allowed and sends a man home. The standard's third point, whole. The boat waits for a man she came for and brings back a man she took if he asks. Every wording the squadron's captains tried (the table in the triage) is either an order that works or is refused in words that name the order that does.

**Step 3, every boat a hull.** Each boat in a ship's file can be put on the water, several at once. The boat files that are wanting (barges, pinnaces, jolly boats, long-boats, punts) are made by the project's own generator, never by hand, each from a source: strive for open or out-of-copyright sources (period draughts, the establishments, published tables); otherwise cite the source and keep it; no source comes to the owner as a question. The older boat that is no hull goes altogether, and with it "The launch has no file of her own to be a vessel by". An officer in a boat commands her (carried fault 167). Bailing, for a boat and for a vessel with no pumps (the owner's note 13).

**Step 4, carrying.** Several people for several ships in one trip, each stepping aboard by his own word at his ship. Letters and things by hand, rightly (carried faults 309 and 163). Stores between ships: water, provisions, powder and shot, spare spars, canvas and cordage, by weight to the boat's burden, between any two ships whose captains agree; ship to ship without a boat only where it could really be done, taking the time it would take.

**Step 5, the sea and the boats.** The owner's form B. Package 150 (queued) builds B's refusal and warning; if it has merged, build on it, and if not, say so and the lead will order the two. Yours here: when a ship goes down her people are given the boats, the stationed people first, then by seniority, to each boat's number, and B's refusal does not stand in the way of leaving a ship that is sinking.

**Step 6, the view.** The view shows and follows the boat when the player is in one (the owner's note 12). The view's own builder is the ships session: propose the least change in your report and the lead will place it.

## Added before launch: eight things from the ships session's reading of this brief against the code (24 December, about 22:00 UTC)

By reading, its account, not tried by the lead. Each is placed in a step; your first report says, for each, whether you find it so and where it goes.

1. **A visitor whose own ship is lost (step 1, and its scene in the tests).** `crews.release_done` gives up a vessel's world and discharges her whole company, wherever each man is. So a captain aboard another ship when his own goes down is in no list after: the standard's first point. The scene: he stays where he is, keeps his station, and somebody's words say his ship is gone.
2. **Who holds a place today (step 1).** A person has `hull`, `home`, `aboard`, `where` and, after carried fault 303's fifth commit, `left_hull`; a master had a second place in the reckoning, which carried fault 314's mend ends. By the ships session's search `aboard` or `hull` is taken away in six files: boats, captive, court, dealings, orders, and people's movement by way of them. **The one record is the only thing that writes them.**
3. **Four carriers, not one (step 3).** The script's boat (`dealings.boat`), a sleeping hull's boat worked by jobs, the waterman's jobs, and the boat that is a hull (`boats.py`). Carried fault 303 was the same fault in three of them. Step 3 says whether the waterman becomes a boat too.
4. **An id is a post (step 1).** `captain` is every captain. 303 pairs it with the man's ship in the boat's lists; the rest of the code still passes the bare id about. Step 1 gives a person one name of his own, or says why not.
5. **The three older shoulds of carried fault 303, left for this package (step 2):** a visiting captain who is a model is refused `go ashore` for having the deck; `send the boat ashore for Captain Pope` goes for the price list; the log says "from the Lynx's boat" of the Amazon's launch. And the two mays with them: a visitor cannot reach the waterman; a visitor whose own ship is lost (point 1).
6. **A held station that does not answer is of four kinds (step 2):** asleep, standing by, let go with nobody at it, and thinking. The third has nobody to ask. Step 2's stated time says what the boat does for each. And a player's own person, at the page: how he is asked, and that he is not carried while the game runs fast.
7. **The captain's leave to his officer (step 2).** After the officer's mend, `tell the officer to go to the Lynx` is leave to go and not a carrying. It fits the owner's word that a held officer decides. **Nobody builds a second way.**
8. **What carried fault 318's mend leaves (step 1).** `station_home_again` moves a station only when its person comes home or it is taken again. A station whose person changes ship for good, or is made prisoner, is not followed by it.

9. **Orders from a person who is not in the ship, done by the ship (steps 1 and 2).** From the play reader's verdict on carried fault 303's fifth commit (24 December; tried in play): "heave the log" and "make her out" from the quay are still done by the ship visited; the waterman is paid from the visited ship's purse, and does not look for the player's own ship when the other has gone; "where am i" in one ship's launch says "in the other's boat"; "say good day" from the quay is said by "the captain, on the quarterdeck". And `short allowance` from the quay is taken as the ship's (the ships session, by typed orders). These were not chased commit by commit: with the one record, every order asks whose it is and where he stands, and the answer says so. **Amended 25 December (the ships session's request): the quay's orders come off this point if the join of carried faults 303 and 318 (24eda90b) merges as named:** by its builder, `heave the log` and `make her out` from the quay, and `short allowance` and the like, are refused in one place at the head of every order's handling, for a visitor and for her own captain on the quay alike. What then stays here is what that join's readers find still open (the waterman who does not look for the player's own ship when the other has gone; "where am i" in a launch; "say good day" from the quay said by "the captain, on the quarterdeck"), to be checked against the play's reader's verdict on the join before this package starts.

10. **What carried fault 318's readers left for this package (step 1).** From the journals' reader's twenty-third verdict (tried): where a visitor's own station is held by another in the meantime, the old voice stays in the host's list, a dead seat if asked for by name, and while held it keeps his station refused to all; the player's own seat let go abroad leaves the old voice and the old let-go seat in the other ship; a man who comes off from the shore does not pass through `put_aboard`, so his let-go station stays listed in the old host until it is taken again. Not tried by anyone: a man killed, taken, or his ship lost, while his station is let go abroad; a director's order for such a station.

11. **The one record of where a person is will also be what the deck view looks from (step 1; the view itself is the ships session's).** The owner, 24 December, word for word in `docs/playtests/2026-12-24-owner-gate-notes/README.md`: the position of a person defines the view he gets in the deck view: the decks by name (the quarterdeck, the waist, the forecastle, the poop where a vessel has one), the tops, the masthead; interiors later. So step 1's record names a person's place finely enough for that (which deck, which top), and says how he comes there by his own word; the ships session proposes the view and the ships' files' part. Fit the two; build neither twice.

Step 6 is the ships session's to place; the boat astern (carried fault 253) comes before it.

## The squadron's game is the test

Each of these becomes a scene played to its end by both roads of a load (by checkpoint and by replay), written from the triage and not from the save: the commodore fetched in another captain's place and landed in a third ship; his own `come aboard` landing another man; the man in no ship; the stand-down abroad and the seat taken again; the visitor aboard the flagship whom nobody could find; the six never fetched; the same boat words taken from one ship and refused from another; five captains visiting at once, every one home in his own ship at the end; the hails unanswered; the dispatch cutter that vanished in sight (find why a far vessel is removed while in sight, and report it before you change it).

## The gate

By the owner's rules (`docs/gates/README.md`). **Yours:** lint and format clean; the tests you add or change; the slow tests of the code you change, named with what you left out; your push check green; no whole tier. **Every step is the shared core** (the world's own state, saves, checkpoints and replay), so the lead stages it and it has two readers and the cloud's whole run.

- Each new rule fails with its mend taken out: a table in each report, by a changed copy for each.
- Every pinned day that moves, old beside new, with its one cause; a pin is re-measured only where it moved and is passed by someone other than you. Tell the lead the count before you write them in, if it is more than a handful.
- A save made before each step still loads, and a save with a person already misplaced comes right as it loads; an older build loads a save made on your hash as it loads its own, or the loader says plainly why not.
- Declare first, in each report, every difference in what a player, a director or a model's seat is served against the trunk: every new or changed line with its words.
- A section "what was measured on which tree", and under "what else it changes" everything a reader would otherwise have to find.

## How the tests are written

- A test does not check a rule with the function that chose the answer: it reads the log, the door's answer or the world's own state by itself. Scenes are driven BY ORDERS, as a player or a model would give them, not by calling the functions under them by hand.
- No test asserts on the wall clock, sleeps to wait for something, or loops without a bound; a wait is for the effect itself, within a bound.
- No test and no probe seats or questions a real model, starts a command-line agent program of any maker, or reaches the network. A held station in a test is the scripted fake's.
- The slow mark is given in `tests/conftest.py`'s lists, never by a decorator in a test file.
- A truth states a state, a count or a band, never a digest. Ask the lead for truth numbers and fault numbers before you allot any.

## How you work

- **Python 3.11 for every run you report.** Lint: `python3 -m ruff check .` and `python3 -m ruff format --check .`.
- **A first report before anything is built,** short: where a person's place is kept today and every reader of it; every order that moves a person, and what each does to a held station; how a boat keeps her passengers after fault 303's mend; what the dead seat's mend (318) leaves for step 1; which of a ship's boats can be hulls and how many at once; what happens to a ship's people today when she founders or is taken; what the game's own captains do with boats; your design for steps 1 and 2 in a page, with the words a station would be served; what you expect to move among the pinned days; anything in this brief the code contradicts. The lead answers with one list.
- Merge the trunk in before you report a hash (never a rebase). `docs/dev/TuningNotes.md` conflicts are resolved by keeping both sides' sections whole.
- Push when you have a state worth keeping, not oftener; say in each report which hash is the one you name. The lead gates the hash you have reported, never one you have merely pushed.
- Any subagent you use to read or review your work runs on Opus 5.6.
- Do not edit `docs/dev/M7-WorkPackages.md`, `docs/dev/ShipsNudge.md`, `docs/dev/CarriedForward-M7.md`, `docs/DesignProposal.md`, `docs/gates/`, `docs/playtests/`, or anything under `docs/agents/consent/` or `docs/agents/ConsentBrief.md`. The primer's chapters and `docs/agents/Harness.md` are yours where a sentence becomes untrue, each change quoted old beside new in your report. Your own account goes in `docs/design/Report-Package151.md`.
- Text the game serves inside the world is in the world's own words; a door's own answer is plain and says what is so. In anything you write into the repository, use no gendered pronoun for the owner or for a reader. A ship is "she".

## How you report

Report to the lead by `create_trigger` (persistent_session_id `session_01DTAvj6mwzAZMm2fER1Bi3U`, initiation `human_request`, a short name, **your whole message as the trigger's own prompt**, beginning "From package 151:", and no `run_once_at`) and then `fire_trigger` on the id it returns, **with no `text`**. If `create_trigger` is refused, say so in your branch's report and go on; do not look for another road.

Each report is one message, stamped by the clock as you read it. Your own estimates of time are not deadlines. Correct in your next message anything you told the lead that proved untrue. The lead manages this session and may rule a named change in by message; a word of the owner's reaches you only through the lead.

## The rules that hold whatever else (not for bargaining)

- No model identifier (no model's or maker's name or version) in any file you write or change, and no path or user name of the owner's machine. The one exception is your own commit attribution lines. Do not set a commit's author by hand.
- What a test protects is not given up: no test is skipped, disabled or marked as expected to fail, and no catch is dropped, without the owner's word through the lead. How a test protects it may change, old beside new, read by someone other than you.
- Nothing under `freesail/physics/` changes; its equations are read, not changed. An existing ship file changes only through the project's generator and only where a step names it.
- The consent conversation's own words are the owner's and no builder's. Consent records are not committed.
- API keys, tokens and sign-ins never in the repository, a save or a log.
- Push only to your own branch, `claude/pkg-151-people-and-boats`. Never push to the trunk or another session's branch, never force-push, never rebase a pushed branch. Do not open a pull request. You start, re-run or cancel no workflow on any branch but your own, and you never start the downloads workflow by hand.
- If your session refuses an edit or a command, you do not work round it and you ask no other session to do it for you: you report it.
- If something outside this scope blocks you, or the scope proves larger than it reads, stop and report it: do not rule on it yourself.

12. **Added 25 December (the lead).** The boat's right man, in its sixth commit as mended, draws ONE line at the head of the road every order takes: a visitor aboard another ship, and a man on the quay, may say only what is on a list, and every order of a ship he is not in is refused (the short allowance, the lead, the reckoning, the boat cut adrift, weighing, her book). So of point 9 only this is left for this package: A MAN's WORDS ON THE QUAY HEARD BY THOSE ON THE QUAY AND NEAR IT (`say`, `ask`, `tell`, and a hail from the quay to a ship lying off it, to be sent a boat), each by who could hear him from where he stands. And two carried faults of the passengers come to this package from the engine's builder: 174 (a hired waterman never arrives) and 178 (a passenger sent ashore by the boat and come back is held "in the boat" for the rest of the voyage); read their entries first. **Added 25 December:** her own captain on the quay or in his boat is refused every order of her deck by the join of carried faults 303 and 318 (a leave, a telling to an officer, the taking of the deck among them), "since nobody aboard hears him"; whether a hail within hailing distance carries an order to his own officer, and what brings a captain home whose boat is stove and whose purse is empty (the play's reader's finding: nothing does today), are this package's to answer with who hears whom by distance.
