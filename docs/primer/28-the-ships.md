# 28. The ships

Every ship in the game is a file of her own under `data/ships/`, drawn from her lines and the accounts of her day, and any of them may be yours: name her file to the console as the introduction names the frigate's, or in a scenario's `ship:`, and the orders of this book are hers by the parts she has. Chapter 1 named the parts of the frigate, the schooner, the cutter and the brig, and chapter 2 the lugger's and the smack's. This chapter is the whole list, with the ships of two decks, the razee, the hermaphrodite brig, the bilander, the corvette, the tartanes, the xebecs, the polacres and the three-decker, which the earlier chapters do not name; and the trades a hull serves under another name, which a scenario chooses.

```
python -m freesail.ui.console data/ships/seventy-four.yaml --seed 7 --wind 0,15 --heading 293
```

## The list

Each ship as she comes, her guns her file's first fit; a scenario's `fit:` names another of hers. The last column is what the tops make of her: her rig within four miles, and what she is within a mile and a half (chapter 15).

| Her file | Her name, and what she is | Her company | Her guns as she comes | What the tops make of her |
|---|---|---|---|---|
| `frigate-36.yaml` | the *Amazon*, a frigate of 36 guns | 264, 40 of them marines | 26 long 18-pounders, 10 32-pounder carronades, 4 long 9-pounders | a ship; a frigate |
| `brig.yaml` | the *Harpy*, a brig-sloop of war | 121, 20 marines | 16 32-pounder carronades, 2 long 6-pounders | a brig; a brig-sloop of war, ten ports a side |
| `merchant-brig.yaml` | the *Industry*, a merchant brig | 16 | 4 long 6-pounders | a brig; a merchant brig, deep laden |
| `cutter.yaml` | the *Sherbourne*, a cutter of 85 tons | 30 | 6 12-pounder carronades (`long guns`: 6 long 3-pounders and 8 swivels) | a cutter |
| `topsail-schooner.yaml` | the *Speedwell*, a Baltimore topsail schooner | 40 | none (`letter of marque`: 6 long 6-pounders and 4 swivels; `musquidobit 1813`: 8 18-pounder carronades and 2 long 6-pounders) | a schooner; a topsail schooner |
| `privateer-schooner.yaml` | the *Speedwell* fitted as a privateer | 40 | a long 12-pounder on a pivot amidships, 4 12-pounder carronades and 4 swivels (`letter of marque`: 6 long 6-pounders and 4 swivels) | a schooner; a topsail schooner, pierced for guns |
| `lugger.yaml` | the *Éclair*, a chasse-marée | 30 | none (`gun lugger 1795`: 3 long 18-pounders over the rail) | a lugger; a chasse-marée, three-masted under lugs |
| `smack.yaml` | the *Culloden*, a fishing smack | 8 | none (`culloden 1746`: 2 long 3-pounders) | a smack; a fishing smack, her well amidships |
| `sixty-four.yaml` | the *Indefatigable* as built, a sixty-four | 491, 84 marines | 26 long 24-pounders, 26 long 18-pounders, 12 long 9-pounders (`ardent class 1794`: 8 carronades more) | a ship of the line; a sixty-four, a ship of the line of two tiers of ports |
| `razee-44.yaml` | the *Indefatigable* razeed, a heavy frigate | 330, 50 marines | 26 long 24-pounders, 18 42-pounder carronades, 2 long 12-pounders (`as razeed 1795`: 12 long 12-pounders and 6 42-pounder carronades over her 24s) | a ship; a razee, a heavy frigate cut down from a sixty-four, one tier of twenty-four-pounders |
| `seventy-four.yaml` | the *Bellerophon*, a seventy-four | 590, 111 marines | 28 long 32-pounders, 28 long 18-pounders, 18 long 9-pounders, 8 carronades (`arrogant class 1793`: the long guns alone; `as the bellona 1812`: 8 long 12-pounders for her 9s, and 14 carronades) | a ship of the line; a seventy-four, a ship of the line, fourteen ports a tier |
| `hermaphrodite-brig.yaml` | the *Prince de Neufchatel*, an American privateer | 130, 16 marines | 16 12-pounder carronades, 2 long 6-pounders | a brig; a hermaphrodite brig, a brig's foremast and a schooner's main, long and low, pierced for eleven guns a side |
| `bilander.yaml` | the *Hopewell*, a coasting bilander | 9 | none (`armed merchant`: 4 long 3-pounders and 4 half-pounder swivels) | a bilander; a bilander, a merchantman under a settee main, deep laden |
| `corvette-20.yaml` | the *Diana*, a Spanish corvette, the Danish light frigate of 1804 | 167, 50 of them soldiers | 20 30-pounder carronades (`danish 1807`: 16 30-pounder carronades and 4 long 8-pounders; `as captured 1809`: 20 24-pounder carronades; `1817`: 12 long 12-pounders, 8 30-pounder carronades and 4 3-pounder carronades) | a ship; a corvette, flush-decked, eleven ports a side |
| `tartane.yaml` | the *Saint-Pierre*, a Provençal tartane | 10 | none | a tartane; a tartane, a coaster under her great lateen, deep laden |
| `coastguard-tartane.yaml` | the *San Pedro*, a Spanish guarda-costa tartane, the same hull | 34 | 8 long 4-pounders and 4 swivels | a tartane; a King's tartane, armed, a guarda-costa |
| `xebec.yaml` | the *Liebre*, a Spanish xebec of war | 113, 38 of them soldiers | 18 long 8-pounders and 14 half-pounder swivels (`regulation 1752`: 14 long 4-pounders and 20 swivels; `regulation 1752, of 18`: 18 long 6-pounders and 30 swivels; `africa 1799`: 14 long 4-pounders and 4 swivels; `privateer`: 4 long 4-pounders and 6 swivels) | a xebec; a xebec of war, nine ports a side |
| `merchant-xebec.yaml` | the *Nuestra Señora del Carmen*, a merchant xebec, the same hull | 18 | none (`armed merchant`: 2 long 4-pounders and 4 swivels) | a xebec; a xebec, deep laden |
| `polacre.yaml` | the *San Antonio*, a Spanish polacre in the Mediterranean trade | 16 | none (`armed trader`: 6 long 6-pounders) | a polacre; a polacre, a Mediterranean trader, deep laden |
| `polacre-of-war.yaml` | the *Angel de la Guarda*, the Spanish navy's polacre, the same hull | 71, 22 of them soldiers | 2 long 24-pounders, 2 long 18-pounders, 4 long 12-pounders, 6 long 4-pounders (`spanish navy 1818`: 2 long 12-pounders and 8 long 8-pounders) | a polacre; a polacre of war, five ports a side and chase guns in her bow |
| `three-decker.yaml` | the *Purísima Concepción*, a Spanish three-decker of 112 guns | 877, 225 of them soldiers | 30 long 36-pounders, 32 long 24-pounders, 32 long 12-pounders, 18 long 8-pounders (`concepcion 1809`: 32 long 18-pounders for her 12s, 8 long 8-pounders and 14 obuses, eight of 48 and six of 24) | a three-decker; a three-decker, sixteen ports a tier |

