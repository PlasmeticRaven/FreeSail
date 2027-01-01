# Report: the ships' guns (`claude/ships-guns`)

The plan is `docs/design/Plan-Ships-Guns.md`. The newest entry is first.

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
- **One question for the owner**: the carriages in plain wood, as now, or in dull red
  (`pictures/ships-guns/carriage-colour.webp`).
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
