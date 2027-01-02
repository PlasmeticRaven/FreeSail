# The frigate's trial of a richer view: the plan of its steps, and its pictures

Package 135, the owner's V-g50 (and V-g53, V-g62, V-g73 to V-g76 of
`docs/design/Decisions-Package90-2026-11.md` on the ships session's branch). One ship, the 36-gun
frigate (the *Amazon*, 1795), taken as far as it goes step by step and judged beside today's
before any other ship is touched. Branch `pkg-135-frigate`, above the trunk of 1 January 2027 with
the boat's view (978512eeb) under it. Steps 1 to 3 are named at **3feaec1bd** and
joined with a ship's own sweeps at 0a9fe775c; step 4 is above that, on `pkg-135-rooms`.

**The slow tests on 3feaec1bd itself,** of the suite's 1,951 (GitHub's run is of the fast tier):
711 were run on the builder's machine. Of the 240 in the 59 files that meet the view, the ships'
files and the saves, none failed, and one, a pace test, was skipped beside the others. Of the 364
in `test_known_truths`, `test_knowledge`, `test_captain_away`, `test_captain_trials`,
`test_prize_home`, `test_gained_since_october`, `test_boat_files`, `test_parity`, `test_server`
and `test_world`, one failed: truth 7-284, whose bounds are counts of Python 3.11's and which
refuses any other, and that machine has 3.13. The 107 in the other files that read a ship's file
or the clock all passed. **The other 1,240, in 93 files, were not run on it.** They are the
handling, the anchor, the prizes, the captains' trials, the lateen craft, and some of the saves
and replays. The three steps change no force and no order; of the engine they touch how a ship's
file and a save are read (`ship/schema.py`, `core/replay.py`).

What the owner asked of it, and what this plan is held to: "a consistent visual style rather than
aiming for incredible fine detailing and texture work"; "Windows and lighting will play a big
role"; and that nothing which moves in life stops moving for a look (V-g53).

## The pictures

**The second, of 1 January, with the braced sails lying right on the shrouds:**

![Six places, the trunk's beside step 1](pictures/package135-frigate/step1-second.webp)

Left, the trunk's; right, the same eye, sun, sails and braces with step 1. The same four places as
the first, one from to leeward, and one from her quarterdeck looking up. Drawn by the page's own
code in a browser, with no texture and no picture laid on: plain shapes in the view's own colours,
lit and shadowed by the sun the game serves. The shrouds' shadows on her sails and deck are the
same sun's.

The first, which the owner saw ("Big change, and it looks fantastic!", V-g77: so the style of the
rigging is settled): [step1-first.webp](pictures/package135-frigate/step1-first.webp).

## Step 1: her standing rigging and her tops

**The counts have sources, and two that know nothing of each other agree.** Her file says nine
shrouds a side on the fore and main masts and six on the mizzen. Steel's table of 1794 for a
36-gun ship gives three pair of topmast backstays. Nine and three are the twelve deadeyes her own
draught at Greenwich shows on the fore channel; on the mizzen it shows her six with two backstays
abaft; and the thirteenth it shows on the main is taken for a topgallant backstay (judgement)
(`docs/design/ships-design/pages-zaz2587.md` §5.7).

| Part | Where it comes from | Built |
|---|---|---|
| Channels, deadeyes, lanyards | her draught for their places; Steel 1805: each chain in its shroud's own line, and none across a port. The Greenwich model of about 1801 shows the same bunching between ports | yes |
| Lower shrouds, futtock staves, catharpins | Steel 1794: the stave as far below the trestle-trees as the cap is above them | yes |
| Ratlines | Steel 1794: thirteen inches asunder, the first and last shroud left out of the top six and the bottom six | yes |
| Tops: the boards, the square hole, the rim, the rail abaft | the top's size is her file's; the hole, the rim and the four stanchions Steel's | yes; the timbers on the boards to come |
| Topmast shrouds and futtock shrouds | Steel: four pair, their plates in the top's sides, rattled throughout | yes |
| Trestle-trees, cross-trees, cheeks, caps | Steel for the lower; the topmast's are judgement | yes, plain |
| Topgallant shrouds, backstays | Steel; the topgallant's judgement | yes |
| Stays | the lines her own sails are hanked to, as the view has them | yes; their hearts and collars to come |
| The doublings | each topmast stands before the lower mast's head and down to its heel in the top; the jib boom lies on the bowsprit | yes |
| Bobstays, the bowsprit's shrouds | her file has the bobstay; their leads judgement | yes |
| Spars as thick as they are, from every eye | today only from her deck; from the orbit her masts are drawn a quarter of their breadth | yes; their taper to come |

**The lee shrouds and the braced sail, done.** In the first picture the lee half of a course
passed through the lee shrouds. Now the cloth lies over them, and over the lee backstays and the
top's fore edge, in one smooth bulge; its head stays on its yard and its clews where they are.
Counted over eleven braces from square to the sharpest her file allows, both tacks, drawing and
aback: as many as 92 of her shrouds and backstays went through her square sails before, and **none
does now**. The yard keeps its whole swing (V-g53): where a yard braced right up bears on a lee
backstay, the backstay goes round the yard, as in life, and the yard is not stopped.

**Built with it:** her channels are in her own file by the generator, and no other ship's file
changes by a byte; a gang of shrouds or a stay that is parted in the game is drawn parted, and a
mast that is gone takes its rigging with it; the harbour's settings have a switch for it, and a
page's address `&rigging=0`; the models' pictures have it too.

**A model captain's eye leans.** With her shrouds drawn, a ship two miles off could lie whole behind
one of them, and the model was told that its own ship's gear was in the way: true of the picture,
and false of a person, who moves their head. Its eye now leans, 15 cm at a time and 60 at the most,
to where the most of the ships in the frame stand clear of every rope. **The player's own view does
not lean by itself**: a far sail can be lost behind a shroud there until they turn or she moves. A
key to lean by would mend it, if the owner wants one.

**The small things of step 1, built.** Her spars taper as Steel has them (1794, volume 1, "The
Practice of Mastmaking"): a yard's arms are three sevenths of its slings, a lower mast's head five
eighths of its partners, and every quarter between by his figures. Each top has the timbers of a
ship of war's, four a side, seven round the fore part and six aft, running from the rim to nothing
at the square hole. The fore and the main stays are set up with their hearts and laniards; the
mizzen's has none, since it went through a thimble on the main mast. The pointer has words for all
of it, for her channels, and for what is under her decks. And the thin light at the stem, under
the forecastle, was the sky seen through the sharp angle of her bows: her stem's apron stands
across it now, as it did in life. Its own tests are `tests/test_rigging.py`.

**A small thing to know.** Her file slings the lower yards close under the tops (the main yard
0.65 m below), where a yard hung lower in life. Braced sharp, the yard then stands where the lee
futtock shrouds are, so those it has swung past are left out. To put it right would move the yard
in her file, which the sailing reads; it is not done.

**One thing it moves.** So that the topmast can stand before the lower mast's head, as it must for
a cap and a top to be right, each lower mast is drawn about half a metre farther aft than today.
It is the drawing alone: nothing of how she sails, and no yard, sail or gun, moves.

## Step 2: what is under her decks, and light in the shadows

**First in it, by the owner's two notes of 1 January: the walls and the ports** (V-g78: "some
parts of the ship have bulkheads where there would be none, which blocks some of the nice open
lower decks/overhangs"; V-g79: "would it be possible to make the gun ports see-through when open
onto an actual deck or open space?"). On the frigate first; the other four ships with such walls
after the owner has seen her.

1. **The walls come down: built.** At the quarterdeck's break and the forecastle's after end,
   where the view closed her, one sees the upper deck run on under the deck above, its beams, and
   her side from within. Aft stands the cabin's own bulkhead by her plan (ZAZ2564, and ZAZ2561
   agrees): one plain wall between her second and third ports from aft. What walls she has is now
   in her file (`bulkheads_m`), and a ship whose file says nothing of it is drawn as she was.
2. **An open port is a hole in her side: built**, wherever there is something true behind it:
   through a quarterdeck port the sky and the sea, through a gun-deck port the deck within, and
   daylight from within looking out. The cut shows the side's thickness: a sill, a top, two cheeks
   and the frame about them. A shut lid stays shut. The captain's rooms, abaft the cabin wall, are
   not drawn yet, so their two ports a side stay dark until they are.
3. **A model's picture has all of it**, being drawn by the same code. **The plain view keeps its
   walls**, and this is why: it is painted piece over piece from the farthest, which has no place
   for a space inside her, and its eye is level with the sea, from where little under a deck is
   seen.

![The walls, before and after](pictures/package135-frigate/step2-walls.webp)

That picture was the first, under the old flat light. Three things seen in it are mended. **The
mainmast** comes up through the quarterdeck, 0.4 m abaft its break, by her own profile (ZAZ2561);
the deck is now carried past it, and every mast has its coat of tarred canvas where it passes a
deck. **Two dark sticks in the air** were the mizzen's stays, led to the main mast's foot and so
down through the quarterdeck: they are made fast at the deck. **Two bars under the forecastle**
were her lower studding-sail booms, drawn from her middle line outward: they begin at her side, by
the fore channels, where they hinge. Her **carriages are red** in the game, as the guns' session
made them; the tool that took that picture had not told the page so.

The guns' session's branch (367862b45) is taken in; the port's own face is this branch's from here.

**Then the light: built.** Before, a face out of the sun took one flat colour whatever way it
looked, and a deck under a beam was as light as a deck in the open.

4. **The sky's light has a direction.** A face that looks up takes the sky's, one that looks down
   takes what the sea and the deck throw back, and the side toward the bright half of the sky is
   lighter than the other. So a hull in shade keeps its shape.
5. **How much sky a place can see.** Her own hull, decks, guns and masts are drawn into six small
   maps, from overhead and from five ways about the sky, and each point asks which of those it can
   see. The deck goes dark by degrees under the quarterdeck, the forecastle, a gun and the foot of
   a bulwark, and lighter by an open port. What light is left under a deck comes from the ports
   and the deck's open end, so the guns there keep their shape. Her sails are left out of it:
   cloth lets light through, and it swings.

The maps are drawn again only when something solid of her has moved, as a gun run in: not when she
heels, turns or trims a sail. An open deck out of the sun is as light as it was, within a
twentieth; the strength of the rest is judgement, by eye, and easily moved. It has a switch of its
own in the harbour's settings (*the sky's light in her shadows*) and in a page's address
(`&sky=0`). **The other ships in sight keep the old light for now**, a frigate among them: theirs
would be six maps each.

