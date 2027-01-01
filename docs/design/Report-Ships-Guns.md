# Report: the ships' guns (`claude/ships-guns`)

**PIECE A IS NAMED: `e345b199c06f95bc7099057deb419f18af0d3474`.** Its one reader is the view's. The
entry below has what ran on it, its files and its tests, old beside new.

**Piece B (the frigate's quarterdeck) is NOT NAMED and not here.** It is kept on
`claude/zealous-ride-q8ma11` for safety alone: no pin is laid, its days are not looked at, and nothing
is to be taken from there. That branch is the one this session is given besides its own;
`claude/ships-guns-b`, which the ships session asked for, would want the owner's word.

The plan is `docs/design/Plan-Ships-Guns.md`. The newest entry is first.

## 1 January 2027: PIECE A NAMED, `e345b199c06f95bc7099057deb419f18af0d3474`

**Where it stands.** Above the trunk at `93a9cc9c` (the sixth merge, stage 16), taken in by merge. The
trunk has gone on to stage 17 since: no file is touched on both sides, and git merges the two without a
word. Nothing was run on that later merge. What is pushed after the named hash is this report alone.

**What it changes, plainly.** Every ship's guns are drawn as solid things near to: a long gun with its
true taper and mouldings on a truck carriage, a carronade on its slide, a swivel on its stock, a pivot
gun on its turning slide, each with its breeching and tackles, moving as they did (run in, run out,
trained, housed, cast loose, thrown down). Far off they are simpler, by distance. Lids are solid and
are hauled up to 80 degrees, where they were 70 and nine ships' guns touched them. No wood comes
through her side (fault 466). The carriages' colour follows who supplied the guns (V-g80). No figure
of the physics, the gunnery or the crew is changed.

**V-g80's rule for the red carriages.** A set of guns a navy supplied has red carriages; any other has
plain wood. The set says it itself in the ship's file (`carriages: red`), written by the generator
from one table. It follows the guns and not the holder, so a prize keeps the carriages she was taken
with. Of 36 sets, 24 are red. Every set with its reason is in the table of the entry "the carriages'
colour" below. These eight are doubtful and stand as the table has them, by the ships session's word:

| Ship | Set | As it stands | The doubt |
|---|---|---|---|
| corvette-20 | as captured 1809 | red | the book names no source for the set |
| cutter | carronades | red | her source serves the Admiralty's and the hired cutters alike |
| smack | culloden 1746 | red | the Navy's by her source, but two small guns over a fishing smack's rail |
| topsail-schooner | musquidobit 1813 | red | the Navy's arming of a taken privateer, whose guns may have been her own |
| coastguard-tartane | long guns | plain wood | the King's, but a revenue cruiser and not the navy's |
| cutter | long guns | plain wood | the revenue's or a hired cutter's: the Crown's service, if not the navy |
| hermaphrodite-brig | as taken 1814 | plain wood | the Admiralty's record of her, judged to be her guns as taken |
| lugger | gun lugger 1795 | plain wood | drawn in a Navy yard, but the game's ship is a privateer |

**What ran on that very hash**, by the builder (Linux, Python 3.11, with the browser):

| Run | Count |
|---|---|
| `ruff check`, `ruff format --check`; the generator against every ship file | clean; no difference |
| The view's browser tests, the saves', the hulls' and piece A's own, slow ones too | 1,035 passed, 1 skipped (the pace test, which wants the machine alone) |
| That pace test alone, twice | 1 passed, 1 passed |
| The page's other browser tests, slow ones too | 240 passed |
| Every test file that reads an armament (34 files), fast tier | 2,503 passed |
| The slow tests over every hull | 2,200 passed |

GitHub's three Linux shards, run 53141621965, each log read by the builder:

| Shard | Count |
|---|---|
| 0 of 3 | 4,907 passed, 67 skipped; then the picture's budget alone, 1 passed |
| 1 of 3 | 5,641 passed, 61 skipped, 1 expected failure |
| 2 of 3 | 4,572 passed, 132 skipped |

GitHub's machines have no browser and no history, so they skip the browser's tests and those that
compare with an older commit. Every file they skipped in was run by the builder in the runs above.

**What it costs.** Time to draw one frame with twelve ships near, in milliseconds, on a machine that
draws by software alone; a real graphics card was not measured:

| | Ship turning, before | after | Fresh state, before | after | Guns recoiling, before | after |
|---|---|---|---|---|---|---|
| Twelve 36-gun frigates | 116 | 139 | 139 | 177 | 136 | 185 |
| Twelve 74s | 129 | 167 | 164 | 214 | 160 | 224 |

**Every test changed, old beside new.** No pinned figure of a day, a fight or a passage moves.

| Test | Old | New |
|---|---|---|
| `test_ship_gl_depth.py` | judges a gun and an open lid on their flat plates | judges them on the solid the view lays; bound and tolerance as they were |
| `test_ships_in_sight.py` | the exact list of what a ship in sight is served | one field more, `carriages` |
| `test_bill_marines_and_flag.py` | no fit pickles `carriages` | a navy's set pickles it, and no other does |
| `test_hull_brig.py`, `test_hull_frigate.py` | set aside what is drawn only before comparing with the older file | set `carriages` aside too |
| `test_hull_cutter.py` | each set the same as the older file's | the same, but for `carriages`: red on the carronades, none on the long guns |
| `test_parity.py` | every block of the snapshot and where a model meets it | `carriages` added: the `ship_view` picture |
| `test_carriages.py`, `test_guns_drawn.py` | | new |

**Its files, by the diff against `93a9cc9c`** (41):

- `client/`: `projection.js`, `scene.js`, `shipgl.js`, `style.css`
- `data/ships/`, by the generator: `brig`, `corvette-20`, `cutter`, `frigate-36`, `polacre-of-war`,
  `razee-44`, `seventy-four`, `sixty-four`, `smack`, `three-decker`, `topsail-schooner`, `xebec`
  (`.yaml`), each by the word `carriages` and its note alone
- `freesail/`: `api/queries.py`, `api/viewer_guns.py`, `api/viewer_ships.py`, `core/gained.py`,
  `ship/schema.py`
- `tools/gen_ships.py`
- `tests/`: `test_bill_marines_and_flag.py`, `test_carriages.py` (new), `test_guns_drawn.py` (new),
  `test_hull_brig.py`, `test_hull_cutter.py`, `test_hull_frigate.py`, `test_parity.py`,
  `test_ship_gl_depth.py`, `test_ships_in_sight.py`
- `docs/design/`: `Plan-Ships-Guns.md`, `Report-Ships-Guns.md`, and under `pictures/ships-guns/`
  `carriages-by-supplier`, `frigate-one-gun`, `frigate-ports`, `frigate-quarterdeck`, `schooner-deck`,
  `schooner-pivot`, `schooner-ports`, `states` (`.webp`)

**For the view's reader**, where the drawing is changed: in `client/shipgl.js` one line in `laid`, and a
block of its own (`solidsLaid`, `solidInto`, `solidly`). In `client/projection.js`, `portFigures`,
`gunFiguresAt` and `gunState`, `LID_OPEN_DEG` from 70 to 80, and the new functions from `lidSolid` to
`gunSolid`. In `client/scene.js`, `shipsIn` and `SHIPS_GUNS_M`. In `client/style.css`, the iron's shade,
the carriages' red and the gun ropes' colour.

## 1 January 2027, later that night: the fight, the wear's words, and the ports by distance (piece B)

All of it in the builder's own copy, off the branch; no pin laid.

**The guns going short of 83 men does not turn a fight.** Her starboard battery at a mark abeam at 200
m for twenty minutes, sail before guns, the mean of three seeds; the order given five minutes in:

| | As she is | To her source |
|---|---|---|
| Steady: rounds, and pounds of shot | 446 rounds, 9,898 lb | 533 rounds, 9,983 lb |
| With sail shortened | 368 rounds, 8,258 lb | 435 rounds, 8,353 lb |
| With the ship tacked | 379 rounds, 8,160 lb | 436 rounds, 8,261 lb |

The manoeuvre costs her about a sixth of her fire either way, and she throws one part in a hundred
more than before in every case: the new 9-pounders, quicker to work than they are heavy, make up for the men
lent. She throws it farther too. The pinned days she fights are still to be looked at by eye.

**What the log says when the wear fails.** It said, when it began, "Only 28 hands to wear ship; there
are no more on deck", and at the end only that she would not come to. Now, old beside new:

- "Only 28 hands to wear ship; the rest are at the guns: 'sail before guns' gives them to the sails."
- "Could not wear: she came round but would not come to, (as before). Her hands are at the guns: 'sail
  before guns' gives them to the sails."

It is a clause in the runner's own words (`Runner._note_short`, `_fail`), so it serves every ship and
every work that goes short or fails for that reason, and no other. Tested, the cure too: after the
failed wear, that order and the wear again bring her round. Her company, her bill and the fifteen minutes
are as they were. One pinned line moves, in `tests/test_concepcion.py`, which had "there are no more on
deck" of a three-decker with her crews at their guns.

**Her ports of two sizes are told by distance** (the lead's nudge 991): within the 1,500 m of her lines
and her carriages, and beyond it every port of a deck is served at its deck's size. Tested each way. The
page keeps a ship's drawing once it has it, so it now asks for it again, once, as she comes near:
`askGraphs` in `client/app.js`, and one condition in `shipsIn` of `client/scene.js`.

**For the viewer's builder**, piece B's changes in `client/projection.js` outside the guns' functions:
one line in `profileHullFigures` and one in `formHullFigures`, where each lays a deck's strake
(`var ports = profile.ports_m[word];` becomes `portsOfItsSize(profile, word)`), and the new function
itself, above `portsInSide`.

## 1 January 2027, night: what the quarterdeck costs her in handling, and two sizes of port (piece B)

The owner has said yes to piece B (V-g82). It is ready in the builder's own copy and off the branch,
its pins not laid, until the sweeps and fault 613's hash are on the trunk.

**How she handles at quarters, before and after.** Minutes, the middle of six headings (285 to 297.5
degrees), close hauled at seed 7, her guns run out:

| | Cleared, either way | Sail before guns, before | after | Guns before sail, before | after |
|---|---|---|---|---|---|
| To tack | 6.6 | 6.6 | 6.6 | 8.9 | **11.4** |
| To wear | 8.3 | 8.3 | 8.3 | 15, each time | **fails at four of the six** |
| To shorten sail | 6.5 | 6.5 | 6.5 | 19.3 | **29.3** |
| To reef the topsails | 6.5 | 6.5 | 6.5 | 18.1 | **27.6** |
| Men taken from the guns to tack or wear | | 67 | **83** | none | none |
| Men taken from the guns to shorten sail | | 103 | **115** | none | none |

**This is not quite what the owner was told.** By her file's own rule, *sail before guns*, **she is no
slower at all**: the sail work takes the men it wants back from the guns, sixteen more of them, and it
is the guns that go short while she turns. She loses time only when the player orders *guns before
sail*. Then she takes half as long again to shorten sail, and **wearing mostly fails**: 28 hands cannot
brace her yards round within the fifteen minutes the game allows, and she lies with the wind abeam.
Before, with 44, she came round at every heading, her yards not yet sharp up. Nothing is built for
this; whether 28 should be enough is for the owner if it is thought wrong.

**Two sizes of port on one deck: put in B, being small.** One optional line in a hull's profile,
`port_own_size_m`, gives a port its own width and depth; her three carronade ports a side have the
sheet's 3 ft by 2 ft 11 1/2 in. No other ship's file moves by it. Two things go with it, both outside
the builder's own functions, to be joined with the viewer's builder's work:

- `client/projection.js`, one line in each of the two places that lay a deck's painted strake
  (`profileHullFigures`, `formHullFigures`) and one new function, `portsOfItsSize`: the strake runs by
  the long guns' sills. Without it the strake dipped 18 cm at each carronade's port.
- The same key among the fields of a ship in sight's drawing (`viewer_ships.DRAWN`, and the exact list
  in `tests/test_ships_in_sight.py`): a shape, and nothing else.

**Sure to move already**, each because it states the old quarterdeck: eight tests of
`tests/test_hull_frigate.py` (the five ports, the forty guns, the word INCORRECT) and one of
`tests/test_viewer_action.py` (forty guns, five ports). The whole fast tier is being run on the
change; the days she fights follow.

## 1 January 2027, evening: the carriages' colour by who supplied the guns (V-g80), and two looks

**The colour is built** as the owner decided it. A set of guns says it itself, `carriages: red` on
the fit in the ship's file (`armament.fits.<name>`), written by the generator from one table,
`NAVY_SUPPLIED`; a set that says nothing has plain wood, and a colour of the owner's choosing would
be a third word. It follows the guns: nothing of who holds the ship is asked. Swivels' stocks and a
pivot's slide go with their set. The picture: `pictures/ships-guns/carriages-by-supplier.webp`.

- **Older saves**: a set saved before the word is given her file's as the save is opened, and nothing
  is said. Tested on the razee's real save from before.
- **A stranger's carriages** are seen by how near she is, by the lead's ruling (nudge 983): within the
  1,500 m at which her lines and her oars are served, whether or not her colours are made out, and
  beyond it not at all. Tested each way, of a ship awake and of a far one. Nothing in words comes of
  it: a test holds that no reading, hail, order or line of the log reads the word. One field more,
  `carriages`, in what a ship in sight is served, and in the exact list of
  `tests/test_ships_in_sight.py`.
- **No figure of the physics reads it.** The ship files differ from before by that word and its note
  alone, in twelve files. That no pinned day moves is being shown by the whole fast tier on the three
  Linux shards, with no pin touched, and by the slow tests.

**Every ship's every set** (36; 24 red). "Doubtful" is for the ships session to settle with the
owner; each stands as the table has it until then.

| Ship | Set | Carriages | Why | |
|---|---|---|---|---|
| bilander | armed merchant | plain wood | a merchantman's own guns (Lloyd's Register 1779 and 1782) |  |
| brig | diligence class 1796 | red | the Navy's Diligence class (Winfield) |  |
| coastguard-tartane | long guns | plain wood | a guarda-costa's: the King's, but a revenue cruiser and not the navy's (Chapman's plate names no owner) | **doubtful**: her file calls her "a King's tartane"; whether her guns were the navy's is not read |
| corvette-20 | danish 1807 | red | the Danish navy's, as her papers of 1807 have her (Roos 1957 p. 94) |  |
| corvette-20 | as captured 1809 | red | a navy's ship's, as she was taken (Winfield et al. 2023 p. 930, who names no source for it) | **doubtful**: the book gives no source for the set; a navy's either way, if it was hers |
| corvette-20 | carronadas de a 30 1810 | red | the Spanish navy's own plan of her (BVD 1037832) |  |
| corvette-20 | 1817 | red | the Spanish navy's, her armament of 1817 (Winfield et al. 2023 p. 930) |  |
| cutter | carronades | red | the Admiralty's fit of 1805 (Winfield) | **doubtful**: her source is for the Admiralty's cutters and the hired ones alike; a hired cutter's guns were partly her owner's |
| cutter | long guns | plain wood | "the revenue and hired cutters' fit" of her own file: the customs' or a private owner's | **doubtful**: the revenue was the Crown's service, if not the navy; a hired cutter's were her owner's or the Ordnance's |
| frigate-36 | amazon class 1795 | red | the Navy's Amazon class (Winfield p. 143) |  |
| hermaphrodite-brig | as taken 1814 | plain wood | an American privateer's own, as she was taken | **doubtful**: the count is the Admiralty's record of her, judged to be as taken and not as the Navy rearmed her |
| lugger | gun lugger 1795 | plain wood | the sheet of a gun lugger taken off at Portsmouth Yard in 1795 (ZAZ6306), which the game gives to a privateer | **doubtful**: drawn in a Navy yard as a gun lugger, so the sheet's guns were a navy's; but the game's ship is a privateer |
| merchant-brig | merchant | plain wood | a trader's few guns (judgement) |  |
| merchant-xebec | armed merchant | plain wood | a trader's guns (judgement) |  |
| polacre-of-war | spanish navy 1800 | red | the San Josef, 'the Spanish national polacre-ship' (James vol. 3) |  |
| polacre-of-war | spanish navy 1818 | red | the Spanish navy's Angel de la Guarda (Winfield et al. 2023) |  |
| polacre | armed trader | plain wood | an armed trader's (James vol. 4 p. 346) |  |
| privateer-schooner | long tom | plain wood | a privateer's, the owner's own loadout |  |
| privateer-schooner | letter of marque | plain wood | a letter of marque's, the Lynx's (Chapelle 1930) |  |
| razee-44 | as razeed 1795 | red | the Navy's establishment of her as a frigate (Winfield p. 99) |  |
| razee-44 | as carried 1796 | red | the Navy's, as Pellew had her at the Virginie (James vol. 1 p. 361) |  |
| seventy-four | arrogant class 1793 | red | the Navy's establishment (James vol. 1, Abstract No. 1) |  |
| seventy-four | arrogant class 1795 | red | the Admiralty Order of 19 November 1794 (James vol. 1) |  |
| seventy-four | as the bellona 1812 | red | the Navy's, the Bellona's at Chatham (Lavery 1985 p. 22) |  |
| sixty-four | ardent class 1784 | red | the Navy's Ardent class as built (Winfield p. 99) |  |
| sixty-four | ardent class 1794 | red | the Navy's Ardent class from 1794 (Winfield p. 99) |  |
| smack | culloden 1746 | red | the Navy's smack Culloden (Charnock 1802 vol. III p. 274) | **doubtful**: the Navy's smack by her source; two small guns over a fishing smack's rail |
| three-decker | concepcion 1797 | red | the Spanish navy's establishment of 112 (Winfield et al. 2023 p. 407) |  |
| three-decker | concepcion 1809 | red | the Spanish navy's, as altered at Ferrol (Winfield et al. 2023 p. 407) |  |
| topsail-schooner | letter of marque | plain wood | a letter of marque's, the Lynx's (Chapelle 1930) |  |
| topsail-schooner | musquidobit 1813 | red | the Navy's arming of H.M. schooner Musquidobit (Winfield p. 335) | **doubtful**: the Navy's arming of a taken privateer; her 6-pounders may have been her own |
| xebec | cazador 1759 | red | the Spanish navy's Cazador class (Winfield et al. 2023) |  |
| xebec | regulation 1752 | red | the Spanish navy's Regulation of 1752 (Winfield et al. 2023) |  |
| xebec | regulation 1752, of 18 | red | the Spanish navy's Regulation of 1752 (Winfield et al. 2023) |  |
| xebec | africa 1799 | red | the Spanish navy's xebec África (James 1837 vol. II p. 365) |  |
| xebec | privateer | plain wood | a privateer's, the César's (James vol. V p. 128) |  |

