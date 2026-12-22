# The backlog swept, 21 December 2026

*Written for the lead by a reader on 21 December 2026, at the owner's word that evening that the backlog be mined ("to clean it up, where wanted, or to strike old packages if they are no longer relevant or are superseded"), and placed here by the lead as the reader wrote it but for this paragraph. **Nothing in it is struck by being listed here: the owner strikes, from this list.** The reader's probes and the script that made its tables are kept with the lead. What the lead did on it the same night: marked as mended the seven carried faults it proved mended (74, 77, 85, 93, 123, 136, 139); numbered the passenger held in the boat (carried fault 178); sent for the credits' hash, which holds the mend of the download's licence notice; and wrote into the nightly runs' page the nights that had no run. Its other loose ends in the records are the lead's to mend after the gate is cut.*

Read on the trunk at cb701eee, with nothing changed. The lead's page was being edited while I read; what was added after that commit (a carried fault 177, and more on 132, 135, 163 and 170) is not counted here.

## 1. In a page, for the owner

**How much is owed.** The records hold three kinds of thing.

- **Packages:** 46 lines still open in the lists. 39 are live, 2 are done and only want marking, 3 are overtaken or dropped, 2 I could not settle.
- **Faults found and carried:** 175 on the list. 29 are mended and say so, 4 were closed with nothing built, 7 are mended and do not say so, 5 are overtaken or no longer true, 3 I could not settle. **127 are live.** Eleven of those are on the way to your gate, and six more are being worked on beside it.
- **Ideas and questions booked:** 73 entries. 38 are live, 18 are finished, 14 are overtaken or repeat something else, 3 are unclear.

So the backlog is mostly real. Little in it is dead; much of it is one thing written down several times, in small pieces, with no hand named.

**Ten I would strike or close first**

