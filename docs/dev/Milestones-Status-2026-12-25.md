# Where milestones 6, 7 and 8 stand (facts only)

Read at trunk f469bd7ba, 25 December 2026. Paths are under `/home/user/FreeSail/docs/`. Short names: **CF** = `dev/CarriedForward-M7.md`; **WP7** = `dev/M7-WorkPackages.md`; **WP6** = `dev/M6-WorkPackages.md`; **WP7b** = `dev/M7b-WorkPackages.md`; **DP** = `DesignProposal.md`; **Sweep** = `dev/BacklogSweep-2026-12-21.md`; **m8a** = `gates/gate-m8a.md`; **notes** = `playtests/2026-12-24-owner-gate-notes/README.md`.

**How it was read.** Whole: the gate pages of 6 to 8a, CF sections 1-3 and 5-9, DP's milestone sections and decision 79, the package tables, the owner's gate notes. CF section 4 (386 entries, some thousands of words on one line): each entry's head and tail, plus its sentences about merging or placing; not every word. WP7 (about 18,000 lines): table, headings and the last nudges read; the rest searched. The three technical specs: scope, gate, package and "not done" sections read; the rest searched. Nothing was run. **"(inf.)" marks an inference.**

## The short answers

| Question | What the documents say |
|---|---|
| Is M6 closed? | Yes, by the owner's word of 24 November, with M7 (`gates/gate-m6a.md:3`, `gates/gate-m6c.md:3`, DP:528, DP:1194, CF:715). M6's own spec and package file do not say so. No M6 close-out page. |
| Is M7 closed? | Yes, "closed, with a list", 24 November (`gates/gate-m7.md:3`, DP:530, CF:3). M7b closed with it, its gate never run (DP:529). No close-out page for either. |
| Is m8a passed? | Yes, "passed, with notes", 24 December (m8a:198-214); but the top of the page still says "Verdict: Pending." (m8a:3). |
| Does M8 have exit criteria? | A middle and an end gate named in one sentence (DP:539). No spec, checklist or package file. |

The gates' own rule: no milestone is finished until the owner has checked it live and said so (`gates/README.md:3`); a gate is run before a milestone is closed or the next begun (decision 78, DP:1159-1160).

## 1. Milestone 6

Defined at `TechnicalSpec-M6.md:3-21`; "Proves: parity; the game can be played by a model, at any station and on any ship" (:21). Gates 6a after package 40b, 6b after 42, 6c after 44 (:2245).

| Part | To deliver | Gate | Outcome |
|---|---|---|---|
| 6a | People and the captain's station | `gates/gate-m6a.md`, cut 10 October | One gate for 6a and 6b (decision 44, `gate-m6a.md:3`). Owner played 10-11 October (:180-192); findings became package 45. Checklist items 1-13 all unticked. "Open" until closed with M7 on 24 November by the owner. |
| 6b | The wardroom | None of its own | Folded into 6a's page. |
| 6a again | Re-try | `gates/gate-m6a-2.md:3` | "Not cut" (15 October); folded into 6c. |
| 6c | Other ships with captains; the regatta | `gates/gate-m6c.md`, cut 17 October | Run in part 17 October: items 1-3, 5, 8. The rest deferred to 7b's gate (decision 50), which was never run. Closed with M7. |
| Chart line | To Madeira | Within 6c | Item 7 (Funchal to Angra) not run. |

**Words of closing:** "Closing milestone 7 may also close the older gates." (the owner, 24 November; `gate-m6a.md:3`, `gate-m6c.md:3`, DP:1194-1196.)

**Packages** (WP6:16-32): 37p, 38, 39a-f, 40, 40b, 40c, 41, 42, 42a, 42b, 43, 43b, 44, 45, 45c. All merged 9-17 October. Package 38's cell still says only "launched" (WP6:18; merged, inf.).

**Never played at any M6 gate:** 6c items 4, 6, 7, 9-13: the pictures, the chart whole, Funchal to Angra, a model captain of another ship, the world's business, the lugger and smack, the regatta, the seat hook. The documents do not say whether later play covered them.