**The guns looked at with a port cut through** (in the builder's test page alone, on the frigate's two
decks, the brig's bow and the corvette's quarter, from within and from without): each carriage's and
slide's front stands inside her side and each breeching is made fast beside the port. Two things came
of it. A ring bolt now stands at least 12 cm clear of its port's edge. And **an open lid lay on its
gun**: at 70 degrees nine of the fourteen ships had a gun that touched its lid or passed through it, by
up to 7 cm. Lids are now hauled up to 80 degrees, where every gun clears, and a test holds it.

**The browser tests, slow ones too**, on the draft as first pushed: 484 passed, 1 failed, 1 skipped. The
failure was the depth checker's, which judged a gun on its old flat plate where the view lays the
solid; it now judges a gun and an open lid on what is laid, as it does a sail held by its mast. Its
bound and its tolerance are as they were.

**Run again on the colour's state (33aa4856)**, the view's browser tests, the saves' and the guns', slow
ones too: 823 passed, 1 skipped. After the lead's ruling on strangers, the carriages' and the ships in
sight's tests again: 28 passed. **Still to run for A**: everything on the merge with the trunk once the
boat's view is there, and the three Linux shards on that hash, each log read. A is not named.

**Piece B** waits for the owner's answer and stays off the branch. Its fast tier is running in the
builder's own copy, to find every pin that moves.

