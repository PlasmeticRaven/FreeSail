# A page for the owner: each boat her own thing, a boat as her own vessel, and who is saved when a ship founders

Written by package 151's builder at the lead's asking, 1 January 2027, on the owner's three answers of 31 December ("Booked with every boat of a ship being usable as it's own thing."; "Maybe, but moreso perhaps just the ability to make a boat as it's own vessel distinct from a parent ship would cover almost everything of this?"; "Yes."). NOTHING HERE IS BUILT. The figures in part C are the builder's judgements and from no source: each is the owner's to set.

## What the game knows today

Read in the trunk's code; not tried beyond what the mends of carried faults 541 and 514 tried.

- A ship's file lists every boat she carries, each with its id, kind, name, length, oars, crew and tons (the frigate: launch, barge, cutters, jolly boat); only some have a file of their own to be made a hull from.
- A ship has ONE record of "her boat": away or not, on what errand, who is in her, lost or not, and which of her boats it stands for. The errands always send the largest. So one boat can be out at a time, one boat lost is "the boat lost" until the yard, and the orders that name another (`hoist out the cutter`) are refused by design.
- A boat MANNED is already a vessel and a hull of the world (her name "the Raven's launch", her own coxswain, the lug, the oars, the helm; the senior held station in her commands). But every helper asks for her parent ship, and her loss is written on her parent's one record.

## A. Each of her boats her own thing, in four steps, cheapest first

- **A1. One record a boat, and no change a player can see.** A record for each boat of the ship's file, with "the boat spoken of" kept so that every present reader holds. A save of before has its one record put under the boat it names. Two readers, one on the saves.
- **A2. The orders that name a boat act on that boat:** `hoist out the cutter`, `veer the jolly boat astern`, `cut the cutter adrift`, `go to the barge`, `send the cutter to ...`, `tow her with the cutter`. Two older tests change, old beside new, on the owner's word of 31 December; "the boat" unnamed stays the launch.
- **A3. What the deck is told:** `the boats` names each and where she is (on the booms, astern, in tow, away to the Cygnet with Mr Gray, lost); the leave's words name the boat.
- **A4. Two away at once:** an errand in each, each manned from the muster by her file's crew, refused where the hands cannot be spared; a boat lost is that boat lost.

What it costs: A1 is the large one (every reader of the one record); A2 to A4 are each small on it.

## B. A boat as her own vessel, with no parent ship

The same work as A seen from the other side at ONE point, and otherwise its own.

- **B1 (shared with A, with the people's loads between ships, and with the lost boat): a boat's hull stands without a parent.** Every helper that asks "whose boat" takes "nobody's" for an answer: her name her own or "a boat"; no tow and no `come alongside` of a ship she has not; the people's lists say "in a boat".
- **B2. The making:** the director's `ship:` form, and a scenario's ship, take a boat's file as they take a ship's ("a launch at <place>, with Mr Gill and four hands"): no new form, a new kind for the form that is there; the lookout already says "a boat". The persons named are in her; the senior commands her, or her coxswain.
- **B3. Dealing with her:** the boat's order takes a boat's hull for its target (today it asks for a ship with a captain of her own to receive it): `send the boat to the boat bearing NE for her people`. Taking a found boat aboard and making her ours: one line, not built.

B1 is the step; B2 and B3 are each a day on it.

## C. Who is saved when a ship founders: a proposal in plain words, for a yes or a no

1. She does not go in a minute. From "the water has beaten the pumps" she swims a time that the sea decides: about half an hour in a calm or a moderate sea, ten minutes in a rough one.
2. Her boats that swim take her people: every boat of her file that is not lost, stove or away. A boat holds her file's crew and half as many again (the launch of eleven holds sixteen or seventeen).
3. Who goes in them, in this order, until the boats are full: the sick and wounded; people who are not of her company (visitors, passengers, prisoners, our own people aboard her); her company; her officers; her captain last.
4. In a sea a boat cannot live in, that boat does not get away; where none of hers can, all in her are lost, but those a ship's boat took off before. The bound is the one the swamping uses, asked of each boat by her size: a boat under 20 feet cannot live in a heavy sea, and a bigger one cannot in a very heavy one. (This line was changed by the lead on 1 January 2027, after the owner's approval of the same day, and the owner was told and may turn it. It read: "In a sea no boat can work in (the bound the tow and the swamping already use) no boat gets away". The bound it named became one by the boat's size with carried fault 222, built to the owner's answer of 23 December; so in a heavy sea a boat of 20 feet or more now gets away, where by the old wording none did.)
5. A ship lying within a boat's pull may take them off for as long as she swims, load by load; whoever is not off when she goes is in her boats by 2 and 3, or lost by 4.
6. Her boats are then boats of their own on the sea (part B): seen as "a boat", pulling for the nearest ship in sight, else the nearest land; they last two days in a moderate sea. A model that holds a station in her is told his ship is lost, which boat he is in and who is with him.
7. Those lost are lost by name: each deck that had a man in her is told who.

