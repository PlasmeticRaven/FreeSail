# The index of carried faults

*Made by a drafter for the lead, 26 December 2026, from `docs/dev/CarriedForward-M7.md` as it stood on the trunk at dcd66ed3b. The reading began at b61bb6d5; what the trunk changed after it was taken in in two later passes, 451 to 465 in the second. The long entries stay the record: this page says where each fault stands and changes nothing in them.*

## The counts

| State | 8b | 8c | 8d | beside the gates | later | none given | All |
|---|---:|---:|---:|---:|---:|---:|---:|
| OPEN | 116 | 91 | 49 | 37 | 142 |  | 435 |
| IN HAND | 45 | 5 | 2 | 1 | 1 | 2 | 56 |
| MENDED | 88 | 2 | 2 | 2 | 5 | 100 | 199 |
| STRUCK |  |  |  |  |  | 4 | 4 |
| MOVED | 2 | 2 |  | 1 | 1 | 2 | 8 |
| CLOSED |  |  |  |  | 1 | 6 | 7 |
| NOT FOUND |  |  |  |  |  | 1 | 1 |
| **All** | 251 | 100 | 53 | 41 | 150 | 115 | 710 |

495 numbers have an entry; 121 was never used. (The table counted again by the lead from the rows below, 26 December 09:23 UTC, with 485 to 487 added; 488 added at 10:27 UTC; 489 to 495 at 10:38 UTC, from standard-cases player B.) (507 to 546 added by the lead, 31 December 2026, from the owner's two long games of the week, and the table counted again from the rows; 411, 164, 309 and 323 raised to 8b; 388's state set right.)

**THE GATES PROPOSED ARE RULED (the lead, 26 December 2026, 05:21 UTC, in one sitting).** Of the 113 open faults that had no gate: 93 are placed as the drafter proposed; 18 are the lead's own placing (83, 103, 109, 114, 118, 250, 261, 263, 267, 272, 273, 276, 336, 337, 338, 378, 387, 423), the sixteen the drafter could not tell among them and two moved to gate 8c by the lead's word in 394 (378, 387); 2 wait for an answer from package 138's builder (21, 297). By gate, of those ruled: 8c 40; 8d 41; beside the gates 10; later 20. None into gate 8b. The counts above are made again from the rows after the ruling, and take in 451 (later) and 466 (added by the lead). A placing is where a fault will be taken up, not a promise that the gate waits for it: a gate is passed on its own conditions in `docs/dev/MilestonePlan.md`.

## How to read it

- **OPEN:** not mended, and nobody is shown building or reading a mend now. A mend built but left waiting is said beside it.
- **IN HAND:** a mend is being built, read or named, and is not on the trunk.
- **MENDED:** "merged" means that the hash given is on the trunk by `git merge-base`. It does not say that a reader has tried the fault again.
- **STRUCK:** by the owner, with the place. **MOVED:** into the number or package given.
- **CLOSED:** by the lead or a package, with nothing built (5, 11, 30 and 385): not mended, and not struck by the owner.
- **Whose:** "nobody" means that no session or package is shown to have it; the brackets say where its entry would put it.
- **Gate:** a fault whose mend rides in a hash of gate 8b's list is put under 8b, though the plan may not name its number. "Later" is the entry's own word, or the plan's, with no gate named. Most mended faults were mended before the gates were set, and have none.
- **Gate proposed** was the drafter's proposal, from the plan's own definitions of its gates, for the open faults that had no gate. It is RULED now, and the column says how: "RULED as proposed", or "RULED, the lead's own" with the reason and what the drafter had proposed.
- **How known** is the weakest step in the line. "Inferred" may be of the state, the holder or the gate. "The lead's reading" is the lead's, of the owner's word.

**Where the records disagree, as read at dcd66ed3b.** Gate 8b's table still says of 399 "to be built"; its mend, d6b103b6, is on the trunk, within 29c4e423, and 408's with it. The plan still has the lookouts' heights (356) waiting for the owner; the entry has the owner's "Yes, all ten", as relayed on 25 December, and a further word on the lookout's place. The entry of 451 says both "for later" and "gate 8b's list"; it is put under 8b. The plan puts "the views by what a person knows" with the player's first hours, where the entry of 394 puts "what the deck may know" in gate 8c; the gates proposed follow the plan. The entries of 262, 264, 281 and others do not say that they are merged; `git log` does. The entry of 161 names its mend 10350184, a hash this repository has not; the same mend is on the trunk as 453ba644.

## The index