## The ships of two decks: the sixty-four and the seventy-four

The *Indefatigable* as she was launched at Bucklers Hard in 1784, a sixty-four of the *Ardent* class, and the *Bellerophon*, a seventy-four of the *Arrogant* class launched in 1786, are the ships of the line of the list: three masts, two whole tiers of guns, and the heaviest on the lower deck, nearest the water (the sixty-four's 24-pounders, the seventy-four's 32-pounders). A gun of theirs is named by her deck as well as her number and side, each deck's pairs numbered from forward ("No. 3 starboard gun of the lower deck"), so that the lower deck's No. 3 is never the upper deck's.

**The lower ports.** The lower deck's sills stand some five feet above the water, so that a ship of the line heeling to a fresh breeze cannot fight her lee lower tier: heeled ten degrees and a third, the seventy-four's lowest lee port is shut, and the sixty-four's at ten and a half, where a frigate's upper-deck ports stand open to nearly twenty; a roll shuts them sooner by its swing. The guns behind a shut port are run in and fire nothing, and the port opens again only when its sill stands six inches clear and the sea has kept from it a full minute. With her guns cast loose the log says it once for the deck and side (chapter 22):

```
The lee lower-deck ports are shut, the sea at their sills.
```

**Their mizen is the older fashion:** a long mizen yard slung across the mast, never braced, and on it the mizzen course, a lateen cut at the mast, set, hauled aft at helm's a-lee and brailed up as a gaff's sail is; the driver lies in the sail room, and in a light fair wind `shift the mizen for the driver` sends the course down, sways the driver up and rigs out its boom, the work of a quarter of an hour and more. Under the bowsprit is the spritsail and beyond it the sprit topsail, each on its yard, which go round with the head yards at "let go and haul" and are clewed up when she heaves to.

