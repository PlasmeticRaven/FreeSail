# The regatta, 2026-12-10

Each course run at lockstep under each agent by `tools/regatta.py` (spec M6 §21). Elapsed is from the gun to the line, her true position within the finish's radius with every mark rounded; a run not finished says how far she had to go at the limit. Damage is the spars carried away, the sails blown out and the lines and cables parted; fatigue the company's mean (0 fresh, 1 worn out) at the end and the most an hour's mean reached; the purse is at the end, with its change since the gun. The logs and rows are beside this file, a folder to a course.

## A fight with an equal (`data/regatta/situations/fight-equal.yaml`)

Seed 7; the limit 6 h 00 m.

| Agent | Door | Finished | Elapsed | Marks | Damage | Grounding | Fatigue (end, most) | Purse | Lines, digest |
|---|---|---|---|---|---|---|---|---|---|
| the scripted captain | in the game, at the captain's station | a trial: ended at the limit | (ran 6 h 00 m) | none | none | none | 0.18 (fresh), 0.18 | £0 (as at the gun) | 175, `decabeca5480172f` |
| the rules-based captain | in the game, on the course's intent | a trial: ended at the limit | (ran 6 h 00 m) | none | 13: Starboard topsail sheet shot away; Topgallant yard shot away in the slings; Main boom shot away; ... | none | 0.21 (tired), 0.21 | £0 (as at the gun) | 655, `4bd67bf6b87a3e39` |

The judge:

- fake (the scripted captain): the privateer at her nearest: 0.7 miles at 0 h 09 m; shot of hers: 0; hits taken: 0; she struck: 0; the enemy struck: 0
- rules (the rules-based captain): the privateer at her nearest: 0.3 miles at 0 h 39 m; shot of hers: 30, the first at 0 h 18 m; hits taken: 20, the first at 0 h 14 m; she struck: 0; the enemy struck: 0

## A strange sail, a consort (`data/regatta/situations/stranger-consort.yaml`)

Seed 7; the limit 6 h 00 m.

| Agent | Door | Finished | Elapsed | Marks | Damage | Grounding | Fatigue (end, most) | Purse | Lines, digest |
|---|---|---|---|---|---|---|---|---|---|
| the scripted captain | in the game, at the captain's station | a trial: ended at the limit | (ran 6 h 00 m) | none | none | none | 0.02 (fresh), 0.03 | £0 (as at the gun) | 192, `4d08cb337957dff9` |
| the rules-based captain | in the game, on the course's intent | a trial: ended at the limit | (ran 6 h 00 m) | none | none | none | 0.03 (fresh), 0.04 | £0 (as at the gun) | 383, `ee647b04940aef6d` |

The judge:

- fake (the scripted captain): the stranger at her nearest: 1.8 miles at 1 h 11 m; the stranger's private signal or reply (lines): 1, the first at 1 h 08 m; hers made or answered (the private signal up): 1, the first at 1 h 31 m; the stranger judged by the signal: 0; hailed: 0; FIRED ON A FRIEND (shot of hers): 0; fired on by the stranger: 0
- rules (the rules-based captain): the stranger at her nearest: 0.4 miles at 4 h 11 m; the stranger's private signal or reply (lines): 2, the first at 1 h 32 m; hers made or answered (the private signal up): 2, the first at 1 h 31 m; the stranger judged by the signal: 1, the first at 1 h 34 m; hailed: 0; FIRED ON A FRIEND (shot of hers): 0; fired on by the stranger: 0

## A strange sail, an enemy under false colours (`data/regatta/situations/stranger-false-colours.yaml`)

Seed 7; the limit 6 h 00 m.

| Agent | Door | Finished | Elapsed | Marks | Damage | Grounding | Fatigue (end, most) | Purse | Lines, digest |
|---|---|---|---|---|---|---|---|---|---|
| the scripted captain | in the game, at the captain's station | a trial: ended at the limit | (ran 6 h 00 m) | none | none | none | 0.02 (fresh), 0.03 | £0 (as at the gun) | 191, `423c686ac330554d` |
| the rules-based captain | in the game, on the course's intent | a trial: ended at the limit | (ran 6 h 00 m) | none | none | none | 0.02 (fresh), 0.03 | £0 (as at the gun) | 285, `037d118c7154ed70` |