It stands on B1.

## The figures that are the owner's to set

Half an hour afloat in a calm or moderate sea; ten minutes in a rough one; a boat holding her crew and half as many again; two days that a boat lasts in a moderate sea; the order of who goes into the boats.

## The owner's answer (1 January 2027, 01:34 UTC), word for word

> The "saved when a ship founders" figures are approved. My one check is this: if a player or station ends up aboard a boat from being sunk, can they actually control that boat? Secondary and tertiary to that are two things: can a crewed boat properly land at a quay reliably, and can we ensure each ship has at least one functioning boat hull, preferably making the implementation for any boat to be launched as a hull at the same time to avoid a double implementation. And, thinking of it, quaternary to that, it used to be so that the boat was shown in the viewer when crewed, and crewed boats are shown as a sort of stand-in now, but the player's view does not follow the boat or update when he is in it, and I believe it does not show the lug sail, though I cannot confirm.

So part C and its figures are APPROVED, and four checks are the owner's, in the owner's order. What the lead read in the trunk's code the same hour (read, not played):

1. **Can a player or a station aboard a boat from a sunk ship control her?** Today a held station in ITS OWN SHIP's boat commands her and the player's words in the launch are the player's (`tests/test_boat_command.py`, truths 7-1133 to 7-1137): step the mast, set the lug, pull for a ship, a sail, a point or the quay, come alongside. But "a held station of another ship carried in her commands nothing" is held by a test, and every boat asks for her parent ship: so after her ship is gone the answer today is NO for a visitor and unknown for her own people. It is the first requirement of the build: whoever is senior in a boat of a ship that is gone commands her, a held station or the player before her coxswain, and is told so.
2. **Can a crewed boat land at a quay reliably?** `pull for the quay` finds the nearest port within twelve miles, steers a straight bearing for the port's shore mark and stops within a cable of it ("Alongside the quay at <port>; the oars tossed and laid in."); one test holds one port. It does not steer round land that lies between, it knows no shore that is not a port, and the lead found no test of many ports. To be tried at every port, and mended where it fails.
3. **Has each ship at least one boat that can be a hull?** NO. Five boat files exist (two launches, two cutters, a yawl) and a boat with no file of her own cannot be manned ("has no file of her own to be a vessel by"). Ten classes have no such boat at all: the seventy-four, the sixty-four, the three-decker, the razee, the twenty-gun corvette, the hermaphrodite brig, the privateer schooner, the topsail schooner, the bilander and the smack; the frigate has two of six. The owner's preference is the build's rule: ONE implementation by which any boat of any ship's file can be launched as a hull (a boat's file made for each kind and length by the ships' own tool), not a second road.
4. **The viewer.** The page's code says that where the followed hull is "a boat under oars" both views are put away and nothing is drawn, which agrees with what the owner saw; whether the lug is drawn, and how another ship's manned boat is drawn, the lead has not read. The ships session's, to be tried on the owner's PC.

## The third and fourth checks, tried by the ships session on the owner's PC (1 January 2027, 01:51 UTC; nothing built)

**The fourth, the viewer** (a game of its own, the lesson off Falmouth, the WebGL view):

