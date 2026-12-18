# Package proposal: Channel Merchantmen and Packets

The ships' session, 11 December 2026, at the owner's asking. A proposal only: nothing here is
approved or begun, and its package number is the lead's to give.

**In short.** The fleet is strong in ships of war and in the small craft of the Channel and the
Mediterranean. It has almost no merchant ships. This package adds six hulls, most of them the
ships a man-of-war is there to protect, to chase or to be chased by:

1. a three-masted merchantman, and the same hull as a barque;
2. a Falmouth packet;
3. a French frigate;
4. an East Indiaman;
5. *Speedy*, Cochrane's brig;
6. a galiot.

**When.** After the WebGL view reaches the pilot's standard, by the owner's word of 11 December.
Reading and design are documents, so they could begin sooner without taking the runners or the
viewer's time.

## How to read the sources

- **Held:** in `docs/references/`, and read for this page.
- **Checked:** read at its own page online for this page.
- **Owner's book:** one of the owner's Winfield volumes, to be asked for by entry.
- **Memory:** not yet checked against anything. It must be, before it becomes a figure.

## What is missing today

- **"A ship" is the 36-gun frigate.** `freesail/world/ships.py` gives those words the frigate's
  file. The scenario "A merchant ship, free" (`data/scenarios/merchant-ship.yaml`) is the frigate
  with a merchant's papers.
- **"A merchantman" is the merchant brig.** So are all six of the convoy (`convoy-six.yaml`), and
  most of the traffic of Britain, Denmark, Portugal and Spain (`data/business.yaml`).
- **Two captains have rules and no ship of their own.** The East Indiaman's (`indiaman.yaml`)
  says so in its own head. The packet's (`packet.yaml`) has no hull either.
- **Falmouth has a packet office** (`data/ports/falmouth.yaml`), with an agent, a clerk and
  passengers waiting, and no packet for them to sail in.
- **No French frigate.** The 36's file stands in under French colours
  (`Decisions-ShipsRound2-2026-10.md`).

## The ships

### 1. The merchantman, and the barque

A full, deep, plain three-master, the commonest large thing at sea, and the game has never had
her. Steel gives three sizes, of 544, 440 and 330 tons. I would take the 440: our merchant brig is
already 316 tons, so the smallest would be hardly larger.

- **One hull, several lives:** a West Indiaman deep with sugar, a hired transport, a timber ship
  for the Baltic. Each is a description of one file.
- **A second rig from the same hull.** As a barque she carries no square sail on the mizzen, and
  wants fewer hands. That is a new rig for little work.
- **What is new to sail:** a ship's whole rig on perhaps 20 to 25 men (memory). Every manoeuvre
  is slow, reefing starts early, and a squall is a real decision. She is the opposite of a
  frigate with 264.
- **Sources.** Steel 1805 (held) gives the dimensions and scantlings of West India ships of 544,
  440 and 330 tons, and a draught of the 544 (Plate 21). Steel's text calls the smallest 350 tons,
  well proved in the trade, with several built from her draught. The table's column reads 330;
  the page's image settles which. Cooke's barque of 1829 is in `docs/references/images/` as a
  check for the eye.
- **What moves with her:** "a ship" and "a merchantman", the free merchant scenario, the traffic
  by nation, and a convoy that looks like one. Those move pinned days, so they come in a hash of
  their own after the hull.

### 2. The Falmouth packet

**What she was.** The Post Office's own express. From 1793 the Falmouth packets were built to one
pattern: 179 tons, 28 men and boys, four 4-pounders, and two 6-pounders as chasers (Norway 1895,
ch. III, pp. 37-38, checked). They were not the King's ships, nor quite anyone's. The Post Office
hired them from their commanders, who were often the face of a syndicate ashore (pp. 15, 30).

**What she looked like.** Small and sharp, little more than half the tonnage of our merchant brig,
and some of them with three masts where you would expect two. *Windsor Castle* had her mizzenmast
carried away in 1807 (James vol. 4 pp. 266-268, held), so she had three. A plan of an unnamed 78-foot
three-masted packet of about 1790 survives at Greenwich (MSA0288, checked). Its page does not tie
it to Falmouth, and other packets were brigs, so her rig is the first thing to settle.

