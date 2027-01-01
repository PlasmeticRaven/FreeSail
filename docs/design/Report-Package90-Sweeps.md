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

*Read* is a source in `docs/references`, read at its own line for this table; *measured* is a page of `docs/design/ships-design`. Counts are both sides together. The men to a sweep are a judgement in every row: no source read gives them for one of our ships. The nearest is James V (l. 11751): the gun-brig *Brevdrageren* was lent "two additional sweeps and 10 men", which may be five to a sweep or a relief with them.

| Ship | What the sources say | My pick |
|---|---|---|
| **xebec** | Willaumez, a sweep port between each pair of guns; James III p. 149 (read): a Spanish xebec of 22 guns "pulled away with her sweeps" and "having more sweeps and more men out-pulled the British brig" | **16 of 3 men, as she has** |
| **brig** | her own sheet, eight sweep ports a side (ZAZ4491, measured); James (read): the *Speedy*, *Seagull*, *Wizard*, *Scorpion*, *Rambler* ("a pull of 20 hours at the sweeps"), brigs of the Navy all | **16 of 3** |
| **cutter** | her own sheet, four sweep ports a side (ZAZ6381 and 6382, measured); James V (read): the cutter *Entreprenante* "manned her starboard sweeps, and, getting round, brought her larboard guns to bear" | **8 of 2**, both fits |
| **privateer schooner** | Chapelle p. 13 (read): the use of sweeps in the Baltimore clippers "very common", the oar-ports between the gun-ports, "popular with American privateersmen"; the *Grecian* twelve, six a side; the *Flying Fish* ported for them; James IV (read): the schooner *Pitt* "upwards of 50 hours at their sweeps". Against: her own draught, the *Lynx*'s, shows none | **12 of 2**, both fits |
| **topsail schooner** | the same hull as a trader; Chapelle, the same page: "of course they would only be used in small vessels with large crews" | **12 of 2 on her two armed fits, none unarmed** |
| **hermaphrodite brig** (*Prince de Neufchatel*) | eleven small ports a side (ZAZ6177, measured); Chapelle (read), the *Pictou*: 22 sweeps, 11 oar-ports a side. Against: no account has her sweep, and she lay becalmed on 10 October 1814 | **22 of 3, if the owner's word covers her** (D11(a) says none) |
| **lugger** | James III (read): a chasse-marée, which is what she is, "by the aid of her sweeps, nearing the shore very fast" in a dead calm. Her sheet (ZAZ6306, measured) cuts no port; eight uprights stand on the waist rail each side, 3.2 ft apart, which may be tholes | **12 of 2 for the privateer; 6 of 2 for the coaster** |
| **corvette** (the *Diana*) | a small square opening between each pair of ports on her own plan, seven or eight a side, read as sweep ports by judgement; James (read): the *Cyane*, of her size, "manned her sweeps", and the ship-sloop *Renard* plied them from eight to eight. Against: no source says the *Diana* rowed, and her design files none for that | **14 of 4** |
| **frigate** | Steel 1805, ROW PORTS (read): cut "through the sides of frigates, sloops, and small vessels". Against: none is noted on her own class's sheets (ZAZ2587, 2559), and the one frigate James has at it, the *Galatea*, got "sweeps out of the head" to turn her | **none**, and I am least sure of this one |
| **razee, 64, 74, three-decker** | Steel's definition stops at frigates; no account found | **none** |
| **merchant brig, bilander, merchant xebec** | 16, 9 and 18 people; Chapelle's "large crews". The merchant brig is drawn on the *Harpy*'s hull, so the eight ports on that sheet are a sloop of war's and not hers | **none** |
| **smack, the two tartanes, the two polacres** | still being looked for, in French, Spanish and English sources | open |

**What the lead or the owner has to settle is in four rows:** the *Prince de Neufchatel* (D11), the *Diana* (her design said none for want of an account), the frigate, and whether a trader's unarmed fit carries them. The rest I would file as they stand.

**What the picks would make in a calm,** by the boats' law and no new figure, men fresh and after three hours: brig 2.4 and 1.9 knots; cutter 2.3 and 1.7; privateer schooner 1.9 and 1.4; *Prince de Neufchatel* 2.6 and 2.1; the lugger as a privateer 2.6 and 2.0; the *Diana* 2.3 and 1.7; the xebec 2.3 and 1.7.

**X5's second half needs a word.** It asks that a xebec at her sweeps draws away from a brig at hers. With three men to a sweep on both, the brig is a tenth of a knot the faster, for she has the same sixteen. James's brig was not ours: the *Pasley* was hired, with 54 men and boys. So I hold that truth with the brig manned as the *Pasley* was, "more sweeps and more men" being the whole of James's reason, and I do not take a man from the brig's sweeps to make it true.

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

Not the gate. So far only the tests nearest the change; the counts come with the name. Truths 7-1188, 7-1189 and 7-1190 are written and hold.