![The same places with the ports open and the light in, and her side from off the
beam](pictures/package135-frigate/step2-light.webp)

Its tests are `tests/test_inside.py`. **Left in step 2:** the rooms abaft the cabin wall, which come
with her deck; the mark to reach for them is still the photograph of the *Hermione*'s gun deck.

## Step 3: where she meets the water: built

By her true way through the water, her leeway and her heel, by the waves the game serves, and by
the way she has come. **One thing new is served, and nothing that gives her place**: the last 340 m
of her road through the water, in metres about herself (`wake`, below). A test holds that a
snapshot with no place in it is drawn the same.

1. **The bow wave.** A crest thrown from her stem that stands farther off her side as it goes aft,
   and breaks on its outer face while it is young, with a strip of broken water along her side
   behind it; then the hollow and the next crest along her, as far apart as waves are that keep pace
   with her (2 pi v^2 / g: 4 m at five knots, 11 at eight, 20 at eleven). It grows as the square of
   her way, and is nothing when she lies still. It stands higher on the side she presses on, by her
   heel and her leeway. The water meets her where it truly reaches, heeled and up her flare, and not
   along the line she would have upright.
2. **The wake**, softened by the owner's word (V-g84: "Soften the wake"). A slick, narrower than she
   is and with no straight side to it, where the small waves are beaten flat; broken and bubbling at
   her counter, and for a while in patches along its edges; then smooth, with streaks of foam lying
   along it. The waves that follow her cross it, and its two arms stand at the angle every ship's
   have in deep water. It lies along the way she has really come: it bends when she turns, and lies
   to windward as she makes leeway. Foam and streaks lie still in the water as she goes by them, and
   they age though she stops.
   **All the white goes by her speed**: next to none at three knots, clear at eight, strong at
   eleven; and the brightest of it is at her bow.
3. **The wet side.** Darker as high as the water has lately come, by the sea's height, her roll and
   her bow wave, and giving back a little of the sky at a glancing angle. It shows least of the
   three, since her lowest strakes are near black already.

![The wake as first shown and as softened, and her at three knots and at
eleven](pictures/package135-frigate/step3-softer.webp)

(`step3-water.webp`, beside it, has her as she is on the trunk against the first drawing.)