**Undone, deferred or handed on**

| Item | Where said | Where it went |
|---|---|---|
| Player at `--seat captain --ship`: saved game replays only the parent ship's stations | `TechnicalSpec-M6.md:1528` | No later placing found |
| Two "not built" notes in the text | `TechnicalSpec-M6.md:367`, `:395` | No later placing found |
| Cold review of the orders system | WP6:1722, :1822 (deferred by the owner, 16 October) | M7b §26; dropped from 7b's gate (WP7b:154-167); not in CF |
| Stream at the Goulet and in Torbay (43b) | `TechnicalSpec-M7b.md:2294-2315` | 7b's list. CF:266, :540 name the Goulet and CF:354 Torbay's form; no entry carries the original item (inf.) |
| Held tide gauges' blend | same | Done by packages 89 and 94 (inf.) |
| Rule for deep-sea tiles | same | Not in CF by that name |
| Course clear of the land | same | Package 61, now "the world that moves" (CF section 9, :729-738) |
| Cost of the test battery | same | Package 128 (inf.) |
| Chart's drawn coast at harbours | same | Faults 97, 99 and package 147's work (inf.) |
| Regatta with a director above it | WP7b:154-167 | Dropped from the gate; no later placing |
| Viewer layering; gybe; needs; local knowledge | WP6:1708-1731, :1962-1972 | M7 or M7b packages |
| Combat, hail, prizes; director; deck view, tutorial, Gironde and Tagus; warrant stations | `TechnicalSpec-M6.md:2248-2256` | Placed outside M6 from the start: M7, M7b, M8 |
| Taken in from M5: platform difference, datum offsets at three ports, GEBCO fill, pumps, roach of square sails | `TechnicalSpec-M6.md:2258-2267` | Platform difference is package 69 (CF section 9); datum offsets are kin of fault 41; the others not traced |

## 2. Milestone 7, and 7b

### 7b, the director

Ten parts, 7b-i to 7b-x (`TechnicalSpec-M7b.md:47-2044`); gate outline §23 (:2143). Decision 51 (23 October): "frozen open, not closed" (WP7b:188-192). Never run; closed with M7 (DP:529). No `gate-m7b.md`.