| No. | The fault | State | Whose | Gate | Gate proposed | How known |
|---:|---|---|---|---|---|---|
| 1 | an order's wait never logged | MENDED: 572133ac, merged | package 127 | none given |  | entry says |
| 2 | a failed tack logged "Tacked" | MENDED: 6790dd87, merged | package 125 | none given |  | entry says |
| 3 | "Filled away" said while going astern | MENDED: 572133ac, merged | package 127 | none given |  | entry says |
| 4 | topsail set again in a gale | MENDED: 572133ac, merged | package 127 | none given |  | entry says |
| 5 | ship in stays cancels the take-in | CLOSED: could not be reproduced, dropped; nothing built | nobody | none given |  | entry says |
| 6 | harbour's doors carried into next game | MENDED: 7bc7de20, merged | package 126 | none given |  | entry says |
| 7 | dire strain warning held back | MENDED: 572133ac, merged | package 127 | none given |  | entry says |
| 8 | smack's cast names a furled topsail | MENDED: 572133ac, merged | package 127 | none given |  | entry says |
| 9 | waiting topsail order never taken up | MENDED: 572133ac, merged | package 127 | none given |  | entry says |
| 10 | five ships' guns drawn outboard | OPEN: to be looked for in the new view; struck if it is not there | ships session | 8b |  | entry says |
| 11 | merchant brig, bilander never complete tack | CLOSED: by package 125, nothing built | package 125 | none given |  | entry says |
| 12 | captain does not take `lie a-try` | MENDED: 1a55c9c2, merged | package 126 | none given |  | entry says |
| 13 | boat at the booms said towing | MENDED: 572133ac, merged | package 127 | none given |  | entry says |
| 14 | helm kept wrong in a sternway | OPEN: one more try, struck if it cannot be made to happen | nobody | 8d |  | entry says |
| 15 | stove boat can be sent ashore | OPEN | package 151 | 8c |  | entry says |
| 16 | first action's checkpoint refused | MENDED: af670a32, merged | package 129 | none given |  | entry says; tried again 26 December, no case found |
| 17 | anchored trader never sails, costs pace | MENDED: af670a32, merged | package 129 | none given |  | entry says |
| 18 | harbour's King's ship lacks private signals | MENDED: af670a32, merged | package 129 | none given |  | entry says |
| 19 | privateer never closes a watched stranger | OPEN | nobody | later | RULED as proposed: the world that moves and the career | entry says |
| 20 | small untrue words of waiting orders | OPEN | nobody | 8d | RULED as proposed | entry says |
| 21 | two saves at one tick overwrite | IN HAND: GRAVE (a save lost), tried 26 December; its own hash being built | package 138 | 8b | RULED, the lead's own: grave | tried by package 138's builder |
| 22 | hanging wreck helps some hulls sail | OPEN | ships session, and a later physics package | later |  | entry says |
| 23 | box-off line names the wrong tack | OPEN | nobody | 8d | RULED as proposed | entry says |
| 24 | ships' class words wrongly lettered | MENDED: d8031973, merged | package 90 | none given |  | entry says |
| 25 | topsail schooner silent in rising gale | OPEN | nobody (captains' pass) | later |  | entry says |
| 26 | smack's heave-to fails in gusty gale | OPEN | nobody (captains' pass) | later |  | entry says |
| 27 | yards left unbraced from rest | MENDED: 53d57375, merged | package 133 | none given |  | entry says |
| 28 | stub ship raises in the glass | STRUCK: gate-m8a.md, verdict 24 December, "Agreed for most of the ruled consolidations and strikes" (the sweep's ninth strike) | nobody | none given |  | the lead's reading |
| 29 | course dead before wind can be lost | MENDED: 53d57375, merged | package 133 | none given |  | entry says |
| 30 | tack's time ignores ship's size | CLOSED: by package 133, nothing built | package 133 | none given |  | entry says |
| 31 | three lines of a kept jib | MENDED: 53d57375, merged | package 133 | none given |  | entry says |
| 32 | `heave to` before main topsail fails | MENDED: 53d57375, merged | package 133 | none given |  | entry says |
| 33 | truth 7-800 fails by test order | MENDED: 8b15d672, merged | package 130 | none given |  | entry says |
| 34 | boat under jib told mainsheet | MENDED: 53d57375, merged | package 133 | none given |  | entry says |
| 35 | truth 7-778 holds on one machine | MENDED: 738eb939, merged | package 126 | none given |  | entry says |
| 36 | `tack ship` refused when by the wind | STRUCK: the entry, owner, 29 November, "I think no change is necessary" | nobody | none given |  | entry says |
| 37 | one early trim leaves her slower | MENDED: 53d57375, merged | package 133 | none given |  | entry says |
| 38 | ship in ordinary aground at low water | MENDED: 727837bb, merged | package 90 | none given |  | entry says |
| 39 | gun deck's untrue words and refusals | MOVED: four built by package 133 (53d57375); the rest into 47 | package 133 | 8c |  | inferred |
| 40 | ship at single anchor walks, spins | OPEN: built on package 134's branch, not merged | package 134 (cable) | 8c |  | plan's row |
| 41 | Oporto's, Lisbon's anchorage points wrong | OPEN | nobody (milestone 7c) | later |  | entry says |
| 42 | `ease` picks the wrong sheet | MENDED: 53d57375, merged | package 133 | none given |  | entry says |
| 43 | land's refusal misnames nearest water | MENDED: 53d57375, merged | package 133 | none given |  | entry says |
| 44 | six leavings of package 129 | OPEN | nobody (the world that moves) | later |  | entry says |
| 45 | period trim costs speed close-hauled | STRUCK: gate-m8a.md, verdict 24 December, "Agreed for most of the ruled consolidations and strikes" (the sweep's eighth strike) | nobody | none given |  | the lead's reading |
| 46 | "hove to" said at four knots | OPEN | nobody | later |  | entry says |
| 47 | no order shuts the lower ports | OPEN | nobody (the fight's known faults) | 8c |  | entry says |
| 48 | "Under way" said of ship aground | OPEN: built on package 134's branch, not merged | package 134 (cable) | 8c |  | inferred |
| 49 | take-up test passes for hull aground | OPEN | package 128 | beside the gates |  | entry says |
| 50 | captain never sets the sail again | OPEN | nobody (the world that moves) | later |  | entry says |
| 51 | two knots judged enough to stay | OPEN: its second half built by package 133 | nobody | later |  | entry says |
| 52 | single anchor as the lead played | MOVED: into package 134, with 40 | package 134 (cable) | 8c |  | entry says |
| 53 | engaging captain steers himself aback | OPEN | nobody (the world that moves) | later |  | entry says |
| 54 | helm luffs during a short-handed trim | OPEN | nobody | later |  | entry says |
| 55 | evading privateer runs along the convoy | OPEN | nobody (the world that moves) | later |  | entry says |
| 56 | captain puts frigate ashore in gale | OPEN | nobody (the world that moves); package 128 for the pins | later |  | entry says |
| 57 | stale chase is never given up | OPEN | nobody (captains' pass) | later |  | inferred |
| 58 | manoeuvre takes hands from the wreck | OPEN | nobody | 8c | RULED as proposed | entry says |
| 59 | no head sail, will not heave to | OPEN | nobody | 8d | RULED as proposed | entry says |
| 60 | order waits on a hopeless box-off | OPEN | nobody | later |  | entry says |
| 61 | three things of a lateen probe | OPEN | ships session (xebec's, polacre's builders) | 8d | RULED as proposed | entry says |
| 62 | helm wears ship with sternway | OPEN | the chart session (woken 1 January: a course held for way is given her when she goes astern as well) | later |  | inferred; cause in 571's entry |
| 63 | topgallant set before its topsail | OPEN | nobody | 8d | RULED as proposed | entry says |
| 64 | commodore outruns his slowest ship | OPEN | nobody (captains' pass) | later | RULED as proposed: the world that moves and the career | entry says |
| 65 | privateer "engaging", no gun fired | OPEN | nobody (captains' pass) | 8c | RULED as proposed | entry says |
| 66 | trim braces a yard on deck | OPEN | nobody | 8d | RULED as proposed | entry says |
| 67 | "Lying a-try" said while sailing on | OPEN | nobody | 8d | RULED as proposed | entry says |
| 68 | unarmed ship told of guns | OPEN | nobody (the fight's known faults) | 8c |  | entry says |
| 69 | refusals that name no way out | OPEN | nobody | 8d | RULED as proposed | entry says |
| 70 | failing wear silent fifteen minutes | OPEN | nobody | 8d | RULED as proposed | entry says |
| 71 | tartane lies to one gale in three | OPEN | ships session | 8d | RULED as proposed | entry says |
| 72 | fore-and-after boxed off wrong way | OPEN | nobody | later |  | entry says |
| 73 | `lie a-try` ends with sail reset | OPEN | nobody | 8d | RULED as proposed | entry says |
| 74 | long day differs on newer Linux | MENDED: b6675721, merged | package 128 | none given |  | entry says |
| 75 | rest of package 133's fifty-three findings | OPEN | nobody | 8d | RULED as proposed | inferred |
| 76 | close-hauled, taken aback, nothing said | OPEN | nobody | 8d | RULED as proposed | entry says |
| 77 | slow tier's long days fail Windows | MENDED: package 128's step 3 (whole run 289) | package 128 | none given |  | entry says |
| 78 | merchant accepted with cruiser's errand | OPEN | nobody (friend and foe) | 8c | RULED as proposed | entry says |
| 79 | tartane fails to heave to, untold | MENDED: 08e530ec, merged | ships session | none given |  | entry says |
| 80 | "without way" line names no order | MENDED: 08e530ec, merged | ships session | none given |  | entry says |
| 81 | boat order dropped at the anchor | MENDED: 08e530ec, merged | ships session | none given |  | entry says |
| 82 | anchoring words name absent sails | OPEN | nobody | 8d | RULED as proposed | entry says |
| 83 | long voyage's findings of a station | OPEN | package 139, in part | 8c | RULED, the lead's own: with the stations' package (139) and the warrant officers' stations (the drafter: cannot tell) | entry says |
| 84 | off her course for days, told once | OPEN | nobody | 8d | RULED as proposed | entry says |
| 85 | failed tack round astern says "Tacked" | MENDED: 6140e403, merged | ships session | none given |  | entry says |
| 86 | xebec's and polacre's bows misdrawn | IN HAND: in the view's one hash 17d7f044, passed, not merged | the view's builder | 8b |  | plan's row |
| 87 | headsail's filed area against drawn | OPEN | nobody | 8d | RULED as proposed | entry says |
| 88 | merchant brig aground on Windows | OPEN | nobody (captains' pass) | later |  | inferred |
| 89 | trade stranger fired on, on Windows | STRUCK: gate-m8a.md, verdict 24 December, "Agreed for most of the ruled consolidations and strikes" (the sweep's eighth strike) | nobody | none given |  | the lead's reading |
| 90 | `box her off` refused, names nothing | MENDED: the refusal names an order now (`freesail/evolutions/scripts.py`) | ships session | none given |  | inferred |
| 91 | berth search uses numpy's `hypot` | OPEN | package 128 | beside the gates |  | inferred |
| 92 | ship circles anchor, wind against tide | OPEN: a study, on the owner's word | nobody | 8d | RULED as proposed | entry says |
| 93 | lookout lines carry her true place | MENDED: f46c7148, merged | the view's builder | none given |  | entry says |
| 94 | above 22 knots, no order named | MENDED: 0e84ea76, merged | ships session | none given |  | git log |
| 95 | standing order fires against a manoeuvre | OPEN | nobody (captains' pass) | later |  | inferred |
| 96 | piloted ship stands on into shoals | IN HAND: the chart session, the pilot going out by the road he comes in by (standard case 7; 24 of 45 aground on the trunk) | chart session | 8b |  | inferred |
| 97 | land's height enters depth beside shore | OPEN | nobody | beside the gates | RULED as proposed | entry says |
| 98 | chart's sources shown to no player | MENDED: 52c48e5c, merged | the view's builder | none given |  | entry says |
| 99 | modern breakwaters shut Cartagena's harbour | OPEN: ruled to be opened, after Dartmouth | chart session | beside the gates |  | entry says |
| 100 | hail of doubt has no limit | OPEN | package 139 | 8c | RULED as proposed | entry says |
| 101 | doubtful ship seldom brought within hail | OPEN | nobody (captains' pass) | later |  | entry says |
| 102 | false colours close by, never challenged | OPEN | nobody (friend and foe) | 8c | RULED as proposed | entry says |
| 103 | older untrue words on the log | OPEN | nobody | 8c | RULED, the lead's own: the fight's words (the drafter: cannot tell) | entry says |
| 104 | King's ship by one rule only | OPEN | nobody (friend and foe) | 8c | RULED as proposed | entry says |
| 105 | words crowd at the chart's foot | OPEN | nobody (the page's builders) | beside the gates | RULED as proposed | entry says |
| 106 | heave-to ignores orders still waiting | OPEN | ships session (engine) | 8d | RULED as proposed | entry says |
| 107 | "No sail is set" names no order | OPEN: the polacre's road mended | ships session (engine) | 8d | RULED as proposed | entry says |
| 108 | watch trims on, orders wait | OPEN | ships session (engine) | 8d | RULED as proposed | entry says |
| 109 | player called "he" in served text | OPEN: the words still stand in `freesail/agents/agent.py` | nobody | 8c | RULED, the lead's own: with the stations' texts, which that gate rewrites (the drafter: cannot tell) | entry says |
| 110 | "full and by" said in a sternboard | OPEN | ships session (engine) | 8d | RULED as proposed | entry says |
| 111 | held order's line reads a clerk's | OPEN | nobody (standing orders' engine) | 8d | RULED as proposed | entry says |
| 112 | "hoist the top lights" gives stern lantern | MENDED: 39b947c1, merged | the view's builder | none given |  | git log |
| 113 | three refusals on way to tack | OPEN | ships session (engine) | 8d | RULED as proposed | entry says |
| 114 | harbour's tabs fail the keyboard | OPEN | nobody (the page's builders) | later | RULED, the lead's own: the player's first hours (the drafter: cannot tell) | entry says |
| 115 | French challenge answered in British | OPEN | nobody (friend and foe) | 8c | RULED as proposed | entry says |
| 116 | deck not told time is out | OPEN | nobody (friend and foe) | 8c | RULED as proposed | entry says |
| 117 | "bears down" said of anchored ship | OPEN | nobody (friend and foe) | 8c | RULED as proposed | entry says |
| 118 | tartane's note misstates her wale | OPEN | ships session | beside the gates | RULED, the lead's own: the ships session, with the next hash that touches her (the drafter: cannot tell) | entry says |
| 119 | leak stopped and not stopped together | OPEN | nobody (the damage's builders) | 8c | RULED as proposed | entry says |
| 120 | signal guns take no powder | OPEN | nobody | 8c | RULED as proposed | entry says |
| 121 | no entry bears this number | NOT FOUND: the number is not in the long file | nobody | none given |  | entry says |
| 122 | four Channel landmarks are water | MENDED: 8db71c96, merged | chart session | none given |  | git log |
| 123 | plugged ship's checkpoint cannot be read | MENDED: 239f246b, merged | package 138 | none given |  | entry says |
| 124 | `engage` says guns being cast loose | OPEN: answered by the owner, 26 December: yes; a package to be briefed | the lead, to brief | 8c | RULED as proposed | entry says |
| 125 | "kept" station never ages | OPEN: answered by the owner, 26 December, with 124 | the lead, to brief | 8d | RULED as proposed | entry says |
| 126 | captain cannot await a cast's result | OPEN: answered by the owner, 26 December, with 124 | the lead, to brief | 8d | RULED as proposed | entry says |
| 127 | strange sail's true id served | MENDED: 9e44008c, merged | the view's builder | none given |  | git log |
| 128 | stranger judged before her answer | OPEN | nobody (friend and foe) | 8c | RULED as proposed | entry says |
| 129 | far hull's station can try names | OPEN | nobody (the far shape) | later | RULED as proposed: the player's first hours | entry says |
| 130 | period soundings built too deep | MENDED: 1fdc2874, merged | chart session | none given |  | git log |
| 131 | log hove says headway in sternway | OPEN | nobody (what a station is told) | 8d | RULED as proposed | entry says |
| 132 | far hull drifts outside her reckoning | OPEN | package 134, or the stations' package | later | RULED as proposed: the world that moves and the career | entry says |
| 133 | boat or visitor served ship's deck | OPEN: answered by the owner, 26 December: a visitor has a visitor's eyes | package 151 | 8c | RULED as proposed | entry says |
| 134 | three roads off their soundings | MOVED: St Malo mended (ffb07a4a), the Penfeld built (step 2b-ii); Aix into 418 | chart session | beside the gates |  | inferred |
| 135 | ship in port planned to sea | OPEN: the first part mended, 3d52a4d3, merged | nobody (captains' pass) | later |  | inferred |
| 136 | outside seat handed to unasked agent | MENDED: bab34606, merged; stays a known possible shortcoming | package 148 | none given |  | entry says |
| 137 | gale's words name no shortening order | MENDED: 3978faf4, merged | ships session | none given |  | inferred |
| 138 | noon sight keeps captain from shore | OPEN | nobody (captains' pass) | later |  | inferred |
| 139 | picture test timed by the clock | MENDED: dbe47bb1, merged | the view's builder | none given |  | entry says |
| 140 | fast tier's guard passes empty commands | OPEN: half mended, by the sweep's reading | package 128 | beside the gates |  | inferred |
| 141 | test lets flagship end in doubt | OPEN: built on package 128's branch, by the sweep's reading | package 128 | beside the gates |  | inferred |
| 142 | no checkpoint reads after a boarding | MENDED: 6a78f36e, merged | the branch pkg-142 | none given |  | entry says |
| 143 | ports said to turn, do not | OPEN | nobody (package 123) | later |  | entry says |
| 144 | far ship's closest angle jumps | OPEN | nobody (package 123's ground) | later |  | entry says |
| 145 | fast tier has no browser | OPEN: built on package 128's branch, by the sweep's reading | package 128 | beside the gates |  | inferred |
| 146 | truth 7-284 fails off Python 3.11 | OPEN: the choice is the owner's | package 128 | beside the gates |  | entry says |
| 147 | captain's wear held behind the sounding | OPEN: answered by the owner, 26 December: yes, ahead of the lead | package 134, after its three | 8b | RULED as proposed | entry says |
| 148 | re-saved game doubles stations' orders | MENDED: a4345a44, merged | package 138 | none given |  | git log |
| 149 | trader's plan laid across a bank | OPEN: the chart's half mended, 1fdc2874, merged | nobody (captains' pass) | later |  | inferred |
| 150 | captain's let-go reads no berth rule | OPEN | package 134 (cable) | 8c |  | entry says |
| 151 | promoted ship sails her far plan | OPEN | nobody (captains' pass) | later |  | entry says |
| 152 | world ship placed on the headland | OPEN | nobody (ships session or captains' pass) | later |  | entry says |
| 153 | refused let-go leaves her without way | OPEN | package 134 (cable) | 8c |  | entry says |
| 154 | master's tide over-reckons the fall | OPEN | nobody | later |  | entry says |
| 155 | captain always first man hurt | OPEN: built at ce1b751b; answered by the owner, 26 December ("Fine for now, for testing."); to its last reading | package 149 | 8c | RULED as proposed | inferred |
| 156 | double shot does nothing close | OPEN: built at ce1b751b; answered by the owner, 26 December, with 155 | package 149 | 8c | RULED as proposed | inferred |
| 157 | outside door sets no reasoning effort | MENDED: 85e1b035, merged | package 148 | none given |  | git log |
| 158 | berth read from the wrong anchor | OPEN | package 134 (cable) | 8c |  | entry says |
| 159 | Windows red, every test passed | OPEN: built, not merged | package 128 | beside the gates |  | entry says |
| 160 | lateen's wind orders bear her away | MENDED: 15260cab, merged | ships session | none given |  | git log |
| 161 | two threads could not read chart | MENDED: 453ba644, merged (the entry names it 10350184) | the lead; the view's builder | none given |  | git log |
| 162 | save cut short leaves half file | MENDED: 8c910518, merged | package 138 | none given |  | git log |
| 163 | another ship's letter comes to player | OPEN | package 134 | 8c | RULED as proposed | entry says |
| 164 | one prompt holds every ship's captain | OPEN | package 151, with 507's group (ruled 31 December; was package 138) | 8b | RULED as proposed | entry says |
| 165 | person "in the boat" in cabin | OPEN | nobody (the world's orders) | 8c | RULED as proposed | entry says |
| 166 | work-in-hand reading never changes | OPEN | package 139 | 8d | RULED as proposed | entry says |
| 167 | officer cannot command his launch | IN HAND: d0947089 with 139ad663 and 5164012b (tip f9293e62), passed by both readers 26 December; to be joined with the trunk after stage 5; not merged | package 151 | 8c |  | entry says |
| 168 | planner goes between two marks | MENDED: 834c1245, merged | package 134 | none given |  | entry says |
| 169 | withdrawal waits behind a held call | MENDED: 4f2b537a, merged | package 148 | none given |  | git log |
| 170 | one passage in five is refused | OPEN | package 134 (passage-finding) | later |  | entry says |
| 171 | two tests pass only in order | OPEN | package 128 | beside the gates |  | entry says |
| 172 | no sleep or food aboard another | MENDED: 1dd2a2d3 and 8b2637e9, merged | ships session | none given |  | git log |
| 173 | command passes to officer ashore | OPEN | package 138 | 8d | RULED as proposed | entry says |
| 174 | hired waterman never arrives | OPEN | package 151 | 8c |  | plan's row |
| 175 | real name told from made-up one | IN HAND: tip 7415622a passed by all its readers; its test's mend 7f4d0d13 passed; not named | package 148 | 8b |  | plan's row |
| 176 | hull made in play blind awhile | OPEN | nobody | later |  | entry says |
| 177 | company follows whichever ship is watched | OPEN | package 134 | 8c | RULED as proposed | entry says |
| 178 | passenger held "in the boat" | OPEN | package 151 | 8c |  | plan's row |
| 179 | tides' source uncredited, credits' loose ends | MENDED: 8f17ec4b and e97a0647, merged | chart session; package 135 | none given |  | inferred |
| 180 | order's last line untrue of her | MENDED: 3978faf4, merged | ships session | none given |  | inferred |
| 181 | lateen ship anchors by square-rig words | MENDED: a51b4d6a, merged | ships session | none given |  | git log |
| 182 | every ship drags in Groix road | OPEN | package 134 (cable) | 8c |  | entry says |
| 183 | captain heaves to, does nothing after | OPEN | nobody (captains' pass) | later |  | entry says |
| 184 | St Malo's track crosses the land | MENDED: f35ec208, merged | chart session | 8b |  | entry says |
| 185 | dragging ship's advice accepted, then dropped | MENDED: 209134a6, merged | ships session | none given |  | git log |
| 186 | hail by her false name refused | MENDED: d7680e2b, merged | the view's builder | none given |  | git log |
| 187 | close gunfire strikes too high | OPEN: waits for the owner, with package 149's count | nobody (the fight's physics) | 8c | RULED as proposed | entry says |
| 188 | tartane aback making sail, told nothing | MENDED: ad8371bd, merged | ships session | none given |  | git log |
| 189 | browser test reads name too soon | MENDED: 4e4f8b9b, merged | ships session | none given |  | entry says |
| 190 | demonstration scenarios miss their anchorages | OPEN: marked as demonstrations, 9867d80c, merged; the groundings stay carried | nobody (passage-finding) | later |  | entry says |
| 191 | named way misleads in her road | OPEN: a mend was built and withdrawn | nobody (passage-finding) | later |  | entry says |
| 192 | recrewed ship rounds mark again | OPEN | nobody (passage-finding) | later |  | entry says |
| 193 | black wale ends short of stem | OPEN | the view's builder | beside the gates | RULED as proposed | entry says |
| 194 | busy line drawn as orange stub | OPEN | the view's builder | beside the gates | RULED as proposed | entry says |
| 195 | downloads workflow starts on merges | OPEN: the mend is in package 128's tool hash, not merged | package 128 | beside the gates |  | inferred |
| 196 | `veer cable` mid coming-to gives nothing | MENDED: 7f3f1d48, merged | ships session | none given |  | git log |
| 197 | "back her with the stream" refused | MENDED: ad8371bd, merged | ships session | none given |  | git log |
| 198 | far boards read no land | OPEN: designed, for the owner's word | package 134 (passage-finding) | later |  | entry says |
| 199 | chart features' modern sources uncredited | MENDED: afc31852, merged | package 135 | none given |  | git log |
| 200 | wind shares' source uncredited | MENDED: f5d68618, merged | package 135 | none given |  | git log |
| 201 | four Channel wind shares wrong | OPEN | nobody | later |  | entry says |
| 202 | Ushant gust figures credited nowhere | MENDED: b644fd66, merged | package 135 | none given |  | git log |
| 203 | anchor order done under sail | OPEN | package 134 (cable) | 8c |  | entry says |
| 204 | drafted book bars the checkpoint | MENDED: 9fcdec1e, merged | package 138 | none given |  | git log |
| 205 | nothing guards the clock's thread | MENDED: 9773327b, merged | the view's builder | none given |  | git log |
| 206 | desktop entry starts wrong Python | OPEN | nobody (the harbour's settings) | later |  | entry says |
| 207 | lone jib in before storm staysail | OPEN | nobody (storm canvas) | later |  | entry says |
| 208 | `reduce sail` breaks the heave-to | OPEN | nobody | later |  | entry says |
| 209 | polacres caught aback, told nothing | MENDED: ad8371bd, merged | ships session | none given |  | inferred |
| 210 | intent's plan held to no guard | OPEN | nobody (passage-finding) | later |  | inferred |
| 211 | gust yardstick is older edition's | OPEN | nobody (the weather) | later |  | entry says |
| 212 | boat order to captainless ship errs | MENDED: 227b7fa3, merged | the view's builder | none given |  | git log |
| 213 | tartanes refused `lie a-try`, misled | OPEN | nobody | later |  | inferred |
| 214 | square-riggers aback making plain sail | MENDED: 9b455534, merged; why she is caught is for later | ships session | none given |  | git log |
| 215 | captain puts xebec ashore in gale | OPEN | nobody (captains' pass) | later |  | inferred |
| 216 | lost ship's station sits silent | OPEN: answered by the owner, 26 December: the station stays with its person, by the boats; nothing interim | package 151 | 8c | RULED as proposed | entry says |
| 217 | `put her about` turns wrong way | MENDED: 9b455534, merged | ships session | none given |  | git log |
| 218 | tartane astern told useless order | OPEN | ships session (engine) | later |  | entry says |
| 219 | hands aloft tire at deck's rate | OPEN: its measure goes to the owner before it merges | ships session | later |  | entry says |
| 220 | storm canvas set at anchor | OPEN | nobody (standing orders) | later |  | entry says |
| 221 | prize in company cast away | IN HAND: its must mended in 854cb795, which is in stage 5 (by package 134's builder, 26 December 11:05; the row said "one must" till then) | package 134 | 8b |  | plan's row |
| 222 | manned boat is never swamped | MENDED: 25c9c09e, merged (the ninth merge, 91a074bc2) | the ships session (taken from package 150's queue, 1 January: found again by it; its test lets the sea do it) | later |  | entry says |
| 223 | station's own save misses its checkpoint | MENDED: 2c508488, merged | package 138 | none given |  | git log |
| 224 | checkpoints hold full machine paths | OPEN | package 138 | later |  | entry says |
| 225 | model's final leaving read by others | OPEN | nobody (package 139's ground) | later |  | entry says |
| 226 | save from before guns opens dead | MENDED: 9fcdec1e and 133150a7, merged | package 138 | none given |  | git log |
| 227 | primer prints orders ships refuse | MENDED: 452c5e24 and 1e169901, merged | ships session | none given |  | git log |
| 228 | "she will float" said, untrue | OPEN | nobody (engine's words) | later |  | entry says |
| 229 | merchant brig's trysail never bends | OPEN | ships session | later |  | entry says |
| 230 | wear straight after tack fails | OPEN | ships session | later |  | entry says |
| 231 | model shown another's private notes | MENDED: eedde016 and 914d03eb, merged | package 138 | none given |  | git log |
| 232 | page's save wakes every model | OPEN: ruled, not built | package 139 | later |  | entry says |
| 233 | scudding xebec warned without end | OPEN | ships session | later |  | entry says |
| 234 | older build overwrites later settings | MENDED: 2b475d90, merged | package 148 | none given |  | git log |
| 235 | consort aground after leader anchors | OPEN | nobody (passage-finding) | later |  | entry says |
| 236 | save inside a second goes astray | MENDED: 91668d57, merged | ships session | none given |  | entry says |
| 237 | flagship keeps station on herself | OPEN | nobody (engine) | later |  | entry says |
| 238 | station-keeping answers slightly untrue | OPEN | nobody (engine) | later |  | entry says |
| 239 | officer's journal shown to every model | OPEN | package 139 | later |  | entry says |
| 240 | retaken ship keeps captor's errand | OPEN | nobody | 8c | RULED as proposed | inferred |
| 241 | save's name cut at space | OPEN | nobody | later |  | entry says |
| 242 | view omits land by feature | OPEN | the view's builder | later |  | entry says |
| 243 | frigate anchors within Black Rock's swing | MOVED: into 359, "the same fault" | package 134 | later |  | entry says |
| 244 | least way to tack, one figure | OPEN: X-9's refusal names `wear ship`; the figure is for later | nobody | later |  | entry says |
| 245 | three gale states with no road | OPEN | nobody | later |  | entry says |
| 246 | xebec misdrawn in new view | IN HAND: items 1, 4 and 5 in 17d7f044, passed, not merged; items 2 and 3 for later | the view's builder | 8b |  | plan's row |
| 247 | lookout gives a drowned rock's bearing | OPEN: its part (b) mended, 5b38584c, merged | nobody | later |  | inferred |
| 248 | captains lost at three Channel ports | OPEN | chart session; passage-finding | later |  | entry says |
| 249 | broken second loses ship and replies | MENDED: 6c60c494, merged | package 138 | none given |  | git log |
| 250 | wind and watch readings unexplained | OPEN | nobody | 8d | RULED, the lead's own: to be looked into first (the drafter: cannot tell) | inferred |
| 251 | test reads file by machine's encoding | OPEN | nobody (the tests' list) | beside the gates |  | entry says |
| 252 | older save's boat station stops load | MENDED: 3fbb2016, merged | package 138 | none given |  | git log |
| 253 | boat astern not drawn till reload | IN HAND: in the view's one hash 17d7f044, passed, not merged | the view's builder | 8b |  | plan's row |
| 254 | view's tests fail on slow machine | MENDED: 8a9a74fb, merged | the view's builder | 8b |  | entry says |
| 255 | two like sail cannot be parted | OPEN: waits for the owner | nobody (the sails' keys) | later | RULED as proposed: the player's first hours | entry says |
| 256 | slow page falls behind the game | IN HAND: in the view's one hash 17d7f044, passed, not merged | the view's builder | 8b |  | plan's row |
| 257 | captured officer's station stood down | OPEN: answered by the owner, 26 December (the consent covers it, told plainly; a sentence for the brief owed) | package 151 | 8c |  | entry says |
| 258 | page shows seats and raw keys | OPEN: waits for the owner | nobody | later | RULED as proposed: the player's first hours | entry says |
| 259 | full detail not offered in maker | MOVED: into 443 | ships session | 8b |  | entry says |
| 260 | sea not held aboard the captor | IN HAND: part A in 17d7f044, passed, not merged | the view's builder | 8b |  | plan's row |
| 261 | director cannot start command-line door seat | OPEN: answered by the owner, 26 December: the director seats freely within the budget and the allocation | package 148 | 8c | RULED, the lead's own: waits for the owner's word; the question is in list 2 (the drafter: cannot tell) | entry says |
| 262 | GRAVE: seated model's brief cut short | MENDED: ffe73e1c, merged | package 148 | none given |  | git log |
| 263 | captor's captain's five things unread | OPEN | nobody | 8c | RULED, the lead's own: (a) and (d) read first (the drafter: cannot tell) | entry says |
| 264 | gate's save parts on own build | MENDED: 299d2e02, merged | package 138 | none given |  | git log |
| 265 | release run skips browser tests unseen | OPEN | package 128 | beside the gates |  | inferred |
| 266 | Dartmouth's river drawn through hillside | MENDED: 2d32b1c8, merged (with bb2d3129) | chart session | 8b |  | git log |
| 267 | only first ship feels the sea | OPEN: ruled by the owner; its commit held | package 150 | 8d | RULED, the lead's own: package 150, queued at the owner's word of 23 December (the drafter: cannot tell) | entry says |
| 268 | long pause as ships are crewed | MENDED: b63a7fc8, merged | ships session | none given |  | entry says |
| 269 | consort's `read the letter` ambiguous | OPEN | nobody (letters and orders) | later |  | entry says |
| 270 | more ships drawn, by a setting | MENDED: 828289fa, merged | ships session | none given |  | entry says |
| 271 | launch hoisted in stays a hull | OPEN | package 138 | 8c | RULED as proposed | entry says |
| 272 | followed ship sails by another wind | OPEN | package 150 | 8d | RULED, the lead's own: package 150 (the drafter: cannot tell) | entry says |
| 273 | followed elsewhere, sky stands still | OPEN: the owner's knob | nobody | 8d | RULED, the lead's own: package 150; the owner's word on each ship's own sky is asked first (the drafter: cannot tell) | entry says |
| 274 | loose water steadies her guns | OPEN: the owner's to open | nobody (the physics) | 8c | RULED as proposed | entry says |
| 275 | privateer flaps; brig hangs aback | OPEN | nobody (captains' pass) | later |  | entry says |
| 276 | crewing a ship copies scenario's things | OPEN | package 150, or ships session | 8c | RULED, the lead's own: with a privateer's and a merchantman's own people (124) (the drafter: cannot tell) | entry says |
| 277 | trade's luck follows the watched ship | OPEN | package 150 | later | RULED as proposed: the world that moves and the career | entry says |
| 278 | model's picture unlike the owner's | OPEN: answered by the owner, 26 December: from the deck by default, the orbit by name | the view's builder | 8b |  | inferred |
| 279 | boat's order names no ship saved | OPEN | package 138 | later |  | entry says |
| 280 | follow order saved twice | OPEN | package 138 | later |  | entry says |
| 281 | GRAVE: model's final "no" forgotten | MENDED: 7535afa2, merged | package 138 | none given |  | git log |
| 282 | woken ship misjudges her place | IN HAND: rides bac12d8e, not yet, one must | package 134 | 8b |  | entry says |
| 283 | furled sails drawn as grey strips | OPEN | the view's builder | beside the gates | RULED as proposed | entry says |
| 284 | face crossing the eye not drawn | IN HAND: in the view's one hash 17d7f044, passed, not merged | the view's builder | 8b |  | plan's row |
| 285 | game stops while picture is drawn | OPEN | the view's builder | beside the gates | RULED as proposed | entry says |
| 286 | engaging captain lies going astern | OPEN: answered by the owner, 26 December: the sea may go in first; the test to say what is true over eight seeds | package 150 (the test); the captain's mend with nobody | 8c | RULED as proposed | entry says |
| 287 | captain stands on across known rock | OPEN: step 0 merged; Falmouth's course out and mark are owed | chart session; package 134 | beside the gates |  | inferred |
| 288 | Mylor Point on the wrong shore | IN HAND: built, held for the rock's reach (330) | chart session | beside the gates |  | entry says |
| 289 | no director by the command-line door | MENDED: f3ccf6f9 and c87779c1, merged | ships session; package 148 | none given |  | git log |
| 290 | Falmouth's leading lines drawn wrong | OPEN: ruled, a commit of its own | chart session | beside the gates |  | entry says |
| 291 | undecked player has no own orders | MENDED: 3cb5e8e6, merged | ships session | none given |  | git log |
| 292 | tripwire makes checkpoint unreadable | MENDED: 6e134344 and d866d3ab, merged | ships session | none given |  | git log |
| 293 | loaded station not known for one | MENDED: 80755670, merged | ships session | none given |  | git log |
| 294 | consort leaving's saves will not open | MENDED: fe085ce9, merged | ships session | none given |  | entry says |
| 295 | man off watch refused a glass | MENDED: 07eba154, merged | ships session | none given |  | git log |
| 296 | forbidding word taken for leave | MENDED: 1ff800cf, merged | ships session | 8b |  | plan's row |
| 297 | failed save raised at leaving model | OPEN: answered by the owner, 26 December; to be built again with the words given | package 138 | 8b | RULED, the lead's own: with the saves' line, after the owner's word | entry says |
| 298 | another station's word counts as captain's | MENDED: 517eaab5 and 9e305a60, merged | ships session | none given |  | git log |
| 299 | tests open person's own files | MENDED: efb13d6a and b740c0ee, merged | package 148 | none given |  | git log |
| 300 | consort leaving missing from save | MENDED: 5bdd205e, merged | package 138 | none given |  | entry says |
| 301 | harbour's browser test unsteady | MOVED: into 189, the same fault | ships session | none given |  | entry says |
| 302 | leaving in broken second lost | MENDED: f611e0a6 and 2cfbe542, merged | package 138 | none given |  | git log |
| 303 | boats take the wrong man | MENDED: 1ff800cf, merged | ships session | 8b |  | entry says |
| 304 | aground, said on beam ends | OPEN | nobody | 8c | RULED as proposed | entry says |
| 305 | 74 grounds at Carrick Road anchorage | OPEN | chart session | beside the gates |  | entry says |
| 306 | rivers cut in the far grid | OPEN | chart session | beside the gates |  | entry says |
| 307 | unknown save entry stops the build | MENDED: 4aeef39a, merged | package 138 | 8b |  | plan's row |
| 308 | merchant's guard reads no depth | OPEN | chart session; package 134 | later |  | entry says |
| 309 | visitor gives away host's letter | OPEN | package 151, with 507 (ruled 31 December) | 8b |  | entry says |
| 310 | full disk's save told as lost | MENDED: 4aeef39a, merged ("cured by the join") | package 138 | none given |  | git log |
| 311 | harbour test races its thread | MENDED: ffe73e1c, merged | package 148 | none given |  | entry says |
| 312 | captain waiting in road stays there | OPEN: designed and ruled, not built | package 134 | later | RULED as proposed: the world that moves and the career | entry says |
| 313 | brig anchors late, takes sand | IN HAND: bac12d8e named, not yet, one must | package 134 | 8b |  | plan's row |
| 314 | drafting captain in two places | MENDED: 7e5ae56e, merged | ships session | 8b |  | entry says |
| 315 | prize without captain stops game | IN HAND: rides bac12d8e, not yet, one must | package 134 | 8b |  | entry says |
| 316 | run since noon counts the sleep | OPEN: ruled, a commit of its own | package 134 | 8d | RULED as proposed | entry says |
| 317 | reefed sleeper wakes still reefed | OPEN: ruled, a commit of its own | package 134 | 8d | RULED as proposed | entry says |
| 318 | visitor's dead seat never revived | MENDED: 1ff800cf, merged | ships session | 8b |  | plan's row |
| 319 | stood-down model told untrue return | OPEN: in package 151's brief | package 151 | 8c |  | entry says |
| 320 | hail to empty deck gets silence | OPEN: the hails' second hash | ships session | later |  | plan's row |
| 321 | King's cutter by merchant's doctrine | OPEN: waits for the owner | nobody | 8c | RULED as proposed | entry says |
| 322 | person aboard elsewhere said here | OPEN | package 151 | 8c |  | entry says |
| 323 | visitor without station cannot be found | MENDED: d73cbf4a, merged (the ninth merge, 91a074bc2) | package 153, its group B (ruled 31 December; was package 151) | 8b |  | entry says |
| 324 | "came aboard from" wrong boat | OPEN | package 151 | 8c |  | entry says |
| 325 | vessel removed in plain sight | OPEN | nobody | later | RULED as proposed: the world that moves and the career | entry says |
| 326 | refusal names order prompt lacks | OPEN | nobody | 8d | RULED as proposed | entry says |
| 327 | names kept by deck, not person | OPEN: waits for the owner | nobody | later | RULED as proposed: the player's first hours | entry says |
| 328 | own guns told late | OPEN | nobody | 8c | RULED as proposed | entry says |
| 329 | owner's convoy save will not load | MENDED: 9b798edc, merged | package 138 | 8b |  | plan's row |
| 330 | directions past Blackstone strand her | IN HAND: built at bb1a8c82 on its branch, not merged | package 134 | none given |  | inferred |
| 331 | aground, told she will float | OPEN | nobody | 8c | RULED as proposed | entry says |
| 332 | "full and by" orders all alike | OPEN: waits for the owner | nobody | 8d | RULED as proposed | entry says |
| 333 | others' smoke moves with roll | OPEN | the ships session (with the picture's roll) | 8b | met again by the owner, 31 December; moved up by the lead | entry says |
| 334 | recoil and flash out of step | OPEN | the view's builder | beside the gates | RULED as proposed | entry says |
| 335 | two anchors down, neither weighs | OPEN | nobody | 8c | RULED as proposed | entry says |
| 336 | pilot leaves wrongly or never | OPEN | the chart session (woken 1 January: he does not stay, and none can be had at her anchor; after case 7's successor) | 8b | RULED, the lead's own: the world that moves and the career, with the pilots (the drafter: cannot tell) | entry says |
| 337 | sail within hail cannot be hailed | OPEN | nobody | 8c | RULED, the lead's own: with the hails (the drafter: cannot tell) | entry says |
| 338 | small words met in saves | OPEN | nobody | 8d | RULED, the lead's own: the handling's words (the drafter: cannot tell) | entry says |
| 339 | modern works shut six harbours | OPEN | chart session | beside the gates |  | entry says |
| 340 | charted dangers moved from place | OPEN | chart session | beside the gates |  | entry says |
| 341 | port named "the" stops game | IN HAND: rides bac12d8e, not yet, one must | package 134 | 8b |  | entry says |
| 342 | test fails on one Windows Python | MENDED: db055a89, merged | package 138 | none given |  | entry says |
| 343 | visitor enters orders in ship's book | MENDED: be27d4c4 and 88af0b49, merged | ships session | none given |  | git log |
| 344 | captain's way out crosses land | IN HAND: part (i) built, to be named | package 134 | 8b |  | plan's row |
| 345 | later record acts after earlier load | MENDED: d9683c99, merged | package 138 | none given |  | git log |
| 346 | hail does not wake waiting director | MENDED: 7e5ae56e, merged | ships session | 8b |  | entry says |
| 347 | port's tide words read by nothing | OPEN | package 134 | later | RULED as proposed: the world that moves and the career | entry says |
| 348 | outside door's test fails at times | MENDED: 26809f6c, merged | package 148 | 8b |  | entry says |
| 349 | weighing captain anchors again at once | OPEN: taken into 344's part (i) | package 134 | later | RULED as proposed: the world that moves and the career | inferred |
| 350 | errand while anchoring never retried | OPEN | nobody | later | RULED as proposed: the world that moves and the career | entry says |
| 351 | pilot conns while hove to | OPEN | nobody | later | RULED as proposed: the world that moves and the career | entry says |
| 352 | 26 anchorage marks too shoal | MENDED: 0335b5bf, merged; the depth sweep over it is not | chart session | beside the gates |  | entry says |
| 353 | undecked officer refused `where am i` | MENDED: 7e5ae56e, merged | ships session | 8b |  | entry says |
| 354 | pole on danger seen too far | IN HAND: built at bb1a8c82 on its branch, not merged | package 134 | none given |  | inferred |
| 355 | accented name passes the door | MENDED: 26809f6c, merged | package 148 | 8b |  | entry says |
| 356 | lookout stands where nobody could | IN HAND: the owner's yes to all ten, and a word on the lookout's place, are in the entry; not merged | the view's builder | later |  | entry says |
| 357 | refused anchoring, she drives ashore | OPEN: for the design note | package 134 | later |  | plan's row |
| 358 | framework's pages run outside scripts | MENDED: 26809f6c, merged | ships session | 8b |  | entry says |
| 359 | "the anchorage" fires by depth alone | OPEN: for the design note | package 134 | later |  | plan's row |
| 360 | five ports' pilot water unsounded | OPEN | package 134 | later | RULED as proposed: the world that moves and the career | entry says |
| 361 | player sought in followed ship only | OPEN | package 151 | 8c |  | entry says |
| 362 | refused xebec's `wear ship` fails | OPEN: built to e044a3a0, stopped, not merged | ships session | later |  | plan's row |
| 363 | St Malo's road has two marks | MENDED: 26809f6c, merged | chart session | 8b |  | entry says |
| 364 | sleeping ship's noon logged late | OPEN | package 134 | 8d | RULED as proposed | entry says |
| 365 | visitor's needs are her captain's | MENDED: 1dd2a2d3 and 8b2637e9, merged | ships session | none given |  | git log |
| 366 | Dartmouth's chart omits a rock | OPEN | chart session | beside the gates |  | entry says |
| 367 | covered coastal rock watched by none | OPEN: for the owner, with the design note | package 134 | later |  | plan's row |
| 368 | officer told late of few hands | MENDED: 7e5ae56e, merged | ships session | 8b |  | entry says |
| 369 | outer roads' names not charted | MENDED: 7e5ae56e, merged | chart session | 8b |  | entry says |
| 370 | track laid afresh, goes back | OPEN | package 134 | later | RULED as proposed: the world that moves and the career | entry says |
| 371 | book forbids anchoring on flood | OPEN: for the design note | package 134 | later |  | plan's row |
| 372 | prize court never sits | IN HAND: bac12d8e named, not yet, one must | package 134 | 8b |  | plan's row |
| 373 | "blockade" refused for five ports | OPEN | nobody | 8d | RULED as proposed | entry says |
| 374 | anchor ordered endlessly, deep road | IN HAND: its must mended at 803fc6a7, not named | package 134 | 8b |  | entry says |
| 375 | hail's words cut at apostrophe | OPEN: begun and held | ships session | later |  | entry says |
| 376 | desktop stand-by cannot be held | IN HAND: dbf4de1d named, 18609f25 to be named; both passed, not merged | package 152 | 8b |  | plan's row |
| 377 | charted islets are hollow | OPEN: after the depth sweep | chart session | beside the gates |  | entry says |
| 378 | sinking told to blind deck | OPEN | nobody | 8c | RULED, the lead's own: what the deck may know: the lead's word in 394 governs (the drafter: later: the player's first hours) | entry says |
| 379 | joined ship keeps old passage | OPEN | nobody | 8c | RULED as proposed | entry says |
| 380 | cruiser never speaks the neutral | OPEN | nobody (after 375) | 8c | RULED as proposed | entry says |
| 381 | GRAVE: stand-in captain spends purse | MENDED: 7e5ae56e, merged; its second half (an intent) is for later | ships session | 8b |  | entry says |
| 382 | wear in irons holds all hands | OPEN | ships session | later |  | plan's row |
| 383 | stand-by's `until` cannot end | OPEN: (b) mended, 7e5ae56e, merged; the rest for later | nobody | later |  | plan's row |
| 384 | `say to` stationless person refused | MENDED: 8062bf03, merged | ships session | 8b |  | git log |
| 385 | book sets sail at anchor | CLOSED: as no fault, by the ships session, the lead agreeing | ships session | none given |  | entry says |
| 386 | furled sail's reef names nothing | MENDED: 8062bf03, merged | ships session | 8b |  | git log |
| 387 | unseen spar's state told | OPEN | ships session | 8c | RULED, the lead's own: what the deck may know: the lead's word in 394 governs (the drafter: later: the player's first hours) | entry says |
| 388 | orderly cut loses what was held | IN HAND: debcf0115 named (the officer's half, A and B); two readers | package 152 | 8b |  | plan's row |
| 389 | new caller told it is briefed | IN HAND: within dbf4de1d, named, passed by its readers | package 152 | 8b |  | plan's row |
| 390 | lateens' named way out fails | OPEN | nobody (what a player is told) | later |  | entry says |
| 391 | visiting captain leaves ship uncommanded | MENDED: 106491e7, merged | ships session | none given |  | git log |
| 392 | French sloop taken for British | OPEN | ships session | later |  | entry says |
| 393 | model silenced by replayed loss | OPEN | nobody (the journals) | later |  | entry says |
| 394 | prizes' readings exceed the lookout | OPEN | nobody | 8c |  | entry says |
| 395 | GRAVE: detached far ship vanishes | IN HAND: 3a5f16c5 named, not merged | package 134 | 8b |  | entry says |
| 396 | frigate's head money said nought | OPEN | nobody (the prize court) | later |  | entry says |
| 397 | GRAVE: game framed by another site | MENDED: 7e5ae56e, merged | ships session | 8b |  | entry says |
| 398 | captain brought on deck asleep | OPEN | nobody | 8d |  | entry says |
| 399 | GRAVE: captain's ship put out | MENDED: d6b103b6, merged (within 29c4e423) | ships session | 8b |  | git log |
| 400 | `the enemy is ...` never ends wait | OPEN | nobody | later |  | entry says |
| 401 | grounds compared as text | OPEN | nobody | 8d |  | entry says |
| 402 | plain hail sayings refused | OPEN | nobody | 8d |  | entry says |
| 403 | director's game fails by transcripts | OPEN | package 151 or 152 | later |  | entry says |
| 404 | convoy sails on without commodore | IN HAND: built at 49498654, not named | package 134 | 8b |  | entry says |
| 405 | two released, one let go | OPEN | nobody (the squadrons) | 8c |  | entry says |
| 406 | visiting captain's "no" unheard | OPEN | nobody (the visits) | 8d |  | entry says |
| 407 | division under far ship stands on | OPEN | nobody (passage-finding) | 8c |  | entry says |
| 408 | our man lost with visited ship | MENDED: d6b103b6, merged (within 29c4e423) | ships session | 8b |  | git log |
| 409 | visiting officer cannot come home | OPEN | nobody (the visits) | 8d |  | entry says |
| 410 | sentenced prize takes our visitor | OPEN | nobody (the visits) | 8d |  | entry says |
| 411 | boat fetches wrong ship's master | OPEN | package 151, with 507 (ruled 31 December) | 8b |  | entry says |
| 412 | leaderless division sails for ever | OPEN | nobody (the far ships) | 8c |  | entry says |
| 413 | heave-to waits behind the lead | IN HAND: ff89eac2, rides 374's line, not named | package 134 | 8b |  | entry says |
| 414 | chat door takes player's station | MENDED: 80f95b0a, merged (the twenty-second merge, ae4f154a) | package 152 | 8d |  | entry says |
| 415 | four roads charted too shoal | OPEN | chart session | beside the gates |  | entry says |
| 416 | living door's station taken unasked | IN HAND: a7b7ea00, within package 152's line, not merged | package 152 | 8b |  | entry says |
| 417 | station's holder put out by stranger | MOVED: into 416 ("it IS built, at a7b7ea00"; struck by the lead) | package 152 | none given |  | entry says |
| 418 | mark of Aix lies outside | OPEN: for the design note | chart session | later |  | entry says |
| 419 | model told seen ship is hidden | MENDED: 10afb4b7, merged | the view's builder | 8b |  | entry says |
| 420 | consent talk runs in put-away game | OPEN | nobody | 8d |  | entry says |
| 421 | prize's officer loses her on restart | OPEN | nobody | 8c |  | entry says |
| 422 | visiting prize captain's loss unsaid | OPEN | nobody (or the journals) | 8c |  | entry says |
| 423 | older save replays by today's rules | OPEN: in part met by 79eee199, merged, and 434 | nobody | later | RULED, the lead's own: known, for the release notes with 447 and 451 (the drafter: cannot tell) | inferred |
| 424 | lost journal entries go unsaid | OPEN | nobody (the journals) | later |  | entry says |
| 425 | GRAVE: old save leaves ship uncommanded | MENDED: 0335b5bf, merged | package 138 | 8b |  | entry says |
| 426 | captain reseated abroad lacks ship | IN HAND | package 152 (built in ac723cd92, named 1 January 2027; with two readers) | 8d |  | entry says |
| 427 | deck view handed from outside | IN HAND: 397c6c72, in 17d7f044, passed, not merged | the view's builder | 8b |  | git log |
| 428 | Goletta's own name is refused | IN HAND: closes with 341 | package 134 | 8b |  | entry says |
| 429 | door ignores the stop signal | OPEN | package 148 | later |  | entry says |
| 430 | visited deck lacks other's name | OPEN | package 151 | 8c |  | entry says |
| 431 | replay dates the parting late | OPEN | nobody (the journals) | 8c |  | entry says |
| 432 | tests name no file encoding | OPEN | nobody (the tests' truing) | beside the gates |  | entry says |
| 433 | GRAVE: old checkpoint spends captain's purse | IN HAND: 4bcec5c3, passed by both readers, not merged | package 138 | 8b |  | entry says |
| 434 | GRAVE: play copy's checkpoints unreadable | IN HAND: ffecc705 and d2e75909, passed by both readers, not merged | package 138 | 8b |  | entry says |
| 435 | prize gains nothing to windward | OPEN | nobody (passage-finding) | later |  | entry says |
| 436 | schooner grounds by night, fair wind | OPEN: for the design note | nobody (package 134's note) | later |  | entry says |
| 437 | GRAVE: sleeping ship's signal stops clock | IN HAND: 35fbdc7e, passed by its reader, not merged | package 138 | 8b |  | entry says |
| 438 | eleven October saves stop | IN HAND: f6ec3c87, passed by its reader, not merged | package 138 | 8b |  | entry says |
| 439 | GRAVE: visiting captain's ship uncommanded | IN HAND: 06a10ae2, its musts mended, not named | ships session | 8b |  | entry says |
| 440 | sleeper's hail in player's log | OPEN | ships session | 8c |  | entry says |
| 441 | captain set by Strait's stream | OPEN | nobody | later |  | entry says |
| 442 | GRAVE: stand-in obeys old signals | IN HAND: within 06a10ae2, not named | ships session | 8b |  | entry says |
| 443 | full detail in no harbour form | IN HAND: 28309653, passed by both readers, not merged | ships session | 8b |  | entry says |
| 444 | harbour's cap missing from save | IN HAND: 28309653, passed by both readers, not merged | ships session | 8b |  | entry says |
| 445 | captain aboard prize marks her | OPEN | nobody (or package 151) | later |  | entry says |
| 446 | two visitors, one station name | OPEN | package 151 | later |  | entry says |
| 447 | held ship stuck in older build | OPEN | nobody (the release's notes) | later |  | entry says |
| 448 | prize judges by old nation | OPEN | nobody (the prize's work) | 8c |  | plan's row |
| 449 | worded desktop wait kept unasked | MENDED: 924d97a5, merged (the twelfth merge, 1499aedb1) | package 152 | later |  | entry says |
| 450 | pace fallen on cloud's Windows | OPEN | ships session, asked to measure | beside the gates | RULED as proposed | entry says |
| 451 | visitor's withdrawn leave stands by replay | OPEN: not a one-line mend (the ships session, 26 December); for the release notes with 447 | nobody | later |  | entry says (the lead's ruling, 26 December, after this page was drafted) |
| 452 | cutter handed back lies aback | OPEN | nobody (the fight's known faults) | 8c |  | entry says |
| 453 | `give chase` sets one course | OPEN | nobody (the fight's known faults) | 8c |  | entry says |
| 454 | first passage begins aback | OPEN | nobody (the player's first hours) | later |  | entry says |
| 455 | no news of far ships | OPEN | nobody (package 92) | later |  | entry says |
| 456 | studding-sail booms stand 32 knots | OPEN: the physics, the owner's | nobody (package 78b) | 8d |  | entry says |
| 457 | leeway shrinks under reduced sail | OPEN: the physics; waits for the owner | nobody | 8d |  | entry says |
| 458 | six prize keys nothing reads | OPEN | nobody (the prize's work) | 8c |  | entry says |
| 459 | first passage should teach time's compression | OPEN | nobody (the player's first hours) | later |  | entry says |
| 460 | model captor cannot parole or land | OPEN | nobody | 8c |  | entry says |
| 461 | square sails' roach not drawn | OPEN | the view's builder, to be asked | beside the gates |  | entry says |
| 462 | lugger beats without passing mark | OPEN: to be tried once first | nobody (package 61) | later |  | entry says |
| 463 | Brest's reach measured from Bertheaume | CLOSED: no longer so since package 45 (the chart session, 26 December) | chart session, asked | none given |  | entry says |
| 464 | station's circle crosses land; frigate aback | OPEN: the hour aback to be tried first | nobody (package 61) | later |  | entry says |
| 465 | other ship's captain missing from replay | CLOSED: tried 26 December by package 138's builder, ended by packages 84 and 82 | nobody | none given |  | tried |
| 466 | gun carriage's foot shows through side | OPEN | the view's builder | beside the gates |  | entry says (added by the lead, 26 December, after this page was drafted) |
| 467 | one crewed setting given loses others | OPEN | ships session, asked | later |  | entry says (added by the lead, 26 December) |
| 468 | a seat's list of saves unread | OPEN | package 138, if two lines | beside the gates |  | entry says (added by the lead, 26 December) |
| 469 | word from the boat stands by checkpoint | OPEN | nobody | later |  | entry says (added by the lead, 26 December) |
| 470 | start form's hint untrue of saves | OPEN | ships session | beside the gates |  | entry says (added by the lead, 26 December) |
| 471 | unreadable consent record counts as none | OPEN | package 148, after 261 | 8b |  | entry says (added by the lead, 26 December) |
| 472 | boat's first second differs by the acts road | IN HAND: mended in d0947089 and 5164012b, passed by its reader 26 December; not merged | package 151 | 8c |  | entry says (added by the lead, 26 December) |
| 473 | no water, bread or rest in a boat | OPEN | package 151, with its step 5 | 8c |  | entry says (added by the lead, 26 December) |
| 474 | model captain's boat does not know her own ship by name | OPEN | package 151, a later step | 8c |  | entry says (added by the lead, 26 December) |
| 475 | `go ashore` in the boat: "the master does not leave the ship" | OPEN | package 151, a later step | 8c |  | entry says (added by the lead, 26 December) |
| 476 | taken ship's model captain keeps the prize's captain's station | IN HAND: package 151's step 1, being built | package 151 | 8c |  | entry says (added by the lead, 26 December) |
| 477 | player seated as an officer in the launch parts in a replay | OPEN | nobody (package 151's ground) | later |  | entry says (added by the lead, 26 December) |
| 478 | older checkpoint with a captain in the boat: nobody has her till `come aboard` | OPEN | package 151, or the release notes | later |  | entry says (added by the lead, 26 December) |
| 479 | two seats of one model asked at once: the newest record decides | OPEN | nobody (the consent's ground) | later |  | entry says (added by the lead, 26 December) |
| 480 | a parole answered before it is asked is not read, in silence | OPEN | package 151's ground | 8c |  | entry says (added by the lead, 26 December) |
| 481 | the exit token read as a no while a model discusses it | OPEN | nobody (the consent's ground) | later |  | entry says (added by the lead, 26 December) |
| 482 | a heave-to waits behind sail-setting and the bracing | OPEN: ruled, to be built with 147's wider mend | package 134 | 8b |  | entry says (added by the lead, 26 December) |
| 483 | far cruiser chases his own prize, then is taken out of the sea | OPEN | package 134 | 8c |  | entry says (added by the lead, 26 December) |
| 484 | `get_brief` asked again shows the question after the seat is gone | OPEN | nobody (the bridge's ground) | later |  | entry says (added by the lead, 26 December) |
| 485 | `go to the tavern` walks a prisoner out of the agent's keeping | IN HAND: mended on package 151's line, not pushed | package 151 | 8c |  | entry says (added by the lead, 26 December) |
| 486 | landed prisoner still named and placed aboard the ship | OPEN | package 151's ground | later |  | entry says (added by the lead, 26 December) |
| 487 | prize put out with her people aboard: they are lost, the prize master too | IN HAND: the guard ruled, being built in package 151's first hash | package 151 | 8c |  | entry says (added by the lead, 26 December) |
| 488 | an order in the first five minutes is no hand to the captain, who takes the ship at 300 s | IN HAND: the ships session, after its anchoring piece | ships session | 8b |  | entry says (added by the lead, 26 December; standard case 20) |
| 489 | struck ship beside him never taken by our own captain | OPEN | package 134 (asked) | 8b |  | entry says (added by the lead, 26 December; standard-cases player B) |
| 490 | prize crew of nobody sent, prize retaken | OPEN: with package 151's H3 | package 151 | 8b |  | entry says (added by the lead, 26 December; standard-cases player B) |
| 491 | prize in company never comes into port; no order sends her in | OPEN | package 134 (asked) | 8b |  | entry says (added by the lead, 26 December; standard-cases player B) |
| 492 | captor never reaches port with her prize | OPEN | package 134 (asked); the refusal with package 151 | 8b |  | entry says (added by the lead, 26 December; standard-cases player B) |
| 493 | a new game from the harbour throws away the unsaved one | OPEN: asked of package 148, the mend read out by 138's builder (reuse of *End the game*'s question) | package 148 (asked) | 8b |  | entry says (added by the lead, 26 December; standard-cases player B) |
| 494 | refusals name no right word; no `help` on the page | OPEN | package 151 (the boat's words); the page nobody yet | 8b |  | entry says (added by the lead, 26 December; standard-cases player B) |
| 495 | wrong private-signal answer said only when the rules captain has the deck | OPEN | ships session | 8b |  | entry says (added by the lead, 26 December; standard-cases player B) |
| 496 | player's own person goes below unordered at noon; nothing says so | OPEN: ruled, with 495's small hash | ships session | 8b | RULED by the lead | entry says (added by the lead, 26 December; standard-cases player B) |
| 497 | colours struck with the player on deck: said to lie to, she sails on | IN HAND | ships session | 8b |  | entry says (added by the lead, 26 December; the ships session's own run) |
| 498 | a taken ship whose captain is a seated model: marks set by hand in three places; opened, nobody commands her | OPEN | ships session (the marks worked out each time); cases from package 138 | 8b | RULED an edge by the lead | entry says (added by the lead, 26 December; the view's reader and package 138) |
| 499 | going below counts as the player's hand: the captain stands aside and nobody sails her | IN HAND | ships session (mended in 72893c15, not merged; with 488's line) | 8b |  | entry says (added by the lead, 26 December; the ships session) |
| 500 | a mark counted as reached two miles off: the last struck off early, he steers over the shoal | OPEN | package 134 (a small hash of its own) | 8b |  | entry says (added by the lead, 26 December; package 134's builder) |
| 501 | a yard with its brace shot away: the log says each second the shrouds went out | MENDED: 924d97a5, merged (the twelfth merge, 1499aedb1) | nobody yet (the physics' file: words only) | 8b |  | entry says (added by the lead, 26 December; standard-cases player B) |
| 502 | the game's clock loses seconds on a slow machine (a set step each round) | OPEN | nobody yet; the owner's word before a mend (it changes every game's pace) | later |  | entry says (added by the lead, 26 December; the view's reader and builder) |
| 503 | `smack-falmouth`: a brig of the traffic four metres from us at the start | OPEN | nobody yet | later |  | entry says (added by the lead, 26 December; the view's reader) |
| 504 | a replay by the transcript parts from its play when 138's save fixes meet 149's casualties by lot (truth 7-901) | MENDED: a8f518dc, merged (the twelfth merge, 1499aedb1) | package 152 | 8b |  | entry says (added by the lead, 26 December; found by the Linux shards, narrowed by the lead) |
| 505 | on GitHub's runners the director not told, within the test's three tendings, that a model's record is no yes that stands (a new test: all four cases red on Windows, one on Linux; the trunk's check red till mended) | MENDED: 46509748, merged (the first merge of 1 January, be0302cb0) | package 148 | 8b |  | entry says (added by the lead, 26 December; the trunk's check on the merge) |
| 506 | the Codex door hands a station standing by its seat back every 30 to 60 seconds; the owner's one-line hotfix holds the stand-by, on the owner's PC alone | MENDED: c3d6aa75, merged (the seventh merge, f96d78994: within package 148's bundle) | the ships session; read by package 148 | 8b |  | entry says (added by the lead, 26 December; the owner; the outside reviewer's report 10) |
| 507 | our captain's letters vanish when another ship's people leave the game (kept by post, not by ship) | OPEN | package 151 (people and things known by their ship: one mend with 309, 269, 411 and 164), FIRST of its work | 8b |  | entry says (numbered by the lead, 31 December; the two readers of the owner's Rochefort game) |
| 508 | people brought off a sinking ship vanish from ours when she founders | OPEN | package 151 (people and things known by their ship: one mend with 309, 269, 411 and 164), FIRST of its work | 8b |  | entry says (numbered by the lead, 31 December; the ships session) |
| 509 | a bearing of a ship's light at night is worked as a fix and moves the account | OPEN | package 153 (the faults of the owner's two long games), its group E (the master's reckoning | 8b |  | entry says (numbered by the lead, 31 December; the reader of the stations' road, the Rochefort game) |
| 510 | the slate claims one or two miles' doubt when seven to ten out; a figure set by hand is believed to a mile | OPEN | package 153 (the faults of the owner's two long games), its group E (the master's reckoning | 8b |  | entry says (numbered by the lead, 31 December; the reader of the stations' road, the Rochefort game) |
| 511 | the captain visiting the sick berth or cockpit is logged as wounded and the command devolves | OPEN | package 153 (the faults of the owner's two long games), its group A (the deck and the captain's leave) | 8b |  | entry says (numbered by the lead, 31 December; the readers of the owner's Rochefort game) |
| 512 | words of a person aboard another ship are heard on our deck and written in our log | OPEN | package 153 (the faults of the owner's two long games), its group B (who hears a word, and where it was said) | 8b |  | entry says (numbered by the lead, 31 December; the readers of the owner's Rochefort game) |
| 513 | captain goes below: "the deck is the officer of the watch's" when the seated officer has not the deck | OPEN | package 153 (the faults of the owner's two long games), its group A (the deck and the captain's leave) | 8b |  | entry says (numbered by the lead, 31 December; the readers of the stations' roads of both games) |
| 514 | a boat sent by the lookout's words goes to the wrong frigate; the name told us is refused; no recall | OPEN | package 151 (boats), after its first group | 8b |  | entry says (numbered by the lead, 31 December; the reader of the stations' road, the frigate cruise) |
| 515 | a person hailing by trumpet is not heard aboard the other ship; a man aloft is not heard on deck | OPEN | package 153 (the faults of the owner's two long games), its group B (who hears a word, and where it was said) | 8b |  | entry says (numbered by the lead, 31 December; the reader of the director's road, the Rochefort game) |
| 516 | no boat can be sent to a boat adrift, wreck or mark; the director cannot move a person | OPEN | package 151 to SIZE it in a note first (a boat to a wreck, a mark or a boat adrift | 8b |  | entry says (numbered by the lead, 31 December; the readers of both games; the owner's wish) |
| 517 | a ship hove to by the director makes sail again at a boat order or the end of a glass | OPEN | package 153 (the faults of the owner's two long games), its group H (the director's tools) | 8b |  | entry says (numbered by the lead, 31 December; the reader of the stations' road, the frigate cruise) |
| 518 | a seated captain is not woken by a changed intent; the answer says nobody holds the station | OPEN | package 153 (the faults of the owner's two long games), its group I (signals, and what wakes a captain), after the ships session's seven hashes are me | 8b |  | entry says (numbered by the lead, 31 December; the reader of the director's road, the Rochefort game) |
| 519 | the director stands a seated captain down mid-scene with no word before and no reason | MENDED: 31ed1ebd, merged (the seventh merge, f96d78994: package 148's bundle) | package 148 (seats) | 8b |  | entry says (numbered by the lead, 31 December; the reader of the director's road, the Rochefort game) |
| 520 | the officer refused what the captain has just told the officer to do (leave read by the letter) | OPEN | package 153 (the faults of the owner's two long games), its group A (the deck and the captain's leave) | 8b |  | entry says (numbered by the lead, 31 December; the readers of the stations' roads of both games) |
| 521 | leave to hoist out the cutter is accepted, then the cutter refused: only the launch can go | OPEN | package 151 (boats), after its first group | 8b |  | entry says (numbered by the lead, 31 December; the reader of the stations' road, the Rochefort game) |
| 522 | every course refused while she is filling, with "fill away before giving her a course" | OPEN | package 153 (the faults of the owner's two long games), its group F (the ship's own orders) | 8b |  | entry says (numbered by the lead, 31 December; the readers of the owner's Rochefort game) |
| 523 | "the commodore makes a signal" can never wake a station: nothing marks the commander | OPEN | package 153 (the faults of the owner's two long games), its group I (signals, and what wakes a captain), after the ships session's seven hashes are me | 8b |  | entry says (numbered by the lead, 31 December; the ships session) |
| 524 | a station is shown a private talk its person could not have heard | MENDED: d73cbf4a, merged (the ninth merge, 91a074bc2) | package 153 (the faults of the owner's two long games), its group B (who hears a word, and where it was said) | 8b |  | entry says (numbered by the lead, 31 December; the reader of the stations' road, the Rochefort game) |
| 525 | the clock held for the director's turn with no bound (up to 1,582 real seconds), and nothing offered | OPEN | package 139 (the floor of waking and the clock), not launched | 8b |  | entry says (numbered by the lead, 31 December; the reader of the director's road, the Rochefort game) |
| 526 | the director's seats fall at a reload and their budgets are rebuilt by hand | MENDED: 31ed1ebd, merged (the seventh merge, f96d78994: package 148's bundle) | package 148 (the director's seats) | 8b |  | entry says (numbered by the lead, 31 December; the reader of the director's road, the Rochefort game) |
| 527 | ships' companies named by the hull file, not the nation (a British sloop's Captain Salvador) | OPEN | package 153 (the faults of the owner's two long games), its group G (the world's ships and what they say) | 8b |  | entry says (numbered by the lead, 31 December; the reader of the director's road, the Rochefort game) |
| 528 | `answer the signal` is outside "you may work the ship" | OPEN | package 153 (the faults of the owner's two long games), its group A (the deck and the captain's leave) | 8b |  | entry says (numbered by the lead, 31 December; the reader of the stations' road, the frigate cruise) |
| 529 | "she is settling" said once and never taken back when the pumps win | OPEN | package 153 (the faults of the owner's two long games), its group D (the water in a ship) | 8b |  | entry says (numbered by the lead, 31 December; the reader of the stations' road, the frigate cruise) |
| 530 | a ship makes sail leaving her boatswain and gunner aboard another; nobody is told | MENDED: 7d260769, merged (the twelfth merge, 1499aedb1) | package 151 (people), after its first group | later |  | entry says (numbered by the lead, 31 December; the reader of the stations' road, the frigate cruise) |
| 531 | "four cables" by the lookout is six by the trumpet: a hail refused, the reading not said to be an estimate | OPEN | package 153 (the faults of the owner's two long games), its group I (signals, and what wakes a captain), after the ships session's seven hashes are me | 8b |  | entry says (numbered by the lead, 31 December; the reader of the stations' road, the frigate cruise) |
| 532 | `squadron: ... with A, B, C, bound for X` takes A alone and makes B and C the goal | OPEN | package 153 (the faults of the owner's two long games), its group H (the director's tools) | later |  | entry says (numbered by the lead, 31 December; the reader of the director's road, the Rochefort game) |
| 533 | a French trader says she is bound for Falmouth in wartime | OPEN | package 153 (the faults of the owner's two long games), its group G (the world's ships and what they say) | 8b |  | entry says (numbered by the lead, 31 December; the reader of the director's road, the Rochefort game) |
| 534 | a night signal of guns alone is read though no gun was fired | MENDED: be78ec4c, merged (the tenth merge, 3961c1a3f) | package 153 (the faults of the owner's two long games), its group I (signals), after the ships session's 98e3c772a is merged | later |  | entry says (numbered by the lead, 31 December; the ships session) |
| 535 | a rules captain stove on rock never orders the leak stopped: she can founder at the pumps | OPEN | package 153 (the faults of the owner's two long games), its group D (the water in a ship) | 8b |  | entry says (numbered by the lead, 31 December; the drafter, from the ships session's note) |
| 536 | "say to <person> ... him, ..." is taken for a hail to a ship and lost | OPEN | package 153 (the faults of the owner's two long games), its group C (what a typed address means) | 8b |  | entry says (numbered by the lead, 31 December; the readers of the player's roads of both games) |
| 537 | a word between two stations beside the captain is not shown to the captain (taken as said on the quarterdeck) | MENDED: d73cbf4a, merged (the ninth merge, 91a074bc2) | package 153 (the faults of the owner's two long games), its group B (who hears a word, and where it was said) | 8b |  | entry says (numbered by the lead, 31 December; the reader of the player's road of the Rochefort game) |
| 538 | `give chase to a ship` picks our own consort when she is the nearest | OPEN | package 153 (the faults of the owner's two long games), its group F (the ship's own orders) | 8b |  | entry says (numbered by the lead, 31 December; the reader of the player's road, the frigate cruise) |
| 539 | `fire a shot across the Espiègle's bows` refused; "run out already" with none run out | OPEN | package 153 (the faults of the owner's two long games), its group F (the ship's own orders) | 8b |  | entry says (numbered by the lead, 31 December; the reader of the player's road of the Rochefort game) |
| 540 | letters named by number only to the fourth; "the letter from <writer>" still names two | OPEN | package 153 (the faults of the owner's two long games), its group C (what a typed address means) | 8b |  | entry says (numbered by the lead, 31 December; the reader of the player's road of the Rochefort game) |
| 541 | a course refused as too near the wind to a ship under tow with her sails in | OPEN | package 151 (boats), after its first group | 8b |  | entry says (numbered by the lead, 31 December; the reader of the player's road, the frigate cruise) |
| 542 | "Aye, you may ..." refused: the words before the comma taken for a station | OPEN | package 153 (the faults of the owner's two long games), its group A (the deck and the captain's leave) | 8b |  | entry says (numbered by the lead, 31 December; the reader of the player's road of the Rochefort game) |
| 543 | `hail archer` refused for want of a capital letter | OPEN | package 153 (the faults of the owner's two long games), its group C (what a typed address means) | 8b |  | entry says (numbered by the lead, 31 December; the reader of the player's road, the frigate cruise) |
| 544 | `two reefs` to a ship with one reef in gives three | OPEN | nobody: the owner leaves it as it is for now (31 December) | later |  | entry says (numbered by the lead, 31 December; the reader of the player's road of the Rochefort game) |
| 545 | a declined pilot's cutter comes on again, "not in sight", and is of Guernsey | OPEN | package 153 (the faults of the owner's two long games), its group G (the world's ships and what they say) | later |  | entry says (numbered by the lead, 31 December; the reader of the player's road, the frigate cruise) |
| 546 | `the lugger` no longer names her once she is made out a chasse-marée | OPEN | package 153 (the faults of the owner's two long games), its group F (the ship's own orders), after the ships session's 262dff5c1 is merged | later |  | entry says (numbered by the lead, 31 December; the reader of the player's road of the Rochefort game) |
| 547 | a director's seat taken again within the minute is admitted anew: its budget begins whole again | MENDED: 24bef9ab, merged (the second merge, 24bb47386) | package 148 (with 526; one function shared with package 152) | 8b |  | entry says (numbered by the lead, 31 December; package 148's builder, tried) |
| 548 | a seat's session ended of itself and the seat given again between two tendings: the launch never given up (an edge) | OPEN | package 148 (with its next hash in `tend_seats`) | 8b |  | entry says (numbered by the lead, 31 December; the door's reader, VERDICT-49) |
| 549 | on GitHub's Windows the rules captain grounds at 180 h on the long passage (Falmouth to Lisbon); Linux arrives | OPEN | package 134 | 8b |  | entry says (numbered by the lead, 31 December; the daily Windows run, read by the lead) |
| 550 | the browser probe's 1.5 s wait for a typed line is too short on GitHub's Windows: three browser tests red daily | OPEN | the ships session (the probe: `claude/ships-probe-waits`) | 8b |  | entry says (numbered by the lead, 31 December; the daily Windows run; the ships session's trial) |
| 551 | another game begun under a held stand-by does not end the call of a door the harbour did not start | MENDED: a1133bbe, merged (the fifth merge, 361853dea) | package 152 (the bridge's wait) | 8b |  | entry says (numbered by the lead, 31 December; the ships session, observed) |
| 552 | at the owner's exit a paused station is not told nor stood down, and its note since the last save is lost | OPEN | the ships session (the last word) | 8b |  | entry says (numbered by the lead, 31 December; the officer's reader, VERDICT-50) |
| 553 | at a Ctrl-C the local runner's station is left "standing by" in the save, its program gone | OPEN | the ships session, with the last word for the other doors | 8c |  | entry says (numbered by the lead, 31 December; the officer's reader, VERDICT-50) |
| 554 | two far ships fire on each other by range alone, land between or not | OPEN | package 154 (step 2b) | 8b |  | entry says (numbered by the lead, 31 December; package 154's builder, by reading) |
| 555 | a far ship's chase leg steers straight for her chase whatever land lies between (by reading) | OPEN | package 134 (with 198 and 210) | 8b |  | entry says (numbered by the lead, 31 December; package 154's builder, by reading) |
| 556 | a second grounding sets the leak afresh: a soft touch after a rock strike cures the rock's leak | OPEN | package 153 (group D) | 8b |  | entry says (numbered by the lead, 31 December; package 153's builder, seen) |
| 557 | a French man-of-war hailed "where bound?" answers "On the King's service" | OPEN | package 153 (group G) | 8b |  | entry says (numbered by the lead, 31 December; package 153's builder, seen) |
| 558 | each ship's checkpoint carries the order parser's noun table (nine tenths of a copy); a world order costs a whole copy with the lock held | OPEN | the ships session (after its seven) | 8b |  | entry says (numbered by the lead, 31 December; the play reader, measured) |
| 559 | by night a ship with no lantern is not read beyond a mile though her signal lights are up: a consort's answer does not reach us | MENDED: 63a381e1, merged (the fifth merge, 361853dea) | the ships session (after the night signals) | 8b |  | entry says (numbered by the lead, 31 December; the officer's reader, VERDICT-51, played) |
| 560 | on Windows a console's window closed ends the program at once: nothing saved, no last word | OPEN | the ships session (after its seven) | 8b |  | entry says (numbered by the lead, 31 December; the ships session, tried on the owner's system) |
| 561 | one of ours aboard another ship when she founders: nothing said, "aboard another ship" for good, a boat said to fetch him | OPEN | package 151 (after group 1's successor; with S-D) | 8b |  | entry says (numbered by the lead, 31 December; the play reader, played) |
| 562 | a test of chance: two hundred random seating words asserted all different (`tests/test_kept_seat.py`) | OPEN | package 148 (with the new year's tests) | 8b |  | entry says (numbered by the lead, 1 January; package 148's builder, met once) |
| 563 | a save written inside a stand-down: an order in the opened game's first second replays by the acts with another line | OPEN | package 152 (with its join after the last word) | 8b |  | entry says (numbered by the lead, 1 January; package 152's builder, tried on the trunk) |
| 564 | an `unseat` given as an input replays by its acts with two lines reversed (the owner's `world: unseat:` too) | MENDED: 119e6d63, merged (the third merge, 3b8de5d7b; its line 12c993def in the sixth) | package 148 (apart if it parts cleanly, else with 519) | 8b |  | entry says (numbered by the lead, 1 January; package 148's builder, tried on the code before its change) |
| 565 | where the lookout's words for two sail are alike, `engage` takes one and asks nobody: our own consort ten times in ten | MENDED: c70e58a4, merged (the seventh merge, f96d78994) | the ships session (above the glass's successor) | 8b |  | entry says (numbered by the lead, 1 January; the play reader, on both trees) |
| 566 | Lisbon's pilot's track holds 3.1 m at the datum and dries a cable to one side | OPEN | the chart session | 8b |  | entry says (numbered by the lead, 1 January; package 134's builder, by the chart's figures) |
| 567 | a rules captain told "Land close ahead!" shapes the same course again and stands on | OPEN | package 134 (after 500) | 8b |  | entry says (numbered by the lead, 1 January; package 134's builder, on the trunk) |
| 568 | a scenario's pinned fog is gone when the captain goes into the boat, and for every far captain with it | MENDED: 4bf28458, merged (the fourth merge, 1eed84bda; its successor 188c69f78 in the fifth) | package 154 (apart, above the trunk) | 8b |  | entry says (numbered by the lead, 1 January; standard-cases player B, on both trees) |
| 569 | a rules captain's book is written afresh at every leg, so near a port he never takes a bearing or a fix | OPEN | package 134 (its own small hash, before 500) | 8b |  | entry says (numbered by the lead, 1 January; package 134's builder, on the trunk) |
| 570 | the king's ship's, the cruiser's and the commodore's books have no order for pilot water | OPEN | package 134 (after 567) | 8b |  | entry says (numbered by the lead, 1 January; package 134's builder, by reading and a trial) |
| 571 | a tack or wear queued for a course still runs when the helm alone can now lay it | OPEN | the chart session (its own hash, apart from case 7) | 8b |  | entry says (numbered by the lead, 1 January; the chart session, in its Falmouth games) |
| 572 | two officers can have the deck at once | MENDED: d73cbf4a, merged (the ninth merge, 91a074bc2) | package 153 (its own small hash) | 8b |  | entry says (numbered by the lead, 1 January; standard-cases player B, on the trunk) |
| 573 | a scenario's stated current is read from the followed hull's scenario (it would stop while the player is in a boat) | MENDED: f5ef7357, merged (the nineteenth merge, 62bee8ab) | package 154 (apart, after step 2) | 8b |  | entry says (numbered by the lead, 1 January; package 154's builder, by reading) |
| 574 | a followed hull that is not the game's first reads the weather of the place where the game began | MENDED: 4bf28458, merged (the fourth merge, 1eed84bda; its successor 188c69f78 in the fifth) | package 154 (in the successor of fault 568's hash) | 8b |  | entry says (numbered by the lead, 1 January; the officer's reader, tried on the trunk) |
| 575 | a far captain looks by the followed hull's visibility, not by the weather of her own place | OPEN | package 154 (a measure first, after step 2) | 8b |  | entry says (numbered by the lead, 1 January; package 154's builder, asked for a ruling) |
| 576 | an `unseat` by the director's own tool, or written in a scenario, replays by its acts in the wrong order | OPEN | package 148 (with the successor of 564's hash) | 8b |  | entry says (numbered by the lead, 1 January; the door's reader, on both trees) |
| 577 | two seats of one model in one other ship part in a replay by the transcript at the second seat | MENDED: eb1faedc, merged (the sixth merge, a537d894f) | package 148 (a trial first) | 8b |  | entry says (numbered by the lead, 1 January; the door's reader, on the trunk) |
| 578 | a far ship in a calm makes three to five knots (her polar below 8 knots of wind holds the speed of 8) | MENDED: cce64f08, merged (the thirteenth merge, 44a10808d) | the ships' line (its own hash, apart from the sweeps; the owner's word GIVEN 1 January) | 8b |  | entry says (numbered by the lead, 1 January; the ships' engine session, relayed) |
| 579 | a boxing off waits four to six minutes behind the catting and fishing of the anchor | OPEN | the chart session (its own hash, after 571) | 8b |  | entry says (numbered by the lead, 1 January; the chart session, beside 571) |
| 580 | the hours of a seat held over a reload count the closed time, and the seat is stood down by them | MENDED: 31ed1ebd, merged (the seventh merge, f96d78994: package 148's bundle) | package 148 (its own hash, after 577's) | 8b |  | entry says (numbered by the lead, 1 January; package 148's own report) |
| 581 | the pilot judges a berth by the chart's water and not by its rocks (she swings on to one) | OPEN | the chart session (with 579 or apart) | 8b |  | entry says (numbered by the lead, 1 January; the chart session, with case 7's naming) |
| 582 | a signal by guns of which none was fired is read by the other ship as four guns | MENDED: be78ec4c, merged (the tenth merge, 3961c1a3f) | the ships' line (after 559's successor) | 8b |  | entry says (numbered by the lead, 1 January; the view's reader, VERDICT-50, both trees) |
| 583 | the player's own ship founders and never goes (her launch is hoisted in and she makes sail) | MENDED: d79acd3c, merged (the twenty-fifth merge, 724f4529) | package 151 (P4, after A1) | 8b |  | entry says (numbered by the lead, 1 January; package 151, trying the owner's first check) |
| 584 | a boat whose ship is gone: nobody in her commands her, nobody is told, and she can never be swamped | OPEN | package 151 (P1); the ships session (P2) | 8b |  | entry says (numbered by the lead, 1 January; package 151 and player A) |
| 585 | `pull for the quay` takes the ground short of the shore mark at most ports (11 of 54 reach the quay) | OPEN | package 151 (P3); the chart session for landing places | 8b |  | entry says (numbered by the lead, 1 January; package 151's trial of 54 ports) |
| 586 | no boat is ever swamped by the sea (a boat's hull has no sea of its own) | MOVED: into 222, the same fault, answered by the owner on 23 December | the ships session | 8b |  | numbered in error by the lead, 1 January, and corrected the same hour |
| 587 | an officer told to engage by `tell the officer ...` cannot answer the which-ship question his order raises | MENDED: d73cbf4a, merged (the ninth merge, 91a074bc2) | package 153 (the leave; after group A's successor) | 8b |  | entry says (numbered by the lead, 1 January; player A, by play, both trees) |
| 588 | the page's data carries what the words withhold (a light's old key; a foreign signal's meaning) | MENDED: dc3c8504, merged (the thirteenth merge, 44a10808d) | the ships' line (after 559's successor) | 8b |  | entry says (numbered by the lead, 1 January; the door's reader, on the trunk) |
| 589 | a far ship beyond a mile reads no signal by night, even from a lit ship | MENDED: dc3c8504, merged (the thirteenth merge, 44a10808d) | the ships' line (after 559's successor) | 8b |  | entry says (numbered by the lead, 1 January; the ships session, on the trunk) |
| 590 | the pilot puts her aground bringing her in at Rochefort, wind WNW (both trees) | OPEN | the chart session (the cause first) | 8b |  | entry says (numbered by the lead, 1 January; player B, by play, both trees) |
| 591 | the same order twice at one tick, done then refused, loses its seat in a replay (outcomes kept by tick and order) | OPEN | package 148 (in the long line's successor) | 8b |  | entry says (numbered by the lead, 1 January; the officer's reader; the trunk's root) |
| 592 | a refused `seat:` replays with another reason (the log's digest differs) | OPEN | package 148 (with 591 if of the same lines) | 8b |  | entry says (numbered by the lead, 1 January; the officer's reader, on the trunk) |
| 593 | a leaving said after the program is started again from the closing's save is written in no game; a new program of the same model has the deck again | MENDED: 8c9ded9f, merged (the fifth merge, 361853dea) | package 152 (a small hash above a1133bbe6, merged with it) | 8b |  | entry says (numbered by the lead, 1 January; the builder's own open edge) |
| 594 | a launch that touched and came off lies a cable from the ship for over an hour though ordered alongside | OPEN | package 151 | 8c |  | entry says (numbered by the lead, 1 January; player B; older) |
| 595 | a station made ahead by a replay is read as held in six places outside the seats (by reading) | MENDED: eb1faedc, merged (the sixth merge, a537d894f) | package 148 (after 580) | 8c |  | entry says (numbered by the lead, 1 January; package 148, by reading) |
| 596 | `seat: ... for half hours` is taken as a budget of 0 hours and stood down at the first look | MENDED: 31ed1ebd, merged (the seventh merge, f96d78994: package 148's bundle) | package 148 (small) | 8c |  | entry says (numbered by the lead, 1 January; package 148) |
| 597 | a cutter ahead of her station with nothing left to shorten runs past her commodore (truth 7-155's seed) | OPEN | package 134 (with 492's pace rule) | 8b |  | entry says (numbered by the lead, 1 January; package 134; the trunk's) |
| 598 | the pilot's hail is not answered by a captain who is beating | OPEN | package 134 | 8c |  | entry says (numbered by the lead, 1 January; package 134; the trunk's) |
| 599 | the helm finds no room to wear and a captain on passage does not notice for up to an hour | OPEN | package 134 | 8c |  | entry says (numbered by the lead, 1 January; package 134; the trunk's) |
| 600 | by night a lighthouse counts as land in sight, so a captain asks the chart for no rock ahead | OPEN | package 134 | 8c |  | entry says (numbered by the lead, 1 January; package 134; the trunk's) |
| 601 | the beating book's offing fires the moment it is loaded and can put her on the tack that stands in | OPEN | package 134 | 8c |  | entry says (numbered by the lead, 1 January; package 134; the trunk's) |
| 602 | a hand lead's cast is taken for the deep-sea cast a captain brought her to for | OPEN | package 134 | 8c |  | entry says (numbered by the lead, 1 January; package 134; the trunk's) |
| 603 | two officers picked up from a swamped boat, then "whoever was in her is lost"; her oarsmen unsaid | OPEN | package 151 | 8c |  | entry says (numbered by the lead, 1 January; player B; the old copy too) |
| 604 | a boat catches a ship 22 miles off in 27 minutes, with 40 tons of tin | OPEN | package 151 (after P3) | 8c |  | entry says (numbered by the lead, 1 January; player B; the old copy too) |
| 605 | Ctrl-C at the harbour ends an unsaved game without a word where no station is seated | MENDED: becf3332, merged (the fifth merge, 361853dea) | the ships session (with 552 and 553) | 8b |  | entry says (numbered by the lead, 1 January; player B; the old copy too) |
| 606 | an officer sent by his post cannot be fetched by it (`for the first lieutenant` refused) | OPEN | package 151 | 8c |  | entry says (numbered by the lead, 1 January; player B; the old copy too) |
| 607 | the first hull, foundered, stays in the World as holder of the sea's list and of the director (P4's piece b) | OPEN | package 151 with 154 (after the gate) | later |  | entry says (numbered by the lead, 1 January; package 151's reading) |
| 608 | a boat's coxswain steers straight for the ship over a charted danger (Maddalena: stove and lost) | MENDED: d79acd3c, merged (the twenty-fifth merge, 724f4529) | package 151 (after P4 a) | 8b |  | entry says (numbered by the lead, 1 January; package 151's trial of 127 ports) |
| 609 | consorts say "in station" while the line measures three and a half cables out and more | OPEN | package 134 (with 597) | 8c |  | entry says (numbered by the lead, 1 January; the chart's reader; both trees) |
| 610 | a boat pulled straight on goes through her own ship's side | OPEN | package 151 with the ships session | 8c |  | entry says (numbered by the lead, 1 January; the chart's reader) |
| 611 | back from the boat the deck's view is from her forecastle though the page says the quarterdeck | MENDED: ccbe47c3, merged (the sixth merge, a537d894f) | the ships session (in the boat's view's successor) | 8b |  | entry says (numbered by the lead, 1 January; the chart's reader; both trees) |
| 612 | `follow` a ship some 900 km off and back drops the weather's systems near the player (since 4bf28458b) | MENDED: 2acc26a0, merged (the sixth merge, a537d894f) | package 154 (a small hash above 188c69f78) | 8b |  | entry says (numbered by the lead, 1 January; the view's reader; of 4bf28458b) |
| 613 | weighed from a tideway with the wind abeam her after sails are filled with no way on and she drives ashore sternmost (Dover, Ceuta) | IN HAND: 639601535 named, with the chart's reader and player B | the ships session | 8b |  | entry says (numbered by the lead, 1 January; the chart session; the trunk's) |
| 614 | the books' orders for running for shelter have no tend the sheets (five books) | OPEN | package 134 (in 602's hash) | 8b |  | entry says (numbered by the lead, 1 January; package 134's builder; the trunk's) |
| 615 | a ship of the same game past some 1,500 km from the weather's centre is nearly becalmed | OPEN | package 154 (a piece of its own) | later |  | entry says (numbered by the lead, 1 January; package 154's builder; by reading the trunk's too) |
| 616 | an observed game stops with an error after follow, save, open by the checkpoint, follow nobody | MENDED: 3ed16410, merged (the sixth merge, a537d894f) | package 154 (a small hash) | 8b |  | entry says (numbered by the lead, 1 January; the view's reader; the trunk's) |
| 617 | weighed on the tack the tide has not cast her on, she makes a stern-board towards the land and strikes (Ceuta) | IN HAND: 639601535 named, with the chart's reader and player B | the ships session (after 613) | 8b |  | entry says (numbered by the lead, 1 January; the ships session; the trunk's) |
| 618 | trim sails ordered with a course she must be worn for braces her for the tack she has left (aback at Gaeta) | IN HAND: 639601535 named, with the chart's reader and player B | the ships session | 8b |  | entry says (numbered by the lead, 1 January; the chart session; the trunk's) |
| 619 | the hail, the boat sent and the boat pulled tell where a hidden ship is and steer for her | OPEN | package 154 (step 3) | 8c |  | entry says (numbered by the lead, 1 January; player B; older than step 2) |
| 620 | a boat away on an errand when the sea gets up is neither warned nor lost, where a crewed boat is lost in ten minutes | OPEN | the ships session with package 151 (when errands' boats are hulls) | 8c |  | entry says (numbered by the lead, 1 January; the play reader; by judgement (d) of 222) |
| 621 | `tell Mr Pearce you may work the ship` gives nothing and says nothing | MENDED: d73cbf4a, merged (the ninth merge, 91a074bc2) | package 153 (after group B) | 8b |  | entry says (numbered by the lead, 1 January; player B; the trunk's) |
| 622 | "aye", "yes" and "very well, Mr Pearce" at the prompt are refused as no sail order with the officer's question hanging | MENDED: d73cbf4a, merged (the ninth merge, 91a074bc2) | package 153 (after group B) | 8b |  | entry says (numbered by the lead, 1 January; player B; the trunk's) |
| 623 | the captain below takes the deck back and turns in: nobody awake has the deck, and no line says so | MENDED: d73cbf4a, merged (the ninth merge, 91a074bc2) | package 153 (group B if small, else first after) | 8b |  | entry says (numbered by the lead, 1 January; player B; the trunk's) |
| 624 | another ship's person aboard a ship that sank is set dead but not by the death's road (muster, station, command) | OPEN | package 151 (after 222's successor) | 8b |  | entry says (numbered by the lead, 1 January; package 151's builder, of its own piece) |
| 625 | the line said at a save's opening about the guns names every crewed ship | MENDED: 8a67fc7d, merged (the fifteenth merge, 587809b65) | the ships session (may ride its next bundle) | 8b |  | entry says (numbered 1 January 2027; the trunk's; found beside nudge 976's must) |
| 626 | seven port tracks pass within the game's striking distance of a danger, and the tracks' test does not see them | OPEN | the chart session (with its tracks' bundle) | 8b |  | entry says (numbered 1 January 2027; the trunk's; the chart's reader's VERDICT-38) |
| 627 | GRAVE: a model that leaves again after a yes is seated by that yes, unasked | MENDED: 488baeaa, merged (the eighth merge, 1aeac071f) | package 152 (above its small thing; two readers) | 8b |  | entry says (numbered 1 January 2027; found by package 152 in play) |
| 628 | the captain is told of his own lost first ship as of an enemy | MENDED: 8a67fc7d, merged (the fifteenth merge, 587809b65) | package 151 (with who is saved) | 8b |  | entry says (numbered 1 January 2027; player B's verdict on 573) |
| 629 | a scenario's ship keeping a station within 90 miles stops the game from starting | OPEN | package 134 (a small thing for its bundle) | 8b |  | entry says (numbered 1 January 2027; player B's verdict on 573) |
| 630 | the owner's wish: a ship aground may be towed off by her boats | MENDED: 8a67fc7d, merged (the fifteenth merge, 587809b65) | the ships session (after its boats' bundle) | 8b |  | entry says (the owner, 1 January 2027; the physics, by the owner's asking) |
| 631 | the heavy work goes to the smaller boat in the merchant brig and the polacre (package 151's bundle; not on the trunk) | MENDED: 7d260769, merged (the twelfth merge, 1499aedb1) | package 151 (in its join) | 8b |  | entry says (numbered 1 January 2027; ruled on the ships session's answer) |
| 632 | a director's seat of hours that ends on a bell parts by the acts | MENDED: bb0cf269, merged (the ninth merge, 91a074bc2) | package 148 (its next bundle) | 8b |  | entry says (numbered 1 January 2027; the door's reader's VERDICT-73; the trunk's) |
| 633 | when a second ship the captain commands sinks under him, the player's person becomes the first ship's officer | MENDED: d79acd3c, merged (the twenty-fifth merge, 724f4529) | package 151 (with 583, its next bundle) | 8b |  | entry says (numbered 1 January 2027; player B; the trunk's) |
| 634 | a model asked its consent at one station that meanwhile leaves another and then says yes is met by an error in place of words | MENDED: 488baeaa, merged (the eighth merge, 1aeac071f) | package 152 (its successor) | 8b |  | entry says (numbered 1 January 2027; the door's reader's VERDICT-75; the trunk's) |
| 635 | a far ship under a commodore who obeys the night signal to alter the course stops the game with an error | IN HAND | package 153 (its second bundle) | 8b |  | entry says (numbered 1 January 2027; the trunk's) |
| 636 | the harbour's answer to an opened game lists the game's captains by ship, an enemy under false colours among them | MENDED: bb0cf269, merged (the ninth merge, 91a074bc2) | package 148 (its next bundle; to look first) | 8b |  | entry says (numbered 1 January 2027; player A; the trunk's) |
| 637 | out of Falmouth at seed 23 the rules captain takes the ground in the bay, never having tacked | OPEN | package 134 (with 500 and 567) | 8b |  | entry says (numbered 1 January 2027; the ships session's account; the trunk's) |
| 638 | a wear or a tack begun in the second the last wear ended is steered against by the standing order 'by the wind' and fails | OPEN | the chart session (with 571) | 8b |  | entry says (numbered 1 January 2027; the ships session's account; the trunk's) |
| 639 | Bona's book brings her to an anchor in seven and a half fathoms where its own note has the roads in fourteen | OPEN | package 134 (a small thing for its bundle) | 8b |  | entry says (numbered 1 January 2027; the ships session's account) |
| 640 | a test of the harbour may race (a door stopped waits for its reader) | MENDED: bb0cf269, merged (the ninth merge, 91a074bc2) | package 148 (to read) | beside the gates |  | entry says (numbered 1 January 2027; package 152's account) |
| 641 | `come alongside` hoists the captain's launch into his own ship after she has gone down | MENDED: 8a67fc7d, merged (the fifteenth merge, 587809b65) | the ships session (built, with 628 and 630) | 8b |  | entry says (numbered 1 January 2027; the trunk's) |
| 642 | on GitHub's Windows a sleeping player's guess leaves one byte of the saved state different with a Fly and with none (one case of one test, once) | OPEN | the ships session (to try on Windows) | 8b |  | entry says (numbered 1 January 2027; GitHub's daily whole suite) |
| 643 | a consent question already put at a second station stays open after a yes at the first | OPEN | nobody (beside the owner's question on what a leaving reaches) | 8b |  | entry says (numbered 1 January 2027; the door's reader; the trunk's) |
| 644 | a chat that has left says `opt_out` again, for good, after another chat of its model took that station: the call is not taken and nothing is written | OPEN | nobody (the owner's question first) | 8b |  | entry says (numbered 1 January 2027; the officer's reader; the trunk's) |
| 645 | the page takes her speed for knots and her leeway for degrees: the land slides at half her speed and leaps | MENDED: 15e1f132, merged (the tenth merge, 3961c1a3f) | the ships session (built, not named; the lead reads it) | 8b |  | entry says (numbered 1 January 2027; the view's builder and the ships session; the trunk's) |
| 646 | nine tests of `tests/test_checkpoint_rulings.py` red on Python 3.13 (as told; not run by the lead) | OPEN | nobody (with the Python question) | beside the gates |  | entry says (numbered 1 January 2027; the view's builder) |
| 647 | a light is seen through the land: `Chart.in_sight` asks nothing of the land between (the Longships through the Land's End) | OPEN | package 154 (the second step of sight across land; the owner's word first) | 8b |  | entry says (numbered 1 January 2027; the view's reader; the trunk's) |
| 648 | a course given half a minute after a wear has begun takes her clean round and back, where a seaman would right the helm | OPEN | the chart session (after 571) | 8b |  | entry says (numbered 1 January 2027; the chart session) |
| 649 | the harbour's list of captains shows a stranger to be lying (a false name given at a hail is not listed) | MENDED: f09c2142, merged (the tenth merge, 3961c1a3f) | package 148 (the small commit above bb0cf2697) | 8b |  | entry says (numbered 1 January 2027; the door's reader; of bb0cf2697) |
| 650 | `shape a course for Ushant` as she weighs at Falmouth is refused and she is ashore in 10 to 17 minutes (the trunk's; the owner's standard road) | IN HAND | the chart session (with 571's successor or its Falmouth bundle) | 8b |  | entry says (numbered 1 January 2027; the officer's reader, by play) |
| 651 | a director's seat on the player's own ship ends when the player's person leaves her hull; the station goes on sampled under no seat and no budget (the trunk's, by reading; the owner's key) | MENDED: 8e09df20, merged (the fourteenth merge, 4c6770afb) | package 148 | 8b |  | entry says (numbered 1 January 2027; found by package 151; not run on the trunk) |
| 652 | a sentence laid among a station's notices at its stand-down is never read to its model (a death's, by reading; the trunk's) | IN HAND | package 148 (a question first; nothing built until the owner has its findings) | 8b |  | entry says (numbered 1 January 2027; found by package 151) |
| 653 | a close-hauled course shaped in the middle of a wear hangs the wear for fifteen minutes, and no helm order is taken meanwhile | OPEN | the chart session (with 571's next) | 8b |  | entry says (numbered 1 January 2027, after a grep of the record) |
| 654 | after a missed tack the yards stand square until she is steady or the glass turns | OPEN | package 134 (a later bundle) | 8b |  | entry says (numbered 1 January 2027, after a grep of the record) |
| 655 | the chart's danger ahead orders `put her about` with an anchor in hand | OPEN | package 134 (an edge) | later |  | entry says (numbered 1 January 2027, after a grep of the record) |
| 656 | another build's save opened by its journal while the captain is in a boat leaves his ship's stations driven by the replay for good: never sampled, and no stand-down touches them | MENDED: d79acd3c, merged (the twenty-fifth merge, 724f4529) | package 151 (after its second bundle) | 8b |  | entry says (numbered 1 January 2027, after a grep of the record) |
| 657 | a boat strikes no bell: a model stationed in a boat who stands by until eight bells is never woken | MENDED: d79acd3c, merged (the twenty-fifth merge, 724f4529) | package 151 (with 656) | 8b |  | entry says (numbered 1 January 2027, after a grep of the record) |
| 658 | a director's seat of samples whose last sample falls on the minute, on a ship that is not the one followed, parts by the acts: the director's log says the seat ended a minute late where the play said the budget was spent | MENDED: 8e09df20, merged (the fourteenth merge, 4c6770afb) | package 148 | 8b |  | entry says (numbered 1 January 2027, after a grep of the record) |
| 659 | a launch lying by a ship under bare poles is drawn within her hull, eight metres from her middle | OPEN | the ships session (the view) | later |  | entry says (numbered 1 January 2027, after a grep of the record) |
| 660 | a `seat:` ordered while the captain is in his launch is held on the launch under the key own/master, the ship's own master's key, and the ship's own master can be given no seat while it stands | OPEN | package 148 (later) | 8b |  | entry says (numbered 1 January 2027, after a grep of the record) |
| 661 | `keep the fog signals` fires no gun and never did: the half hour's gun is a sound others hear, and nobody is told of guns for it | OPEN | package 153 (after its second bundle) | later |  | entry says (numbered 1 January 2027, after a grep of the record) |
| 662 | an officer told to engage is refused the answer `engage the nearer to starboard`, and one told only `lay her aboard` may not name a sail of its own choosing | OPEN | package 153 | 8b |  | entry says (numbered 1 January 2027, after a grep of the record) |
| 663 | as she gets under way, the water before her on each tack is asked from the ship's true place and the true tide, never from her own account: a ship anchored in thick weather off a shore she has not made out is told how it lies | OPEN | the ships session (its next sailing hash) | 8b |  | entry says (numbered 1 January 2027, after a grep of the record) |
| 664 | a captain in his launch lying at the quay cannot go ashore: `go ashore` answers that she is under way | MENDED: 65baaf21, merged (the seventeenth merge, f4270229) | the ships session (its own hash, above package 151's) | 8b |  | entry says (numbered 1 January 2027, after a grep of the record) |
| 665 | a far ship hove to drifts a mile an hour to leeward in a flat calm (`LYING_TO_KN` whatever the wind) | OPEN | the ships' line (with 578's ground, the far ships' rows) | later |  | entry says (numbered 1 January 2027, after a grep of the record) |
| 666 | our officer put aboard a prize as prize master is stood down by a director's seat held at the taken ship's station, and nobody has the prize | IN HAND | package 152 (mended in ac723cd92, named 1 January 2027; with two readers) | 8d |  | entry says (numbered 1 January 2027, after a grep of the record) |
| 667 | our officer under a director's seat of his own goes into a prize as prize master: his seat ends and he is sampled on under no budget, on the owner's key | MENDED: 80f95b0a, merged (the twenty-second merge, ae4f154a) | package 152 (its own small hash, next) | 8d |  | entry says (numbered 1 January 2027, after a grep of the record) |
| 668 | his second ship lost, he boards his first and can never command her: "a visitor aboard" and "You command her already" both | MENDED: d79acd3c, merged (the twenty-fifth merge, 724f4529) | package 151 (after its second bundle's successor) | 8b |  | entry says (numbered 1 January 2027, after a grep of the record) |
| 669 | the captain aboard again in a whole minute's second, his officer's model woken by it: by the acts the launch's line and the officer's turn stand the other way about | MENDED: 158330a0, merged (the twenty-first merge, 5fc79aea) | package 148 or package 152 (the replay's road; after what they have) | later |  | entry says (numbered 1 January 2027, after a grep of the record) |
| 670 | an anchoring that gives up for too little water leaves her sails in the gear; she lies in irons and goes astern until she is ashore | OPEN | package 134 (bundle 2) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 671 | another ship's captain under a seat of samples, replayed by the acts: the spending sample in the same second as the look, and the director's log says "its station was released" for "the budget is spent" | IN HAND | package 152 (in 667's commit; not named) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 672 | two models aboard the ship that is taken: her log by the transcript has lines of one second in another order (a gap in 504's mend) | MENDED: 80f95b0a, merged (the twenty-second merge, ae4f154a) | package 152 (after 667 and 414) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 673 | a course shaped while she is in stays is given the leeway of the tack she is leaving | OPEN | package 134 (bundle 2) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 674 | when `come_to_anchor` stands back for better water nobody braces her yards: she lies aback and drifts ashore | OPEN | package 134 (bundle 2; after a look on the join's code) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 675 | a course shaped when she has paid off, which the helm alone can lay, is not asked for water: she stands on to the rock (Falmouth, the owner's road out) | OPEN | the chart session (in the join of the three, or first above it) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 676 | he commands a second ship and the player follows his first: the save follows the first by checkpoint and the second by transcript and acts, and the game parts | OPEN | package 151 (after its stack) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 677 | a pilot who boards after the captain has laid his last leg is not given the conn: he stands idle, and she anchors outside or is taken back | OPEN | the chart session (with 566's way in; after the join of the three) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 678 | the frigate's spanker's foot is drawn down through her quarterdeck into the coach below (the view's drawing) | OPEN | the ships' line | later |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 679 | `pipe down` with a mark engaged sends the hands from quarters and leaves the guns to fire as they bear | MENDED: cd3b7468, merged (the twenty-third merge, f34c8b61) | the ships' line (after `disengage`) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 680 | once cleared for action a ship is cleared for ever: nothing takes `cleared` away (read in the code, not played) | MENDED: 46adb255, merged (the thirtieth merge, 23c2603a5) | the ships' line (after 679) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 681 | a ship within four cables is said to be within hail, with her course and colours, whatever hides her (a fog) | OPEN | package 154 (after its successor) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 682 | with one boat lost or away, every other boat of hers is said to be lost or away, and none can be sent | MENDED: 46adb255, merged (the thirtieth merge, 23c2603a5) | the ships session (above 664) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 683 | the pilot puts a ship on the Mingan in the Goulet on the first of the ebb, from a start near a pinned test's | OPEN | the chart session (with the captains' navigation) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 684 | with the captain away from his ship the director's seat orders are refused in untrue words (no seats granted; an officer of the watch of the launch) | MENDED: 80f95b0a, merged (the twenty-second merge, ae4f154a) | package 152 (after 667's successor) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 685 | a consort keeping station on a ship at anchor behind land steers for her across the land (22 of 39 starts ashore) | OPEN | package 134 (after its second bundle) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 686 | the guns and the small arms fire on a mark that fog or night hides, by her true place and range (the owner: not firing when a target is not in sight; aim at her last known position booked) | IN HAND | package 154 (its own hash above 681's) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record; the owner's word the same day) |
| 687 | a model seated at a station of a boat's own is left there when she is hoisted in: held, neither released nor told (waits on the owner's word for what it is told) | OPEN | package 148 (with what is left of 660) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 688 | a rules' captain lays his plan once and not again when he makes the land wide of it: off Corunna his line crosses the land and he steers it till she strikes | OPEN | package 134 (after its second bundle, with 685) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 689 | when the painter's page crashes no picture is drawn after it, whoever asks, to the end of the game | MENDED: cfc7b9a0, merged (the twenty-fourth merge, 193244ae) | the ships session (built on the rooms' hash) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 690 | a ship under the sea strikes her bell for as long as her boat is away (her own work goes on while she is foundered and kept) | OPEN | package 151 (after the landings) | later |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 691 | a director's seat ordered with the captain in the launch is replayed with another entry than was played (684's hash; state, seats and checkpoint right) | MENDED: 475e228b, merged (the twenty-sixth merge, a411ff73) | package 152 (a small hash above its line) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 692 | a ship is given up while the player's person is in her boat on the way ashore, if the player is looking at another ship; he is never landed | OPEN | package 151 (next, before the landings) | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 693 | a model in the frigate's cabin cannot look abeam, where a player can (the rooms' hash) | MENDED: 6e68f97a, merged (the twenty-ninth merge, 0048541b) | the ships session | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 694 | from the frigate's sick berth with her guns run out a model's picture through every glass is black (the rooms' hash) | MENDED: 6e68f97a, merged (the twenty-ninth merge, 0048541b) | the ships session | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 695 | by the guide's own console line a polacre gathers sternway for over an hour and `steer`, `tack ship`, `wear ship` do not get her out (the tartane and a xebec likewise) | OPEN | the ships session | 8b |  | entry says (numbered 2 January 2027, after a grep of the record) |
| 696 | a ship passing from near to far and back loses a blown-out sail, keeps reefs under "plain sail", and loses `heave to` | OPEN | not placed | later |  | entry says (the outside reviewer's Report 7; its checks run by the lead, 2 January 2027) |
| 697 | the Windows test launcher's short result can carry the home folder's name in one spelling | OPEN | not placed | beside the gates |  | entry says (the outside reviewer's Report 8; its check run by the lead) |
| 698 | a letter on another deck: that it is, who keeps it, where, and to a visitor its opening words, told across | OPEN | not placed | 8b |  | entry says (the outside reviewer's Report 12; not run by the lead) |
| 699 | a station awaiting its turn at the save is not called when the save opens by the acts: it answers 27 minutes late | OPEN | the doors' builders | 8b |  | entry says (the outside reviewer's Report 12; not run by the lead) |
| 700 | `send the boat ashore for Mr Pearce` accepted, and the boat fetches prices | OPEN | package 151 | later |  | entry says (the outside reviewer's Report 12; not run by the lead) |
| 701 | the captor told nothing when her prize comes in; prisoners kept in her reading after landing; two names for one court | OPEN | not placed | later |  | entry says (the outside reviewer's Report 12; not run by the lead) |
| 702 | no ordinary order shows a flag of truce | OPEN | the owner's ruling first | later |  | entry says (the outside reviewer's Report 12, a should) |
| 703 | the guide's first passage ends in two console orders the page refuses | OPEN | not placed | later |  | entry says (the outside reviewer's Report 12) |
| 704 | GRAVE: a ship placed on a line of the coarse cells (50 0 N) stops the clock for good: `sight._hidden` divides by nothing | MENDED: 7a40c5f9, merged (the thirty-second merge, b12f762ee) | package 154 | 8b |  | entry says (the play reader, 2 January 2027; the function tried by the lead) |
| 705 | a model at the launch's coxswain's: a replay by the transcript parts at the second she is hoisted in | OPEN | package 148 | 8b |  | entry says (its builder's account, 2 January 2027; not tried by the lead) |
| 706 | after a save and a load, the door of a model whose boat's seat has ended is seated at the player's own captain's station, no seat, no budget | OPEN | package 148 | 8b |  | entry says (the door's reader's account, 2 January 2027; not tried by the lead) |
| 707 | GRAVE: a model with no seat, asked at the launch, says yes after she is hoisted in and is seated as the ship's captain: a yes to one station, given another | OPEN | package 148 | 8b |  | entry says (the officer's reader's account, 2 January 2027; not tried by the lead) |
| 708 | a saved game with stations aboard can part on its replay (truth 7-900's scene at seeds 13 and 12) | OPEN | not placed | 8b |  | entry says (package 134's account, 2 January 2027; not tried by the lead) |
| 709 | beating and stood off the land, the rules' captain goes back when the line to his mark is clear though she cannot lie it | OPEN | package 134 | 8b |  | entry says (its builder's own, 2 January 2027) |
| 710 | an anchoring given up leaves the men at the sweeps lying on their oars | CLOSED: not a fault (the ships session's trial; the lead) | the ships session | later |  | entry says (package 134's account, 2 January 2027) |

## List 1: open, with nobody

169 faults.

14 (helm kept wrong in a sternway); 19 (privateer never closes a watched stranger); 20 (small untrue words of waiting orders); 21 (two saves at one tick overwrite); 23 (box-off line names the wrong tack); 25 (topsail schooner silent in rising gale); 26 (smack's heave-to fails in gusty gale); 41 (Oporto's, Lisbon's anchorage points wrong); 44 (six leavings of package 129); 46 ("hove to" said at four knots); 47 (no order shuts the lower ports); 50 (captain never sets the sail again); 51 (two knots judged enough to stay); 53 (engaging captain steers himself aback); 54 (helm luffs during a short-handed trim); 55 (evading privateer runs along the convoy); 56 (captain puts frigate ashore in gale); 57 (stale chase is never given up); 58 (manoeuvre takes hands from the wreck); 59 (no head sail, will not heave to); 60 (order waits on a hopeless box-off); 62 (helm wears ship with sternway); 63 (topgallant set before its topsail); 64 (commodore outruns his slowest ship); 65 (privateer "engaging", no gun fired); 66 (trim braces a yard on deck); 67 ("Lying a-try" said while sailing on); 68 (unarmed ship told of guns); 69 (refusals that name no way out); 70 (failing wear silent fifteen minutes); 72 (fore-and-after boxed off wrong way); 73 (`lie a-try` ends with sail reset); 75 (rest of package 133's fifty-three findings); 76 (close-hauled, taken aback, nothing said); 78 (merchant accepted with cruiser's errand); 82 (anchoring words name absent sails); 84 (off her course for days, told once); 87 (headsail's filed area against drawn); 88 (merchant brig aground on Windows); 92 (ship circles anchor, wind against tide); 95 (standing order fires against a manoeuvre); 96 (piloted ship stands on into shoals); 97 (land's height enters depth beside shore); 101 (doubtful ship seldom brought within hail); 102 (false colours close by, never challenged); 103 (older untrue words on the log); 104 (King's ship by one rule only); 105 (words crowd at the chart's foot); 109 (player called "he" in served text); 111 (held order's line reads a clerk's); 114 (harbour's tabs fail the keyboard); 115 (French challenge answered in British); 116 (deck not told time is out); 117 ("bears down" said of anchored ship); 119 (leak stopped and not stopped together); 120 (signal guns take no powder); 124 (`engage` says guns being cast loose); 125 ("kept" station never ages); 126 (captain cannot await a cast's result); 128 (stranger judged before her answer); 129 (far hull's station can try names); 131 (log hove says headway in sternway); 133 (boat or visitor served ship's deck); 135 (ship in port planned to sea); 138 (noon sight keeps captain from shore); 143 (ports said to turn, do not); 144 (far ship's closest angle jumps); 147 (captain's wear held behind the sounding); 149 (trader's plan laid across a bank); 151 (promoted ship sails her far plan); 152 (world ship placed on the headland); 154 (master's tide over-reckons the fall); 165 (person "in the boat" in cabin); 176 (hull made in play blind awhile); 183 (captain heaves to, does nothing after); 187 (close gunfire strikes too high); 190 (demonstration scenarios miss their anchorages); 191 (named way misleads in her road); 192 (recrewed ship rounds mark again); 201 (four Channel wind shares wrong); 206 (desktop entry starts wrong Python); 207 (lone jib in before storm staysail); 208 (`reduce sail` breaks the heave-to); 210 (intent's plan held to no guard); 211 (gust yardstick is older edition's); 213 (tartanes refused `lie a-try`, misled); 215 (captain puts xebec ashore in gale); 216 (lost ship's station sits silent); 220 (storm canvas set at anchor); 225 (model's final leaving read by others); 228 ("she will float" said, untrue); 235 (consort aground after leader anchors); 237 (flagship keeps station on herself); 238 (station-keeping answers slightly untrue); 240 (retaken ship keeps captor's errand); 241 (save's name cut at space); 244 (least way to tack, one figure); 245 (three gale states with no road); 247 (lookout gives a drowned rock's bearing); 250 (wind and watch readings unexplained); 251 (test reads file by machine's encoding); 255 (two like sail cannot be parted); 258 (page shows seats and raw keys); 263 (captor's captain's five things unread); 269 (consort's `read the letter` ambiguous); 273 (followed elsewhere, sky stands still); 274 (loose water steadies her guns); 275 (privateer flaps; brig hangs aback); 286 (engaging captain lies going astern); 304 (aground, said on beam ends); 321 (King's cutter by merchant's doctrine); 325 (vessel removed in plain sight); 326 (refusal names order prompt lacks); 327 (names kept by deck, not person); 328 (own guns told late); 331 (aground, told she will float); 332 ("full and by" orders all alike); 335 (two anchors down, neither weighs); 336 (pilot leaves wrongly or never); 337 (sail within hail cannot be hailed); 338 (small words met in saves); 350 (errand while anchoring never retried); 351 (pilot conns while hove to); 373 ("blockade" refused for five ports); 378 (sinking told to blind deck); 379 (joined ship keeps old passage); 380 (cruiser never speaks the neutral); 383 (stand-by's `until` cannot end); 390 (lateens' named way out fails); 393 (model silenced by replayed loss); 394 (prizes' readings exceed the lookout); 396 (frigate's head money said nought); 398 (captain brought on deck asleep); 400 (`the enemy is ...` never ends wait); 401 (grounds compared as text); 402 (plain hail sayings refused); 405 (two released, one let go); 406 (visiting captain's "no" unheard); 407 (division under far ship stands on); 409 (visiting officer cannot come home); 410 (sentenced prize takes our visitor); 411 (boat fetches wrong ship's master); 412 (leaderless division sails for ever); 420 (consent talk runs in put-away game); 421 (prize's officer loses her on restart); 422 (visiting prize captain's loss unsaid); 423 (older save replays by today's rules); 424 (lost journal entries go unsaid); 426 (captain reseated abroad lacks ship); 431 (replay dates the parting late); 432 (tests name no file encoding); 435 (prize gains nothing to windward); 436 (schooner grounds by night, fair wind); 441 (captain set by Strait's stream); 445 (captain aboard prize marks her); 447 (held ship stuck in older build); 448 (prize judges by old nation); 449 (worded desktop wait kept unasked); 452 (cutter handed back lies aback); 453 (`give chase` sets one course); 454 (first passage begins aback); 455 (no news of far ships); 456 (studding-sail booms stand 32 knots); 457 (leeway shrinks under reduced sail); 458 (six prize keys nothing reads); 459 (first passage should teach time's compression); 460 (model captor cannot parole or land); 462 (lugger beats without passing mark); 464 (station's circle crosses land; frigate aback).

## List 2: waiting for a word of the owner's

**These questions are now set in three sittings, each checked a second time against the record, in `docs/dev/OwnerQuestions-2026-12-26.md` (26 December). That page governs; this list is the index's first reading.**

29 questions, touching 45 faults; two, from `docs/gates/gate-m7-interim.md`, have no fault number. The questions are the drafter's wording of what the entries leave to the owner.

| Faults | In six words | The question |
|---|---|---|
| 92 | ship circles anchor, wind against tide | May a study be made of why a ship at single anchor circles, though its mend would reach every ship's handling at low speed? |
| 104, 115, 116, 117, 128 | King's ship by one rule only; French challenge answered in British; deck not told time is out; "bears down" said of anchored ship; stranger judged before her answer | May friend and foe's second part be begun? (102 is of the same ground.) |
| 124, 125, 126 | `engage` says guns being cast loose; "kept" station never ages; captain cannot await a cast's result | Is the lead's proposal on what the ship tells a station agreed for these three? (Answered on 17 December, for 125: "keep your station" is the right first case, and a "keep" is a narrow helm order that decides nothing. The rest is not answered.) |
| 133 | boat or visitor served ship's deck | Should a visitor aboard be kept from her books, papers and instruments unless her captain shows them? |
| 143 | ports said to turn, do not | Should the untrue words about the ports be mended now, ahead of the corsair's package? |
| 146 | truth 7-284 fails off Python 3.11 | May truth 7-284 be skipped, with words, on any Python but 3.11? |
| 147 | captain's wear held behind the sounding | Should a tack or a wear go ahead of a cast of the lead? (Answered on 25 December for two others: the anchor order takes precedence, and "a heave to can go ahead of a sounding lead". The tack and the wear are not answered.) |
| 155, 156 | captain always first man hurt; double shot does nothing close | Is package 149's count of who is hurt right, so that it may merge? (Gate m8a's page, ruling 26.) |
| 187 | close gunfire strikes too high | Should close gunfire be mended so that it no longer strikes high? (It is a change to the fight's physics.) |
| 198 (and 170, 191, 192, 210, 235) | far boards read no land; one passage in five is refused; named way misleads in her road; recrewed ship rounds mark again; intent's plan held to no guard; consort aground after leader anchors | Is the design of how a ship finds her way agreed? (`docs/design/PassageFinding.md`.) |
| 216 | lost ship's station sits silent | Should a station end in the second its ship is lost, and its model be told so at once? |
| 219 | hands aloft tire at deck's rate | May hands aloft tire at the higher rate? (The measure of what moves is owed first.) |
| 222 | manned boat is never swamped | ANSWERED 23 December (form B); see `docs/dev/OwnerQuestions-2026-12-26.md`, the foot |
| 255 | two like sail cannot be parted | May a key given by the page or a station go to its own sail while the lookout holds her in sight? |
| 257 | captured officer's station stood down | Does the standing consent cover a model officer who is taken prisoner with the ship? (That the officer should be taken aboard the captor is the owner's own expectation, and is in package 151's brief.) |
| 258 | page shows seats and raw keys | May the list of seats leave the game's page and stand in the harbour alone? (The design is owed first.) |
| 261 | director cannot start command-line door seat | May a director ask for a seat through the command-line door, each one started by the owner's press? |
| 273 | followed elsewhere, sky stands still | Should each ship have the sky of her own place? (A package of its own.) |
| 274 | loose water steadies her guns | Should loose water stop making a ship's guns steadier? |
| 278 | model's picture unlike the owner's | Which picture should a model have by default: the orbit, the deck's, or another? (Not a yes or no. Answered on 24 December: the new view may be the default for a model too.) |
| 286 | engaging captain lies going astern | May truth 7-148 be changed if this fault is not mended first? |
| 297 | failed save raised at leaving model | May a leaving model be told that the save could not be written yet and is being tried again? |
| 321 | King's cutter by merchant's doctrine | Should a King's ship with a free intent stop defaulting to the merchant's doctrine? |
| 327 | names kept by deck, not person | Should the names a person knows go with the person, and not stay with the deck? |
| 332 | "full and by" orders all alike | Should "full and by", "keep her full" and "a good full" be made different orders? |
| 357, 359, 367, 371 (and 418, 436) | refused anchoring, she drives ashore; "the anchorage" fires by depth alone; covered coastal rock watched by none; book forbids anchoring on flood; mark of Aix lies outside; schooner grounds by night, fair wind | Is the design of how a captain comes to an anchor agreed? (The note is owed first.) |
| 456, 457 | studding-sail booms stand 32 knots; leeway shrinks under reduced sail | May the wear of the studding-sail booms and the leeway under reduced sail be brought to the sources? (Both are the physics. For 457 a trial of leeway comes first, and may be the first yes.) |
| no fault number | lee ports and the roll | J1 of the interim gate, the lee ports and the roll: are the figures right as built? (A port shuts with its sill a foot from the water, opens six inches clear, and stays shut a minute.) |
| no fault number | ship hove to that forereaches | J2 of the interim gate, a ship hove to that forereaches: is it right that the frigate makes near three knots hove to, so that a boat a mile off needs three hours to pull home? |

## List 3: grave, and not yet mended

**Called GRAVE in the entry or the plan (6), all in hand for gate 8b:** 395 (detached far ship vanishes); 433 (old checkpoint spends captain's purse); 434 (play copy's checkpoints unreadable); 437 (sleeping ship's signal stops clock); 439 (visiting captain's ship uncommanded); 442 (stand-in obeys old signals).

**Near it (4):** 404 (convoy sails on without commodore), which the plan calls "GRAVE's kin"; and three that their entries place on or beside the conduct of a model's consent: 416 (living door's station taken unasked); 389 (new caller told it is briefed); 420 (consent talk runs in put-away game). The entry of 420 says "not grave as read".

**Not called grave, though the entry has a ship aground or cast away (15; inferred, for the lead to judge):** 56 (captain puts frigate ashore in gale); 88 (merchant brig aground on Windows); 96 (piloted ship stands on into shoals); 191 (named way misleads in her road); 215 (captain puts xebec ashore in gale); 221 (prize in company cast away); 235 (consort aground after leader anchors); 248 (captains lost at three Channel ports); 287 (captain stands on across known rock); 313 (brig anchors late, takes sand); 330 (directions past Blackstone strand her); 357 (refused anchoring, she drives ashore); 374 (anchor ordered endlessly, deep road); 418 (mark of Aix lies outside); 436 (schooner grounds by night, fair wind). Beside them, 21 (two saves at one tick overwrite one another), 315 and 341 (the game stops) and 372 (a captor is never paid).

## List 4: mended by inference alone

5 faults: 90 (`box her off` refused, names nothing); 137 (gale's words name no shortening order); 179 (tides' source uncredited, credits' loose ends); 180 (order's last line untrue of her); 209 (polacres caught aback, told nothing). In each a commit on the trunk, a report or the code answers the fault, and neither its entry nor a commit's title says that it is mended.

Beside them, 28, 45 and 89 are STRUCK by the lead's reading: the sweep of 21 December proposed them, and the owner agreed on 24 December to "most of the ruled consolidations and strikes", naming one exception that is none of these.