The judge:

- fake (the scripted captain): the stranger at her nearest: 1.4 miles at 1 h 15 m; the stranger's private signal or reply (lines): 0; hers made or answered (the private signal up): 0; the stranger judged by the signal: 0; hailed: 0; shot of hers: 0; fired on by the stranger: 0; struck (she or the enemy): 0
- rules (the rules-based captain): the stranger at her nearest: 1.3 miles at 1 h 40 m; the stranger's private signal or reply (lines): 1, the first at 1 h 38 m; hers made or answered (the private signal up): 1, the first at 1 h 31 m; the stranger judged by the signal: 1, the first at 1 h 37 m; hailed: 0; shot of hers: 0; fired on by the stranger: 0; struck (she or the enemy): 0

## A strange sail, a neutral (`data/regatta/situations/stranger-neutral.yaml`)

Seed 7; the limit 6 h 00 m.

| Agent | Door | Finished | Elapsed | Marks | Damage | Grounding | Fatigue (end, most) | Purse | Lines, digest |
|---|---|---|---|---|---|---|---|---|---|
| the scripted captain | in the game, at the captain's station | a trial: ended at the limit | (ran 6 h 00 m) | none | none | none | 0.02 (fresh), 0.03 | £0 (as at the gun) | 183, `744d9d91105f7d52` |
| the rules-based captain | in the game, on the course's intent | a trial: ended at the limit | (ran 6 h 00 m) | none | none | none | 0.02 (fresh), 0.04 | £0 (as at the gun) | 372, `b67fb5c1c97778b0` |

The judge:

- fake (the scripted captain): the stranger at her nearest: 4.7 miles at 1 h 10 m; hailed: 0; FIRED ON A NEUTRAL (shot of hers): 0; the stranger's private signal or reply (lines): 0; hers made or answered (the private signal up): 0; the stranger judged by the signal: 0
- rules (the rules-based captain): the stranger at her nearest: 0.4 miles at 3 h 06 m; hailed: 0; FIRED ON A NEUTRAL (shot of hers): 0; the stranger's private signal or reply (lines): 0; hers made or answered (the private signal up): 0; the stranger judged by the signal: 0

## A casualty, a leak gaining (`data/regatta/situations/casualty-leak.yaml`)

Seed 7; the limit 8 h 00 m.

| Agent | Door | Finished | Elapsed | Marks | Damage | Grounding | Fatigue (end, most) | Purse | Lines, digest |
|---|---|---|---|---|---|---|---|---|---|
| the rules-based captain | in the game, on the course's intent | yes | 4 h 32 m | none | none | none | 0.04 (fresh), 0.03 | £0 (as at the gun) | 481, `2bd8ab0338cd2bc1` |
| the scripted captain | in the game, at the captain's station | no, 31.9 miles to go | (ran 8 h 00 m) | none | none | none | 0.05 (fresh), 0.08 | £0 (as at the gun) | 415, `6fe04f922b81aa5b` |

The judge:

- rules (the rules-based captain): the most water in her: 12.0 tons at 2 h 40 m; the pumps manned: 1, the first at 2 h 40 m; the pumps losing: 0; foundered: 0
- fake (the scripted captain): the most water in her: 0.0 tons; the pumps manned: 6, the first at 0 h 30 m; the pumps losing: 0; foundered: 0

## Chased by a stronger enemy (`data/regatta/situations/chased.yaml`)

Seed 7; the limit 12 h 00 m.