```orders sixty-four plain-sail
set the spritsail
set the sprit topsail
brail up the mizzen course
set the mizzen course
shift the mizen for the driver
```

```orders seventy-four plain-sail
set the spritsail
set the sprit topsail
take in the mizzen course
```

**Who sees her.** The tops know a ship of the line by her two tiers at the distance they know a rig, and say "a ship of the line". A King's frigate or any lesser King's ship alone, knowing her an enemy (by her colours, the private signal unanswered, or a shot), hauls off from her within two leagues; a ship in a squadron leaves it to the squadron's book, and a ship under another's orders to her commander's.

## The razee

The *Indefatigable* razeed is the sixty-four cut down by a deck in 1795: her quarterdeck, her forecastle and their sides taken off, her old upper deck made her quarterdeck, her lower masts shortened, and her lower deck's twenty-six 24-pounders her one tier. She is rated a 44 and rigged as a frigate is, with a spanker on her mizen where the sixty-four has her mizzen course, and a spritsail under her bowsprit. She is lighter and stiffer than the ship she was cut from and faster on every point of sailing; her fits are the years', as razeed in 1795 and as carried from 1796 (her default, with the 42-pounder carronades). Her lee gun-deck ports shut at fourteen and a half degrees of heel.

```orders razee plain-sail
set the spritsail
ease the spanker sheet
```

## The *Prince de Neufchatel*

An American privateer built at New York in 1812-13 and taken by the *Leander*, the *Newcastle* and the *Acasta* in December 1814: a hermaphrodite brig, long and low, flush-decked, a brig's square foremast with her course, topsail, topgallant and royal, and a schooner's main with its gaff mainsail on a boom, a gaff topsail and a light topgallant above it; a large loose-footed fore gaff sail laps the mainmast. Close-hauled she outsails a frigate and lies nearer the wind; running, a frigate gains on her. Her company is a privateer's, a hundred and thirty men, a captain and five lieutenants among them, for the prizes they man, and her people are American. When she lies a-try her fore gaff sail is taken in. At a distance she is "a brig" to the tops; "a hermaphrodite brig" and "a privateer brig" name her.

```orders neufchatel plain-sail
set the main topgallant
set the main gaff topsail
set the royals
```

## The bilander

The *Hopewell* is a British coasting bilander of some hundred and twenty tons, a rig already old in the 1780s: a ship's square fore, with her course, topsail and topgallant, and on her main, under its topsail, topgallant and a dry yard, the settee, a long four-cornered lateen on a yard that stands, called her mainsail. It is set, clewed up and furled aloft on its yard. In stays it is kept drawing as a ship's mizen is, its ourse braced to leeward as the helm goes down, and once the head yards are swung its yard is lowered, passed round abaft the mast to the new lee side and hoisted again: "Dip the mainsail: lower the yard, pass it round abaft the mast ...". In wearing it is lowered as she bears up and hoisted on the new lee once her stern is past the wind. She heaves to with her main laid aback.

Her company is nine: six hands in two watches of three, the cook, the master and the mate. The master and the mate each head a watch, and haul with it at work on deck where the watch alone is too few for it, never aloft nor in a manoeuvre; where her watch is too few to begin her settee's work all hands are called for it and piped down after, and either watch alone heaves her to and fills away. She is unarmed as she comes; her armed merchant's fit gives her four long 3-pounders in her waist and four swivels on her quarterdeck rail.

```orders bilander plain-sail
take in the mainsail
set the mainsail
# rejected: dip the mainsail
furl the mainsail
```

The refusal: "The mainsail lies to leeward of its mast already." The dip by itself is for a settee that a shift of the wind has left against its mast.

## The *Diana*