## 1 January 2027, later: the frigate's quarterdeck prepared (piece B, not named, not on the branch)

**For the owner, as a change to the game.** The 36-gun frigate gets the guns her source gives her.
Nothing is laid: the change stands in the builder's own copy until the sweeps and fault 613's mend
are on the trunk.

| | As she is | To her source |
|---|---|---|
| Quarterdeck | eight 32-pounder carronades, two 9-pounders | six 32-pounder carronades, **eight 9-pounders** |
| Pieces in all | 40 | 44 |
| Her broadside, one side's guns | 412 lb | 407 lb |
| The same as the game weighs a ship against her (every chaser counted) | 421 lb | 416 lb |
| Gun crews manned at quarters | 21 | 23 |
| Men at the guns | 176 | 192 |
| Men left for the sails at quarters | 44 | **28** |
| Her company | 264 | 264 |
| Cartridges for the 9-pounders | 316 | 790 |
| Cartridges for the carronades | 790 | 632 |
| Round shot, 9-pounder | 240 | 600 |
| Round shot, 32-pounder | 600 | 480 |
| Powder below, beyond the cartridges | 77 barrels | 82 barrels |
| Men filling cartridges | 10 | 11 |
| The guns' weight | 68 tons | 74 tons |

- **How she fights.** Her broadside is 5 lb lighter and reaches farther: three more long guns a side,
  one carronade fewer. **The sixteen men more at the guns come from the sail trimmers**, by the rule
  her file already states (the company less the guns of a side and the two at the wheel), so she works
  her sails with fewer hands while she fights. No man is added to her.
