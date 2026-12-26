# The deck view from where a person stands (proposal)

The view's builder, 25 December 2026, for the lead and the owner: nudge 510's five questions.
Measured on the deck view of 64381aa2, on all 26 ship files. **Step 1 is built, and the tops with
it:** `docs/design/Report-Package135-Places.md`. The table of what is seen in section 1 was wrong
aloft, and is measured again below.

## In a line

It can be built, at no more cost a picture than today, and it can start on today's places. **The
owner has settled where the masthead is:** where the lookout stands (below). The places' names and
the way to them go with package 151, and what is seen from them with the view's builder.

![A frigate under plain sail from six places: the quarterdeck, the forecastle, the fore top's
weather rim, the main top, the topmast head and over the main topgallant
yard](pictures/package135-deckview/a-frigate-from-six-places.webp)

## 1. The places there are, and the points to look from

| Place in the game today | A point to look from |
|---|---|
| the quarterdeck | yes; the deck view's own |
| the deck ("the waist and the forecastle", one place) | both can be found from her decks on file |
| the tops (one place, no mast named) | yes, on the 12 files that have tops: 27 tops |
| the masthead: the lookout's alone; `go to the masthead` is refused | yes: the height the game's lookout looks from |
| the poop: no place | yes, on the 4 files with a roundhouse, from its deck |
| the boat | yes, in the boat's own drawing; for package 151's step 6 |
| the cabin and the other rooms below | none: a picture of the ship is refused there today |

**What is seen.** The share of the horizon clear of her own hull, spars and canvas, on every ship as
she sails: plain sail set by order and trimmed by her own hands, the wind 60 and 135 degrees off the
bow. The eye is where step 1 puts it.

| From | Cases | All round, least, middle, most | The 90 degrees ahead |
|---|---|---|---|
| the quarterdeck | 42 | 5, 49, 82 % | 2, 40, 90 % |
| the forecastle | 42 | 27, 48, 87 % | 0, 46, 92 % |
| the fore top, at the clearer rim | 24 | 14, 40, 81 % | 0, 0, 60 % |
| the topmast head | 42 | 22, 42, 98 % | 0, 12, 97 % |

**My first table was wrong aloft.** It gave the fore top 90, 93 and 100 % of the view ahead, and the
topmast head 0, 68 and 100 %. Those were taken with the yards square and the wind on the bow. Every
square sail was aback, and the eye stood before its own topsail. With her sails full, the man in a
top has his own topsail before him and sees little or nothing ahead. From the masthead it is the
topgallant. **The best view ahead under sail is from the forecastle.**

So a man aloft does not see all round him: his own mast's sail hangs before him. Three rules follow:

- **In a top** he goes to the rim that is the clearer for the way he looks. "The tops" with no mast
  named is the fore top: abaft it there is one topsail fewer between him and what is ahead.
- **"The deck"** with no more said is the forecastle, since a deep waist sees no sea.
- **At the masthead, the owner's word** (25 December): "I think the masthead should be at the
  topmast head, where the lookout stands, or wherever the lookout would stand if there is no place
  at the topmast for a lookout on that vessel. Reasonably, not every vessel will have each location
  or view, or matching ones, so judgement can be used to get the intended view and locations per
  ship." I had proposed a place over the highest square sail set, and that is not built. The view
  reads the lookout's own height, so that what is reported and what is seen agree. Canvas often
  hides what is ahead, and the picture's words then say so. (The owner answered with my first
  table before them; it made the topmast head look better ahead than it is.)
- **A place she has not got** is refused in words that name what she has.

Where the lookout stands on each ship is in `docs/design/Table-Lookouts.md`.

## 2. What a ship's file wants

- **For the decks, nothing.** Every ship has her upper deck on file, 8 a quarterdeck, 5 a forecastle
  and 4 a roundhouse, whose deck is the poop. On a flush deck the forecastle and the waist are found
  from her masts.
- **For the tops, one key** on a lower mast that has one: its breadth and its length. The generator
  works both out by Falconer's rule for the Navy (1780, TOP): a third of the topmast's length
  athwart, and three quarters of that fore and aft. He also calls it "a place for looking out". A
  merchantman's and a schooner's want a source each.
- **It cannot be read from the crew's bill:** both polacres have hands named `main_top`, and their
  files say they have no tops.
- **The tops themselves are not drawn today,** in either view. They should be, or a man in one sees
  the deck through his feet. That changes how 12 ships look from outside, so pictures and pins are
  measured again, old beside new.

## 3. How a person gets there, and what he may order

**Today,** by typed orders on the frigate:

- `go aloft` and `go to the tops` work. The foretop, the maintop, the masthead, the forecastle, the
  waist, the poop and `go forward` are all refused as no place aboard.
- **Every move is done at once,** at no cost in time.
- `go aloft` answers "into the tops" on the cutter, the smack and the xebec, which have none.
- **From the tops the deck's orders are refused,** in words that say to go on deck: helm, sails,
  anchors. An officer who has the deck may go aloft and keeps it, and is refused the same orders.
- From there he may still take a bearing, order the lead, send for a man, and `say to` anyone
  aboard.
  `hail the deck` is refused to all but the lookout.

**Proposed:** those names, and `go forward`, `go aft` and `go to the masthead`. On deck a move stays
at once. Aloft it takes time, up and down alike: a minute to a top and three to the masthead (my
judgement; I have found no source). The deck's orders stay refused aloft. A man aloft may hail the
deck, so that a captain at the masthead can tell the officer what he wants.

## 4. The picture for a model

The same eye, and the same cost. On this machine, with no graphics card, the frigate's took 1.7 to
2.1 s from every place, the quarterdeck's 2.0 s among them. The size is the same, so a picture is
still about 1,230 tokens. Not measured on the owner's machine.

## 5. What is package 151's, and whether to wait

**Do not wait.** Three steps, each its own hash:

1. **The view, on today's places** (the view's builder, once the deck view is merged): the eye for
   each place, for the page and a model's picture alike, tested on every ship. It asks **one
   function** which ship a person is in and which place.
2. **The places** (package 151's step 1): the new names, the time, the orders. Its record answers
   that one function, and the view changes by nothing but the new names.
3. **The tops drawn,** with the generator's key (the view's builder).

**Why one function:** today two records can disagree. On the cutter and the smack the captain is
also the master. After `go aloft` one record has him in the tops and the other on the quarterdeck.

## For the deck view as it stands

**Its eye is close to the main boom on seven ships,** with the boom nearly amidships: 0.08 m from
the boom's middle line on the two schooners, 0.31 on the smack, 0.41 on the cutter, and 0.50 to 0.54
on the three brigs. A man there would stand to windward of it. With the eye 1.3 m to windward the
schooner's deck and foremast come clear.

## Beneath the surface (asked beside this)

Feasible in this view: the sea's bed drawn from the chart's depths within a few hundred metres, and
the water let through by its depth and the light. By reading, it costs one small mesh and one
blended pass more; not measured. The view's finest cells are 25 m, so a smaller rock would have to
be drawn from the list of dangers.