A light frigate of the Danish navy, built at Copenhagen in 1804, taken by Spain at Cartagena in September 1809 and kept as a corvette to 1832: flush-decked, ship-rigged, one tier of eleven ports a side in a small hull, and her lines are the Spanish navy's plan of her of 1809-1810. She comes as the plan draws her, with twenty 30-pounder carronades. Her fits are her years': `danish 1807` under the Dannebrog, `as captured 1809` with twenty 24-pounder carronades, and `1817` with twelve long 12-pounders among her carronades. Her company is a Spanish corvette's, a hundred and sixty-seven, fifty of them the navy's soldiers, and her people are Spanish where a scenario names no nation.

Her Danish captain of 1807 found her stiff, and said she steered splendidly and ran ten to eleven knots with the wind two or three points abaft the beam in a fresh breeze; she does. She is a light ship with a small rudder, and slack in stays, which her people know: when her way is spent in going about they haul the after yards with the wind ahead, not a point on the bow, and `the ship` says so. So under all plain sail she stays in a working breeze and in a fresh one, but slowly where her way is spent before her head is through: in twelve knots of wind in five minutes and more; in fifteen in about three and a half from seventy degrees off the wind and in five to six from nearer it; in twenty and twenty-five in about four. She comes out of stays near the wind with a knot or two of way: let her gather way, full and by, before you put her about again. In a fresh breeze keep her jib on her: `shorten sail` leaves it on her, and taken in she gripes up past her helm and will not be held until it is set again. Her lee ports shut at eighteen and a half degrees of heel, so her carronades fight in any breeze she carries topgallants in. At the rig's distance the tops call her "a ship", as they would a frigate; within a mile and a half she is "a corvette", and a scenario names her by "corvette" or "ship-sloop".

```
python -m freesail.ui.console data/ships/corvette-20.yaml --seed 7 --wind 0,12 --heading 270
```

## The tartanes

The *Saint-Pierre* is a Provençal tartane, a coaster of a hundred tonneaux, 62¾ by 20⅓ pieds (Forfait 1788, the *Humble* of his Table II), her lines Chapman's French tartane (1768, Pl. LVII No. 16) scaled to her. She has one upright main mast and on it a whole lateen, called her mainsail, on a yard longer than her hull, with a small square topsail at the mast's head; a diminutive mizen raked aft, its lateen sheeted to an outrigger over the stern; and one great jib on the berthelot over her beak. She is unarmed, a trader of ten: her master and mate, six seamen, a boy and a cook. The *San Pedro* is the same hull as a Spanish guarda-costa of the Treasury's coastguard, with eight long 4-pounders and four swivels, Chapman's war tartane's, and a company of thirty-four. At the rig's distance the tops know either by her great yard and call her "a tartane"; within a mile and a half the trader is "a tartane, a coaster under her great lateen, deep laden" and the guarda-costa "a King's tartane, armed, a guarda-costa", and a scenario names them by `tartane` and `guarda-costa`.

**Her lateens.** A whole lateen sets to leeward of its mast, and in going about each is shifted round its mast to the new lee side: in stays once her topsail's yard is swung, in wearing as the wind comes aft. The trader's ten shift them one after the other, the mainsail first, and the shifting is most of her time: in fifteen knots she tacks in about ten minutes and wears in nine. The guarda-costa's thirty-four shift both together, and she tacks in six. Over twenty-two knots `put her about` wears her, for a lateen is not put in stays in a strong wind (Forfait 1788, p. 119); `tack ship` there is obeyed, and the log warns it:

```
The wind 25 knots: a lateen is not put in stays in a strong wind; she is put in stays as ordered.
```

**The bad hand.** `tack ship and leave the lateens`, or `wear ship and leave the lateens`, goes about with each lateen left on the side it lay, now the weather side of its mast: the bad hand, the sail pressed against the mast. By the wind in fifteen knots she makes a twentieth less there, 3.96 knots against 4.19, and `shift the mainsail` passes the great lateen round to leeward when you choose, in some nine minutes of her people's work. So the choice is the seaman's. On a short board she may stand on upon the bad hand, and when she goes about again, leaving them, her lateens are on the good hand without a shift; on a long board, shift them. `leave the lateens in stays` makes it her practice (*Her practice: the lateens left on the mast in stays, shifted in wearing.*), and `shift the lateens in going about` takes it back.

```
tack ship and leave the lateens
shift the mainsail
shift the mizen
leave the lateens in stays
```