- **Her weight.** The guns' six tons more change nothing in how she sails or floats: her
  displacement is filed by itself, and no gun's weight enters it. It enters what a prize court gives
  for her guns, and how long a gun takes to work.
- **Where each piece stands**, a side, from forward:

| Pair | Place (from midships) | Piece | Why |
|---|---|---|---|
| 14 | 4.0 m abaft | carronade | **Judgement: no sheet draws a port here.** |
| 15 | 6.35 m | 9-pounder | her sheets' sixth port, a gun port |
| 16 | 9.01 m | 9-pounder | the fifth, a gun port |
| 17 | 12.02 m | carronade | the fourth, a carronade port |
| 18 | 14.90 m | 9-pounder | the third, a gun port |
| 19 | 18.18 m | 9-pounder | the second, a gun port |
| 20 | 21.49 m | carronade | the first from aft, a carronade port |

  Her class's sheets draw **six** ports a side on the quarterdeck, looked at again on ZAZ2561 and
  ZAZ2565 and measured earlier on six sheets (`ships-design/pages-zaz2587.md` §7.2): four are 2 ft
  3 in wide with sills 18 1/2 in over the deck, two are 3 ft wide with sills 11 1/2 in over it. That
  the narrow ones are for long guns and the wide for carronades is judgement, by Steel's sizes. So
  eight 9-pounders and four carronades have their own ports, and one carronade a side has none. The
  only stretch of bulwark with room for it is the 3.7 m of whole bulwark between the sixth port and
  the break of the deck; the Greenwich model of about 1801 has the same plain stretch there. The
  forecastle's pair of carronades becomes No. 21.
