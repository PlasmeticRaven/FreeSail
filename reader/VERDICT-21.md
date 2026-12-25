# The reader's twenty-first verdict: the view pilots, and what a model is served and told (b6c63574, aa46f79d, 64381aa2)

Read first on the stage f53a35fc; every probe run again on the stage 4ae8034a (tree d758b02b), with the same answers. (7a04c070, the drawing of a face, is not mine.) OBSERVED unless I say READ or INFERRED. No real agent program was started, and no model called: the seats were stand-ins.

**FAIL as it stands: four musts, two shoulds, four mays.** The builder's mend stops a hidden name from *finding* a ship. But the refusal still tells a model that its guess was right, and a name with an accent on it still finds her.

## MUST

**M1. The refusal confirms a guessed name.** A French brig, the Fly, is six miles off; the deck has her only as "a sail". `ship_view(focused_on=...)` answers:

| asked | answer |
|---|---|
| "Fly" (she is there, and her name is not known) | "Nothing in sight answers to 'Fly': **look at a sail by the lookout's words.**" |
| "Nonesuch" (no such ship) | "Nothing in sight answers to 'Nonesuch', **so there is no picture of …; the readings …**" |

So any model can try names, and the odd answer out is the ship in sight. Her id ("ship-1") is told the same way.

It is not only the pilot's. The check comes before anything else in `tools.call` (`tools.py`, the lines on `focused_on`), so the difference shows:
- in a game with **today's picture**, the default, and with `webgl`, where "Nonesuch" gets "This game draws no picture from the deck …";
- in a game with no painter at all;
- **from the cabin**, where every other name is answered "you are in the cabin: come on deck to see her";
- at every station I tried: captain, officer, master, lookout, passenger, watcher.

An order does not leak so: "take a bearing of Fly" and "take a bearing of Nonesuch" are refused in the same words.

*Least mend, tried in a copy:* let the refused name go on to the painter as one that finds nothing, so that every refusal is made in one place. The two answers are then the same under `orbit`, `plain` and no painter, and "the sail" still gives the picture.

**M2. A name with an accent gets past the door.** "Flŷ", "the Flý", "FLÝ", "Ｆｌｙ" (wide letters), "ﬂy" (one joined letter) and "shíp-1" all give the picture, "looking at a sail". Her name and her id are confirmed again, and this time she is found.

This is older than the commit: "take a bearing of Flŷ" is answered "A sail bore SE, two leagues by estimation." So it is a hole in the door that carried fault 127 built, and this commit opens it to one more tool. Cause (READ): the door compares names as they are written (`sail_keys._norm`, `sail_keys.py:238`), and the lookout takes accents off first (`lookout._key`).

*Least mend:* the door reads a name exactly as the lookout does.

**M3. The tool's description promises what most games refuse.** Every model at a picture door now reads that `ship_view` shows "what is seen from her own deck", that `from_deck` is "'yes' for the view from her quarterdeck", and that `focused_on` makes the picture look at a sail. Under `plain`, which is the default, and `webgl`, each is refused every time. By your measure this is a word to a model that is false. The builder told you that the words go to every model; not that they are untrue for most.

*Least mend:* one clause at the head of the three: "only in a game that draws the view from the orbit; elsewhere it is refused in words". Better, though more work: the bridge asks the game which picture it draws, and leaves the three out.

**M4. The picture's book tells the model to open it again by the wrong call.** The *name* in the book is now true: "the view from her deck, looking at a sail, …", and where a door shows no picture, "A picture of what is seen from her deck … was drawn, but it is not shown to you". But beside the name stands the call that opens it again, and that names `facing` alone (`tools.book_of`, `tools.py:2253`):

| the picture | the book says it opens again by |
|---|---|
| from her deck, looking ahead | `ship_view(facing='leeward')` |
| from her deck, looking 40 degrees to starboard | `ship_view(facing='40')` |
| from her deck, at a sail, through the glass | `ship_view(facing='leeward')` |

Each of those draws the ship from off her, another picture altogether. A model that shelved the view reads that line in its place. *Least mend:* the three words in the call, where they were given.

## SHOULD

**S1. The test of the leak does not hold the leak shut.** With the mend taken out it fails, as it should. But it asks only that each refusal *begins* "Nothing in sight answers to", and the two endings are the leak. It wants: the answer for the hidden name equals the answer for a name of no ship, but for the name; under each picture, and from below; and one accented name.

**S2. A bad number for `facing` is answered in the program's words.** `facing="nan"` or `"1e999"` gives "cannot convert float NaN to integer". It should be the sentence other wrong words get.

## MAY

1. The refusal of a wrong `facing` from the deck speaks of "a place to stand" and of "leeward"; from the deck it is a way to look.
2. `glass` with `focused_on` and no `from_deck` is passed over without a word; `glass` alone is refused with one.
3. "The one other ship drawn about her**,** is in the picture": a comma too many.
4. From a boat the three words are refused with "the readings it would have shown, in words, instead", and there are none.

## What you asked

**1. The leak and its kin.** I tried some seventy names, ids, keys and phrases. But for M1 and M2, nothing the deck had not made out was served: not "the brig", "the French brig" or "the Frenchman" before she was made out; not a frigate beyond sight, by name, id or key; not "the brig Fly", "Fly's boat" or half a name. The picture's words name her as the deck does. The count is of the ships in sight.

**2. A direction to a degree.** The game gives as much: "The bearing of the sail: SE (132°)". The picture at 20 times does show more than "a sail" (her masts, faintly, at six miles). A man with a glass has it: "make her out" at that moment answers "a brig, standing to the north-westward". The glass aloft gives it in words; the picture gives it with no order given. Her range by her size in the glass can be worked out only if her length is known; the lookout gives a distance already. I count neither as a leak.

**3. The three words refused.** In words, and a model can act on them, but for S2. In a boat: "From the boat there is no deck to look from". **A visitor** (the brig's captain aboard the frigate): `from_deck` stands on the *frigate's* deck, with her lookout's sight; the visitor's own brig is seen from it as "a merchant brig". That is right.

**4. The longer description.** It goes from 630 characters to 1,513, which I put at some 220 tokens more for every such model at each seating, wanted or not. But for M3 it is true and plain. It names no maker, and nothing in it reads amiss.

**5. The consent words.** No file of them is changed, and no word said at a seating but this description.

**6. The test.** S1.

**7. Unsaid by the builder.** M1's reach to every game and to the cabin; M2; M3; M4.

**8. What you added.** The view is named truly in its book, but for the call beside the name (M4). A door that shows no such view says so plainly when it is asked; before it is asked, it offers it all the same (M3).

## Tests run

`test_picture_gl`, `test_pictures` and `test_painter` on 4ae8034a: 31 passed and 1 failed, the picture's limit on its time, on a machine with other work; by itself it passed. Python 3.13.

## Not checked

- The picture as a picture: the other reader's. I looked at one, of the sail through the glass.
- The real bridge program and API service. I used the game's own tools, which they call.
- More than two ships in the picture's words; night; fog.
- My trial mend of M1 against any test; the mends of M2, M3 and M4 I have not built.