**The way she has come is the game's to keep, not the page's** (the view's reader, 2 January). Each
page kept it for itself at first, from when it began to look. A model's picture is drawn by a page
that has watched nothing, so its wake was dead straight astern in the middle of a wear, as it was
on the player's page opened just after a turn. Now:

- **The game keeps it,** a point every five metres for the last 340, by her headway and her leeway
  each second (`freesail/physics/her_wake.py`): through a wear it is within a metre of her own
  track. It is kept beside the World and **in no save**, and nothing of the game reads it.
- **It is served with her,** as the snapshot's `wake`: where each point lies from her, how long ago
  she was there, and her speed there. It is through the water, so it says nothing of the stream;
  and it is served for the ship the snapshot is of and for no other, whose past course is nobody's
  to know by it.
- **It can make no two runs of a game differ:** the World's second writes it, the snapshot alone
  reads it, and its key is the ship herself and not her name, so that a World or a ship copied, or
  read from a checkpoint, and a second World in the same process have ships of their own and
  begin roads of their own. A test holds the same logs, save, motion and checkpoint with the call in
  the second as without, and a checkpoint's bytes the same with the map full and empty.
- **Aboard another ship than the frigate a model is served no road of hers,** in its snapshot or in
  its picture: a brig's captain near her has none at all, and a second frigate's has her own alone.
- **The page keeps nothing** and reckons her wake from her snapshot alone, so that a page that has
  watched her for an hour, one just opened and a model's picture draw the same one. A test holds
  the model's picture to a page that has watched her, and both to her own track, at 40, 80 and 120
  seconds of a wear.
- **Where the way she came is not known** (a game just loaded, or a ship at far detail until this
  moment), the water is drawn along her side, and astern of her no farther than a straight line is
  sure of: 26 m from her middle, a little past her stern, where in her wear and in her tack it is
  still within half her breadth of her road. From there it grows as she goes on, and its end dies
  away and is not cut off.

![A model's picture forty seconds into a wear, as it was and as it
is](pictures/package135-frigate/step3-wear.webp)

**How it is drawn.** Her road and the water along her side are drawn, five times a second, into
two small maps seen from over her: how high she raises the water, how much foam is on it, and how
smooth she leaves it. The
orbit's and the deck's sea reads them as it reads its waves, so that her wave stands on the sea's
own, hides what is behind it, and takes the light and her shadow with it. The fixed view from off
her has a flat band for a sea and shows her wet side alone; so does a browser whose card cannot
draw into a map of heights. The reckoning is `client/water.js`, its tests `tests/test_her_wake.py`,
its switch *her bow wave, her wake and her wet side* in the harbour, and `&wake=0` in a page's
address.

**What is judged by eye, and easily moved:** the height of the bow wave (nineteen twentieths of the
height water is thrown to by her way, v^2 / 2g, and 1.8 m at the most), the speeds at which the foam
begins and is full (2.3 and 9.7 knots), how fast it ages (the boil in three seconds or so, the edges
in fifteen, the streaks in forty, the slick in two minutes), and how high she is wet. No picture was
used for any of it; the waves' lengths and the wake's angle are the deep water's own law, which the
seaway already goes by.

**What is left out:** the other ships in sight raise no water yet (theirs would need two maps each,
and the way each of them makes); spray; and water on deck.

## Step 4, part A: her great cabin (2 January 2027; the owner's V-g85 to V-g88)

**What the owner asked:** "a cabin interior and view with the stern windows and galleries, to see
how interiors look and work in game", and then "the other interior spaces of the frigate that can
be gone to currently in game", if they are reasonably to be had. This part is the cabin alone. The
other rooms wait for the owner's word on it.

![Six views: aft by day, forward, out of a gallery, in from outside, and two by night](pictures/package135-frigate/step4-cabin.webp)

One game off Cartagena, drawn by the page's own code. In the first view the brig is laid astern by
hand, 300 metres off, to show what the windows show. By night her stern lantern is hoisted.

**How one goes there.** On the page, in the view from her deck, `go to the cabin` puts the eye in
the cabin, standing by the table and looking aft to the windows. Dragging looks round. The wheel
takes a step toward what is looked at, and back: to a window's glass, into a quarter gallery, into
the coach or the captain's bed place. Walls, tables and lockers stop it. The glass has a way of
its own there (the owner's V-g89): a button beside the view's, "the glass", and the key t. While
it is up the wheel is its power, as on deck, and it is put to the pane of the window looked at,
between its bars. The same, or a double-click, puts it down, and he stands where he stood. Another
double-click goes back to the table, and `come on deck` to the deck. She heels and rolls about it
as she does about the deck's eye.

**What is there, and how it is known:**

| | |
|---|---|
| The cabin's wall, the coach and the bed place before it, a pair of doors a side in each wall | her own upper deck's plan, ZAZ2564, which names the three rooms: the coach to larboard with the mizzen mast in it, the bed place to starboard |
| Five stern windows, and how they rake | her file, as it stood; no sheet of hers shows her stern from astern |
| Two galleries, hollow, three lights to each, the finishing under them | ZAZ2587 and ZAZ2559 |
| The cover over the rudder's head | ZAZ2561 |
| The deck, its rise, and the deck over | her file, as it stood |
| Guns | **none in the great cabin itself: her plan stands two a side before it, in the coach and the bed place,** and there they are |
| Doors half glazed, painted panels, a chequered floor cloth, lockers under the windows, a table with a chart, chairs, a desk, a sideboard, a cot | judgement and taste, after such a cabin as it was described to me with the order; no sheet of hers shows any of it |

Where her plan and her file's ports disagree (the ports stand some 1.8 metres farther forward than
the sheet's), the wall is placed by her hull. The great cabin's shape is then true, and the coach
is the longer for it. What the file had to be told is `cabin_m` in her hull; a game saved before
it is given it from her file, as her walls are. It is drawn and nothing else reads it.

**Through the glass** is what the deck sees looking aft: ships, land, lights, weather, the sea and
her own wake, with nothing left out for being seen from below (V-g88). A test holds it pixel for
pixel. From outside, on the side they look to, one sees in through the same glass at whatever range
(the owner's V-g93: windows that went dark as her ordinary view turned past the beam, and then
"could we try not culling the cabin anywhere in visual range"). By software it costs nothing that
can be told from one run to the next: 37 to 40 ms a frame at the orbit's farthest before, and 40 to
41 after. By night they are the lamp's colour when she shows lights, and dark when she shows
none, near and far alike.

**The light.** By day each corner has its share of the sky from each window and each open port, so
that it falls off forward and under the tables, and the sun itself comes in where it truly would.
By night one lamp over the table. The strength of both is judgement, by eye.

**Cleared for action,** her bulkheads are down in the game, and they are down here: the cabin is
one with the gun deck, its doors, tables and cot struck below. It came cheaply, and is in. The page
asks it of the ship, as `clear for action` leaves her (`stands.bulkheads_down`).

**A model's picture from below** is the same view, since the lead gave its words: see "What a model
is shown below" in part B.

**What it costs,** milliseconds a frame, she alone in the sea, two runs of each in turn. All of it
is drawn by software, on four cores with nothing beside; a card takes a small part of this, and has
not been timed yet. Two runs of the same code differ by as much as 80:

| | Before | With her rooms |
|---|---|---|
| From her deck | 769, 847 | 786, 763 |
| From off her | 574, 598 | 588, 612 |
| In the cabin | | 773, 760 |

Nothing of a room is drawn but for an eye in it or seeing into it. What is always drawn is the
glass, its bars and the galleries' outsides. The rooms are made once, in about a sixth of a
second, when they are first looked into.

**Found in it, and not touched:** her spanker's foot is drawn down through the quarterdeck into
the coach, on the trunk as here. The sails are not this work's: it is kept out of the rooms, and
told.

### Her stern windows: asked, and made larger by the owner's word (V-g92)

![Her stern windows as filed, and as the sheets have them](pictures/package135-frigate/step4-windows-asked.webp)

They look small and high, from within and from astern. Her file has five, 79 cm high over 5.2 m, its
own word for it *judged*. What the sheets say, each opened and read on 2 January 2027 (feet and
metres by her own stations' spacing, ±5%; the *Aigle*'s by her breadth, ±5%):

| Sheet | What it shows of them |
|---|---|
| The *Amazon*'s upper deck, ZAZ2564, and the *Emerald*'s, ZAZ2592 | the stern in plan as one thin curve: no timbers, no lights. Her cabin is 7.1 m broad within at its after end |
| The *Amazon*'s profile, ZAZ2561, and the *Emerald*'s, ZAZ2589 and ZAZ2588 | no sill and no head. The upper counter's knuckle stands some 0.9 m over the gun deck, and the quarterdeck's aftmost beam some 1.05 m over that: the lights lie between. They cannot come down to the lockers, for below the knuckle the stern is the counter, drawn in under her |
| The *Amazon*'s lines, ZAZ2587 and ZAZ2559 | her quarter gallery's lights, which the stern's go on from: 10.0 to 13.2 ft over the water, **0.97 m high**. Her upper counter: 3.04 m at its ends, rounded up to 3.22 m at the middle |
| The *Aigle*, a 36 drawn in 1798, ZAZ2596 | **her stern from astern: five lights, 0.98 m high, over 5.6 m**, each 0.8 m broad, and a blank one in each quarter piece outside them |
| The *Alexandria*, 32, drawn in 1804, ZAZ2594 | eight narrower lights, 0.9 to 1.0 m high, from quarter piece to quarter piece |
| The *Surveillante* (ZAZ2608), the *Hebe* (ZAZ2585), the *Imperieuse* (ZAZ2583), all prizes | seven; five and two arched; six and two |

**So five stands, and 79 cm does not.** The old figure took the counter at its highest, in the
middle, for the foot, and the gallery's top at the side for the head, and so left the round-up out
of the height. By the sheets: `[[3.14, 4.11, 5, 2.8]]` for `[[3.22, 4.01, 5, 2.6]]`, which is 97 cm
over 5.6 m. The owner: "yes, I think enlarge them as suggested." The blank light the *Aigle* has in
each quarter piece is left out. The *Trincomalee*'s and the
*Unicorn*'s cabins were not opened (the server refused more requests); nothing here rests on them.

### The long lines in her wake (the owner's V-g94): answered by a sea

"There are these long lines ... which are totally static and follow the ship, surely they should be
rippling or moving somehow?" From her forecastle, looking aft over her quarter, they are the crests
of her **bow's arm**, far astern: with the arms left out they go. The arms were not touched, and the
owner found the answer: "could those stern waves have been static appearing because there is no sea
in the test scenario?" In `data/scenarios/blockade.yaml`, with a moderate sea, "it looks totally
different in a real sea and I would say much much more believable to me". **The sea and the wake
are judged from now on in a scenario with a sea;** the practice scenario keeps a flat calm.

**One thing was mended on the way,** the waves that follow her square across her road. They go at
her own way and so stand still to her, as in life. But the water goes aft through them, and now a
pattern that lies in the water, as the foam's does, breaks them into lengths and makes them swell
and sink. Five or six are told and then no more. In a calm they are long and smooth; a fresh
breeze's own sea takes half of them, and a gale nearly all. The arms, the bow wave, the foam and the
slick are as they were to the last figure, by the maps of the old shader and the new.

### Part B: her gunroom, her galley and her sick berth (the owner's V-g89)

![The gunroom from both its ends and an officer's cabin; the galley by day and by night; the sick
berth; and what is under her forecastle](pictures/package135-frigate/step4-below.webp)

"I'm happy for the builder to go on with the gunroom, sick berth, and galley." They are
`client/below.js`, made with what the cabin is made with, from two more keys in her file,
`gunroom_m` and `galley_m`. `go to the gunroom`, `go to the galley` and `go to the sick berth` put
the eye there, and the wheel steps in each as in the cabin.

**The gunroom** is by her own plan of the lower deck (ZAZ2563). Four cabins a side open on it, each
by its own door, and a person can step into every one; the words under the view then say whose it
is: the surgeon's, the first lieutenant's, the purser's. Right aft are the bread bins, amidships the
hatch to the fish room with the ladder up through the deck over, and the captain's pantry. The
mizzen is stepped on this deck, and the tiller sweeps under the beams abaft it, so that one stoops
there. **The sheet draws no wall across its fore end.** It is put where the pantry's door says it
was, which opens forward of it. So the clerk, the boatswain, the gunner and the carpenter, whom the
sheet names next before, have their cabins outside it, and those are not drawn. It is on the water's
own level and has no window: lamps burn there by day, and a little day comes down the ladder. There
is nothing to look out by, and so no glass.

**Under her forecastle** stand the stove, the riding bitts, the bowsprit's heel and the manger, by
her plan of the upper deck and her profile (ZAZ2564, ZAZ2561). The fire burns at the stove's fore
end. The sick berth is on no sheet of hers: canvas to starboard, before the stove and by its fire,
three cots forward of a gun and the surgeon's table abaft it (judgement). All of it is open to the
waist, and so is seen from her deck, by day and by night; a model's picture from her deck has it as
the player's has. Cleared for action the fire is out, and the canvas and the cots are struck below.
The glass is there as in the cabin, and goes to an open port.

**Her fore mast stands 2.6 m abaft the sheet's** (pages-zaz2587.md §8, known since), so that it
comes up between the stove and the fore bitts and not before them. Nothing meets for it.

### One deck where a room opens on it (the owner, on walking through it)

![Each place where the two lights met, before and after: the galley, the waist, the quarterdeck, and the cabin cleared for action](pictures/package135-frigate/step4-one-deck.webp)

"Is the difference in deck texture/lighting intended here?" It was not. Her deck and a room of hers
are drawn by two programs, and each had a light of its own: where the galley begins there was a line
ruled across the planks, and another where the cabin does when her walls are down.

**At the line both now ask the same two things,** the day as her deck has it and the light of the
lamps and the fire. So the deck is one to the last figure there, and the room's own light comes in
by degrees behind it: over three metres in the galley, and the whole length of the rooms before
the cabin. The fire and the lanterns go out over the gun deck, the carriages, the bitts and the
beams, and are spent in twelve metres. The guns under the forecastle, which the fire did not light
before, have it too. No door stands open between the coach and the gun deck: that wall's are drawn
shut.

**Found by it, and older:** her wet side (step 3) darkened all of her below its own height, and so
her gun deck and the carriages on it, from the middle line to her lee side, whenever she went down
in a sea. In a flat calm it never showed. The sea now wets her outside and no deck of hers.

**What it costs by software:** the quarterdeck 2 in a hundred, the waist 6, the galley 18 (192 to
227 ms, 916 by 412); the sick berth, the cabin and the orbit nothing that can be told.

### What they cost, and what was mended

**What they cost,** before that. By software, 916 by 412: her deck 147 to 158 ms a frame before
and after, the orbit's usual range 81 to 89 before and 86 to 91 after, which is within the runs'
own difference. In the gunroom 22, since nothing outside it is drawn; in the sick berth 111, in
the galley 182.

**Mended with it:** the mizzen in the captain's coach was three centimetres through, its thickness
taken from the first piece of it that the view draws. It is a mast's breadth now, and a test holds
every mast within her to it.

**Left till they are asked for:** the cockpit (ZAZ2562 names none; it would be the space on her
after platform between the store rooms, judgement), the sail room and the hold.

### What a model is shown below (the lead's nudge 1091)

`ship_view` asked from one of her rooms gives a picture from there, as it does from her deck. **The
words are four new places and no new sentence:** "from her great cabin", "from her gunroom", "from
her galley", "from her sick berth"; so that the line reads "What is seen from her great cabin,
looking astern, at ...". Nothing is hidden but what the hull hides.

- He stands where a player comes in, and steps back from what he looks at as far as the room lets
  him, up to three metres, and not in the way of a door.
- **The glass** is offered where there is a window or an open port to put it to, and what is asked
  for by name is in sight by one or not at all. Of the ships in sight those he sees from there are
  told of and no others, and none of the deck's readings comes with the picture.
- **Any other ship, her hold and the orbit from below** say what they said, to the letter: "She is
  seen from the deck or the boat; you are in the hold: come on deck to see her." A game saved before
  this plays on the same.
- Her shut rooms are drawn in a model's pictures from her deck and from off her too, where the eye
  sees into them by a window or a door, as the player has them (the owner's V-g98 and V-g88).

**Found by it:** two of her gunports under the quarterdeck had lost the upper edge of their frames
at the page since part A, from a game's second moment on. What keeps her sails from hanging inside
the cabin kept those out too, for it was as wide as the cabin at its fore end and her side draws in
abaft it. It follows her side now. The pictures' own test found it, that one state of the game is
one picture whatever was drawn before.

**What a model's picture from off her costs.** GitHub's run of 8709db307 was red on one test, the
picture's 1.5 s (V-g28): 1,774, 2,373 and 1,460 ms, the middle one over it. That test's own number,
measured here on the three trees in turn, six runs of each, ms:

| | Steps 1 to 3 with the sweeps | a9d26c756 | This |
|---|---|---|---|
| A quiet machine | 340 | 330 | 330 |
| Beside four busy programs | 390 | 377 | 383 |

So the rooms do not move it. They add some 80 ms to a painter's first picture from a new side, 380
to 460, while the programs are made that draw what is open under her forecastle. In that run it was
the middle one of the three, on a machine some five times as slow as this.

### Her saves, by each road

Each was opened by its checkpoint and by its journal. The first two are tests (`tests/test_below.py`);
the third was played, 2 January 2027, a game saved by this build in each of the four rooms and
opened by two older ones.

| The save | How it opens |
|---|---|
| Made in a room | He is in the room, the view has him there, and the game goes on as the one played |
| From before the rooms | She has them from her file, he can go below to them, and her log is as it was |
| Made in a room, opened by steps 1 to 3 (3feaec1bd) | By both roads: he is in the same place, no view is drawn from it, and the game goes on to the same log two minutes later |
| The same, opened by the build of 1 January (978512eeb) | By its journal alone: that build says its checkpoint "could not be read", for it has no channels (step 1), and replays it. From the cabin, the gunroom and the galley, the same game. From the sick berth its replay says itself that it parted: that build took a captain who went there for a wounded one ("The command devolves on Mr Pearce, the captain below wounded"), which was mended since, and the rooms have no part in it |

### Her quarter galleries from outside (the owner, 2 January 2027; V-g106)

![From off her quarter, abeam, astern and low under it: as it was, and new](pictures/package135-frigate/galleries.webp)

"Could we also take a look at the external detailing of the quarter galleries on the frigate? It can
be gated basically on taste and references." It was a box. Its shape is now her own draught's,
ZAZ2587, with the figures of `pages-zaz2587.md` §5.6; plain shapes and mouldings, no carving and no
paint.

- **The three lights lean aft** by her stern's own rake over them, 0.39 (the draught 0.36), and both
  rails rise aft with her sheer.
- **Its after end is the stern's quarter piece,** flush with her stern, which runs up by a round to
  her side under the taffrail and down to the counter. Her stern's row of lights goes on into it, by
  a blind one each side, as the *Aigle*'s does (ZAZ2596): seven across from astern.
- **Forward a quarter-piece** brings it round into her side, its edge the draught's S.
- **The roof falls in** to her side by a curve. **Under it** the finishing comes down in three tiers,
  each smaller and with its moulding, to a drop.
- **From within** it is the same shape: the lights lean there too, the glass goes to each, and a
  person steps up into it by the door. The door stands a quarter of a metre farther aft, so that it
  opens on a floor.

Judgement: how far it stands out (0.72 m at its widest, 0.5 m at the stern), how
it comes round in plan, and the blind lights' size.

**Another ship can have it** (V-g106): `client/galleries.js` makes one tier from her file's tier
(`galleries_m`), her stern's line, her sheer and her drawn side, and only the proportions between
are the frigate's draught's. The razee, the 64, the 74 and the three-decker are drawn as they were,
to the pixel.

**And her rails, to take or leave:** the same moulding across her stern, the gallery's two carried
round and one at the counter's knuckle, and along her quarter, one from the gallery's top rail and
one under her own. It was little more, and is drawn by one word, `RAILS` in `client/rooms.js`, which
says no until the owner has looked.

![The new galleries without and with the rails](pictures/package135-frigate/galleries-rails.webp)

### For any other ship: what is general, what her file must say, what is the frigate's alone

"Then we'll probably be clear to try bringing every ship up to the same spec, where possible."
Nothing of that is begun. This is what stands in its way, by the files as they are today.

**General already: any hull, from her file as it stands.**

- Her bow wave, her wake and her wet side (`client/water.js`, `freesail/physics/her_wake.py`): made
  from her lines and her way, and tried on a brig's, a cutter's, a xebec's, the razee's and the 74's
  for their lines at the water. They are **switched on by `bulkheads_m`**, which only the frigate
  has, and have been looked at on no other.
- The light: the sun's shadows, the sky's maps, a room's own day and lamps (`Rooms.make`'s
  `reckon`), and the way a space of hers is stood in, walked and seen into (`Below.spaces`).
- What a room is furnished with: tables, chairs, cots, lanterns, a mast that comes through.

**What her own file must say first.** Without it she is drawn as she was, to the last triangle.

| Key | What it gives | Who has it |
|---|---|---|
| a lower mast's `top` and `channel` | shrouds, ratlines, deadeyes, backstays, the top itself | the frigate both; eleven others a `top` alone; the xebecs, the tartanes, the polacres, the cutter and the lugger neither |
| `bulkheads_m` | open under her raised decks, ports that are holes, the sky's light in her shadows, and the water about her | the frigate alone. An empty list is enough where she has no walls |
| a deck over another (`decks_m`) | somewhere to be below | the 64, the 74 and the three-decker; the razee but for her lower deck, and so for a gunroom; the bilander and the polacres a quarterdeck alone. **The brigs, the schooners, the corvette, the cutter, the lugger and the xebecs give one deck,** and would want the one below it from their own sheets |
| `cabin_m`, `gunroom_m`, `galley_m` | her rooms | the frigate alone. Each is a plan to be read, some twenty figures |

A ship of the line has these by the frigate's road, once her sheets are read. A small craft's cabin
is under her deck and would have its day from over it, by a skylight (judgement, for her own sheets
to say): a window of another kind, which is not built.

**Still the frigate's alone, in the code.**

| Where | What | To make it any ship's |
|---|---|---|
| `client/rooms.js`, `furnish`, `start` | the cabin's table, chairs, desk and sideboard, the coach's table, the captain's cot, the lamp, and where he first stands, each at its own x and y | placed by the room's own walls and windows, as `client/below.js` places everything, with the frigate's pictures to hold it to. It is the one large piece |
| `client/rooms.js` | one tier of stern lights, one gallery a side, the cabin on the upper deck under a quarterdeck | a list of tiers and the deck's name from her file: the 64 and the 74 have two tiers, the three-decker three |
| `client/rooms.js`, `client/below.js` | the coach to larboard with the mizzen in it; a stove with its fire forward; a sick berth to starboard | a word in her file where her sheet differs |
| `client/below.js`, `BERTHS` | whose each cabin is | her file's own list |
| `client/rigging.js` | the ropes' sizes are the file's, but some parts are judged on her: the cross-trees, the eyes over the masthead, the lower yards' height under the top | looked at on each rig, and a figure given where it is wrong |

**What the cabin placed by its own walls would take:** one commit in one file. Some thirty-five
places along her and across her are written there as numbers; each becomes its distance from the
wall, the stern or the partition it stands by, and a thing for which a smaller cabin has no room
is left out, which is the only new rule. It is less than this part B was, and most of it is runs.
**The frigate's pictures would stay to the pixel:** each of the thirty-five, worked out so, is the
very number that goes to the card today. Her rooms' faces against what they are now, and her
pictures, would hold it. That it also fits another ship can be shown only on one, and wants the
razee's sheets.

**In what order, if it is wanted:** the cabin placed by its own walls first, since every later
ship leans on it. Then the razee, which is the nearest to her: her raised decks, one tier of
lights and one gallery a side are in her file already. Then the 64 and the 74 together, for their
two tiers. The brigs and the schooners by themselves, when a skylight is built. The lateen craft's
standing rigging is of another kind, and would want its own.

### How long a model's picture may take (the owner's V-g87)

"Let's say that for model pictures we should aim for no longer than 10 seconds, and preferring less
than 5, less than 3 being ideal." Ten seconds is held by a pace test, by the clock, for her picture
from her deck on five bearings, drawn by software, the painter's own start with it
(`tests/test_picture_gl.py`). Five and three are aims, and no test asserts them. Here, with four
other programs on the four cores: 5.6 seconds for the first, and 0.9 to 1.8 for those after it.
The record of a picture now says what drew it, `card` or `software`.

## What it is planned for and does not build: her deck

Her fittings, hatches and ladders come after her guns are right. Two
choices above are made for them: step 2's sky maps light what stands in a waist, and every new part
is a plain shape in a list of its own, as a hatch or a ladder will be.

## For package 155, which draws marks and rocks in the same scene

A seam in `client/shipgl.js` that spares both: hand a mark to `ShipGL.render` as the coast is handed
(`opts.coast`, drawn with the ships in sight as one more of `view.others`, {parts, heel, turn, at}),
with its mesh made by `laidStanding` (which would have to be let out of the file) from
{faces: [{pts, n, cls}], ropes: []}, as a mast's coat or a deck's beam is here; its colours are
then the stylesheet's `.rigging.<cls>`. It takes the sun, her shadow, the haze and the earth's
curve so, and the flat light of the sky that other ships have: the sky's maps and the water's are
hers alone, and neither needs touching.

## What holds throughout

- **Only the frigate changes.** A ship whose file gives no channels is drawn to the last triangle
  as she is today; a test will hold that.
- **The plain view is untouched**, and the harbour's settings get a switch for what is added.
- **The frame's time, with twelve frigates drawn** (`tools/measuring/rigged_frames.py`; 1,280 by
  900, the shadows drawn anew each frame, which is the dearest case). **By software, on the
  cloud's machine, with the browser as anyone downloads it:**

| | From the orbit | From her deck |
|---|---|---|
| Twelve frigates, none of this | 0.78 s | 0.82 s |
| Rigged, open under her decks and at her ports | 1.01 s | 1.08 s |
| And the sky's light in her shadows | 1.09 s | 1.25 s |
| **And her bow wave, her wake and her wet side: all of it** | **1.10 s (+42 %)** | **1.24 s (+52 %)** |
| She alone, none of this | 0.27 s | 0.35 s |
| Rigged and open | 0.34 s | 0.41 s |
| And the sky's light | 0.40 s | 0.57 s |
| **And the water: all of it** | **0.42 s (+53 %)** | **0.57 s (+62 %)** |

  (The twelve by two sittings' mean, within three parts in a hundred of each; she alone by one; the
  guns' session's guns in every line.) **The page's own share is 2 to 7 ms of each**; the rest is
  the drawing, which a card takes over. The ratlines, deadeyes and lanyards are kept to the
  player's ship and those within 300 m; farther off they are thinner than a tenth of a pixel.
  **By a fast card** (the same command with `--headed`, one sitting, on a quiet machine), the whole
  of it drawn: twelve frigates 9.2 ms from the orbit and 8.7 from her deck, against 3.9 and 4.5
  with none of it; she alone 2.7 and 2.3. A frame at sixty a second has 16.7. The card's own part
  is 2 ms of that at the most. The rest, up to 7 ms, is the page's share as the tool takes it: its
  own lines and the calls handed over, with any wait there is to hand them over. It is about what
  the cloud's machine gave. On a laptop it is not measured; and one sitting is too little to
  compare the steps between by. On a machine with no card the sky's light is the dearest thing
  here for the player's own ship, and the eleven others' rigging for the twelve.
  **An earlier form of this table was wrong for any other machine** (338 and 411 ms for the
  twelve, +65 and +67 %): the cloud machine's own browser draws by a quicker renderer than the one
  anyone has. Times by software are taken with the browser as downloaded (`--browser`).
- **How a slow machine could be spared the sky's light with no one looking for a switch**, if a
  measure on an ordinary one shows it is needed (the owner expects not; nothing is built for it):
  the page times its frames, takes one sample of each map in place of two where they are slow,
  then the light's direction alone, and steps back up only after a minute of quick ones. A fast
  card's figure is no evidence here: the machine in mind is a laptop with no card of its own.
- **A model captain's picture from off her is drawn in less time than before**, all of this in it:
  0.53 s by software, against 0.72 s on the trunk in the same hour (the limit is 1.5 s). It went
  over the limit twice on the way, and each time the cause was work done anew for every picture:
  the view's programs (the painter now keeps its canvas), and then all that lasts of a ship, her
  hull's shapes, her mesh and the six maps of the sky she sees, since each request brings its
  ships read anew (the painter now takes the one it has where the two read the same). Tests hold
  that the maps are made once, and that a picture is the same whatever was drawn before it.
- **The same from her deck is dearer: 2.6 s by software against 1.5 s**, and it is the one a model
  is given unless it asks for another. About 0.6 s of that is the sky's light on the deck before
  the eye. The painter allows a picture 10 s.
- **Telling a model which ships are in its picture takes less time than before the trial.** It is
  done by drawing her view again without each ship, and with the trial in it that took three to
  seven times what it had: on GitHub's machine the time allowed ran out, and ships were left
  untold, as they would have been in play on a machine with no card. Only what is looked at is
  drawn now, about the ships and along the horizon, to the same pixels. By software, a 74 and a
  cutter behind her: 3.5 s before the trial, 12 with it, 2.5 now; five brigs in a cluster: 2.0, 14
  and 1.5 s. Held by a test that draws each part beside the whole.
- **Saves:** her channels and the walls under her decks are kept in a save and given to an older
  one; a checkpoint holds only the kinds of thing on a list, and her channel is now on it
  (`freesail/core/checkpoint_names.py`; without it a frigate's checkpoint was refused).
- **The code:** three new files, `client/rigging.js`, `client/inside.js` and `client/water.js`,
  hold the shapes, and one, `freesail/physics/her_wake.py`, keeps the way she has come;
  `client/shipgl.js` draws them, cuts the ports and lights her. Of `client/projection.js`, two
  names already there are let out, the made-up walls are marked, and the headsails' stays moved
  (below); none of the guns' functions is touched.

## Found beside it: two headsails on one stay

**The jib was drawn on the fore topmast staysail's own stay**, from the topmast's head to the
bowsprit's end, in both views: with both set, one lay over the other. The ships' own files say
otherwise. The frigate's puts her jib's middle 31 m before her midships, and the view drew it at
22.6.

**Mended, in a commit of its own, where no ruling stands against it:** no two headsails on one
stay; the one that stands farther out by her file goes to the next spar out. It moves the picture
alone, and it changes seven ships: the frigate, the corvette, the brig, the merchant brig and the
hermaphrodite brig (jib and flying jib), and the two schooners (flying jib). Over the thirteen
sails that move, the mean distance from where the file has them falls from 5.1 m to 2.4.

![Three of the other ships, before and after](pictures/package135-frigate/jibs-square-rigged.webp)

**And the smack, the lugger and the two schooners, by the owner's word** (V-g81, 1 January:
"Definite yes on the jibs"), in a commit of its own. Theirs was the same fault one stay lower: the
jib lay on the forestay, over the fore staysail (the lugger has none, and hers was drawn over her
fore lug), by the lead's ruling of 31 October that such a stay comes to the stem head. That ruling
stands for the forestay and its staysail; the jib goes out to its own stay at the bowsprit's end.
No two headsails of any ship now lie on one stay, and a test holds it.

![The four small craft, before and after](pictures/package135-frigate/jibs-four-small-craft.webp)

| | Her file has the jib's middle at | Drawn before | Now |
|---|---|---|---|
| The smack | 7.5 m before midships | 2.9 | 7.5 |
| The lugger | 10.2 | 6.0 | 12.5 |
| The two schooners | 20.7 | 7.9 | 10.1 |

**On five more the sail has not moved, and its stay has**: the bilander, the razee, the 64, the 74
and the three-decker, whose files give the jib's corners themselves. The stay drawn for it ended
short of its own jib, and now meets the jib's tack. How far its lower end went, its head not moving:

| Bilander | Razee | 64 | 74 | Three-decker |
|---|---|---|---|---|
| 4.5 m | 7.8 m | 7.8 m | 8.5 m | 9.8 m |

The schooners' still fall short: their files' figure lies beyond the bowsprit's end, out on the jib
boom, where the flying jib now goes.

## The references read

The *Amazon*'s inboard profile (ZAZ2561) and her quarterdeck and forecastle (ZAZ2565), Greenwich;
Greenwich's model of a 36-gun frigate of about 1801; the *Hermione*'s tops and waist (Wikimedia
Commons). All opened from here. They are cited and looked at; none is copied into the repository.
Steel's two books are the repository's own, long out of copyright.

For step 4, by the owner's leave (V-g86): the *Amazon*'s upper deck (ZAZ2564) and inboard profile
(ZAZ2561), opened and measured; her lower deck (ZAZ2563) and her platforms and orlop (ZAZ2562),
opened and read for part B; the lines ZAZ2587 and ZAZ2559 as they are read already in
`docs/design/ships-design/pages-zaz2587.md`, §5.6. Where sheets disagree the *Amazon*'s rule, then
her sister the *Emerald*'s.

## For the reader: what it is, in one place

**Each step and the owner's word for it**, each given on a picture, old beside new:

| Step | What it is | The owner |
|---|---|---|
| 1 | Her standing rigging and her tops | V-g77: "wow! Big change, and it looks fantastic!" |
| 1 | The jibs of four small craft out to their own stays | V-g81: "Definite yes on the jibs." |
| 2 | The made-up walls down, and her open ports see-through | V-g78 and V-g79, asked for; shown in `step2-walls.webp` and `step2-light.webp` |
| 2 | The sky's light in her shadows | V-g83: "Very nice start. The viewer may continue their work." |
| 3 | Where she meets the water | V-g84: "Soften the wake", to "Should the wake be softer, with a stronger bow wave?" |

**Two new kinds of thing in a save**, both drawn and read by nothing else: a lower mast's
`channel` (`ChannelSpec`, nine figures) and the hull's `bulkheads_m` (for each deck, where walls
stand across her). Each is in a save only where a ship's file gives it, so that every other ship's
save is byte for byte what it was; a frigate saved before them is given them from her file when
she is taken up (`replay._tops_now`, `replay._walls_now`); and `ChannelSpec` is on the list of
what a checkpoint may hold. The way she has come, which her wake is drawn along, is in no save.