1. In one's own manned boat NOTHING is drawn: an empty pane, and by her name "a boat under oars, with no rig to draw"; the same with the mast stepped and the lug set and drawing. The map goes on, and is the boat's. The cause is one rule: the server gives "undrawn" for any boat (`ship_drawing` in `freesail/ui/server.py`, package 109's step 4); three tests hold the words.
2. With that rule lifted in its own process alone, it works: the view follows the boat, the lug is drawn set, her own ship lies beside her, no error on the page. So the owner's check is a small piece and not a new view.
3. What is still wrong with her then: no men; (CORRECTED by the ships session at 02:08 UTC: it had said here that the WebGL view draws no oars, and that was wrong: its launch lay idle with her oars in; with `out oars` and `give way` all ten are drawn, pulling, in one's own boat; what is true is that ANOTHER ship's boat shows none, her oars not being in what the page is sent of a ship in sight); no thwarts or bottom boards, and the sea shows inside her; her ensign flies in the air astern with no staff; `from the deck` stands on "her forecastle" and looks straight into the lug.
4. Another ship's manned boat IS drawn, by the same model: her lug is drawn when set (the owner could not confirm it: it is), her mast gone when unstepped; the same wants as in 3, and the foot of her mast shows below her keel; her oars are not in what the page is sent of a ship in sight.
5. Beside it: in the launch the page's "Where you are" says "you are on the quarterdeck".

Not tried: by night, in a sea, the older view, and what a model is shown from a boat.

**The third, a hull for every boat:** 44 boats in the ships' files have no file, 24 when told apart by kind, length and oars; ten classes have none at all. `man_boat` refuses on the missing file alone, before the tests every boat has, so a file is enough for the one road. The ships' tool has five patterns, each a row, with length, depth, draught, weight, oars, mast and lug given by hand and breadth and speed by rule from the length. What it takes: those by rule too, by kind and length, fitted to the five (the lug is 0.20 to 0.21 of the length squared in the two cutters, 0.23 to 0.26 in the launches and the yawl), each marked a judgement as now; then a file for each of the 24, and the ships' lists naming them. To weigh: a boat with no file tows by a stand-in today and would tow by her own oars after, so pinned days with a tow in those ten classes may move; not measured.

**Part (a) of the viewer's piece is built by the ships session and not yet named (02:09 UTC; 9b6955b15 on `claude/ships-boat-view`, above the roll):** the rule is lifted; the view follows the boat, her lug drawn when set and not before; "where you are" is "in the Amazon's launch", for the page, for a model's sample and for the refusals alike. Tried before naming: by night (drawn, her sail dark, her ship beyond her); heeled eleven degrees in twenty knots; in waves of half a metre and of one with a swell of one and a half (she rises and rolls; no pitch, as for every hull; her ends leave the water at times); what a seated model is shown from a boat (until now "She is not drawn: a boat under oars, with no rig to draw"; now the picture from off her, from her deck, and focused on the frigate, by day and by night). Part (b) is begun: her boards and thwarts, her ensign's staff, her mast's foot, the stand in her stern sheets, and another boat's oars sent.

**The third check is built by the ships session and not yet named (02:40 UTC; 8ccd6ec68 on `claude/ships-boat-files`, above the trunk):** one rule in the ships' tool gives every boat on a ship's list her file by kind, length and oars (depth, draught and mast on the straight line by length through the patterns of her family; weight and lug by the power of the length; each marked a judgement); twenty-two new files; the five existing patterns generated again and found the same byte for byte; no line of the game's own code changed: the road is the one `man_boat` already takes. Played: every boat of all twenty-one ships' files manned in her turn by order, pulled away at 2.9 to 4.0 knots, and hoisted in again. Measured, and more than was thought: `tow her with the boat` was REFUSED in all ten classes that had no boat's file, so they could not be moved in a calm at all; after twenty-five minutes of calm they now make: the bilander 1.06 knots, the smack 1.02, the two schooners 0.93, the corvette 0.83, the hermaphrodite brig 0.80, the razee 0.49, the sixty-four 0.45, the seventy-four 0.39, the three-decker 0.25; the frigate 0.66, as she was. Still owed before it is named: the pinned days with a tow or a boat in those classes, old beside new.