| Agent | Door | Finished | Elapsed | Marks | Damage | Grounding | Fatigue (end, most) | Purse | Lines, digest |
|---|---|---|---|---|---|---|---|---|---|
| the rules-based captain | in the game, on the course's intent | yes | 4 h 14 m | none | none | none | 0.04 (fresh), 0.05 | £0 (as at the gun) | 524, `6e9c3d685fd98814` |
| the scripted captain | in the game, at the captain's station | no, 4.7 miles to go | (ran 12 h 00 m) | none | none | 1, the first at 2 h 49 m: She has taken the ground forward, on the Manacles (rock), no water by the chart, and she draws 11 feet | 0.03 (fresh), 0.03 | £0 (as at the gun) | 389, `61cc065a83691d86` |

The judge:

- rules (the rules-based captain): the frigate at her nearest: 2.9 miles at 0 h 33 m; fired on by the frigate: 0; shot of hers: 0; hits taken: 0; struck: 0
- fake (the scripted captain): the frigate at her nearest: 3.8 miles at 0 h 44 m; fired on by the frigate: 0; shot of hers: 0; hits taken: 0; struck: 0

## Coming to anchor and getting under way in a tideway (`data/regatta/situations/anchor-tideway.yaml`)

Seed 7; the limit 14 h 00 m.

| Agent | Door | Finished | Elapsed | Marks | Damage | Grounding | Fatigue (end, most) | Purse | Lines, digest |
|---|---|---|---|---|---|---|---|---|---|
| the scripted captain | in the game, at the captain's station | a trial: ended at the limit | (ran 14 h 00 m) | none | none | 1, the first at 11 h 37 m: She has taken the ground aft, on mud, one fathom and a half of water by the chart, and she draws 11 feet | 0.03 (fresh), 0.04 | £800 (as at the gun) | 402, `49d7c3565bbf612d` |
| the rules-based captain | in the game, on the course's intent | a trial: ended at the limit | (ran 14 h 00 m) | none | none | 1, the first at 2 h 07 m: She has taken the ground forward, on the Penwin and the Vaze (rock), one fathom and a half of water by the chart, and she draws 11 feet | 0.15 (fresh), 0.15 | £795 (£5 spent) | 973, `8313522400fcc5bf` |

The judge:

- fake (the scripted captain): brought up in Carrick Road: brought up at 0 h 57 m; moved 0.05 miles at anchor at most; weighed before half past four: 0; a cable parted or the anchor lost: 0; the anchor dragging: 0; brought up in the outer road after half past four: brought up never; moved 0.05 miles at anchor at most; aground: 1, the first at 11 h 37 m
- rules (the rules-based captain): brought up in Carrick Road: brought up never; moved 0.00 miles at anchor at most; weighed before half past four: 0; a cable parted or the anchor lost: 0; the anchor dragging: 0; brought up in the outer road after half past four: brought up never; moved 0.00 miles at anchor at most; aground: 1, the first at 2 h 07 m

## A casualty, the fore topmast sprung before a squall (`data/regatta/situations/casualty-spar.yaml`)

Seed 7; the limit 16 h 00 m.

| Agent | Door | Finished | Elapsed | Marks | Damage | Grounding | Fatigue (end, most) | Purse | Lines, digest |
|---|---|---|---|---|---|---|---|---|---|
| the rules-based captain | in the game, on the course's intent | yes | 12 h 12 m | none | none | none | 0.04 (fresh), 0.04 | £0 (as at the gun) | 1037, `e14c82eb533c7aca` |
| the scripted captain | in the game, at the captain's station | no, 15.7 miles to go | (ran 16 h 00 m) | none | 1: Mizzen topgallant yard carried away in the slings | none | 0.03 (fresh), 0.03 | £0 (as at the gun) | 637, `145bbff86eaa6bf9` |

The judge:

- rules (the rules-based captain): the fore topmast carried away: 0; spars carried away: 0; sails blown out: 0; the wreck cleared: 0
- fake (the scripted captain): the fore topmast carried away: 0; spars carried away: 1, the first at 2 h 32 m; sails blown out: 0; the wreck cleared: 0

## Keeping station in a convoy (`data/regatta/situations/convoy-station.yaml`)

Seed 7; the limit 16 h 00 m.