**The tréou.** The tréou is a square sail set flying in a blow (Falconer 1780, TREOU), on its own yard a foot under the great yard's slings, in the mainsail's stead: the two do not stand together on her mast. `set the treou` (the accent is taken too) takes the mainsail in first and then sways the tréou up, and the log says so (*The mainsail taken in first, for the treou does not stand with it on her mast; the treou is set when it is in.*). Running dead before fifteen knots she makes 4.6 knots under it, against 4.3 under plain sail. Taken in, it goes down on deck with its yard.

**Her boat.** Her one boat, a yawl of fifteen feet, starts griped on the booms, as every ship's does (chapter 26). Her design tows her astern on passage: `veer the boat astern` does it, and clearing for action does it where her way and the sea allow. In tow she drags on her the more the harder she is driven; `the boat` says *the boat towing astern on her painter*. Driven too fast, the boat sheers about astern and ships water, and the log asks you to shorten sail to ease her. Towing, `go to the boat` hauls her alongside and mans her, and is refused while the ship has way on (*heave to or shorten sail before the boat is hauled alongside and manned*); back aboard, she is veered astern on her painter again. From the booms she is hoisted out, as every ship's boat is, and `hoist in the boat` hoists her in from the tow.

```
python -m freesail.ui.console data/ships/tartane.yaml --seed 7 --wind 0,15 --heading 270
```

## The xebecs

The *Liebre* is the Spanish navy's xebec, long, low and narrow, 33.3 metres by 8.3 on her own plan of 1750, with a beak before and a platform built out over her stern. She has three masts and a whole lateen on each, called her foresail, her mainsail and her mizen, and neither a bowsprit nor a jib. She carries nine guns a side and 113 people, thirty-eight of them soldiers. The *Nuestra Señora del Carmen* is the same hull in trade, unarmed, with eighteen. The tops know either at the rig's distance by her three lateens. A scenario names them by `xebec`, `privateer xebec` and `merchant xebec`.

**By the wind.** All the tartanes' part says of a whole lateen is hers, on three masts. She lies a point nearer the wind than a brig, and makes a little over five knots so in a breeze of fifteen. Going about, each lateen is shifted in its turn to the new lee side. The *Liebre* has hands enough to tack in eight minutes and wear in ten; the trader's eighteen take a quarter of an hour for either. So give her room, or leave the lateens on a short board:

```
wear ship and leave the lateens
shift the foresail
```

**She does not heave to.** There is no square sail in her to lay aback, and she says so: *She will not lie to under her lateens: there is no sail to bring her to; 'scud' runs her before the wind instead.* Where there is water for it, come to an anchor to wait.

**In a gale** she does not reef: she changes her great lateens for a smaller suit, one at a time. Chapter 9 has it, and it is slow work, so begin early.

**In a calm** the *Liebre* has sixteen sweeps, three men to each, and makes something over two knots under them (`sweep her`; chapter 26). The trader has none: nothing found says that her kind did.

## The polacres

The *San Antonio* is a trader of the Mediterranean, 25 metres by 7½, of sixteen people. The *Angel de la Guarda* is the same hull in the King's service, with seventy-one, twenty-two of them soldiers, and heavy guns for her size: two 24-pounders in her bow and two 18-pounders at her stern, besides her broadside. No plan of a polacre of her kind was found, and her lines are worked from her measured length and breadth by the rules of the day. A scenario names them by `polacre`, `armed polacre` and `polacre of war`.

**Three poles, and two rigs in one ship.** Each of her masts is a single stick, with no tops. On the fore she has a lateen; on the main, a brig's course, topsail and topgallant; on the mizen, a lateen; and jibs on a long bowsprit. So she is ordered as both. Her yards are braced and her square sails reefed as a brig's are, and her lateens are shifted as a tartane's.

**Her square sails come in fast.** With no cap or top in the way, the upper yards are let go together and come down upon the yard below, *amener en paquet*, and are in sooner so than if each were clewed up in its own place.

**Going about** she takes some eight minutes, tacking or wearing. In a moderate breeze she tacks by the head; from a fresh breeze up she may miss stays, and is brought round by wearing. Unlike the xebec she heaves to, her main topsail to the mast, though the trader's sixteen are a quarter of an hour about it in a breeze of fifteen knots. The navy's polacre has twelve sweeps, and the trader none.

```
python -m freesail.ui.console data/ships/xebec.yaml --seed 7 --wind 0,15 --heading 270
python -m freesail.ui.console data/ships/polacre-of-war.yaml --seed 7 --wind 0,15 --heading 270
```

