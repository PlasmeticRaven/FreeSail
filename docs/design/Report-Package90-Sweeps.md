# Report: package 90, a ship's own sweeps (step A7)

Branch `claude/pkg-90-sweeps`, cut from the trunk at 81df5379 (its code is be0302cb0's). The card is nudge 888. The newest section is at the bottom.

## The card read: what today's code contradicts, and the order of work (2027-01-01, 02:49 UTC)

**Nothing stops the work. Two things want the lead's word, and I go on meanwhile.**

### What does not agree with the card

1. **A far ship in a calm makes 3 to 5 knots, not one.** Her polar is drawn for winds of 8, 15 and 25 knots, and under 8 it gives her the speed she has in 8 (`world/ships.py`, `_interp`). Tried in a game with no wind: a far brig bound somewhere ran 4.45 miles in an hour with the air on her beam and 2.28 with it aft, while the xebec herself lay at 0.09 knots. `VESSEL_MIN_SPEED_KN` is hardly ever what moves her.
   - **So taking the knot away alone changes nothing,** and a xebec at her sweeps, at two and a half knots, would be left behind by a becalmed prize.
   - **My pick:** the polar drawn at lighter winds too, by the same arithmetic and no new figure, falling to nothing in no wind; the floor goes with it. It slows every far ship in less than 8 knots of wind, so I expect many pinned days to move. It is a commit of its own, every move old beside new. **I build it so unless the lead says otherwise.**
2. **The owner has once said no for the *Prince de Neufchatel*.** D11 of `Decisions-ShipsRound2-2026-10.md` was settled as (a), "leave them out, and record the sweep ports in her notes", because rowing was not in the game and no account shows her sweeping. Point 6 reopens it. **I put her in the table and change nothing of hers till the lead says that the owner's word of 1 January covers her.**
3. **Her quarter bill has no post at the sweeps.** Her file says her soldiers are at the sweeps "by the bill", in a note; no such post is filed. Counted aboard her: 57 hands free in her watch, 106 with all hands, and 38 when her guns are manned, where the sixteen want 48. So at quarters she can man twelve of the sixteen from the hands that the guns leave, soldiers among them. That is the design's own rule (§6, "her hands"), and needs no change to the bill.
4. **X5 wants a brig at her own sweeps** to draw away from, and no brig carries any. The brig's plan has sweep ports (ZAZ4491, measured). She comes in the table.

### How I mean to build it

- **One law:** `physics/oars.py`'s `Oars` and `oar_thrust`, unchanged, a sweep being an oar with `men_each` men's pull and power. Kept in `ship.extra["sweeps"]`, added in the substep where the boat's is. Never `oars:`.
- **The men held as the pumps' are,** by the hands' own pool, so that sail work and the guns go short of them and say so; `out sweeps` an evolution that takes time and calls all hands where the watch is too few.
- **The words:** `out sweeps`, `in sweeps`, `give way`, `easy all`, `lie on your sweeps`; and `ship the sweeps`, which a player would say and the game does not know.
- **Served in the boats' shape** (number, out, manned, stroke, hours), under a name of its own, for the ships session to draw.

### Order of work

1. The table of ships with a source for each, before any file is changed.
2. The engine, and X5 on the xebec.
3. Played as a player would: a calm, an enemy in it, sweeps out, guns wanted.
4. The far ships in a calm, apart.
5. The ships of the table, once passed; the primer; the known truths whole; the name.

Then A8, a hash of its own.

## The table of the ships, and the engine built and played (2027-01-01, 03:24 UTC)

**The engine is built and played on the xebec. No ship's file is changed.** The lead's ruling of nudge 895 is taken in: the far ships' light airs are out of this branch (a revert, `534245ab`) and go in a hash of their own, carried fault 578. Nothing is named yet.

### The table: who carries sweeps, and by what source

**Complete since 03:36 UTC**; the first draft of 03:24 had five rows open, and the later sources changed the picks for the lugger, the *Diana*, the topsail schooner and the men to a sweep. Counts are both sides together.

*Read*: read at its own line for this table. *Measured*: a page of `docs/design/ships-design`. NC is the *Naval Chronicle*; the books that are not in `docs/references` were read in the Internet Archive's texts, and nothing of them is copied here but the words quoted.

| Ship | What the sources say | My pick |
|---|---|---|
| **xebec** | Willaumez: a sweep port between each pair of guns. James III p. 149 (read): a Spanish xebec "having more sweeps and more men out-pulled the British brig" | **16 of 3, as she has** |
| **brig** | Her own sheet: eight sweep ports a side (ZAZ4491, measured). James (read): the brigs *Speedy*, *Seagull*, *Wizard*, *Scorpion*, *Rambler*. Smyth, SWEEPS (read): "Brigs of 386 tons have been swept at 3 knots or more" | **16 of 3** |
| **cutter** | Her own sheet: four sweep ports a side (ZAZ6381, measured). James V (read): the *Entreprenante* "manned her starboard sweeps" | **8 of 2**, both fits |
| **lugger** | NC XV, 1806 (read): the French lugger privateer *Princesse Caroline*, "six brass four-pounder guns ... rowing eighteen oars ... thirty-eight men". NC XVI, 1806 (read): one of 26 men "capable of rowing twenty sweeps". James III (read): a chasse-marée, a coaster, "by the aid of her sweeps, nearing the shore very fast" | **18 of 1**, armed and unarmed |
| **privateer schooner** | Chapelle p. 13 (read): sweeps in the Baltimore clippers "very common", and "popular with American privateersmen"; the *Grecian* twelve. Her own draught, the *Lynx*'s, shows none | **12 of 2**, both fits |
| **topsail schooner** | The same hull as a trader. Chapelle, the same page: "only be used in small vessels with large crews" | **none**; the privateer's file is the one that has them |
| **hermaphrodite brig** (*Prince de Neufchatel*) | Eleven small ports a side (ZAZ6177, measured). Chapelle (read): the *Pictou*, 22 sweeps, 11 oar-ports a side. Against: she lay becalmed on 10 October 1814 and no account has her sweep | **22 of 3, if the owner's word covers her** (D11(a) says none) |
| **corvette** (the *Diana*) | A small square opening between each pair of ports on her own plan, seven or eight a side, read as sweep ports by judgement. Hutchinson 1777 (read), of a 22-gun privateer ship: "we rowed with eleven oars on each side". NC XII, 1804 (read): the ship-sloop *Bittern*, "at the sweeps ... for thirty-six hours ... swept the Ship 60 miles without an air of wind". James (read): the *Renard*, the *Cyane*. Against: no source says that the *Diana* rowed, and her design files none for that | **14 of 3** |
| **polacre of war** | James IV p. 185 (read): in a calm the brig and the xebec "assisted by their sweeps and boats, hauled off", and the third, a Spanish polacre privateer of 14 guns and 72 men, "endeavoured to do the same". That is almost our file's force. No count | **12 of 3**, one between each pair of her seven ports a side |
| **guarda-costa tartane** | NC XVII, 1804 (read): a tartan privateer, "4 long guns, having about 74 men, rowing 24 oars". Marshall (read): the guarda-costa *La Vigilante*, one gun, "rowing 30 oars", her rig not said | **24 of 1** |
| **frigate** | Divided. For: Steel names frigates with row ports; Röding 1794 (read) has "on frigates, privateers and others fitted for war" oars of 30 to 45 feet, to turn her and to chase or escape in a calm; Captain Tremlett, 1813 (NC XXIX, read), says frigates are furnished with sweeps, too short. Against: Willaumez, AVIRON (read), gives a great frigate two very long ones to turn her with, "very rarely used", and lets only small frigates and below row; the *Galatea*, her very class of ship, got hers "out of the head" to turn. None is noted on her own class's sheets | **none to row with.** I am least sure of this one |
| **razee, 64, 74, three-decker** | Willaumez, the same: a ship of the line has the two to turn her, forty feet long in a 74 | **none to row with** |
| **merchant xebec** | 18 people. Röding, PINKE (read): the trading pink, rigged as a xebec, being "only for trade ... carries no oars". The *Diccionario marítimo* of 1831 (read) contradicts it: the *pingue* "usa de vela y remo" | **none** |
| **merchant brig** | 16 people. Some merchant ships had them (NC XII, 1804, read: an American's crew "at the sweeps"); no brig and no count found. She is drawn on a sloop of war's hull, and the ports on that sheet are the sloop's | **none** |
| **smack, bilander, trading tartane, trading polacre** | **No source found either way**, in James, the *Naval Chronicle*, Falconer, Steel, Röding, Smyth and Holdsworth | **none filed, and said as not known** |

**The men to a sweep** run from one to five in the sources: one in the luggers and the tartan by their own companies; five in the schooner *Governor Tompkins*, "ten sweeps on each side, and five men to each sweep", with 115 men (Devoe 1862, read); five, or a relief with them, in the gun-brig *Brevdrageren* (James V). I keep the xebec's three for a man-of-war, two where the company is thirty or forty, one where the source gives one.

**The law agrees with the two period speeds found, and nothing was tuned to them.** Our brig with five men to each of her sixteen sweeps makes 2.99 knots fresh, beside Smyth's "3 knots or more". The *Bittern*'s 60 miles in 36 hours is 1.7 knots; the *Diana* as picked makes 2.1 fresh and 1.5 at three hours.

**What the picks make in a calm,** men fresh and after three hours: brig 2.5 and 1.9 knots; cutter 2.4 and 1.7; lugger 2.4 and 1.8; privateer schooner 2.0 and 1.4; *Prince de Neufchatel* 2.7 and 2.1; *Diana* 2.1 and 1.5; polacre of war 2.5 and 1.8; guarda-costa 2.5 and 1.9; xebec 2.4 and 1.7.

**Four things want the owner's word:**

1. **The *Prince de Neufchatel*:** sweeps, against D11(a)?
2. **The *Diana*:** sweeps on the openings of her own plan and the practice of ships like her, though no account has her rowing?
3. **The frigate:** none to row with, the sources being divided?
4. **The four with no source:** none, and her file saying that it is not known?

**X5's second half is not true of our own brig, and the lead should know it.** It asks that a xebec at her sweeps draws away from a brig at hers. With sixteen sweeps of three men on both, our brig makes 2.39 knots to the xebec's 2.25 after half an hour. Giving her only the *Pasley*'s 54 people does not change it: 42 of them man fourteen sweeps, and she keeps level. James's reason is "more sweeps and more men", so truth 7-1191 holds the two ships on that: a brig of twelve sweeps and 54 people is left behind, and our own is not. I take no sweep and no man from our brig to make the sentence true of her.

### What was built

- **One law.** A sweep is an oar of the boats' `Oars` with its men's pull and power, added in the same place of the substep. No equation is changed and no figure of the xebec's file.
- **The orders:** `out sweeps`, `in sweeps`, `sweep her`, `give way`, `easy all`, `lie on your sweeps`, `belay the sweeps`, and `ship the sweeps`, which was no order.
- **The men** are told off as the pumps' are, and everything else goes short of them. All hands are called where the watch is too few. At eight bells the watch coming on deck relieves them.
- **At quarters** every man of a gun goes to his gun, and the sweeps keep what the guns can spare.
- **Her captain, by the rules,** gets them out when he is becalmed and bound somewhere, chasing or chased, and lays them in when a breeze comes.
- **A far ship that carries them** goes straight for her mark in a light air at no less than the pace they give (1.9 knots for the xebec, two hours into a watch).

### Played

**The xebec becalmed, an enemy brig in sight.** `out sweeps` takes two minutes. `give way`, and she makes 2.26 knots in ten minutes and turns to any course. `beat to quarters`: *Thirty-four hands go from the sweeps to their guns, and fourteen the guns can spare take their place: eight of her sixteen sweeps manned.* She goes on at 1.6 knots with every gun manned. The guns secured, `man the sweeps` fills them, and she picks up to 2.

**The other way about.** My own brig becalmed off the Lizard, a Spanish privateer xebec two miles and a half off under her captain's own rules. She gets her sweeps out, pulls down at 2.3 knots under British colours, shifts to Spanish at a mile and a half, runs out her guns, judges the brig too strong, and pulls away again. It is the *Pasley*'s calm without a line written for it.

**What play showed and is mended:** she was said to have "lost what way she had", her sails aback, while she made two knots; a course was warned to lay her aback in no wind; and the men's relief was said before the bells that call it.

### What a ship at her sweeps does beside a far ship in the same calm

**In an hour of no wind at all the xebec at her sweeps ran 2.08 miles, and a far brig, with no sweeps and nothing to sail by, ran 2.98.** So today a player who sweeps after a far sail in a calm does not come up with her. Nothing in the sweeps causes it, and carried fault 578 mends it. It is not only the ships far off. A ship is sailed whole, and lies still as she should, when she has a captain's intent, is within four miles, and is one of the three nearest; a brig that had only a place to go ran on at 2.98 knots at a mile and a quarter from me.

### What a station is told that it was not

`the sweeps` is a reading: laid in, or how many are out and manned, the stroke, and the hours the men have been at them. The lookout says of another ship that she is *pulled by her sweeps*. The snapshot has a `sweeps` block in the shape of a boat's oars (number, out, manned, stroke, hours) with `men_each`, for her own ship; and for one in sight, near or far, the first four. The primer's chapter 26 says how they are worked.

### Not built, and said

Pulling one side alone, to turn her where she lies. The *Entreprenante* and the *Vincejo* did it, and it is how a becalmed ship brought her guns to bear. It wants a turning moment that the boats' law does not have, so it is new physics, and the card shuts that.

### What ran

The counts are in the last section, "Named".

## The owner's answer, and the ships' files (2027-01-01, 03:49 UTC)

**Ten ships' files list their sweeps, and every fit of theirs may be had with them or without.** The owner's V-g72: "if we can reasonably show a ship could use sweeps, then it should at least be optional to have them". Nothing of the later thought, sweeps and boats as things acquired, is built.

### What a player does to have them, or to be without

**It is said where the fit is said,** in a scenario's `fit:` and another ship's, and on the harbour's own list, which offers each fit of these ships the other way too:

- `fit: amazon class 1795, with sweeps`: the frigate with her twenty.
- `fit: carronades, without sweeps`: the cutter with hers left ashore.
- `fit: with sweeps`: her usual fit, with them.

| | Sweeps | As she usually comes |
|---|---|---|
| xebec, brig | 16 of 3 | with them |
| cutter | 8 of 2 | with them |
| privateer schooner | 12 of 2 | with them |
| *Prince de Neufchatel* | 22 of 3 | with them |
| *Diana* | 14 of 3 | with them |
| polacre of war | 12 of 3 | with them |
| guarda-costa tartane | 24 of 1 | with them |
| lugger | 18 of 1 | with them as a privateer; by choice as a coaster |
| topsail schooner | 12 of 2 | by choice |
| frigate | 20 of 4 | by choice |
| the rest | none | |

**Two things differ from the table above, both by the owner's "optional".** The coasting lugger has hers by choice, because a ship that sails unarmed has no fit to list them; one rule for her and the topsail schooner. The frigate's figures are new: Steel puts a row port "between each port in midships", which I read as ten of the twelve spaces between her thirteen ports, and four men for a longer sweep from a higher side. Both are judgements.

**The files are the tool's.** One table in `tools/gen_ships.py`, read by file name as the lookouts' is, and the xebec's own copy of the note-writer taken out for it. The ten files gain their sweeps' lines and nothing else of theirs moves; the *Diana*'s note, which said none were filed, and the xebec's, which said nothing read hers, are put right. `claude/ships-boat-files` at `58a1918d0` was merged in first, as asked, so **this hash stands on the boats' files too.**

### Played

Each in a flat calm, `sweep her`, twenty minutes, then `beat to quarters`:

| | Knots | Sweeps still manned at quarters |
|---|---|---|
| brig | 2.4 | 14 of 16 |
| cutter | 2.0 | 4 of 8 |
| lugger, privateer | 2.1 | 6 of 18 |
| privateer schooner | 1.7 | 6 of 12 |
| topsail schooner, by choice | 1.7 | 10 of 12 |
| *Prince de Neufchatel* | 2.5 | 22 of 22 |
| *Diana* | 2.0 | 14 of 14 |
| polacre of war | 2.4 | 4 of 12 |
| guarda-costa tartane | 2.0 | 10 of 24 |
| frigate, by choice | 2.2 | 10 of 20 |

**A wall did its work.** The page was first served a far ship's sweeps whether they were out or not, and that would have told a brig of war from a merchant brig at three miles. They are served now only while they are out.

### Fault 578

The owner's go is read (nudge 904). It is built on a branch of its own, `claude/pkg-90-light-airs`, **beside A7 and not after it**, since its measuring runs while A7's tests do. Two things are known already. No ship's file holds a polar row and `gen_ships.py` writes none: the game works each out from the file's hull and sails when it loads her, so the rows for the light airs are drawn there, by the same physics, and no ship's file changes. And a brig in four knots of wind on the beam makes 2.16 knots sailed near, 2.26 by the new rows, and 4.47 as the game has her today.

## The tables that list every ship (2027-01-01, 05:23 UTC)

The boats' branch is merged at `9c68a67f`, and the trunk at `546292bd`. My first wide run was on `dee801e9`, before those merges. I interrupted it 45% through: 5,807 tests had passed and 18 had failed. A run cut short is no pass, and it is not counted.

**Mine, mended at `3a67e924`, old beside new.** Each is a table, and no rule is loosened.

| Test | Old | New |
|---|---|---|
| `test_hull_brig`, the brig against git | no sweeps | 16, and 16 on her fit |
| `test_hull_cutter` against git | no sweeps | 8, and 8 on both armed fits |
| `test_hull_frigate` against git | no sweeps | 20 listed, none on her fit |
| `test_bill_marines_and_flag`, the fits that ship sweeps | the xebec's five | eight more files |
| `test_diana`, every evolution against her watches | 116, of which 88 numbered | 118, of which 90 numbered |
| `test_hands`, evolutions that want no hands of the bill | three | and `in_sweeps` |
| `test_hands`, all hands called until manned | the boat's | and `out_sweeps` |
| `test_hands`, work that wants more than the schooner's watch | two | and `out_sweeps` |
| `test_settee`, work that calls all hands for a short watch | ten | and `out_sweeps` |

**The boats' files', left to the ship session.** Besides `test_yard_level`, `test_profile` and `test_schooner_mast`, two more fail for the same cause and were not in the list sent to me:

- `test_anchor_words.py::test_a_lateen_hull_is_one_by_her_rig_on_every_committed_file`: 48 files where it holds 26.
- `test_hull_brig.py::test_no_figure_the_physics_or_the_gunnery_reads_moved[data/ships/merchant-brig.yaml]`: her long-boat's new `file` key.

## Named (2027-01-01, 11:15 UTC)

**`d2733a6c5484c4dca057f9be72621f22418b9292`** on `claude/pkg-90-sweeps`, for two readers. The commits above it touch this report only.

### What it is

A ship whose file lists sweeps can get them out and be pulled by her own men.

- **The law is the boats',** unchanged: a sweep is an oar with its men's pull and power, and the men tire by the same rule.
- **The men come from her own watch.** The sails and the guns go short of them and say so. All hands are called where the watch is too few.
- **Eleven ships carry sweeps by their sources,** the xebec and ten more. Each fit of theirs can be had with them or without.
- **A captain of the game's uses them** to pull down on a ship becalmed, or away from one.
- **A game saved before is given them** when it is opened, by her file and her fit, and is told so in one line.
- **Nothing is drawn.** The figures are served for the client: number, out, manned, stroke and hours for her own ship; the first four for another ship, and only while her sweeps are out.

### What GitHub found first

The check of `617a80b77f8077606a1f2fea798d7bbc5e8d6e0a`, the hash I meant to name, was red in two shards of three. Three tests failed, and all three were mine. I had run the files I changed and those nearest, and not these.

| Test | What was wanting | Mended |
|---|---|---|
| `test_extra_stores.py::test_every_store_into_an_extra_is_in_the_register` | the store of a ship's sweeps had no row, and no world of the checkpoints' census played it | a row, and a world: the xebec pulled ten minutes in a calm, saved, read back and sailed on |
| `test_catalogue.py::test_the_catalogue_reaches_forty_and_every_file_loads` | `in_sweeps.yaml` had no crew line | `hands: 0`, as the reply to the private signal has |
| `test_polacre.py::test_every_evolutions_want_against_her_watches_is_listed` | it counted 116 works | 118: the trader short for 29 of them where it was 28, the polacre of war for one where it was none |

### What ran

| Tests | On | Result |
|---|---|---|
| GitHub's fast tests, whole, on Linux | the named hash | green in three shards of three: 15,346 passed, 1 failed as expected, 366 skipped; and the speed test run alone passed |
| The sweeps' tests, with slow, and the new census world | `7790f1232` | 100 passed |
| The mended files, the trunk's new stage's tests, the boats' and ships' files, `test_orders` and `test_in_world`, fast | `7790f1232` | 1,508 passed |
| 34 files changed or nearest, with slow | `ed3ce1e96` | 3,931 passed, 1 failed as expected |
| The old saves' three files, with slow | `ff8361f7c` | 45 passed |
| The known truths whole, with slow | `3a67e924` | 917 passed, 8 failed as expected, 4 failed |
| The 34 truths nearest the sweeps, boats and lookouts | `ed3ce1e96` | 34 passed |
| Lint and format | the named hash | clean |

- **`7790f1232` is the named hash's code.** The one commit between them brought in two of the trunk's notes.
- **The skipped** are the client's tests that want a browser, which GitHub's machines there have not, and eight that compare a hull with an old commit their short clone does not hold.
- **The four that failed are speed tests** wanting 500 ticks a second. Run alone they fail here on the trunk as well: 417 to 457 ticks a second on the trunk, 433 to 471 with the sweeps. So it is this machine, and the sweeps cost no speed that can be measured.

### What did not run

- **The known truths whole on the named hash.** They ran on `3a67e924`. After that came the sweeps given to old saves, the three mends above and two merges of the trunk.
- **The slow tests of files I did not change,** past the nearest.
- **The whole suite.** That is the stage's run.
- **The named hash joined with the trunk as it now stands.** While the check ran the trunk took its stage 15. The two join without a conflict (tried at `c0c4922e8`), and lint and format are clean on the join. I did not merge it in, for that would be a new hash and a new check. On the join these passed, 2,268 and none failed, with 155 slow ones left out: the sweeps', the register of stores', the catalogue's, the polacre's, `test_orders`, `test_in_world`, and the thirteen test files that stage 15 added or changed.

### Truth numbers

7-1188 to 7-1191 are used here. 7-1192 and 7-1193 are on `claude/pkg-90-light-airs` (fault 578). 7-1194 to 7-1199 are kept for A8.

### For the readers

- **The judgements** are in the tuning notes, "Package 90, step A7": the wind and the way at which sweeps are refused, the times to get them out and in, and the men to a sweep in each of the ten ships.
- **Not built:** pulling one side alone to turn her. It wants new physics.
- **A far ship still sails in a flat calm** on this hash, and outruns a ship at her sweeps. Fault 578 mends that, in a hash of its own.

## The successor, named: the readers' four musts (2027-01-01, 15:57 UTC)

**`84c51b0cc50abc0d9c1ba4d9a4530968387cd846`** on `claude/pkg-90-sweeps`, in the place of `d2733a6c5484c4dca057f9be72621f22418b9292`, for the play reader and the chart's reader on the delta. It has the trunk's stage 17 in it. The commits above it touch this report only.

### The four, and what a player has now

1. **An old save opened names your own ship and no other.** "... the Harpy has hers now ('out sweeps')." Nothing is said where she gained none. Every ship near is given hers all the same. The ship is found by `_players_ship`, the boats' line's own helper.
2. **A course given with `sweep her`, or standing before it, is hers when the sweeps pull.** Given while they are being got out, she says so: "SE by S (150°) is held till her sweeps pull, and given her then: there is too little wind to lay it by." A later word to the helm takes its place. With no course at all in a flat calm she is steadied as her head lies. She is not boxed off while they pull.
3. **A chase in a calm is steered for where she bears,** by you and by an enemy's captain.
4. **A captain lays the sweeps in at anchor, in port and in distress.**

### One answer, in one place

`scripts.steered_anywhere` says whether she goes where she is steered whatever the wind. **Fourteen places judged a course, or acted, by the wind, and one of them had asked about her sweeps.** All fourteen ask now:

| | Who asks | How many |
|---|---|---|
| The helm | `steer`, the points orders and a course shaped (this one asked already); `put her about` | 2 |
| The orders that find a course | the chase; the station kept | 2 |
| The pilot | the course he cons her on; what she makes good along a line; whether a leg can be sailed | 3 |
| A captain by the rules | the engaging helm; his verdict that a leg must be beaten; his boxing her off | 3 |
| What a manoeuvre ends on | a tack or a wear; a fill away; getting under way | 3 |
| The helmsman | his boxing her off | 1 |

They ask how near the wind she may be *steered* (`closest_she_is_steered`), and no more how near she *lies*. A test holds the station and the pilot to it, and holds every other module to the one place. What trims her sails for a course, and how a manoeuvre turns her, still go by the wind she has.

### The same scenes, old beside new

| Scene | Old | New |
|---|---|---|
| Brig and xebec in a flat calm, 32 runs of each order: the course with `sweep her`, just before it, a minute before it | 10 of 32 off their course in each | none |
| The brig off the Manacles, `sweep her` and `steer 150` in either order | ashore (the reader's) | a mile and three quarters clear in an hour |
| A privateer xebec three miles from a becalmed merchant brig, the last air from the south-west | a third of a mile off in an hour and a half | alongside |
| A captain's brig at anchor with the sweeps pulling | pulled for twenty minutes, till I stopped it | laid in within two minutes |
| 24 captains bound for Falmouth from two places near it, in two and a half knots of wind from the four quarters, ten hours each | none aground; 17 of them "beating" at the end, at their sweeps | none aground; none beating |

### What rode with them

- **Another ship's sweeps are counted to the view within 1,500 metres,** as a boat's oars are. The lookout still says of a sail further off that she is pulled by them.
- **When it blows too fresh the men lie on the sweeps, and it is said,** by the same 17 knots at which `give way` is refused. `out sweeps` given again in such a wind is refused, and takes no more hands from the deck.
- **A player who pulls at anchor or hove to is told once.** They are left pulling, for he may be hauling up to his anchor.
- **"laying the sweeps in" and "getting the sweeps out"** in a captain's log and in a refusal, where it was "ining" and "outing".
- **The tartan privateer's source** is the *Naval Chronicle* XVII of 1807, p. 274, of an action of 1804. The volume was right and the year was the action's. Marshall has her too (Supplement I, p. 384).

### A word of mine put right

I wrote above that all hands are called where the watch is too few. They are called only where it cannot man half of the sweeps. Where it can man half or more she pulls what it can man, and nobody is called from below: the cutter six of her eight in the forenoon, the lugger fourteen of eighteen, the privateer schooner ten of twelve.

### A ship by the wind is sailed as before

**In a calm a captain without sweeps does exactly as he did, and by the wind so does everyone.** `steered_anywhere` is true of a ship only while her own sweeps pull her, and a ship with none has no such state to read. I tried it as well, each captain's whole log on this code beside the trunk's at stage 17, four hours from Falmouth Bay (the one bound for Plymouth from off the Manacles, three):

| Captains | Logs |
|---|---|
| Twelve in ships without sweeps, in calms and airs to two and a half knots | eleven the same to the letter. The twelfth, a frigate, differs in the lookout's words for another ship, a cutter now "pulled by her sweeps" |
| Twelve in ships with sweeps, in winds from five and a half to twenty knots, where none gets them out | all twelve the same to the letter |

**My first draft, `ecb050b78`, did not hold to this, and is withdrawn.** The ship session asked for the claim, and looking for it I found the fault. A course she cannot lie is kept for her sweeps, and I had kept it with the courses held for want of way. The making of sail reads those. So a cutter who never touched her sweeps, given a course too near the wind from rest, had her mainsail kept off her, was taken aback, and made 1.4 knots on the wrong heading after 25 minutes where she had made 4.7. The course has a store of its own now, which is read only while the sweeps pull her in a calm. A test sails four ships with sweeps by the wind, with the course kept and with none kept, and wants the same log; it fails on the draft for the cutter and the privateer schooner.

### What ran

| Tests | On | Result |
|---|---|---|
| GitHub's fast tests, whole, on Linux | this hash | green in three shards of three: 16,162 passed, 1 failed as expected, 370 skipped; the speed test run alone passed |
| The 26 pinned days the lead runs on Linux | this hash, here (Linux, Python 3.11.18, four workers) | 26 passed, in 57 minutes beside other runs: none moves |
| The sweeps' tests and the register of stores', with slow | this hash's code | 148 passed |
| The new tests, on the old code | `d2733a6c5` | 27 of 30 fail there; the 3 that pass are two orders that were right before, and the scene of another ship's sweeps served |
| The nineteen files nearest the change, fast | `0c561411d`, before stage 17 and the last mend | 2,533 passed, 60 slow ones left out |
| The files stage 17 added or changed, fast | `ecb050b78`, before the last mend | 1,643 passed |
| Lint and format | this hash | clean |

**Not run on this hash:** the known truths whole with the slow ones, and the slow tests of files this does not touch. **No pin moved.** Two of the sweeps' own tests are changed: the scene of another ship's sweeps served is brought within 1,500 metres, and the census of stores plays the brig where it played the xebec.

**To the lead: the 26 pinned days on a Linux runner of yours, please,** as you ran them for the ships session's 613. They pass here, but this machine is the builder's own.

**It joins what has come since without a conflict,** tried and not merged: the trunk with its stage 18 (`1aeac071f`), and the boats' bundle at `25c9c09e9`, which goes before it.

### For the list, not built

- A captain's ship that got out fewer sweeps than she has, her watch being at the sails, is not filled up afterwards.
- The braces wait for hands over and over in a light air, a line for each.
- A far ship at her sweeps goes straight to windward in three knots of wind at her calm's pace, a little faster than one sailed near.
- A small ship whose watch mans half her sweeps or more calls nobody from below for the rest.

## The second successor: two musts and the play reader's line (2027-01-01, 18:31 UTC)

**Named: `629438f6dd502eae21f448f170a5146e1c48982f`, on `claude/pkg-90-sweeps-alone`.** It is the sweeps with the trunk's thirteenth merge (`44a10808d`) in, as the lead asked (nudge 1070). The chart's reader has passed it whole, both changed tests by name (VERDICT-51), and the lead's 27 long days pass on it with no pinned day moved (nudge 1079). The commits above it are of this report alone. It stands above `84c51b0cc`, which the play reader passed and the chart's reader did not (the lead's nudges 1037 and 1041).

**This is the line without the sailing fixes** (the lead's nudge 1069), on `claude/pkg-90-sweeps-alone`. It was made above the trunk's twelfth merge (`1499aedb1`) as `35d1eaf07`, which was green on GitHub (16,682 passed) and passed the lead's 27 long days with no pinned day moved; the thirteenth merge is taken in above that. Neither `ddc4675d6` nor `5effe8227` is in it or among its ancestors. They are not undone: they come by a join of their own. What that changes is under "Without the sailing fixes", below. The old line, `claude/pkg-90-sweeps`, is left as it is; its `38c4c5044` had the fixes in it, was green on GitHub and passed the lead's 27 long days.

### The three, and what a player has now

1. **Told to anchor, she stops and lets go.** The men lie on their sweeps at the order, and say why. In a light air her helm goes down at once, while the hands are still shortening sail, for it is not her sails that drive her. She is brought to head the stream if there is a fifth of a knot of it, and no sail is kept to bring her to.
2. **A captain at his sweeps judges no leg of the way in by the wind.** So he gives the pilot the conn, which was the fifteenth place. `_leg_serves` and `_entry_stop_for` both ask `steered_anywhere`.
3. **At her anchor the sweeps lie, whoever has her, until she is weighed.** `give way` and `sweep her` are refused there: "she lies at her anchor ('get under way' weighs it)". `out sweeps` gets them out to lie ready. A captain lays them in at anchor whatever he is about.

### The must's kin

**One rule answers for every work that wants her way off her.** Each work says so itself (`Script.wants_her_stopped`), and the rule that refuses `give way` in a fresh breeze reads it. The brig's way five minutes after the order, off Falmouth in two and a half knots of wind:

| Order | Without sweeps | Old, pulled on | New |
|---|---|---|---|
| `heave to` | 0.59 kn | 1.46 | 0.70 |
| `lie a-try` | 1.10 | 1.88 | 1.23 |
| `back and fill` | 0.77 | 1.51 | 0.85 |
| `let go the best bower` | 0.36 | 0.82 | 0.36 |
| `lay out the kedge` | 1.30 | 1.89 | 1.33 |

`moor` is the sixth. If the work is given up, the deck is told that the men lie on them still and that `give way` pulls her on. Getting under way wants no mend: the sweeps may pull while she weighs.

**A boat wanted over the side** was refused with "heave to or come to an anchor", and a ship of lateens will not heave to. While the sweeps pull her the refusal says `lie on your sweeps`.

### The reader's scenes, and mine

| Scene | `84c51b0cc` | Now |
|---|---|---|
| The reader's script, captains on the last legs into Falmouth, one in the afternoon, 2.5 knots from four quarters: brig, xebec, cutter | a xebec and a brig ashore (the reader's figures) | twelve anchored, none ashore, none pulled at anchor |
| The reader's script, a player's order in open water, 24 runs with sweeps | up to half a mile run on (the reader's figure) | let go in 3½ to 9 minutes, a sixth of a mile at the most |
| Mine, the same last legs from two in the afternoon, 2.5 knots, twelve captains | a xebec ashore; a brig never let go; the rest 5 to 12 minutes | twelve let go, 4 to 5 minutes after the order |
| Mine, from three in the afternoon, 1.5 knots, twelve captains | not run | twelve let go, 4 to 6 minutes |

All of these are on the join with Falmouth's way in (`9e21b90df`), as the reader had it, and with the sailing fixes. That way in is not on the trunk yet. What this line does without it is next.

**Twenty-four captains into Falmouth, on this line and on the trunk (`1499aedb1`).** The same ships from the same starts: brig, xebec and cutter, the wind from four quarters, 2.5 knots at two in the afternoon and 1.5 knots at three. Each has ten hours to be at anchor, and one that strikes lies there for a tide. It is a measure of my own; the suite has two such brigs, in `tests/test_sweeps.py`.

| | Trunk | With the sweeps |
|---|---|---|
| At anchor, and never touched | 14 | 23 |
| Struck, and got off | 2 | 0 |
| Struck, and on the ground a tide later | 3 | 1 |
| Afloat and not at anchor in ten hours | 5 | 0 |
| Foundered | 0 | 0 |

The one that strikes with the sweeps in is not one of the trunk's: the cutter, the wind west at 2.5 knots, on the Black Rock. On the trunk she goes clear of it under sail, and a xebec and a brig strike it. With the chart session's way in (`9e21b90df`) joined to this line and nothing else changed, she anchors, and so do the trunk's three that were left on the ground. So it is the old track over the rock (carried fault 566), and it is mended there. With 578 under the sweeps the 24 end the same: 23 at anchor, and that cutter on the rock.

### What I tried and did not keep

- **Rounded to for the wind, as a ship under sail is,** three of twelve were set on the banks of Carrick Road by the flood. That is why she heads the stream.
- **The spanker kept,** as it is to bring a sailing ship to the wind: heading the stream with the wind aft, it drove the brig on at nine tenths of a knot, and she let go only when the work's time was out.

### One edge you said not to build, and how I kept off it

**The pilot goes on giving her courses while she rounds to. I have left him as the trunk has him.** But with his courses taken, one brig of 24 never let go and three took eleven minutes. So the anchoring holds its own helm, as its standing back for good water always has. That is only for a ship who came to it from her sweeps, in a calm. The deck is told once: "She is coming to her anchor: her helm is kept for S by W." **It holds against a player's own `steer` as well;** `belay coming to anchor` gives the player the helm again. A ship under sail has the trunk's fault still.

### Without the sailing fixes

**The code is the old line's less the fixes, and nothing else.** I joined `5effe8227` to this line in scratch, and the trunk to the old line. Every file was the same, but for the two where git stops: the tuning notes, and `freesail/evolutions/scripts.py`.

**To whoever joins the fixes to the sweeps: three places in the getting under way are settled, and git shows only one.** They are in `GetUnderWayScript`, and the old line has them as they should be (`git show c33ae0fff:freesail/evolutions/scripts.py`):

| Place | What it must ask |
|---|---|
| the course she fills on (`closest`, the conflict) | `closest_she_is_steered(self.ship)`, and then the fixes' `bring_to` |
| `_say_what_lies_on_that_tack` | nothing to say where `steered_anywhere(self.ship)` |
| `self.bring_to`, as she casts | never where `steered_anywhere(self.ship)` |

No test catches the other two. With them forgotten, a brig told to `give way` while she weighs in a calm is steered off her course for about two minutes, and ends the same.

**A ship without sweeps does as she did, by the code.** The rule, the helm held and the stream's preference all ask whether men have lain on their sweeps for the work, and a captain's two judgements ask whether sweeps are pulling her.

### With the far ships' rows in light air (carried fault 578)

The two meet in the files only at the end of the known truths and of the tuning notes, and every line of both is kept. In the sailing they meet once. The far pilot's cutter no longer runs in a light air, so he boards the brig of one scene later, and she is told to anchor after 198 minutes where it was 132. She still lets go four minutes after. **The cutter's true pace is twenty minutes of that, by the chart's reader. The rest is a fault of the trunk's, now carried fault 677:** he boards after her captain has laid his last leg, and is not given the conn for 52 minutes. It is the chart session's to mend, with its way into Falmouth, and not here. The test looks for the order for 240 minutes, where it was 150, and what it holds is unchanged. The figures are in the tuning notes, for a reader.

Truth 7-1190's words are mended with it: its brig was said to carry no sweeps. She has hers laid in.

### What ran

| Tests | On | Result |
|---|---|---|
| GitHub's fast tests, whole, on Linux | `35d1eaf07` | 16,682 passed, 370 skipped, 1 expected failure |
| GitHub's fast tests, whole, on Linux | the join | green: 16,694 passed, 370 skipped, 1 expected failure |
| The sweeps' files and the anchor's, slow ones too | `35d1eaf07`'s code | 252 passed |
| `test_trials_144.py`, its pinned days among them, slow ones too | the join | 98 passed, and no pin is moved there |
| The sweeps' file and the anchor's two, slow ones too | the join | 252 passed |
| The mends' files and the captains' trials, slow ones too | the join | 124 passed |
| The lead's 27 long days, on the lead's runner | the join | 27 passed |
| The new and changed tests, on the old code | `84c51b0cc` | 19 of 20 fail there; the one that passes is a captain in distress, who laid them in already |
| Lint and format | the join | clean |

### Two shoulds of the chart's reader, for a later hash

- No pilot's cutter comes off to a ship making less than a knot, so a ship becalmed off a port gets no pilot.
- A captain does not anchor for a foul tide that he cannot stem: the cutter off the Lizard.

The cutter on the Black Rock, in a light air off Falmouth, was ruled no must, and does not hold this hash.