1. **The seven mended faults that still read as open** (74, 77, 85, 93, 123, 136, 139). I checked each in the code or its tests. 136 stays listed as the known possible shortcoming you asked for.
2. **The viewer's light and air (package 91).** The new view does it: sun, night, lamps, flags as cloth, weather. Strike it when that view is in, not before.
3. **Prizes, the continuation (package 80).** Everything in it was built elsewhere but cutting out by the boats, which belongs with the boats' work.
4. **Ships colliding.** You dropped it in November; it is still marked as backlog.
5. **The recorded passages that differ on Windows (package 69).** Done by the test suite's package.
6. **The director with no player's ship, and the old director's gate (package 55).** The consent revision is done, the gate is closed, and a scenario with no player's ship exists.
7. **The land war and your other project.** You called it addressed on 30 November.
8. **The "game's trader fired on" fault on Windows (89) and the trim that costs speed (45).** The first no longer happens; the second is by design and nothing was asked.
9. **The fault no player can reach (28).** It needs a tool of the lead's to show it at all.
10. **The rulings and finished studies kept among the unlaunched work,** about ten of them (your graphics card's name, the true sun, the trimmed checks, the harness study and others). Move them out, so that the list shows only what is owed.

**Five folds**

1. **What a player is told when an order fails or a ship is in trouble.** Some twenty small faults, and your own measure puts them first: refusals that name no order that serves, a ship going astern with nothing said, "hove to" and "lying a-try" said of a ship that is sailing. One package of words.
2. **Finding a way round the land.** One old package (61) and seven faults (135, 149 to 152, 168, 170) are one piece of work: a ship plans a passage that keeps her afloat.
3. **Friend and foe, the second part.** Eight faults, all of the private signal, the hail and false colours. It has waited on your word since 12 December.
4. **Who an action is about.** Package 140, what is left of package 99, and ten faults (133, 163 to 165, 167, 172 to 176) are your reviewer's rule applied: the pilot who goes to the wrong ship, the officer who cannot command his own boat, the visitor who may not sleep.
5. **The game's own captains.** Nineteen faults, the pass you asked for in December and the temperament idea. It has no number, so nothing holds it together.

A smaller one: succession named by the captain (131), the strike and the command (141), and the command falling to an officer ashore (173) are one subject.

**What surprised me**

- **A fault that spoiled one of your voyages was never given a number or a hand.** Robert Dawley, stuck "in the boat" for sixty hours, was the second heaviest finding of 17 December. It is still in the game, and stands only in a paragraph of booked notes. The ten small mends of that day waited for your answers to eight questions, and the matter was not taken up again; three of the ten have since gone into the waking package.
- **The download still says the game is under the old licence.** You settled the new one on 12 December. The page of credits that would put this right, and show the chart's sources, was built the same day and has not come forward since.
- **Four of the packages, 140 to 143, are still in no table,** though the lists speak of them as booked.
- **The anchor's cable, whose change of physics you approved, was built by 12 December and has waited its turn since.** Three carried faults are mended or answered in it and three more are placed with it.
- **About a third of the live faults, forty-four, have no builder's name that counts:** small things of words, helm and handling, left to "the engine", "a later look" or nobody.
- **The records say more than once, as fact, that every port turns against a pirate.** It was found on 18 December that none does.

**What waits on you and is not on the gate's page:** what a visitor aboard may read of the ship; friend and foe's second part; the five questions on the corsair; the seven questions left of 17 December; a voyage's log-book, now due; whether a real model is to be seated at the trials; whether one test may be skipped on a newer Python.


---

## 2. Packages not merged, or merged with a part still owed

GATE: on the path to milestone 8a. A part of a package is its own line. "M7" is the milestone 7 packages' file.

| Number | What | State the table gives | Sorting | Evidence |
|---|---|---|---|---|
| 60, steps 3 to 5 | a ship priced, bought and sold | held (14 November) | LIVE | Steps 1 and 2 merged 4cc57053. The roadmap keeps "the rest of package 60" in milestone 8. |
| 61 (7b) | a course laid clear of the land | "to plan in full at briefing" | LIVE | The planner has grown by pieces; faults 149, 168 and 170 show the need. See fold 2. |
| 65b | follow-up to the place's knowledge | in no table row and not on the carried page | LIVE | Booked in the record of 65's close (M7 file, line 2922). Forgotten: put on the page or struck. |
| 69 (7b) | passages that differ on Windows | "booked"; placed with the suite | DONE, NOT MARKED | Pins by system (tests/systems.py), 74 and 77 settled, line ends kept (harbour.py `newline_of`). Left: fault 88. The banner test not checked. |
| 51, the rest (7b) | director's chart, focus, logs by kind | "brief to write" | LIVE | No such chart in the code. The owner's note 37 asks for the same. Placed with the world that moves. |
| 55 (7b) | solo director, consent, gate | "deferred" | DONE, NOT MARKED | Consent by 117; gate closed 24 November; a world with no player's ship and a director's station is `the-channel-observed.yaml` (package 82, truths 7-320, 7-321, 7-334). Inferred that this meets "the solo director". |
| 75's list of 79 | the ships' leftovers | "open items for the owner's design review" | UNCLEAR | Items 8 and 37 used by package 90; the rest not read against the trunk. Settled by the ships session going down its own list. |
| 77 | the fight's and damage control's evolutions | briefed, approved 11 November; row says launch at 75's close | LIVE | Not built (no remounting a gun, no fire aboard, no Ordnance at Portsmouth). But parts of its item 4a are on the trunk: the galley fire goes out and the launch really tows (seen in my probe). Its brief is stale there. |
| 78 (collision) | ships colliding | dropped by the owner, "on the backlog" | STALE | Dropped 10 November. Strike the backlog mark. |
| 78a | sight across land | booked | LIVE | The owner's note 20 of 21 December asks for it again. |
| 78b | fine sails, the gybe by hand | booked | LIVE | The owner's note 12 of 21 December joins it. |
| 80 | prizes, the continuation | "behind 74" | SUPERSEDED | By 74 (court, money, new command) and 117 (consent). One thing is left, cutting out by the boats: to the boats' package. "The owner's to decide" since 11 November. |
| 87 | the five warrant officers' stations | to brief after 77 | LIVE | Not built. Milestone 8, first half. |
| 90 | the Mediterranean ships | the xebec left | LIVE, GATE | Four of five hulls merged. The xebec 4acbbc7f and X-9 to come together (nudge 301). |
| 91 | the viewer's light and air | "when the owner likes" | SUPERSEDED | By 135: sun, night, lamps, cloth flags, weather. It asks for these in the old view, which is to be the fallback. |
| 92 | the career study | briefed, approved, "to launch in its turn" | LIVE | Decision 79 replaced its closed economy: the brief needs that said. |
| 96, the rest | a ship's configuration as one thing; flag locker | designed, not built | LIVE | With the world and the career. |
| 99 | the views by what a person knows | held; note first | LIVE | Narrowed: 135's step 2 gave each seat its own picture. Left: last-known values, the readings' leak, fault 133. Fold with 140. |
| 103b | what play owns, what the calendar carries | not begun | LIVE | First of the world that moves. |
| 106, the rest | the coast south of the Canaries | paused | LIVE | Two blocks merged; the desert coast, Senegal and the islands wait on the owner. |
| 107 | ports filled out on built blocks | "not yet, by the owner" | LIVE | Surveyed only. |
| 108 | a scenario from plain words | not briefed | LIVE | Waits on 96's and 103b's halves. |
| 110's three | slavery and its suppression, built | wait for the owner | LIVE | The design note is closed. One of the three is 123's ground. |
| 112, step 3 | the coarse seas, the Mediterranean | held for a design talk | LIVE | Steps 1 and 2 merged. |
| M7c | the data true from 1792 to 1825 | not begun | LIVE | Its brief is 103b's to draw. |
| "The stranger's view" | a small window on a sail in sight | backlog | UNCLEAR | The new view draws ships in sight as themselves. Settled by asking the owner after the gate whether a window is still wanted. |
| 122 | the log read back as shown | booked, low | LIVE | Milestone 8. (The carried page, section 3, lists it again.) |
| 123 | the corsair | booked; note written | LIVE | Five questions wait on the owner (Design-Corsair-123.md, section 9). |
| 124 | a privateer's and merchantman's own people | booked | LIVE | No such people files in data/people. |
| 128, tool and part B | the suite's count; tests that prove more | part A merged | LIVE | Tool, count, gaps and skips pushed (a799c3a7) and unmerged. Part B waits on stage 2. |
| 131 | succession named by the captain | booked | LIVE | Fold with 141 and fault 173. |
| 132 | a raking fire | booked | LIVE | With 149's ground: same file, same pinned fights. |
| 134, the cable | the anchor's cable | road and port mend merged | LIVE | Unmerged since 12 December; holds 40, 48, 52, 150, 153, 158. |
| 135 | the new view | steps 1 to 2 merged | LIVE, GATE | Steps 3 to 7 pushed (8f2ed8e3); keys sent back (nudge 300); step 9 to come. |
| 138, the follow-up | re-saved games | merged; mend out | LIVE, GATE | Fault 148, sent back 21 December. The row does not say so. |
| 139 | the floor of waking | launched 21 December | LIVE | Merges after the gate. |
| 140 | one person across ships | no row | LIVE | Not in the table. Design note first. |
| 141 | the strike and the command | no row | LIVE | Not in the table. The owner ruled its chief question on 10 December. |
| 142 | ports: the yard and the pilot | no row | LIVE | Not in the table. Its pilot half is now being built as faults 163, 174. |
| 143 | orders: the queue, "keep", the books | no row | LIVE | Not in the table. The owner has since ruled what "keep" means (17 December). |
| 144 | trials for a model alone | merged | LIVE | Built. What is owed is one act: a real model seated, on the owner's word. |
| 145 | a voyage's log-book | booked, "when 138 and 144 have shown" | LIVE | Both have merged: due to be put to the owner. |
| 146 | fishermen to the chart's extent | briefed, approved, queued | LIVE | The fishing tartane is not built either: tartane.yaml:29 says her fisherman's description waits. |
| 147 | the land's heights | step 3 merged | LIVE, GATE | Steps 2b-i, 4, 2b-ii owed. The next regions after the gate. |
| 148, the small hash | the outside door's follow-up | merged; more out | LIVE, GATE | Fault 169's mend before the gate; f6f34e88 did not pass, its mend 3fba6495 is pushed. |
| 149 | who is hurt by a shot; double shot | launched 21 December | LIVE | Merges after the gate. |

**Counts (46 lines):** LIVE 39, DONE, NOT MARKED 2, UNCLEAR 2, SUPERSEDED 2, STALE 1.


## 3. Carried faults not marked mended

"Placed" is the record's word. "No later record" means I searched the packages' file, the reports, the code's comments and the commits for the number and found no mend; it does not mean I made the fault happen. "GATE" is on the path to the gate; "beside the gate" is with a hand working on it now, but the gate could be cut without it.

| No. | What | Placed | Sorting | Evidence |
|---|---|---|---|---|
| 10 | five ships' guns drawn outside their side | "for the ships' session" | UNCLEAR | No later record found. It is of the old view, which the new one is to replace. Settled by looking at the five in the new view. |
| 14 | helm kept as for headway in sternway | "not yet placed" | UNCLEAR | My one try of the cutter (25 kn, `lie a-try`, `fill away`) filled and made 6.4 kn, not sternway. Its kin 62 and 76 stand. Settled by the original wind and hull run again. |
| 15 | stove boat still sent ashore | none | LIVE | By reading: `Dealings._send_boat` asks lost and away only; the stove test (boats.py `_boat_gone`) serves the tow orders alone. |
| 19 | privateer never closes the stranger | "not yet placed"; the captains' pass | LIVE | `captains._keep_stranger` still there; no later record. |
| 20 | small waiting words | "not yet placed" | LIVE | No later record. Fold with 111, 124, 147. |
| 21 | two saves at one tick overwrite | "not yet placed" | LIVE | No later record; not tried. Goes with 162. |
| 22 | a hanging wreck helps some hulls | physics, later | LIVE | The physics unchanged; the captain clears a wreck by ruling (section 7). |
| 23 | box off names the wrong tack | "not yet placed" | LIVE | No later record; not tried. Fold with 110. |
| 25 | topsail schooner silent in rising gale | the captains' | LIVE | No later record. |
| 26 | smack's heave-to in a gusty gale | the captains' | LIVE | No later record. |
| 28 | stub ship raises in the glass | none | LIVE | Code still reads `ship.dyn`. The record itself: "no game a player runs has a stub ship". I would close it. |
| 39 | gun deck's untrue words | package 133; the rest to 47 | SUPERSEDED | Four built (page's own line). The rest (`run out the starboard battery`, the lower ports) refused on the trunk in my probe and is fault 47. |
| 40 | ship at single anchor circles, anchor walks | package 134 | LIVE | No catenary in `physics/anchor.py` on the trunk; the cable is on `claude/pkg-134`, unmerged since 12 December. |
| 41 | Oporto's and Lisbon's anchorage points | milestone 7c | LIVE | Probe: Oporto's within-bar anchorage reads 2.15 m. Lisbon's not re-measured. |
| 44 | six things carried from package 129 | the world that moves | LIVE | No later record. The private-signal part is fault 104's. |
| 45 | period trim costs speed close-hauled | the physics', "nothing is asked now" | STALE | By the page: by design (package 37p), told to the owner for knowledge, nothing asked. No work is owed. |
| 46 | "hove to" said at 4.5 knots | a later look at lying to | LIVE | Not tried. Same class as 67. |
| 47 | shut the lower ports; one deck's guns in | booked with the fight's known faults | LIVE | Probe on the 74: "is not an order this ship understands". |
| 48 | "Under way" said of a ship aground | package 134 | LIVE | Built on `claude/pkg-134` (e397d8c7), not on the trunk. |
| 49 | take-up test passes for a hull aground | package 128, third step | LIVE | `_laid` in the test reads anchor, scope, sails, way; never whether she floats. |
| 50 | captain never sets the sail again | the world that moves | LIVE | No later record. Repeated in 75 (item 21). |
| 51 | two knots judged way enough to stay | a later look at the helm | LIVE | Its second half was built in 133; the judgement stands. Repeated in 75 (item 19). |
| 52 | what the lead saw at single anchor | package 134, with 40 | SUPERSEDED | Evidence for faults 40 and 92; package 134 holds all of it. |
| 53 | engaging, taken aback by helm steps | the world that moves | LIVE | No later record. Repeated in 75 (item 22). |
| 54 | helm luffs her while trim is short-handed | later look | LIVE | No later record. |
| 55 | privateer hauls off along the convoy | the world that moves | LIVE | No later record. |
| 56 | frigate ashore in the station's gale | the world that moves; 128 | LIVE | The seeds' table is measured; neither the mend nor the many-seed pins are on the trunk. |
| 57 | a stale chase never given up | the captains' | LIVE | No later record. |
| 58 | manoeuvre takes hands from the wreck | declared | LIVE | No later record. |
| 59 | no head sail set: will not heave to | manual or line, "not built" | LIVE | The owner's measure points to the words. Not checked whether the primer now says it. |
| 60 | order waits on a hopeless box-off | later look at the helm | LIVE | No later record. Fold with 147. |
| 61 | three things of a lateen probe | the xebec's and polacre's builders | UNCLEAR | Those builders are nearly done. Settled by a line in their reports: does either file reach any of the three? |
| 62 | wears a ship with sternway | the captains' | LIVE | No later record. |
| 63 | topgallant set before its topsail | "not mended by the lead's ruling" | LIVE | A measure of its own if ever wanted. |
| 64 | commodore outruns slowest ship | the captains' | LIVE | No later record. |
| 65 | privateer "engaging" an hour, no shot | the captains' | LIVE | No later record. |
| 66 | braces a yard lying on deck | a package's own measure | LIVE | No later record. |
| 67 | "Lying a-try" of a ship sailing on | with 133 or after | LIVE | Reproduced: cutter, 30 kn, "Lying a-try under the topsail and the foresail", mainsail set, 7 knots eight minutes on. The tartane's half is mended. |
| 68 | unarmed ship told of guns | the fight's known faults | LIVE | Reproduced on the bilander: match tubs filled; "the guns are cast loose already"; then "She carries no guns." |
| 69 | refusals that do not say what to do | what a player is told | LIVE | One of five mended (`hoist out the boat`, data/vocabulary.yaml:998). Its first (`tack ship`) was settled "no change" by the owner under 36. |
| 70 | wear says nothing for fifteen minutes | what a player is told | LIVE | The tack reading mended the words at the limit, not the silence before it. |
| 71 | tartane lies to in one gale of three | the ships' package | LIVE | Her design's A8, not built. |
| 72 | fore-and-after boxed off the wrong way | next handling work | LIVE | No later record. |
| 73 | `lie a-try` ends with a sail set again | with 67 | LIVE | No later record. |
| 74 | a long day differs on newer Linux | package 128, step 3 | DONE, NOT MARKED | PROVED: `tide.py` uses `math.hypot`; guard truth 7-840 (tests/test_one_arithmetic.py); merged b6675721. The entry says it "closes when the change joins". |
| 75 | the rest of package 133's list | pointer to its report | LIVE | A pointer to 53 lines. Repeats 46, 50, 51 and 53; should be thinned to what they do not say. |
| 76 | close-hauled by helm, aback, unsaid | what a player is told | LIVE | Met again in the tartane's report (once in 1,080). |
| 77 | slow tier cannot pass on Windows | package 128, step 3 | DONE, NOT MARKED | PROVED: whole run 289 (19 December), every test passed on all six Windows slow shards; pins by system in tests/systems.py; harbour path by `as_posix`. What is left is 88, marked, and 159, the guard. |
| 78 | merchant with a cruiser's errand accepted | friend and foe | LIVE | Not in 136's record; no check found in the maker (grep only). |
| 82 | spanker, topgallants said of ships with none | what a player is told | LIVE | scripts.py:11705, one fixed sentence for every rig. (Not in the words' hash that I could see.) |
| 83 | pictures counted as text; night orders lost | package 139 and the harness | LIVE | Several things in one entry. The clause on "sent for" is in 139's brief; the rest is nobody's by name. |
| 84 | off her course for days, said once | the stations' work | LIVE | Named again at package 144's merge. |
| 85 | failed tack logged "Tacked" | the engine with the tack reading | DONE, NOT MARKED | PROVED: "Missed stays and wore round; ..." (scripts.py:3332, 3382); record "Package 90, the tack reading", merged 6140e403. |
| 86 | xebec's and polacre's bows drawn wrong | the view, after both ships | LIVE, beside the gate | The owner said "Yes, all three" to the mend (section 7); no hash found. It is of the old view. |
| 87 | filed area of jibs against drawn | the ships' work, no package | LIVE | No later record. |
| 88 | merchant brig aground on Windows | the captains' pass | LIVE | Strict expected failure on Windows alone, by the owner's word; tests/test_known_truths.py:4543. |
| 89 | trade stranger fired on, on Windows | the captains' pass | STALE | The entry's own words: not reproduced once the tide's change was in, and that change is on the trunk; no mark carried. |
| 90 | `box her off` with no head yards | kept open, "struck if an order serves" | SUPERSEDED | By the words' hash at the gate: `wear ship` serves (48 cases) and its refusal names it for whole lateens. Strike when c8934de7 is merged; until then the trunk names no order (scripts.py:8973). |
| 91 | berth search uses numpy's hypot | the suite, if a day needs it | LIVE | regimes.py:398, 452. No day shown to need it; guarded by truth 7-840. |
| 92 | circles her anchor, no yaw from the stream | a study, on the owner's word | LIVE | A physics question. The owner was told; no answer found. |
| 93 | lookout lines carry her true place | the view's step 2 | DONE, NOT MARKED | PROVED: `lookout.as_sent` strips distance and bearing; served through ui/server.py; tests/test_view_payload.py; merged f46c7148. |
| 94 | above 22 kn, told no order | the xebec's words | LIVE, GATE | Built in the words' hashes (c8934de7, at the gate), not on the trunk. |
| 95 | standing order fires against a manoeuvre | the captains' pass | LIVE | No later record. |
| 96 | pilot's warning not obeyed | road merged; rest captains' pass | LIVE | The road merged bdfaed18. The Bay's hole, Camaret and the anchoring in hand remain. |
| 97 | land's height in the depth beside a shore | whoever next has the chart's reader | LIVE | No later record. |
| 98 | chart's sources shown to no player | the page's builders | LIVE | Nothing in client/ draws it. Built on `claude/pkg-135-credits` (12 December), never named again: see part 5. |
| 99 | Cartagena's coast follows modern works | the chart session | LIVE | "Asked of it"; no answer found. |
| 100 | hail of doubt has no upper bound | package 139 | LIVE | Not in 139's brief that I could find. |
| 101 | doubtful ship seldom brought within hail | the captains' pass | LIVE | Its second half is as the owner said; only the first is a fault. |
| 102 | false colours met inside six cables | none | LIVE | No later record. Friend and foe. |
| 103 | four older words on the log | none | LIVE | "nobody hurt" is in health.py:833 and can still be said by an empty muster line; the rest not tried. |
| 104 | King's ship to one rule, not another | friend and foe | LIVE | `signals.table_of` still asks papers and role, not `service_of`. |
| 105 | words crowd at the chart's foot | the page's builders | LIVE | No later record. |
| 106 | heave-to does not read waiting orders | the engine | LIVE | No later record. |
| 107 | "No sail is set ... to lay aback" | the engine | LIVE | The polacre's road mended (1269fbd5). The function serves her rig alone; the other eight stand by the record. |
| 108 | watch trims without a break | the engine | LIVE | Met again by the polacre's wear (827 s). |
| 109 | player called "he" in served text | next hash on the brief | LIVE | agents/agent.py:1709, seat.py:4. |
| 110 | "full and by" said in a sternboard | the ships' engine | LIVE | No later record. |
| 111 | a held order's line is a clerk's | the standing orders' engine | LIVE | No later record; met again on the road. |
| 112 | top lights give a stern lantern | the view's third step | LIVE, GATE | Reproduced on the trunk. Mended on the view's branch (`_form_of(verb)`), waiting for step 9. |
| 113 | refusals on the way to a tack | the hash that touches each | LIVE | Its first repeats 36, settled by the owner. The other two stand. |
| 114 | harbour's tabs and the keyboard | next hash on the harbour's head | LIVE | No `aria-selected` and no arrow key in client/harbour.*. |
| 115 | answers a French challenge in British | friend and foe | LIVE | `form_nation` still set only on challenges in succession (signalling.py:1201). |
| 116 | nothing said when the time is out | friend and foe | LIVE | No later record. |
| 117 | "bears down" said at anchor, of friends | friend and foe | LIVE | Named as follow-up in 136's record. |
| 118 | tartane's note on her wale | next hash that touches her | LIVE | tartane.yaml:73 still says 0.16 m; the line's own figures amidships give 0.26. |
| 119 | leak stopped and not stopped at once | the damage's builders | LIVE | tools/struggles.py still reads round it. |
| 120 | a signal's guns take no powder | the hash that next touches it | LIVE, beside the gate | The gun firing itself is on the view's branch, not the trunk; the branch's report says "The powder: not built (fault 120)". |
| 122 | four landmarks are water | the chart's step 2b-i | LIVE, GATE | Reproduced: Pendennis 5.4 m, Drake's Island 7.4, the Star Castle 6.8, Recouvrance 6.5 of water. No pushed branch holds the mend. |
| 123 | a plugged ship's checkpoint refused | package 138 | DONE, NOT MARKED | PROVED: `ShotPlugs` in checkpoint_names.py:96; truths 7-908 b to d; merged 239f246b. |
| 124 | `engage` says guns are being cast loose | the door's design | LIVE | "Not mended." The proposal's part 1. |
| 125 | "kept" never ages | the door's design | LIVE | station.py:522 unchanged. The proposal's part 5. |
| 126 | cannot wait for the lead's result | the door's design | LIVE | readings.py:3326 unchanged. The proposal's part 2. |
| 127 | a strange sail's true id served | the sails' keys | LIVE, GATE | `"id": v.id` still in lookout.py. Keys sent back on three musts (nudge 300). |
| 128 | judged before her answer goes up | friend and foe | LIVE | No later record. |
| 129 | a name tried from a far hull | the far shape | LIVE | Kin of 175. |
| 130 | period soundings too deep | the chart's step 4 | LIVE, GATE | Ruled and being built; not on the trunk. |
| 131 | log hove says headway in sternway | the readings true to the second | LIVE | reckoning.py:2912: the reading is floored at nought and never says sternway. |
| 132 | far hull leaves her own ellipse | package 134 or the stations | LIVE | No later record. |
| 133 | boat or visitor served the ship's deck | package 140 | LIVE | Waits on the owner's question in section 8. |
| 134 | three roads off their soundings | the chart's step 2b-ii | LIVE, beside the gate | With the drowned ground. The gate's page does not name it. |
| 135 | ship in port planned to sea and back | merged 3d52a4d3; the rest carried | LIVE | The remainder (the far order; the mark too shoal) stands and is written in the entry. |
| 136 | a seat handed to another agent | package 148 | DONE, NOT MARKED | PROVED as far as the entry goes: `agents.enabled: false` in agents/codex.py:70, truth 7-981. It stays "a known possible shortcoming" for another build of the program, by the owner's word. |
| 137 | no word names the lateen to take in | the words' hash | LIVE, GATE | Built (truths 7-744, 7-745 on the branch), at the gate, whole run 293. |
| 138 | noon sight keeps a captain aboard | the captains' pass | LIVE | `_tick_noon` does not ask whether she is at anchor. |
| 139 | picture test timed by the clock | the seats' builder | DONE, NOT MARKED | PROVED: `DOOR_WAIT_S = 120.0`, tests/test_pictures.py:76; merged dbe47bb1. |
| 140 | fast tier's command test too loose | package 128 | LIVE | Half done: fast-tier.yml's command compared whole on the trunk; whole-suite.yml's on `claude/pkg-128-gaps`. |
| 141 | flagship may end in doubt | package 128 | LIVE | The trunk still asks only "enemy" of the flagship; mended on `claude/pkg-128-gaps`. |
| 143 | ports said to turn against a pirate | package 123 | LIVE | No reader of `outlaw` in ports or nations; `declare_war`, `make_peace` have no caller. |
| 144 | far ship's closest angle jumps by tens | the rules' captains | LIVE | ships.py:599, still a table's step. |
| 145 | no browser on the fast tier | package 128 | LIVE | fast-tier.yml installs none; built on `claude/pkg-128-count`. |
| 146 | truth 7-284 fails off Python 3.11 | the owner's choice | LIVE | test_known_truths.py:13945. A decision, not work: skip with words, leave, or measure. |
| 147 | helm's order held behind trimming | package 143 | LIVE | Said to be the queue's, not the captain's. |
| 148 | a re-saved game parts from itself | package 138, before the gate | LIVE, GATE | Mend e480a631 sent back on one must, 21 December. |
| 149 | trader's plan across a bank | chart: step 4; planner: later | LIVE, GATE | Two faults. The chart's half is the gate's; the planner's half joins 168 and 170. |
| 150 | let-go reads no berth rule | package 134, the cable | LIVE | No later record. |
| 151 | promoted ship sails her far plan on | the rules captains' | LIVE | No later record. |
| 152 | ships placed on a headland itself | after the gate | LIVE | The nine scenarios still say so. |
| 153 | refused let-go leaves her without way | package 134, the cable | LIVE | The owner will meet it at Bas; said on the gate's page. |
| 154 | master's tide over-reckons the fall | after the gate | LIVE | No later record. |
| 155 | captain always hurt first | package 149 | LIVE | `next(...)` in hits.py:397. Launched 21 December. |
| 156 | double shot does nothing | package 149 | LIVE | Reproduced: "double shot the guns" answered "Load with round shot". Launched 21 December. |
| 157 | outside door sets no effort | package 148's small hash | LIVE | No such setting in codex.py on the trunk or the pushed branch. |
| 158 | berth read from the wrong anchor | package 134, the cable | LIVE | Small; changes nobody measured. |
| 159 | Windows red with every test passed | package 128's tool | LIVE | tests/skips-meant.tsv is not on the trunk. |
| 160 | lateen's own orders bear her away | before the gate | LIVE, GATE | X-9, being built. |
| 161 | two threads read one chart | the lead's hash | LIVE, GATE | No lock in world/chart.py on the trunk; 10350184 at the gate. |
| 162 | a save cut short is lost | package 138 | LIVE | replay.py:87 still writes in place. |
| 163 | another ship's letter and pilot | package 134, before the gate | LIVE, beside the gate | Said by the triage to be before the gate, not of the gate's three things. |
| 164 | one prompt holds every captain | package 138 | LIVE | No later record. |
| 165 | "in the boat" puts one in the cabin | the world's orders | LIVE | No later record. |
| 166 | work in hand reads the same | package 139 | LIVE | Launched 21 December. |
| 167 | officer cannot command the launch | the boats, after the gate | LIVE | No later record. |
| 168 | planner goes between two marks | package 134's builder | LIVE | The lead ruled the chart's step no longer waits on it. Same function as 170. |
| 169 | a withdrawal waits behind a wait | package 148, before the gate | LIVE, GATE | By the lead's ruling; mcp_server.py unchanged on the trunk. |
| 170 | one passage in five refused | package 134's builder | LIVE, beside the gate | Being measured; two guards ruled before the gate in the lead's uncommitted page. |
| 171 | two tests pass only in file order | package 128, after its tool | LIVE | tests/test_business.py:206 still compares with the shared world. |
| 172 | no sleep or food aboard another ship | package 138 | LIVE | needs.py:510 unchanged. |
| 173 | command falls to an officer ashore | with 172 | LIVE | reports.py:716: a held officer is returned unasked. |
| 174 | hired waterman never arrives | package 134's builder | LIVE, beside the gate | With 163. |
| 175 | real name told from a false one | after the gate | LIVE | On the keys' branch by design. |
| 176 | new hull blind for a minute | after the gate | LIVE | Confirmed the trunk's by nudge 300. |

**Counts, of 175 entries (numbers 1 to 176; 121 was never used):**

| | |
|---|---|
| Mended and marked so on the page | 29 (1, 2, 3, 4, 6, 7, 8, 9, 12, 13, 16, 17, 18, 24, 27, 29, 31, 32, 33, 34, 35, 37, 38, 42, 43, 79, 80, 81, 142) |
| Closed on the page with nothing built | 4 (5, 11, 30, 36) |
| Mended and not marked | 7 (74, 77, 85, 93, 123, 136, 139) |
| Superseded | 3 (39, 52, 90) |
| Stale | 2 (45, 89) |
| Unclear | 3 (10, 14, 61) |
| Duplicate, whole | 0 (overlaps in part: 69 and 113 with 36; 75 with 46, 50, 51 and 53; 73 with 67) |
| **Live** | **127** |
| of which on the gate's path | 11 (94, 112, 122, 127, 130, 137, 148, 149, 160, 161, 169) |
| of which beside the gate | 6 (86, 120, 134, 163, 170, 174) |

On the strict wording of the gate, four of the 11 come by a ruling or by travelling with a gate's hash and not by the gate's own terms: 94 (in the words' hash), 148 and 169 (ruled before the gate), 160 (ruled: the ships must be sailable by their own orders).

**The live ones by hand** (my grouping where the record names none):


| Hand | Count | Numbers |
|---|---|---|
| the rules captains' pass | 19 | 19, 25, 26, 44, 50, 53, 55, 56, 57, 62, 64, 65, 88, 95, 96, 101, 138, 144, 151 |
| package 134 (the anchor, the planner, pilots and letters) | 13 | 40, 48, 92, 132, 135, 149, 150, 153, 158, 163, 168, 170, 174 |
| friend and foe's follow-up | 8 | 78, 100, 102, 104, 115, 116, 117, 128 |
| packages 139, 143 and the proposal on what a station is told | 8 | 83, 84, 124, 125, 126, 131, 147, 166 |
| package 140 and the stations' identity | 8 | 129, 133, 164, 165, 172, 173, 175, 176 |
| package 138 | 2 | 148, 162 |
| package 128 | 7 | 49, 140, 141, 145, 146, 159, 171 |
| package 148 | 2 | 157, 169 |
| package 149 | 2 | 155, 156 |
| the chart session | 6 | 41, 97, 99, 122, 130, 134 |
| the view and the page | 8 | 86, 98, 105, 112, 114, 120, 127, 161 |
| the ships' engine, or no hand named: words, helm and handling, the fight's small faults | 44 | 15, 20, 21, 22, 23, 28, 46, 47, 51, 54, 58, 59, 60, 63, 66, 67, 68, 69, 70, 71, 72, 73, 75, 76, 82, 87, 91, 94, 103, 106, 107, 108, 109, 110, 111, 113, 118, 119, 137, 143, 152, 154, 160, 167 |


## 4. Booked ideas and decisions waiting

S1 to S9 are the sections of the carried page.

| Where | What | Sorting | Why |
|---|---|---|---|
| S1 | The first passage teaches the time's compression | LIVE | With the player's first hours. |
| S1 | The harbour's end; fog; a spar replaced | MENDED, MARKED | Package 126. |
| S2 | A model commanding the other ship in a fight, never seen by the owner | LIVE | Not in the gate's page as a step. A model captor's forms for parole: not built (decision 70 left it to the owner). |
| S3 | The cutter aback an hour when handed back | UNCLEAR | Packages 126 and 133 changed the captain since. Settled by playing it once. |
| S3 | `give chase` does not follow | LIVE | navigation.py: one course laid, once. |
| S3 | *A first passage* aback a quarter of an hour | UNCLEAR | Package 133 braces her for the course given (27). Likely gone; settled by beginning it once. |
| S3 | A game with a model seated loads by replay | UNCLEAR | Package 138 keeps each station's model in the checkpoint, but the gate's new page says "still so". |
| S3 | No road of news for what is no longer seen | LIVE | The same as the owner's note 53. |
| S3 | A privateer's people | DUPLICATE | Package 124. |
| S3 | The log read back; `fill away` twice | DUPLICATE | Package 122. |
| S3 | Studding-sail booms' wear to be measured | DONE, NOT MARKED | Measured, old beside new, in the tuning notes (line 38259: about 2.1 of the rating at 32 kn). Inferred that this is what was meant. |
| S3 | Leeway under reduced sail | LIVE | The physics'. |
| S3 | Six prize keys nothing reads | LIVE | Counted: `divide_prisoners`, `worth_least` and `fit_least` appear nowhere in the code; the other three not named. |
| S3 | The cap on one of the server's libraries | LIVE | Still in pyproject.toml. Whether a fixed release is out: not looked up. |
| S5 | 122, 123, 124 | LIVE | As in part 2. |
| S5 | 125, "not launched" | DONE, NOT MARKED | Merged 28 November, 6790dd87. Strike from this section. |
| S5 | The land war and the owner's other project | STALE | Closed by the owner on 30 November ("let's call it addressed"). Keep the study, strike the entry. |
| S5 | 128, step 3, its list of 5 December | SUPERSEDED | By part A, the pushed tool and part B; the page holds a second entry for the same step (10 December). |
| S5 | The heights of the world's coasts | SUPERSEDED | By package 147. |
| S5 | 136 and 138, from the notes of 10 December | DONE, NOT MARKED | Merged. 139 launched; 140 to 143 live. |
| S5 | The rules captains' pass | LIVE | Holds some twenty carried faults. Has no number. |
| S5 | A gold standard | LIVE | First set made; the fleet's scenes are note 6 of 21 December. |
| S5 | The smoke as a factor in the fight | LIVE | After the view's smoke. |
| S5 | The fishermen and a fishing tartane | DUPLICATE | Package 146. |
| S5 | A temperament for rules captains | LIVE | With the captains' pass. |
| S5 | The graphics card may be named | DONE, NOT MARKED | A ruling, not work. Belongs in section 7. |
| S5 | `follow` out of normal play | LIVE | On the sails' keys' branch, not on the trunk. |
| S5 | The true sun and what it gives away | DONE, NOT MARKED | A consequence recorded, no work. Section 7. |
| S5 | When a ship wears her colours at sea | LIVE | The sources still to be read; wanted before 123. |
| S5 | The corsair, and piracy by circumstance | LIVE | 123 for the first; the second a note to write. |
| S5 | The spaces below and the eye on deck | LIVE | A design note by the owner's word; note 7 of 10 December joined. |
| S5 | Channel merchantmen and packets | LIVE | To be put to the owner when 90 closes. |
| S5 | The notes of 17 December, triaged | LIVE | "Nothing is placed until the owner has answered." See part 5: ten small mends and seven questions hang here. |
| S5 | The owner's priorities, week of 17 December | STALE | The week is over; the last words (21 December) give the order now. |
| S5 | The ship's time and no other | LIVE | Wants a number and a brief. |
| S5 | The attention study | DONE, NOT MARKED | `Study-HarnessDesign.md`, 17 December. |
| S5 | The study's eleven recommendations | DUPLICATE | Folded into the proposal below. |
| S5 | The cloud's checks trimmed | DONE, NOT MARKED | Merged eefb34cc, 18 December. |
| S5 | The channel of Bas by eye | LIVE, GATE | The coast as drawn is merged (b6fb07fd); the marks and the truth of the passage are owed. |
| S5 | What the ship tells a station | LIVE | Part 4 is package 139 now; part 7 leans on 140; part 5 is 143's "keep"; part 8 is the second client's door. Question 5 waits on the owner. |
| S5 | A second maker's agents | DONE, NOT MARKED | Package 148, bab34606. Its second half, the other client, waits on the owner. |
| S5 | How the game is given and sold | LIVE | A direction, no work asked. |
| S5 | An agent that arrives by itself | LIVE | Study written; the owner's to book. |
| S5 | The whole Atlantic, and packs by era | LIVE | An idea, not booked. |
| S5 | The clock given back after a sample | SUPERSEDED | By package 139, whose brief holds the six rules. |
| S5 | The provisional build | DONE, NOT MARKED | Given and played. Inside its entry hang some fifteen small things "for notes after the gate, none numbered yet": see part 5. |
| S5 | The reviewer's proposal, first eight | LIVE | Five are faults 163 to 167; the sixth 139; the seventh wants a design; the eighth the boats. |
| S5 | The reviewer's ninth and tenth | LIVE | Held by the owner; not to be begun. |
| S5 | The floor of waking | SUPERSEDED | By 139, launched. |
| S5 | The notes of 21 December | LIVE | Placed in the triage. |
| S5 | Heights, marks and dangers, after the gate | LIVE | Two proposals owed to the owner. |
| S5 | The owner's leave of 21 December | LIVE | Two of three packages used. |
| S5 | An outside reviewer on demand | DONE, NOT MARKED | In force; not work. |
| S8 | What a visitor may read aboard | LIVE | Waiting on the owner; not on the gate's page. |
| S8 | A seat handed on | DONE, NOT MARKED | Decided 18 December; fault 136. |
| S8 | Milestone 7c | DUPLICATE | Part 2. |
| S8 | The chart's work, "parked" | STALE | The chart session has worked since 11 December. |
| S8 | The notes of 27 November | DONE, NOT MARKED | Settled the same day. |
| S8 | 128's approval; its census | DONE, NOT MARKED | Approved 28 and 30 November. |
| S8 | 130: signing; where a friend reports; the preview; the Windows download | LIVE | Four small questions, unanswered in the page since 28 November. |
| S8 | The handling package; fault 40; fault 47; 133's helm rules | DONE, NOT MARKED | Each decided there and then. |
| S8 | Fault 45 for knowledge | STALE | Nothing asked. |
| S8 | The game's licence | DONE, NOT MARKED | Settled 12 December. One end is loose: the download still says MIT (part 5). |
| S9 | 51, 61 | DUPLICATE | Part 2. |
| S9 | 69, 55 | DONE, NOT MARKED | Part 2. |
| Cards | Cards 1 to 5 (before the gate) | DONE, NOT MARKED | 96, 117, 115 C and 116 merged; the file calls itself history. |
| Cards | Card A, package 90 | LIVE, GATE | Runs to its end. Left out by its own words: scenarios for the new ships. The sweeps, which it builds, are not built: the triage puts them after the gate. |
| Roadmap | The crew made true (skill, fatigue, morale) | LIVE | Decided 24 November; no package has the number. |
| Roadmap | The boundary's structural work | LIVE | No package has the number. |
| Roadmap | A first design for a ship made by a player | LIVE | A note; not written that I found. |
| Roadmap | The cold; temperature's first layer | LIVE | Placed 27 November; no number. |
| Roadmap | Ports that mend and man; careening; shore batteries; leaders' offices; the land's design package | LIVE | The world that moves; no numbers. |
| Roadmap | The rigs not yet built; disease; the deck view | LIVE | Unplaced by the owner's word. The deck view is now the eye on deck, section 5. |

**Counts (73 lines):** LIVE 38, DONE, NOT MARKED 17, DUPLICATE 6, STALE 4, SUPERSEDED 4, UNCLEAR 3, MENDED, MARKED 1.


## 5. Contradictions and loose ends in the records

**Owed and on no list**
1. **The ten small mends of the triage of 17 December** (its section 4). The carried page says "nothing is placed until the owner has answered". Since then:
   - 2, 3 and 4 (the visitor's word, the far sleeper, land close aboard) are in package 139's brief.
   - 5 (shaking) is part 6 of the proposal on what a station is told.
   - 10 (an order's answer kept) is partly on package 138's branch: a save keeps whether play refused an order.
   - **1 (the boat's passengers found by id) has no number and no hand, and is live.** (The page's entry for the notes of 17 December describes it.) My probe: a person with the id `author_robert_dawley` is not found by it (`people.find` answers None) and is found by his name; `dealings.py` looks him up by id in ten places (3032 to 3898). Fault 174 is of the same family.
   - 6 (stow the small arms): refused on the trunk, tried. 7 (drafted books), 8 (markets in a `within`), 9 (a gun by name at a struck ship): nowhere that I found; 6 and 7 were meant for package 143, whose line on the page names other notes.
2. **The triage of 10 December, its section 2:** numbers 4 (a prize crew that let the prize sink), 10 (the captain's grants lapse on a reseat), 12 (the tide said two ways), 13 (a letter aboard with no boat), 14 (a station cannot be given up; `give up the station` is refused, tried) and 15 (`bear away` read as luffing) were never numbered. 11 and 14 were meant to ride with 142 and 143; the page's lines for those packages do not say so. Note 23 (a word to any door) is placed nowhere.
3. **The provisional build's entry in section 5** holds some fifteen findings of the lead's own play "for notes after the gate, none numbered yet": `take possession of her`, "the cutter" taken for one of two, words offered and then refused.
4. **Package 65b** is booked in 65's record and in the order of work, and has no row in either table and no line on the carried page.
5. **The credits tab** (fault 98): nudge 243 of 12 December says it "may now be named"; its second pass is at 70517db6; on 17 December the ships session was told only that package 148 touches the same files ("The credits' hash meets it there"), and I found nothing after that; the gate's page does not mention it. With it waits the licence: `tools/bundle.py:359` still writes "under the MIT licence its pyproject.toml names", where `pyproject.toml` now names another, and the bundle copies no `LICENSE` of the game's. Section 8 says "MIT is not to be said anew anywhere". **It should be settled before any download is made for the gate.**

**The tables against the records**
6. Packages 140 to 143 have no row (139 gained one today).
7. Row 77 says it launches at 75's close; 75 closed on 15 November. The roadmap says "he says when it launches".
8. Row 80 waits for "74's close" (11 November).
9. Row 128 says the third step's own hash "is still to be named"; part A merged later in the same row.
10. Row 138 does not say that fault 148's mend went back on 21 December. Row 135 stops at 18 December: steps 3 to 7, and the keys, are not in it.
11. Row 92's brief still speaks of "a closed economy"; decision 79 replaced it.
12. The numbers 113 (package) and 121 (fault) were never used, and only the first says so where a reader would look. Fault 118 stands after 176.

**The carried page against itself**
13. Section 4 opens "none is mended"; twenty-nine are.
14. The paragraph after fault 20 calls 19 to 23 "not yet placed", 10 "for the ships' session"; nothing later places them.
15. Section 5's heading is "not launched"; it holds 125, 136, 138, 139, 147 and 148, launched or merged.
16. The page twice lists package 128's third step in section 5, and sections 3 and 5 both list 122 and 124.
17. Section 7, "Colours by night and the first shot": "every port turns against her". Fault 143: no port does. The entry on the corsair was corrected; this one was not. The module's own account (`combat/action.py`, line 20) says it too.
18. Faults 69 and 113 ask again for the mend of `tack ship`'s refusal that the owner settled under 36: "I think no change is necessary".
19. Section 7 holds rulings later withdrawn, each marked further down and not where it stands: the chart's line at its foot (withdrawn for a credits section); the heights kept in the fingerprint (reversed the same morning).
20. Section 8: "The chart's work, parked" is untrue since 11 December.
21. Fault 122 says the owner's word was given on 17 December; the four marks are still water on the trunk, and I found no pushed branch with the mend.

**Waiting on a decision since given**
22. The strike (141): given on 10 December. "Keep" (143): given on 17 December. The ship's time (note 51): given on 17 December. The clock given back: given on 18 December, and in 139's brief.

**Promises with dates**
23. The count of nightly failures is owed about 1 January 2027 and is not late. But the rule is a whole run **every night**, by the lead's hand until the workflow has a schedule; the page of nightly runs holds one full night, 19 December, and Saturday's Windows run. The evidence will be thin.
24. The effort settings and the first comparison of the new gate's cost were for "next week": this week.
25. Stage 2's first list was to come "when it is through the gate", meaning the count; the count is still off the trunk.

## 6. What I did not check, and how sure I am

**Proved on the trunk** (I read the code or test, found the merge, or ran it):
- DONE: 74, 77, 85, 93, 123, 136, 139; package 69 for the pins and the line ends; packages 125, 136, 138 and 148.
- LIVE by running it: 41 (Oporto), 47, 67, 68, 112, 122, 156. Three more things of the triages the same way.
- LIVE by reading the code: 15, 28, 48, 49, 82, 91, 98, 104, 109, 114, 115, 118, 125, 126, 127, 131, 138, 140, 141, 143, 144, 145, 146, 155, 157, 159, 161, 162, 171, 172, 173.

**Inferred, not proved:**
- **STALE 45 and 89:** from the entries' own words.
- **SUPERSEDED 91 and 80:** 91 from the record of what the new view draws, much of which is still on a branch; strike it when the view merges, not before. 80 from 74's record of what it left.
- **SUPERSEDED fault 90:** true only when the words' hash merges.
- **DONE 55:** the scenario exists; I did not seat a director in it. **DONE for the booms' wear:** from a note's figures.
- **LIVE with "no later record":** a search for the number and nothing found. A fault mended in passing by a hash that did not name it would be missed. The likeliest are the older ones of handling (23, 26, 46, 60, 72, 73), since packages 133 and 90 have touched that ground: whoever takes fold 1 should try each before building.
- The grouping by hand in part 3 is mine wherever the record names no one.

**Not done:** no test was run, no server or browser started; the branches were read for commit names and a few lines, not judged; the ships session's list of 79 and the fifty-three lines of package 133's report were not gone through one by one; the design documents' own "left for later" lists were not swept, and there will be more there; of the packages' file I read the two tables, the order of work and some twenty records, and searched the rest.

The probes and the script that makes the tables and counts are beside this file (`p1.py` to `p5.py`, `faults.py`, `write.py`).
