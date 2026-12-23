# Proposed: furled sails with their bulk (carried fault 283, V-g62)

The pilot's builder, 23 December 2026, for the lead to put before the owner. **Nothing of it is
built.** The pictures are of a draft in a throwaway tree.

The owner asked for furled sails "depicted as more voluminous spreads of sail actually furled on the
yard ... and same for furled staysails and jibs, or every furled sail".

## In a line

Every furled sail is a flat strip today, so it all but vanishes seen from below or along it. The
draft makes each a round roll of its own canvas, with a bunt at the mast, and stows the jibs and
staysails where the books say they were stowed.

![A frigate and a brig seen from the quarter: on the left as they are, on the right in the
draft](pictures/package135-furled/a-frigate-and-a-brig-as-they-are-and-in-the-draft.webp)

![A xebec and a lugger from above: on the left as they are, on the right in the
draft](pictures/package135-furled/a-xebec-and-a-lugger-as-they-are-and-in-the-draft.webp)

## 1. What each sail would be

| Sail | Today | Proposed | From |
|---|---|---|---|
| square | a flat lens hung through the yard | a slim roll before the yard and on its top, with a rounded bunt at the mast and gaskets round it | Lever: the sail is tossed "well on the Top of the Yard", under its bunt gasket |
| jib, fore topmast staysail | a strip a third of the way up its stay | a roll along the jib boom or the bowsprit | Luce 1866: "hauled close down, and the gaskets passed round it"; Lever has the jib hauled "close down on the Boom" |
| staysail between the masts | the same strip | a short bundle at the foot of its stay | Lever: hauled down into the top of the mast ahead |
| lateen, settee | a flat lens along the yard | a roll along the yard | as now, made round |
| lug | a flat lens on the lowered yard | a roll on the lowered yard | as now, made round |
| gaff | a flat lens on the boom | a roll on the boom | as now, made round; see section 3 |

**The bunt's shape is Cooke's,** from the furled fore topsail in his *Prussian Snow* of 1829, which
the project keeps (`docs/references/images/snow-cooke-1829-prussian-snow.jpg`). By my measure of the
plate it takes about a sixth of the yard and stands some three times as thick as the arms.

**The bulk is each sail's own.** Its area and canvas number are in the ship's file already, and
Steel gives the weight of each number (44 lb the bolt for No. 1, down to 21 for No. 8). The
frigate's main topsail comes to 241 kg. How loosely it is stowed is my judgement: about 210 kg to
the cubic metre. That makes a roll 0.28 m through on the average, on a yard of 0.38 m.

## 2. The one thing for the owner to choose: how full

The draft is a sail stowed as a careful crew would. Luce says that a sail neatly furled "appears
neither above nor below the yard", so a man-of-war in harbour would show less than this, and a
merchantman short of hands more. **I would build the draft's fullness for every ship.** One number
makes them all fuller or slimmer, if the owner wants more to see.

## 3. To settle in the building

- **The spanker.** Luce brails it up and covers it along the gaff and down the mast. The view lays
  it on the boom. I would keep it on the boom unless the lead says otherwise.
- **The staysails' bundles stand a little off the mast,** where the ships' files put their tacks,
  and the view draws no tops for them to lie in. The bundle can be led in to the mast.
- **The plain view stays as it is.** Its strips are flat drawings. Only the places of the jibs and
  staysails might be changed there too, so that both views say the same.
- **Sails in their gear,** hauled up and not yet furled, are not in this.

## 4. What it costs, and what it touches

A frigate with all 19 of her sails furled has about 14,000 triangles in them, where she has 2,400
now. The time to draw them has not been measured. It would be, for one ship and for twelve, before
it is named. Ships far off can have a coarser roll.

It is in the page alone: `client/shipgl.js`, with the sail's axis and canvas handed on by
`client/projection.js`. Nothing new is served. The depth tests read a furled sail as a flat patch
today, and would have to read the roll. New tests would hold that:

- every furled sail of every ship is a closed roll holding its own canvas;
- none goes through a mast, a yard or the deck;
- the jibs lie on their booms.

One commit and one reader, from the trunk once the boat and the six pieces now waiting are in.