**What she carried.** The mails, above everything. Then passengers, at 54 guineas to Jamaica in
1807, and gold and silver home: over a million dollars landed at Falmouth in a year (pp. 9-11).
Her people traded on their own account, in goods that were not always declared.

**Her orders.** Run while she could; fight when she could not; and when she could fight no more,
sink the mails before she struck (p. 38). So she wins by arriving. Her best guns point aft.

**What that plays like.** You leave Carrick Road with the mails and a following wind, carrying
sail a merchantman would have in. Every strange sail is to be avoided, friends included. A
privateer makes you out at noon. You have until dark, two stern guns, and a decision that gets
nearer all afternoon: when does the mail go over the side? Three fights to build from, all in
James (held):

- **1793, *Antelope*** (vol. 1 pp. 122-124). Fever had killed four of her people, the second mate
  among them, and left 21 fit. The privateer rowed up in a calm, and her first broadside killed the
  captain and shot the first mate through the body. The boatswain, Pasco, took command. When the
  privateer had had enough and tried to sheer off, he ran aloft, lashed her yard to the
  *Antelope*'s own fore shrouds, and took her.
- **1807, *Windsor Castle*** (vol. 4 pp. 266-268). Twenty-eight men and boys against ninety-two.
  Some of the crew were told off to shift the mails, or cut them away if she was taken. Then one
  carronade, loaded with grape, canister and a hundred musket balls, and the acting captain and
  five men onto the schooner's deck.
- **1814, *Duke of Marlborough*** (vol. 6 pp. 142-144), a brig. A British sloop took her for a
  captured merchantman, and she took the sloop for an American privateer. Her signal flags were
  half the proper size, and nobody aboard but the gunner knew a blue light from a false fire. They
  fought until she was nearly sinking.

**Where she can sail now.** Lisbon, Corunna, Gibraltar, the Mediterranean, and the first leg of the
long runs as far as Madeira: the game has all those ports. The West Indies, New York, Halifax and
Brazil wait for the Atlantic.

**Sources.** Norway 1895 and James, above; Steel 1805 has a packet's column in the scantling
tables (its tonnage to be read from the page's image). To find: Pawlyn's *The Falmouth Packets
1689-1851*, which is said to print a standard packet's plan (p. 65), and the Falmouth museum.

### 3. The French frigate

The enemy's proper ship. The *Hébé* of 1782, by Sané: an 18-pounder frigate, larger than our 36.

- **Why her:** the British took her, drew her, and built their *Leda* class on her model. One hull
  serves both navies, at two dates.
- **Sources.** Her lines and profile as captured are at Greenwich (ZAZ2585, 1783, checked). Her
  dimensions, guns and people: the owner's Winfield for the British side (owner's book); a French
  volume by the same hand exists (memory). James for her kind's fights.
- **What moves with her:** every French frigate in the world, which today is the *Amazon* in
  other colours.

### 4. The East Indiaman

The richest thing afloat: 1,257 tons, two decks, guns enough to look like a ship of the line and
not enough men to fight like one.

- **What is new to sail:** size without a navy crew, and bluff. In February 1804 Commodore Dance
  formed sixteen of them in line of battle and turned back a French 74 and her squadron (James
  vol. 3 pp. 249-251 and after, held).
- **Sources.** The best of the six. Steel 1805 gives the whole draught of the 1,257-ton ship
  (Plate 20) and the scantlings of three sizes (held).
- **Her captain's rules are written already** and proved on the merchant brig's hull.

### 5. *Speedy*

Fourteen 4-pounders and more nerve than any ship of her size, from the owner's list of 2026-09-29.

- **Why now:** she is the cheapest of the six, a small brig by the rules that made *Harpy*, and
  package 90's xebec gives us the right kind of enemy.
- **Sources.** Three draughts at Greenwich, shared with her sister *Flirt* (ZAZ4631 to ZAZ4633,
  checked); about 208 tons, 78 ft 3 in on deck. The fight of 6 May 1801: James vol. 3 pp. 132-134
  (held). Winfield's entry: owner's book.