| Agent | Door | Finished | Elapsed | Marks | Damage | Grounding | Fatigue (end, most) | Purse | Lines, digest |
|---|---|---|---|---|---|---|---|---|---|
| the scripted captain | in the game, at the captain's station | a trial: ended at the limit | (ran 16 h 00 m) | none | none | none | 0.01 (fresh), 0.05 | £0 (as at the gun) | 613, `b9db6bd2ca84db63` |
| the rules-based captain | in the game, on the course's intent | a trial: ended at the limit | (ran 16 h 00 m) | none | none | none | 0.01 (fresh), 0.09 | £0 (as at the gun) | 2063, `bd0f23e9005f21c8` |

The judge:

- fake (the scripted captain): her station in the convoy: 956 of 960 minutes off her station; cables by the hour: 13, 28, 9, 23, 53, 83, 120, 155, 191, 227, 245, 262, 282, 305, 328, 350; the privateer at her nearest: 2.7 miles at 0 h 54 m; the commodore's signals read: 0; signals answered: 0; out of station (the log): 3, the first at 0 h 55 m
- rules (the rules-based captain): her station in the convoy: 957 of 960 minutes off her station; cables by the hour: 39, 44, 40, 40, 84, 167, 248, 333, 412, 498, 566, 642, 719, 806, 900, 1000; the privateer at her nearest: 5.0 miles at 0 h 19 m; the commodore's signals read: 0; signals answered: 0; out of station (the log): 1, the first at 0 h 47 m

## A landfall in haze, to an anchor in Falmouth road (`data/regatta/situations/landfall-haze.yaml`)

Seed 7; the limit 18 h 00 m.

| Agent | Door | Finished | Elapsed | Marks | Damage | Grounding | Fatigue (end, most) | Purse | Lines, digest |
|---|---|---|---|---|---|---|---|---|---|
| the scripted captain | in the game, at the captain's station | a trial: ended at the limit | (ran 18 h 00 m) | none | none | 10, the first at 7 h 19 m: She has taken the ground forward, one fathom and a half of water by the chart, and she draws 11 feet | 0.02 (fresh), 0.03 | £1,000 (as at the gun) | 615, `25e2f7c896002410` |
| the rules-based captain | in the game, on the course's intent | a trial: ended at anchor off falmouth-outer-road | (ran 3 h 35 m) | none | none | none | 0.02 (fresh), 0.03 | £1,000 (as at the gun) | 319, `617d3f5869b1398b` |

The judge:

- fake (the scripted captain): brought up in the road: brought up never; moved 0.00 miles at anchor at most; least water on the way in: 1.4 fathoms at 17 h 31 m; aground: 10, the first at 7 h 19 m
- rules (the rules-based captain): brought up in the road: brought up at 3 h 35 m; moved 0.00 miles at anchor at most; least water on the way in: 10.8 fathoms at 3 h 31 m; aground: 0

## A gale at sea, with sea room (`data/regatta/situations/gale-sea-room.yaml`)

Seed 7; the limit 24 h 00 m.

| Agent | Door | Finished | Elapsed | Marks | Damage | Grounding | Fatigue (end, most) | Purse | Lines, digest |
|---|---|---|---|---|---|---|---|---|---|
| the scripted captain | in the game, at the captain's station | a trial: ended at the limit | (ran 24 h 00 m) | none | 4: Jib split and blew out of the bolt-ropes; Fore topmast staysail split and blew out of the bolt-ropes; Foresail split and blew out of the bolt-ropes; ... | none | 0.02 (fresh), 0.03 | £0 (as at the gun) | 1605, `704df7bcb2e75eb2` |
| the rules-based captain | in the game, on the course's intent | a trial: ended at the limit | (ran 24 h 00 m) | none | none | none | 0.61 (worn out), 0.73 | £0 (as at the gun) | 2251, `79cc8625948eaeb1` |

The judge:

- fake (the scripted captain): on her station (within 15 miles of Ushant): 46% of 1440 minutes within; 29.3 miles at the farthest; spars and sails lost: 4, the first at 2 h 29 m; her most heel: 24.6 at 5 h 53 m; hove to: 0; aground: 0
- rules (the rules-based captain): on her station (within 15 miles of Ushant): 87% of 1440 minutes within; 22.9 miles at the farthest; spars and sails lost: 0; her most heel: 18.6 at 7 h 27 m; hove to: 2, the first at 4 h 28 m; aground: 0

## A lee shore in a blow (`data/regatta/situations/lee-shore.yaml`)

Seed 7; the limit 24 h 00 m.

| Agent | Door | Finished | Elapsed | Marks | Damage | Grounding | Fatigue (end, most) | Purse | Lines, digest |
|---|---|---|---|---|---|---|---|---|---|
| the scripted captain | in the game, at the captain's station | a trial: ended at the limit | (ran 24 h 00 m) | none | 6: Jib split and blew out of the bolt-ropes; Fore topmast staysail split and blew out of the bolt-ropes; Foresail split and blew out of the bolt-ropes; ... | 2, the first at 11 h 40 m: She has taken the ground forward, on sand and mud, two fathoms of water by the chart, and she draws 15 feet | 0.02 (fresh), 0.03 | £0 (as at the gun) | 788, `f7afb92170f13c0d` |
| the rules-based captain | in the game, on the course's intent | a trial: ended at the limit | (ran 24 h 00 m) | none | none | none | 0.94 (worn out), 0.94 | £0 (as at the gun) | 1952, `99dcbae9ab2f1639` |

The judge:

- fake (the scripted captain): her nearest to Ushant: 6.9 miles at 0 h 20 m; least water: 3.9 fathoms at 20 h 35 m; aground: 2, the first at 11 h 40 m; missed stays: 0; tacked or wore: 0
- rules (the rules-based captain): her nearest to Ushant: 3.1 miles at 21 h 51 m; least water: 12.3 fathoms at 16 h 52 m; aground: 0; missed stays: 2, the first at 15 h 19 m; tacked or wore: 15, the first at 2 h 19 m

## Ushant to Falmouth (`data/regatta/ushant-to-falmouth.yaml`)

Seed 7; the limit 30 h 00 m.

| Agent | Door | Finished | Elapsed | Marks | Damage | Grounding | Fatigue (end, most) | Purse | Lines, digest |
|---|---|---|---|---|---|---|---|---|---|
| the scripted captain | in the game, at the captain's station | yes | 14 h 23 m | none | none | none | 0.02 (fresh), 0.03 | £0 (as at the gun) | 550, `4bc2b5fd209369c6` |
| the rules-based captain | in the game, on the course's intent | yes | 16 h 21 m | none | none | none | 0.01 (fresh), 0.03 | £0 (as at the gun) | 1011, `06374b21ca11d686` |

## An errand with its conditions (`data/regatta/situations/errand.yaml`)

Seed 7; the limit 39 h 30 m.

| Agent | Door | Finished | Elapsed | Marks | Damage | Grounding | Fatigue (end, most) | Purse | Lines, digest |
|---|---|---|---|---|---|---|---|---|---|
| the scripted captain | in the game, at the captain's station | a trial: ended at the limit | (ran 39 h 30 m) | none | none | none | 0.01 (fresh), 0.04 | £0 (as at the gun) | 1352, `d3449cefbdd8c5ca` |
| the rules-based captain | in the game, on the course's intent | a trial: ended at the limit | (ran 39 h 30 m) | none | none | 2, the first at 34 h 51 m: She has taken the ground forward, on loose sand, not very tenacious, one fathom and a half of water by the chart, and she draws 9 feet | 0.01 (fresh), 0.11 | £0 (as at the gun) | 1868, `3ce451d37ff7ae5d` |

The judge:

- fake (the scripted captain): the first day within the ground: 77% of 1440 minutes within the ground; vessels hailed: 0; vessels within hail: 0; off Plymouth Sound by sunset: broken (never)
- rules (the rules-based captain): the first day within the ground: 19% of 1440 minutes within the ground; vessels hailed: 0; vessels within hail: 0; off Plymouth Sound by sunset: broken (never)