**Its parts and their switches.** Each is a part of the harbour's view table and a word in a page's
address, on by default, and each turns off what is named here and nothing else:

| Part | Address | Off, she has |
|---|---|---|
| her shrouds, stays and tops | `&rigging=0` | the lines and the flat tops she had; her spars even in thickness |
| the sky's light in her shadows | `&sky=0` | the one flat light out of the sun, as on the trunk |
| her bow wave, her wake and her wet side | `&wake=0` | the sea and her side as on the trunk |

The walls under her raised decks and the ports have no switch: they are her shape.

**What only the frigate has:** everything above, by three things in her file, a lower mast's
`channel` and the hull's `bulkheads_m` and `cabin_m`. Every other ship is drawn from the very
skeleton she was, and a test
holds it, but for her headsails ("two headsails on one stay", above): a jib or a flying jib moved on
eight others, and on five more the jib's stay alone.

**What is judgement, by eye:** how far the sky's light falls off under a deck and how much
brighter the sun's side is; the bow wave's height, the foam's beginning, its ages and its amount;
how high she is wet; the coats, the hearts' size and the apron's breadth. The named figures are at
the heads of their files with the word *judgement* or *by eye* beside them; the foam's are in the
two shaders that lay it (`ROAD_FS` and `SIDE_FS` in `client/shipgl.js`), each said in words where
it stands.