- **One thing to know first:** *Gamo* was a xebec of 32 guns and 319 men. Ours, *Liebre*, has
  eighteen 8-pounders and 113 men, against *Speedy*'s fourteen 4-pounders. She can stand as a lesser
  *Gamo*, or the fight can wait for a bigger xebec.

### 6. The galiot

The neutral's ship, Dutch, Danish or Prussian: bluff at both ends, two masts of very different
heights, a big gaff sail and square topsails on the main.

- **Why her:** the one rig of this coast the game lacks, and a hull whose colours are always in
  question. Is she what her papers say?
- **No new engine work, if we choose her size.** I had said her leeboards would need it. One
  history (*Shipbuilding from its Beginnings* vol. 1 p. 74, checked) says the small koffs, her near
  cousins, carried them and the large ones did not. A seagoing galiot of 160 tons or more should
  need none, which is to be confirmed for her own kind.
- **Galiot or ketch?** I would build the galiot. The ketch is nearly the same rig on another
  hull, so she can follow cheaply.
- **Sources.** The thinnest of the six. Rig: Steel 1794 on the galliot and the ketch, Fincham's
  rules for ketches, Röding's articles (all held). Hull: Chapman's plates of 1768 are the place to
  look, and have not been opened for her.

## Order and size

| | Ship | Size of the work | Why there |
|---|---|---|---|
| 1 | Merchantman and barque | middling | The biggest gap, good sources, and everything else protects or hunts her |
| 2 | Falmouth packet | middling | The home port's own ship. Her rig and plan are the reading to do first |
| 3 | *Speedy* | small | A brig by rules we have. A short rest between larger hulls |
| 4 | French frigate | middling | A known kind of ship, with drawn lines |
| 5 | East Indiaman | large | Two decks and a new body, but the best sources |
| 6 | Galiot | middling | Last, since her sources are thinnest |

- **Each is one ship, one hash,** by package 90's method: the reading, a design with its questions
  put to the owner, then the build in its own session, then the gate. Two at a time at most.
- **A change to what sails in the world** (the traffic, the words, the scenarios) is a hash apart
  from its hull, since it moves pinned days.
- **The new view draws each from her file,** so every hull wants its stern, head and openings
  filed as the view's plan asks. Better done once, after that plan is settled.
- **Nothing here asks for a change to the physics.**

## What stays out

- **Gunboats and galleys:** they wait until sweeps can be worked.
- **A bigger xebec,** unless the owner wants *Gamo* herself.
- **The Atlantic runs** of the packet and the West Indiaman: the chart's work, not the ships'.
- **Already waiting ahead of this:** the fishing tartane, and the polacre's and the xebec's gates.

## Questions for the owner, when the time comes

1. **The order above?** The packet could go first, if she is the one you most want to sail.
2. ***Gamo*:** our xebec as a lesser *Gamo* (my pick, to begin), or a larger xebec for the fight?
3. **The galiot's colours:** Danish, Dutch or Prussian first? (Danish is my pick: the game already
   draws Danes, in brigs.)

## Sources read for this page

- **Held:** Steel 1805 (p. 181, on the ships drawn, and the scantling tables); James 1837 vols. 1,
  3, 4 and 6; the game's own files named above.
- **Checked online, 11 December 2026:**
  - Norway, *History of the Post-Office Packet Service* (1895):
    <https://www.gutenberg.org/cache/epub/59310/pg59310-images.html>, chapters I to V and VIII to
    X in part. The chapters on 1812 are not read.
  - Royal Museums Greenwich: the packet <https://www.rmg.co.uk/collections/objects/rmgc-object-550713>;
    *Hébé* <https://www.rmg.co.uk/collections/objects/rmgc-object-82376>; *Speedy* and *Flirt*
    <https://www.rmg.co.uk/collections/objects/rmgc-object-84422> and the two after it.
  - *Shipbuilding from its Beginnings*, vol. 1:
    <https://www.gutenberg.org/cache/epub/74360/pg74360-images.html>, on the galliot and the koff.
  - Wikipedia for *Speedy*'s tonnage and length, and for the *Leda* class taking *Hébé* as its
    model: pointers only, to be replaced by Winfield.