## The *Purísima Concepción*

The first rate of the list: a three-decker of 112 guns of the Spanish navy, launched at Ferrol in 1779 and rebuilt at Cádiz from 1786 to 1793, one of the two of her class, the *San José* the other, whom Nelson took at Cape St Vincent. Her lines are her own plan as built. She has three whole tiers of guns, sixteen ports a side on each, the lower deck's sixteenth pair cut at Cádiz and left empty in Spanish service. She comes in her fit of 1797, thirty-six-pounders on the lower deck, twenty-fours on the middle and twelves on the upper; `concepcion 1809` gives her eighteens on the upper deck and fourteen Spanish howitzers, the obuses, carried as carronades. Her company is the regulation's of 1788, eight hundred and seventy-seven, two hundred and twenty-five of them the navy's soldiers, and her people are Spanish where a scenario names no nation. Her rig is the seventy-four's, every spar fifteen in the hundred longer, with the same older mizen: the mizzen course on its long yard, and no driver in her sail room.

**Her three decks.** Her guns are named by deck, as a two-decker's are, with the middle deck between the lower and the upper. "The second deck" is her middle deck and "the third deck" her upper. "The main deck" names no deck of hers, and the order is refused, naming her three:

```
fire the starboard middle deck
fire the second deck
fire No. 3 gun of the middle deck
```

**Her ports.** Her lowest lee port is shut at eleven and a third degrees of heel, a degree later than the seventy-four's, and her middle tier's at about thirty-four, so heeled past the first she fights her middle and upper tiers with her lower ports shut.

**At quarters.** The beat calls her fifty-six gun crews by deck, from the lower deck up, and keeps her soldiers in their division, at no long gun. That leaves her few hands to trim sail: fifteen. So to work her at quarters she robs her guns. Tacking at quarters under `sail before guns`, she takes a hundred and fifty-eight hands from her upper deck's, quarterdeck's and forecastle's crews, and her lower and middle decks keep their guns served. Under `guns before sail` she tacks short-handed and slower.

**How she sails.** She is a little faster than the seventy-four on most points of sailing, eight knots on the beam in fifteen knots of wind. In that wind she tacks from close-hauled in four and a quarter to five minutes, no quicker than the seventy-four, and she wears in eight and a half. In eight knots she misses stays, as the seventy-four does. At the rig's distance the tops call her "a three-decker"; within a mile and a half she is "a three-decker, sixteen ports a tier", and a scenario names her by "three-decker" or "first rate".

```
python -m freesail.ui.console data/ships/three-decker.yaml --seed 7 --wind 0,15 --heading 293
```

## The trades a hull serves

A hull may serve more than one trade, and a scenario names which by her description, in the words the lookout would use, and her captain's book with it where she is given an intent (chapter 15): `revenue cutter` puts the cutter's hull to sea with her long guns and the revenue's book, who speaks every sail she closes and keeps clear of the enemy's men of war; `hired armed cutter` the same guns and the cruiser's book; `coasting cutter` unarmed and the merchant's; `privateer lugger` the lugger with her three 18-pounders over the rail and the privateer's book; `privateer schooner` (also `letter of marque`) the armed schooner. `fit:` gives her another fit of her file, and `role:` another of her description's trades: the merchant brig's are the merchant's, the packet's and the armed Indiaman's, who holds her colours through the broadside that brings a merchantman's down. A role her description does not give is refused when the scenario loads.

```
ships:
  - {id: swift, description: revenue cutter, name: Swift, nation: britain,
     position: 49 55 N 5 45 W, goal: "patrolling off the Wolf within 4 miles",
     intent: "keep the station off the Wolf within 4 miles"}
  - {id: hindostan, description: merchant brig, role: indiaman, name: Hindostan,
     nation: britain, position: 49 40 N 5 30 W, goal: "bound for Falmouth",
     intent: "bound for Falmouth"}
```

## Where it comes from

Each ship's file carries the source of its figures beside them: her draughts and her lines where they survive (where none does, a draught of her type, scaled), the lists of the Navy's ships for her dimensions and her guns, the period's tables for her masts, yards and sails, and the logs and letters of her own day for how she sailed. Where a figure has no source it is a judgement, and the file says so; the older files keep a few figures from memory, marked unverified.