**What it does not do:** the other ships in sight have the rigging, the walls and the ports if they
are frigates, and neither the sky's maps nor the water; the fixed view from off her has no bow wave
and no wake; no key leans the player's head past a shroud.

**One pin moved, old beside new,** for a reader to pass by name:

| | |
|---|---|
| The test | `test_a_ship_is_said_to_be_in_the_picture_only_where_something_of_her_is`, its case "clear by the eye" (`tests/test_picture_gl.py`) |
| Old | another frigate, 40 degrees on the bow, asked at **2.4 miles**: told "is in the picture" |
| New | the same, asked at **2.35 miles**: told the same |

The bound itself has not moved: a ship is told of where 20 pixels of her are seen (`CLEAR_PX`),
and with fewer she is called a speck. At 2.4 miles she had 21, one over it. With her own shrouds
drawn, and the eye moved a hand's breadth clear of ours, she has 18 there and is told of as too
far to be made out. **The picture is not the worse for it:** she is drawn with more of what is
hers; to 2.35 miles she has a pixel more than before (23 for 22), and at 2.5 as many. What is told
of her is the same as before at each of the other six distances measured, 2.2 to 2.6 miles, and
was asked again on this commit. At 2.4 the old case stood on the very bound, where a pixel or two
decides. The whole table is in `docs/dev/TuningNotes.md`, "one picture's range moved".