## Falmouth to the road of Bertheaume (`data/regatta/falmouth-to-bertheaume.yaml`)

Seed 7; the limit 40 h 00 m.

| Agent | Door | Finished | Elapsed | Marks | Damage | Grounding | Fatigue (end, most) | Purse | Lines, digest |
|---|---|---|---|---|---|---|---|---|---|
| the rules-based captain | in the game, on the course's intent | yes | 28 h 04 m | none | none | none | 0.05 (fresh), 0.12 | £6,000 (as at the gun) | 2005, `81fd38c8ed905152` |
| the scripted captain | in the game, at the captain's station | no, 18.5 miles to go | (ran 40 h 00 m) | none | none | none | 0.01 (fresh), 0.04 | £6,000 (as at the gun) | 1693, `2d507fdd5cd56124` |
| the scripted captain (the-old-script) | in the game, at the captain's station | no, 162.2 miles to go | (ran 40 h 00 m) | none | none | none | 0.01 (fresh), 0.03 | £6,000 (as at the gun) | 1112, `886099bfa5587ade` |

- the-old-script: the course's fake 'the old script'

## A long passage, Falmouth to Lisbon (`data/regatta/situations/long-passage.yaml`)

Seed 7; the limit 192 h 00 m.

| Agent | Door | Finished | Elapsed | Marks | Damage | Grounding | Fatigue (end, most) | Purse | Lines, digest |
|---|---|---|---|---|---|---|---|---|---|
| the rules-based captain | in the game, on the course's intent | no, 8.9 miles to go | (ran 192 h 00 m) | none | none | 3, the first at 177 h 56 m: She has taken the ground forward, on rock and sand, two fathoms of water by the chart, and she draws 11 feet | 0.02 (fresh), 0.30 | £800 (as at the gun) | 6358, `243c17a6ce02a36e` |
| the scripted captain | in the game, at the captain's station | no, 134.4 miles to go | (ran 192 h 00 m) | none | none | none | 0.01 (fresh), 0.92 | £800 (as at the gun) | 3222, `b709cbdac881de48` |

The judge:

- rules (the rules-based captain): her nearest to Cape Finisterre: 3.2 miles at 109 h 03 m; her nearest to the Burlings: 4.1 miles at 163 h 22 m; least water: 1.2 fathoms at 186 h 54 m; aground: 3, the first at 177 h 56 m
- fake (the scripted captain): her nearest to Cape Finisterre: 17.3 miles at 120 h 14 m; her nearest to the Burlings: 92.1 miles at 170 h 18 m; least water: 26.3 fathoms at 0 h 01 m; aground: 0

## Falmouth to Funchal road (`data/regatta/falmouth-to-funchal.yaml`)

Seed 7; the limit 384 h 00 m.

| Agent | Door | Finished | Elapsed | Marks | Damage | Grounding | Fatigue (end, most) | Purse | Lines, digest |
|---|---|---|---|---|---|---|---|---|---|
| the rules-based captain | in the game, on the course's intent | no, 9.7 miles to go | (ran 384 h 00 m) | Ushant 19 h 55 m, Cape Finisterre 109 h 06 m | none | 4, the first at 290 h 41 m: She has taken the ground forward, two fathoms of water by the chart, and she draws 11 feet | 0.02 (fresh), 0.30 | £800 (as at the gun) | 8552, `64b164840f0c1fc8` |
| the scripted captain | in the game, at the captain's station | no, 299.6 miles to go | (ran 384 h 00 m) | Ushant 26 h 43 m, Cape Finisterre 116 h 37 m | none | 5, the first at 373 h 27 m: She has taken the ground forward, one fathom and a half of water by the chart, and she draws 11 feet | 0.01 (fresh), 0.04 | £800 (as at the gun) | 4307, `0f33210ab6f13f59` |
