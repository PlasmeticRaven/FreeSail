# The frigate's trial of a richer view: the plan of its three steps, and its pictures

Package 135, the owner's V-g50 (and V-g53, V-g62, V-g73 to V-g76 of
`docs/design/Decisions-Package90-2026-11.md` on the ships session's branch). One ship, the 36-gun
frigate (the *Amazon*, 1795), taken as far as it goes in three steps and judged beside today's
before any other ship is touched. Branch `pkg-135-frigate`, above the trunk of 1 January 2027 with
the boat's view (978512eeb) under it. **Nothing here is named.**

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

**What is left in step 1:** the taper of masts and yards; the top's timbers; the stays' hearts;
the words under the pointer for the new parts. Its own tests are `tests/test_rigging.py`.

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

1. **The walls come down: built.** At the quarterdeck's break and the forecastle's after end, where
   the view closed her, one sees the upper deck run on under the deck above, its beams, and her side
   from within. Aft stands the cabin's own bulkhead by her plan (ZAZ2564, and ZAZ2561 agrees): one
   plain wall between her second and third ports from aft. What walls she has is now in her file
   (`bulkheads_m`), and a ship whose file says nothing of it is drawn as she was.
2. **An open port is a hole in her side** wherever there is something true behind it: through a
   quarterdeck port the sky and the sea, through a gun-deck port the deck within, and daylight
   from within looking out. The cut shows the side's thickness. A shut lid stays shut; and a deck
   with nothing drawn inside it keeps its dark ports until it is drawn.
3. **A model's picture has all of it**, being drawn by the same code. **The plain view keeps its
   walls**, and this is why: it is painted piece over piece from the farthest, which has no place for
   a space inside her, and its eye is level with the sea, from where little under a deck is seen.

![The walls, before and after](pictures/package135-frigate/step2-walls.webp)

The light in these is still today's: what lies under a deck is no darker than a shaded side, which is
what the rest of this step is for.

The guns' session's branch (367862b45) is taken in; the port's own face is this branch's from here.

**Then the light.** Today a face out of the sun takes one flat colour whatever way it looks, and a
deck in the open is as dark as a deck under a beam. Two parts, both cheap:

4. **The sky's light has a direction.** A face that looks up takes the sky's, one that looks down
   takes what the sea and the deck throw back, and a side toward the bright half of the sky is
   lighter than the other. So a hull in shade keeps its shape.
5. **How much sky a place can see.** Her own shapes are drawn into a few small maps from a handful
   of places about the sky, as the sun's one map is now, and each point asks how many of them it
   can see. The waist under the gangways, the gun deck under the quarterdeck, the place under a
   boat and the deck under a low sail go dark by degrees, with soft edges; and light falls in by
   an open port, since the maps see it open. They are drawn again only when her sails or spars
   have moved.

The mark to reach is the photograph of the *Hermione*'s waist: the overhang dark beneath, the
light falling in from above and through the ports.

## Step 3: where she meets the water

By her true way through the water, her leeway and her heel, all of them served now, and by the
waves the game serves:

1. **The wet line:** her side darker and smoother as high as the water has lately come.
2. **The bow wave:** a crest thrown from her stem and along her side that grows with her way, none
   when she lies still, higher on the lee bow as she heels.
3. **The wake:** the smooth, foam-streaked road astern and the two arms that spread from her bows.
   It lies along the way she has really come, so that it bends when she turns and lies to windward
   as she makes leeway. The page reckons it from her heading and her way alone: **nothing new is
   served, and nothing that gives her place.**

## What it is planned for and does not build: her deck and her rooms

Her fittings, hatches, ladders, cabin windows and bulkheads come after her guns are right. Two
choices above are made for them: step 2's sky maps light a room through its windows as they light
a waist, and every new part is a plain shape in a list of its own, as a hatch or a ladder will be.

## What holds throughout

- **Only the frigate changes.** A ship whose file gives no channels is drawn to the last triangle
  as she is today; a test will hold that.
- **The plain view is untouched**, and the harbour's settings get a switch for what is added.
- **The frame's time, with twelve frigates drawn** (`tools/measuring/rigged_frames.py`; 1,280 by
  900, the shadows drawn anew each frame, which is the dearest case). **By software, on the
  cloud's machine:**

| | From the orbit | From her deck |
|---|---|---|
| No rigging (today) | 141 ms | 170 ms |
| Every ship's ratlines and deadeyes | 206 ms (+46 %) | 257 ms (+51 %) |
| **Those within 300 m alone, as built** | **174 ms (+24 %)** | **231 ms (+36 %)** |
| She alone, before and after | 83 and 104 ms | 118 and 150 ms |

  So the ratlines, deadeyes and lanyards are kept to the player's ship and the near ones; farther
  off they are thinner than a tenth of a pixel. **By the card: owed.** This machine has none; the
  same command with `--headed` measures it on one that has.
- **The code:** a new file, `client/rigging.js`, holds the shapes; `client/shipgl.js` draws them.
  Of `client/projection.js` only two names already there are let out; none of the guns' functions
  is touched.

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

**And the smack, the lugger and the two schooners, by the owner's word** (V-g81, 1 January: "Definite
yes on the jibs"), in a commit of its own. Theirs was the same fault one stay lower: the jib lay on
the forestay, over the fore staysail (the lugger has none, and hers was drawn over her fore lug), by
the lead's ruling of 31 October that such a stay comes to the stem head. That ruling stands for the
forestay and its staysail; the jib goes out to its own stay at the bowsprit's end. No two headsails of
any ship now lie on one stay, and a test holds it.

![The four small craft, before and after](pictures/package135-frigate/jibs-four-small-craft.webp)

| | Her file has the jib's middle at | Drawn before | Now |
|---|---|---|---|
| The smack | 7.5 m before midships | 2.9 | 7.5 |
| The lugger | 10.2 | 6.0 | 12.5 |
| The two schooners | 20.7 | 7.9 | 10.1 |

The schooners' still fall short: their files' figure lies beyond the bowsprit's end, out on the jib
boom, where the flying jib now goes.

## The references read

The *Amazon*'s inboard profile (ZAZ2561) and her quarterdeck and forecastle (ZAZ2565), Greenwich;
Greenwich's model of a 36-gun frigate of about 1801; the *Hermione*'s tops and waist (Wikimedia
Commons). All opened from here. They are cited and looked at; none is copied into the repository.
Steel's two books are the repository's own, long out of copyright.
