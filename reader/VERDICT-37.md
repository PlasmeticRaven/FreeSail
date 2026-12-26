# Verdict 37: the view from where a person stands, and the deck as default (6ba57cb6)

The whole of 17d7f044 to 6ba57cb6. Python 3.11.18, Linux, no graphics card.

**NOT YET for 6ba57cb6: one must, small, in (c).** (a) and (b) do what they say.

## MUST

1. **Where the painter's browser gives no WebGL2, a bare `ship_view()` now gives no picture** (TRIED on both trees, `reader/probes/p37/nogl.py`, with the tests' own losing browser). A game started with `--picture orbit`; the browser gives no WebGL2, or the drawing is lost twice:

   | Asked | 17d7f044 | 6ba57cb6 |
   |---|---|---|
   | nothing more | today's picture, from off her | none: "its page failed to draw this picture, so there is no picture of what is seen from her deck" |
   | `facing='90'` | today's picture, from her starboard beam | none, the same words |
   | `orbit='yes'` | (not a word it took) | today's picture, from off her |

   The default now carries an `aim`, and `client/painter.js:742` rightly refuses any aim without the WebGL (carried fault 427). The refusal does not tell the model that `orbit` would still give one, and the order's description says that a game that draws no deck gives every picture from off her: in this case it does not.
   **Least mend:** where the deck was the default and not asked by name (no `focused_on`, no `glass`, no `from_deck`) and cannot be drawn, ask once more from off her; the words with that picture already say what it is. If the lead would rather have none there, the refusal and the description must both say to ask with `orbit`.

## SHOULD

1. **"Her own canvas hides the whole of the horizon that way", with a ship in the picture** (TRIED: the frigate under plain sail, from her masthead, looking to leeward). The words were "Of the 3 other ships in sight, 1 is in the picture. ... Her own canvas hides the whole of the horizon that way": the brig is seen in the gap at the picture's edge. "The whole" is said from 95 in the hundred (`painter.py`, `_OWN_CANVAS`). **Least mend:** "nearly the whole".

## What was tried and is right

- **(b), the one that matters most** (TRIED, `told.py`). The frigate, the topsail schooner and the cutter off Cartagena, five sails about each from four cables to thirteen miles; every sail and up to fourteen things in sight looked at, by the captain and by the lookout. The words are where he stands, what the deck calls the thing, the degrees from the bow and the glass. No place in metres, no distance. A sail not made out is "a sail". A ship's true name or her id is answered as a name of nothing in sight. The degrees agree with the master's bearing of the same thing but for one steady difference of two to three degrees, the same for every mark (I take it for the compass's own; I did not trace it), and 17d7f044 gave the same degrees. The fault of 46fcda62 planted again fails the new test.
- **(a) The four places** (TRIED, forty-eight pictures looked at). On the frigate and the schooner each is where its words say; the schooner's and the cutter's quarterdeck is clear of the boom. The captain gone aloft sees from the fore top, gone below is refused in words, come up is on the quarterdeck. An officer sent to another ship sees from the boat, then from that ship's deck. The refusals on the ships with no tops are by the builder's tests, which pass here; with the refusal taken out they fail. The words of the ship, "On deck she has the quarterdeck and the deck; aloft, her masthead is the lookout's", are true of her (READ).
- **(c) The rest of it.** The default, the orbit by name, `facing` in each, and the refusals in the plain game and under `webgl` (TRIED by the builder's tests; with the old default planted they fail). The description is true of all these but the case above. `from_deck` is answered as before, yes and no. A director is not given the tool, as before (READ).
- **(iv) Against 17d7f044** (TRIED, `shots.py`). The cutter and the schooner, from three sides, by the orbit, `webgl` and the plain picture, and the ship looked at past her: the words are the same, and the pictures the same but for the tops now drawn on the ships that have them and the small change in the sea that two runs of 17d7f044 also show. From the deck the eye has moved clear of the boom, as meant.

## FOR LATER

- When a thing is not in sight, the words are "no picture of what is seen from her deck" for a man in the top or at the masthead too.
- Under `knowledge: all` a model whose captain is below is shown the quarterdeck, "from her deck".

## Tests run

`tests/test_deck_places.py`, `tests/test_picture_gl.py` and `tests/test_painter.py` whole, slow ones in: passed. The deck's, the places' and the payload's tests in four files more: passed.

## Not checked

Windows; a graphics card; the time a picture takes; an older save replayed whole with a picture in it. The check of 6ba57cb6 was queued when I looked.