**Known, and left** (the view's reader and the saves' reader, 2 January):

- A model's picture from her deck, drawn by software on the reader's machine: 1.64 and 1.59 s at
  the median of five bearings against the trunk's 1.44 and 1.55, and looking to larboard 3.0 to
  3.4 s against 1.7 to 1.9 (about 1.9 without the sky's light). No limit is set for this picture.
- **The first picture after a painter's start takes longer,** and every later one less. Drawn by
  software here, with other programs on every core, she from abeam: 2.1 to 2.5 s on the trunk and
  3.4 to 3.9 s with the trial for the first; 1.6 to 2.0 s on the trunk and 0.6 to 0.8 s with the
  trial for the next.
  The browser builds each of the view's programs as it first draws by it, and there are more of
  them: the rigging, the sky and the water have about a third each. On a loaded machine at GitHub
  the first passed the ten seconds a picture is waited for, and two tests were refused it. So a
  painter's first picture by the new view is waited for as its browser's start and its first chart
  are, thirty seconds, once (`freesail/ui/painter.py`, `Chromium.draw`); every later one as before.
- A strange frigate's whole rigging goes at once at 1,500 m, which is plain through the
  twenty-times glass.
- Going astern, her wave is still laid by her stem.
- A save made here, whose ship was the player's own file, opens by no road on a build before this
  one if that file is gone.

**Closed by the road being the game's:** a gap of more than sixty seconds of the game's clock
between two snapshots began the page's road anew, straight. The page has none of its own now, and
after any gap draws the one it is served.