- **One departure kept**: the file has one size of port for a whole deck, so a carronade's port is
  drawn at the gun port's size, 2 ft 3 in, where the sheet has 3 ft. It wants a key in the schema.
- **Older saves.** A game saved before the change, with her guns cast loose, was opened by the new
  code: she keeps her forty guns where they stood, each drawn in its own port, and sails on. Nothing
  is given to her, so nothing is said.
- **The generator** writes the change into her file alone: every other ship's file comes out byte
  for byte as it was.
- **Truths and pins.** Certain to move: her broadside of 421 lb pinned in `tests/test_neufchatel.py`,
  and the forty guns listed in `tests/test_hull_frigate.py`. The truth that weighs her against the
  razee already allows 416 to 421. The pinned days she fights are being measured; the whole list, old
  beside new, comes with the named hash.

## 1 January 2027: the reading, the plan and the first pictures

- **Base.** Cut from the trunk at f9174eb4, with `origin/claude/ships-boat-look` (978512ee) merged.
- **Piece A is drafted for every ship and shown**; nothing is named. The plan has the pictures, the
  measures of fault 466 before and after, the frame's time before and after, and every function
  changed.
- **One question for the owner**: the carriages in plain wood, as now, or in dull red (since decided:
  V-g80, above).
- **Run so far**, by the builder, on the draft: the new `tests/test_guns_drawn.py`, 34 passed. On
  earlier states of the same draft: the action, ports, plates, eye, rounds, scene and ships-in-sight
  tests, 326 passed and 14 failed, all fourteen one slip (a page with no stylesheet), mended, and that
  file then 18 passed; the depth checker, the boat's view, the told picture and the mends of package
  109, 50 passed. **Not run yet**: the slow tests, the remaining browser tests, the whole suite and
  GitHub's shards.
- **References.** Seen: the Greenwich model of a 36-gun frigate, the *Hermione*'s waist, and the
  sheets ZAZ2561, ZAZ2564 and ZAZ2565 at the size Greenwich shows on its pages. **Not seen**: the
  *Unicorn*'s gun deck, which Wikimedia refused to this machine (too many requests). No other
  reference was used. None is in the repository.
- **Piece B**: see the entry above.