- Merged (WP7b:27-47): 50, 52, 53, 53b, 54, 56, 57, 58, 59, 62, 66, 67, 68.
- Into M7 and built: 60 (in part), 63, 65; the heart of 51 as package 82. 64 struck.
- **Four left** (CF section 9, :729-738; the lead's proposal, "the owner's to change; none is launched by it"): rest of 51 (director's chart, focus, logs by kind) and 61 (course clear of the land), both to "the world that moves"; 69 (Windows differences) to M8's structural work (the sweep since proposed striking 69 and 55, Sweep:17-28, agreed in the main); 55's revision done by 117, its solo director goes with the rest of 51. No later word from the owner on these placings was found.

### 7, powder

"Proves: combat is the same system" (`TechnicalSpec-M7.md:28`). Parts 7-i to 7-viii. Outline gate in four sub-gates 7a-7d: single-ship action; signals and convoy; regimes; six on six (:1366-1392). **None of the four has a page or a separate record.**

| Gate | State |
|---|---|
| `gates/gate-m7-interim.md:3` | A draft, "not a full gate"; closed with M7 |
| `gates/gate-m7.md:3` | "Closed, with a list", the owner, 24 November. Steps 1, 2, 3, 5 played on the build; 4 did not arise; 6-8 on a build of a few days before; 9 (a model commanding the other ship in a fight) not played on it (CF:24-28) |

**The list's state.** Not mended at the gate: ten points, CF:30-43. Owner's list: CF:13-22; items 2-4 mended by package 126, item 1 (the first passage teaches time's compression) open, placed with the first hours. Of the ten: the log read back and the captain's order given twice = package 122 (not begun); privateer's and merchantman's people = 124 (not begun); a raking fire is a later booking (132). `give chase` and leeway under reduced sail were still so at m8a (m8a:63-87). The cold was deferred (`TechnicalSpec-M7.md` §26; now DP:555).

### Packages: one line each (WP7:53-133)

| State | Packages (WP7 line) |
|---|---|
| Merged or closed before M7's close | 65:82, 70:53, 71:54, 72:55, 73:56, 74:57, 75:58, 76:59 (seven shelf questions stand), 79:64, 81:75, 82:66, 82b:80 (cell says launched), 83:67, 84:68, 85:69, 86:70, 88:72, 89:73, 93:78, 94:79, 95:81, 97:84, 98:85, 100:87, 101:89, 102:90, 104:92, 105:93, 106a/b:94, 109:98, 111:100, 114:102, 115:103 (part F to 117), 116:104, 117:105, 118:106, 119:107, 120:108, 121:109 |
| Merged in M8's time | 125:113, 126:114, 127:115, 129:117, 130:118, 133:121, 136:124, 144:128 (a real model's trial waits for the owner), 148:132 |
| Part merged | 60:88 (steps 1-2; 3-5 held), 90:74 (five ships in; the xebec's sweeps owed), 96:83 (deeper layer not built), 103:91 (103a in; 103b not begun), 112:101 (step 3 held for the owner), 128:116 (stage 2 after the gate), 134:122 (cable owed), 135:123 (through step 9), 138:126 (tip staged), 147:131 (heights, next regions) |
| In flight, unmerged | 139:127, 149:133 (built; the owner's count), 90's sweeps and hails |
| Approved or leave given, not launched | 77:60 (to M8's middle), 92:77 (study), 146:130 (queued), 150 and 151 (**no row**; see section 4) |
| Booked, not begun | 78a:61, 78b:62, 87:71, 91:76, 107:95, 108:97, 122:110, 123:111, 124:112, 131:119, 132:120, 145:129 |
| Held for the owner | 99:86, 110:99 (design note; its three building packages) |
| Dropped, dissolved, archived | 78 collision:63 (kept in the archive, m8a:202-214), 80:65 (with the boats), 137:125 |
| Unbooked ideas | the stranger's view:96 |
| **In no table** | 140, 141, 142, 143 (only CF:474-479), 150, 151 (briefs only) |

By number, packages of M7's own spec (`TechnicalSpec-M7.md:1402-1414`) not finished: **77** (damage control and evolutions), **78a and 78b**, **80**, rest of **60**.

## 3. Gate m8a

- **What it was.** The first gate of milestone 8, "not the close of a milestone" (m8a:7). Set by the owner 12 December (CF:679): the view at the pilot's standard; coast heights beyond Cartagena; package 90's xebec, polacre and tartane.
- **"Passed, with notes" (m8a:198, 24 December, about 20:35 UTC).** The forms offered were passed / passed, with a list / not yet (m8a:16). "With notes" is not defined on the page. The lead's reading is at m8a:216-227.
- **Verdict** (m8a:202-214): the new view may become the default for player and model, the old kept as a fallback; Bas and Aix keep their roads; item 4 accepted; sourced figures covered; backlog strikes agreed except ship collision; temperature added; stations choose their own actions where possible.
- **Condition added after** (notes, "The owner's word on the new view as the default"): the new viewer work is merged first, before the view becomes the default.
- **Known and not mended at the cut:** m8a:63-89.

**The twenty notes** (notes:24-65; where each goes: `TRIAGE.md:13-37`, same folder)

| # | Note | # | Note |
|---|---|---|---|
| 1 | Setting for most ships drawn | 11 | Trial of leeway and tideway against reality |
| 2 | Names of sails shift between ships (327) | 12 | View follows the boat's hull |
| 3 | Stations not stood down when captured (257) | 13 | Bailing without pumps |
| 4 | Seating a director by the assistant's own door (261) | 14 | Taken below for writing: out of step (314) |
| 5 | Moving hands, stores, items between ships | 15 | Smoothed motion |
| 6 | Officer refused own orders without the deck | 16 | Recoil and fire in step |
| 7 | People and stations in boats (the main one) | 17 | Waking when a gun fires |
| 8 | Sweeps expected of package 90 | 18 | Marks with windows and lights at night |
| 9 | Full and by, a good full: distinct (332) | 19 | No way out of Cartagena's inner harbour |
| 10 | Enemy's smoke moves with own roll | 20 | Stand-in land liked as solid |

The triage marks 2, 8, 9, 11 and 18 "for the owner" (`TRIAGE.md:18-34`).

## 4. Milestone 8 as planned

| Subject | What is written |
|---|---|
| Name | "The ship and her people" (decision 75), DP:537 |
| Middle gate | "The ship fights and is kept": the mending step; 77; 87; a privateer's and merchantman's own people (124); 122; the fight's known faults; package 90's ships (DP:539). DP's list adds 132 |
| End gate | "Her people and her handling": the crew made true; 78b; rest of 60; note on a ship made by a player; structural work (DP:539). DP's list adds 131 and the cold |
| Beside | The test suite; the simulation/driver boundary (DP:557) |
| After M8 | The world that moves and the career, then the player's first hours (DP:559-579). M7c is under the first (DP:562) yet has its own row, "Not begun" (DP:531) |
| Old M8 | "Obscure kit and polish", redistributed (DP:581-583). Unplaced remainder: rigs beyond package 90, disease, deck view, 2.5D aspects (DP:1205-1226, item 18) |

**Middle gate, item by item**

| Item | State |
|---|---|
| Mending step (125, 126, 127) | Merged 27-28 November |
| 77 | Approved, widened, not launched (WP7:60) |
| 87 | No brief; after 77 (WP7:71) |
| 124 | Booked (WP7:112) |
| 122 | Booked, low priority (WP7:110) |
| 132 | Booked (WP7:120) |
| The fight's known faults | No list by number found. Known so far: the ten of CF:30-43; package 149, in flight |
| Package 90's ships | Merged, but for the sweeps |

So of the middle gate's named packages, 77, 87, 122, 124 and 132 are not begun. No end-gate package is begun, except 60 (part) and 128.

**m8a is neither gate.** Its three subjects differ from DP:539's two gates; no document says whether it replaces, precedes or adds to them. The page says only "The first gate of milestone 8" (m8a:7). No "m8b" is named anywhere.

**Scope cards.** `dev/ScopeCards-AfterTheGate.md` ended 18 November (:3). It holds one card, package 90 (:7-28), and concerns M7's gate, not m8a. No scope card lists work after m8a.

**What is listed as work after m8a** (scattered): package 150 and the Strait's heights queued next (CF:9); no new packages till the verdict (CF:7), now given; the tests' list, in pieces (CF:542); order of the next heights (CF:519); package 151 (leave of 24 December; its brief waits for faults 303 and 318); sweeps (notes:95-104); booked and not launched, CF:459-544. The sweep's ten strikes (Sweep:17-28) and five folds (Sweep:30-38) were agreed "for most", ship collision excepted (m8a:202-214); the verdict names no other exception. The folds: words a player is told; a way round the land; friend and foe, second part; who an action is about; the game's own captains. **They are the nearest thing to a plan of packages after m8a, and are not matched to M8's two gates.** The strikes include packages 69, 55, 80 and, once the new view is in, 91.

## 5. Carried faults

386 entries, numbered 1-387; number 121 is absent. Each is a line of CF:53-456.

| State | Count |
|---|---|
| Merged or closed | 88 |
| Named or in flight | 70 |
| Placed, not begun | 170 |
| Unplaced | 31 |
| Waits for the owner | 26 |
| Not classified | 1 |
| **All** | **386** |

Open in all: 298, with the one not classified. The sweep of 21 December counted 175 faults, 127 live (Sweep:12).

**How sure.** One is not classified: **75**, a pointer to 53 lines in another report. Of the closed, 32 rest on the git history or gate record, since **the entry itself does not say so**: 28, 45, 89, 90, 94, 112, 122, 127, 130, 134, 137, 157, 160, 169, 180, 181, 185, 186, 188, 196, 197, 200, 202, 205, 209, 212, 214, 217, 227, 234, 262, 289. Of these, 28, 45 and 89 are closed only because the owner agreed on 24 December to "most of the ruled consolidations and strikes" (m8a:202-214), and the sweep had proposed them (Sweep:17-28). The state of 140, 141, 145, 159, 163 and 177 rests on the entry and the 21 December sweep; no merge was found for them. "In flight" was not checked branch by branch.

**GRAVE** (the word in the entry):

| Fault | Line | State |
|---|---|---|
| **281**, a model's final "no" forgotten | CF:347 | OPEN. Passed by its readers, staged with package 138, not merged. "Grave in kind, small in reach" |
| **381**, stand-in captain spends the purse | CF:447 | OPEN. Being built; the owner has ruled (25 December) |
| 262 | CF:328 | Merged 24 December by git (inf.); entry not updated |

Only these three use the word. Others lose a ship or a save without it: 330 (directions past the Blackstone), 162 (half-written save), 357 (drives ashore).

**Waiting for the owner**

| Fault (CF line) | Fault (CF line) |
|---|---|
| **92** (:161) frigate circles at her anchor | **255** (:321) two sails look alike |
| **124** (:191) guns said cast loose early | **257** (:323) officer's station into captivity |
| **125** (:192) 'kept' station says too little | **258** (:324) page names ship by key |
| **126** (:193) cannot await a lead's result | **261** (:327) seating director by assistant's door |
| **133** (:200) what a visitor may read | **273** (:339) unfollowed ships' sky stands still |
| **146** (:213) test skipped on newer Python | **274** (:340) loose water steadies the guns |
| **147** (:214) should wearing await leadsman's cast | **286** (:352) engaging captain goes astern |
| **155** (:222) quarterdeck's hurt by seniority (built) | **297** (:363) failed save told to model |
| **156** (:223) double shot does nothing (built) | **321** (:387) King's cutter, merchant's doctrine |
| **187** (:254) close gunfire strikes too high | **327** (:393) names known by deck, not person |
| **198** (:265) far ships' passage-finding, design note | **332** (:398) full-and-by orders all alike |
| **216** (:454) lost ship's station sits silent | **367** (:433) covered rock near the coast |
| **222** (:288) a boat is never swamped | **371** (:437) order for anchoring on flood |

Also part-waiting, counted elsewhere: 219 (its measure shown before merging), 281 (a note), 330, 357 and 359 (the design note on coming to an anchor).

**Unplaced** (by the entry's own text or a later line). The sweep's folds, agreed in the main on 24 December, would take some of these (words; the captains; friend and foe; Sweep:30-38), but the folds have no package numbers.

| Fault (CF line) | Fault (CF line) |
|---|---|
| **14** (:66) helm wrong in a sternway | **319** (:385) stand-down says may be retaken |
| **15** (:68) stove boat still sent ashore | **325** (:391) vessel vanishes in plain sight |
| **19** (:76) privateer never closes the stranger | **326** (:392) refusal names an unusable order |
| **20** (:78) small words of waiting orders | **328** (:394) own guns are told late |
| **21** (:82) two saves, one tick, overwrite | **331** (:397) aground, told she will float |
| **23** (:86) box-off names wrong tack | **335** (:401) two anchors down, weighing knotted |
| **58** (:127) manoeuvre takes hands from wreck | **336** (:402) pilot leaves at wrong time |
| **59** (:128) no headsail, won't heave to | **337** (:403) hail in fog is refused |
| **63** (:132) topgallant set before the topsail | **338** (:404) small words met in saves |
| **66** (:135) trims a yard on deck | **349** (:415) first sea mark is anchorage |
| **87** (:156) jib areas filed versus drawn | **350** (:416) errand while anchoring never retried |
| **102** (:171) false colours, close, never challenged | **351** (:417) pilot conns while hove to |
| **103** (:172) four older words in log | **373** (:439) blockade of five ports refused (builder unnamed) |
| **154** (:221) master's tide over-reckons | **378** (:444) sinking told to blind deck |
| **263** (:329) captor's captain says five things | **379** (:445) joined ship keeps old passage |
| **304** (:370) aground, said on beam ends |  |

**The numbers in each other state**

- **Merged or closed** (88): 1-9, 11-13, 16-18, 24, 27-39, 42, 43, 45, 52, 74, 77, 79-81, 85, 89, 90, 93, 94, 98, 112, 122, 123, 127, 130, 134-137, 139, 142, 157, 160, 161, 168, 169, 180, 181, 185, 186, 188, 189, 196, 197, 199, 200, 202, 205, 209, 212, 214, 217, 227, 234, 236, 254, 262, 268, 270, 289, 294, 300, 301, 311.
- **Named or in flight** (70): 40, 48, 140, 141, 145, 148, 159, 162, 166, 170, 172, 175, 184, 204, 221, 223, 231, 249, 252, 253, 256, 260, 264, 266, 267, 272, 278, 281, 282, 284, 287, 288, 290-293, 295, 296, 298, 299, 302, 303, 307, 312-315, 318, 320, 329, 330, 341-346, 348, 353, 355, 358, 362, 363, 365, 368, 369, 372, 374, 376, 381.
- **Placed, not begun** (170): 10, 22, 25, 26, 41, 44, 46, 47, 49-51, 53-57, 60-62, 64, 65, 67-73, 76, 78, 82-84, 86, 88, 91, 95-97, 99-101, 104-111, 113-120, 128, 129, 131, 132, 138, 143, 144, 149-153, 158, 163-165, 167, 171, 173, 174, 176-179, 182, 183, 190-195, 201, 203, 206-208, 210, 211, 213, 215, 218-220, 224-226, 228-230, 232, 233, 235, 237-248, 250, 251, 259, 265, 269, 271, 275-277, 279, 280, 283, 285, 305, 306, 308-310, 316, 317, 322-324, 333, 334, 339, 340, 347, 352, 354, 356, 357, 359-361, 364, 366, 370, 375, 377, 380, 382-387.

## 6. Faults that belong to milestone 6 or before

There is **no M6 carried-forward list**. The nearest are `TechnicalSpec-M7b.md` §26 (:2294-2315) and `TechnicalSpec-M7.md` §33 (:1434-1444). **They were not all taken into CF**: the orders review, the deep-sea tiles' rule, the regatta with a director and the replay limit at `TechnicalSpec-M6.md:1528` were not found there.

By their own text, these are older than M7 or name M6's work:

| Fault | Why | State |
|---|---|---|
| 41 | Datum and anchorage data | Placed (7c) |
| 45 (CF:111) | Yards' trim, package 37p | Closed as by design (inf.); the entry says "with the owner" |
| 93 (CF:162) | A leak package 37j missed | Closed |
| 130 (CF:197) | Patches of 35b and 39b | Closed (inf.) |
| 153 (CF:220) | Package 43b's evolution | Placed |
| 190 (CF:257) | A change of late October | Placed |
| 226 (CF:292) | Saves before 5c's end | Placed |
| 266 (CF:332) | Package 39a's grid, copied | In flight |
| 288 (CF:354) | Slack water in 43b's form | In flight, held |
| 312 (CF:378) | Package 45's rule on roads | In flight |

Many others say only "older" and give no milestone, so this list is a least count.

## 7. Promises to the owner still open

**Dated or explicit**

| Date | Promise or question | Line |
|---|---|---|
| 24 Nov | Placing of 7b's four leftovers, "the owner's to change" | CF:729-738 |
| 28 Nov | Package 130: sign the downloads? where a friend reports a fault; the pre-release; the Windows try | CF:719 |
| 27 Nov | Placing of the notes of that day | CF:717 |
| 10 Dec | Package 145, "to be put to the owner in a few lines" | WP7:129 |
| 10 Dec | Real model at package 144's trials | WP7:128 |
| 17 Dec | Seven questions of that day's notes | CF:494 |
| 12 Dec | Friend and foe, second part, after package 136 | Sweep:30-38, :49; WP7:124 |
| 18 Dec | What a visitor may read (fault 133) | CF:711 |
| 18 Dec | **Count of nightly failures the fast tier missed, owed about 1 January 2027**; the table shows no run for 20-21 December | CF:677; `dev/NightlyRuns.md` |
| 24 Dec | The sweeps (A7), "the next thing to be put to the owner after the gate", with two questions. No later answer found | notes:95-104; WP7:16752, :16758 |
| 25 Dec | A captain who left for good with no intent found: ruled in principle; the lead has asked the builder for a proposal | WP7, nudge 576 (:17912-17929) |

**Rulings asked on m8a's page, no answer found** (m8a:91-170). The "yours to overturn" items, 6-14, stand unless changed.

| Item | Subject | Line |
|---|---|---|
| 14(b) | The record of a consent, three points | m8a:112 |
| 17 | Pilot for stand-in marks and dangers | :117 |
| 20 | The director's own stand-bys | :120 |
| 21 | Things to buy; the land's shelter | :121 |
| 22 | Gold standard for a fleet action | :122 |
| 23 | Outside reviewer's changes 9, 10; quiet-watch words | :123 |
| 24 | Names the harbour shows | :124 |
| 25 | Colours by the hour | :125 |
| 26 | Package 149's count, and its (a)-(e) | :126-169 |
| 27 | Passage-finding design | :170 |

**Operations requests of 25 December** (`dev/OperationsRequests-2026-12-25.md:99-110`). Points 1 and 3 granted. No answer to: 2, a builder for the cable (the later word "you may start new sessions whenever needed", CF:535, may cover it; no document says so); 4, a larger machine; 5, old saves in the repository; 6, one file per fault.

**Older, no date of answer found:** package 76's seven shelf questions (WP7:59); 110's three building packages (WP7:99); the design conversation for 112 step 3 (WP7:101); 99 (WP7:86); 60 steps 3-5 (WP7:88); corsair questions (CF:490-491); Channel merchantmen (CF:493); the harness study and proposal (CF:498, :501); consent wording for the corsair and package 117's six findings (DP:1205-1226, items 8 and 9). Sweep:49 has the sweep's own list. Plus the 26 faults of section 5.

**Checked and since answered:** new sessions; push checks ("Whole run stands in"); the lookout's height (356); leaving for good (302); note 14; package 151's launch; harbour works; the desk door of 18 December (CF:712).

## 8. What the documents do not say

**Contradictions**
1. m8a:3 says "Pending"; m8a:198 says passed. The gates' form puts the verdict at the top (`gates/README.md:9-18`).
2. M8's middle gate (DP:539) and gate m8a have different contents, unreconciled.
3. M8's record is kept in files named M7 (CF:5; WP7:3), so "M7's list" now mixes what M7 owed with what M8 found. No line divides them.
4. `TheGameAsBuilt.md:30-32` lists as building ships that have since merged.
5. Stale cells: WP6:18 (38), WP7:74 (90), WP7:80 (82b), and others that say "launched" for merged work.
6. Entries of merged faults not marked so, a grave one (262) among them; 137 still says "Not mended until".
7. Entries 375, 380, 385 and 387 say "unplaced"; nudges 573-576 place them.

**Gaps**
1. No close-out page for M6, M7b, M7 or m8a. M4 and M5 have them (`dev/M4-CloseOut.md`, `dev/M5-CloseOut-5b.md`, `-5c.md`): what landed, the suite, the compliance review, the cut's findings, what was handed on.
2. M6 was closed by one sentence that names "the older gates"; unplayed items of 6a and 6c are not addressed by it or after it.
3. No page for 6b, 7b or sub-gates 7a-7d.
4. M7's list has no statement of when it counts as discharged.
5. M8 has no technical spec, no package file, no gate checklist, no dates, and no test for "the fight's known faults" done.
6. No document says which carried faults must be mended before which gate, except single entries.
7. No document says whether a gate's notes must be mended, and by when.
8. The world that moves, the career, the first hours and M7c have no exit criteria.
9. Packages 140-143, 150 and 151 are in no table.
10. No "as merged" section seen in WP7 for merges of 24-25 December (faults 189, 300, 301; package 148's; the chart's; 134's pages).
11. The strikes agreed on 24 December were not seen applied in the tables.
12. Fault 121 is missing without a word; 90 is a placeholder; 189 and 301 are one fault; 118 and 216 are out of order.
