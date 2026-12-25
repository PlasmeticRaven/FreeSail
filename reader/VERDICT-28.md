# Verdict 28: who is in a model's picture, read from the drawing itself (907a22c6, over e2854094)

Carried fault 419. Python 3.11.18. My browser: the machine's Chromium on Linux, headless, drawing by software (no card). I have no Windows.

## The result

**PASS for 907a22c6.** No ship is told in or out of a picture otherwise than before, no picture is handed that was not drawn whole, and no catch is given up. One should.

## (1) The reading is the old one (TRIED)

- **To the byte.** I had the page read each drawing both ways and laid them together: 220 pictures, from her deck and from the orbit by turns, with one ship to twelve, from 150 metres to twelve kilometres, by the naked eye and by both glasses, by day, dusk and night and under a coast. **839 drawings, and not a byte apart in any.** So no strength and no answer moves, for the orbit and from her deck alike.
- **The old page beside the new.** 98 pictures drawn from the same requests by the trunk's page (26809f6c) and by this one: 68 by day, dusk and night, and 30 under the land, with ships in plenty: the same words, the same strengths and the same picture in every one. (22 more under the land I threw out: the scene itself had come out otherwise from one run to the next, before any page saw it.)
- The orbit's and the deck's drawing leaves nothing of the canvas clear, so reading it with no sky behind it loses nothing: the bytes above say so for every scene I made.
- **Time.** Of a picture's two seconds and more here, the old page and the new were not to be told apart.

## (2) The tests (TRIED)

| | the trunk's page | e2854094 | 907a22c6 |
|---|---|---|---|
| The first copy handed every time, the brig in it | **fails**: "she lies that way and cannot be made out in it" | **fails** | passes |
| The same, the brig not in it | passes, as it should | passes | passes |
| A drawing lost, at five moments; lost past mending | all fail | pass | pass |
| The pilots' test | passes on my machine | passes | passes |

The whole file on 907a22c6: 39 passed, none skipped.

**The pilots' test gives nothing up** (READ, line against line). Every claim it made it makes still. Its floor is stricter, being of the view without the caption's band, and the search for the brig in the picture's own pixels is new. It is a strengthening and no wider, so I see no need of a second reader.

## (3) A drawing lost (TRIED)

I took the context away at six moments, once, twice and always, for the orbit, from the deck and for the thing in sight. And I killed the browser's own graphics process in the middle of a picture, five pictures running.

- **No empty or half-drawn picture is handed.** On the base, the first two kills each gave a model an empty view from her deck, with words of the ships in it. Here the first gave the picture whole, drawn again.
- **It has an end.** Two drawings at the most, then today's picture or none; with the context lost every time as well.
- **It never cries wolf:** in 310 pictures drawn in peace `lost` is never set. The page uses no scissor and no colour mask, which could have made the asking fail (READ).

## SHOULD: after a loss, a picture from her deck can still be another's (TRIED)

e2854094 says "and none for one from her deck". But the second drawing may find **no context to be had**, and then `glPicture` gives null, the road goes on to `shipPicture`, and the model is handed today's picture, the ship seen from off her side, with the caption "viewed from from her deck, looking ahead" and `from_deck` true. It is no made-up case: my browser refused a context after the second death of its graphics process, and the second picture came out so. The same for a picture of a thing in sight.

It is whole and tells nothing of who is in it, so I do not call it a must; and the base handed an empty one there.

**Least mend**, in `paint` (`client/painter.js`), before `made = gl || shipPicture(...)`:

    if (!gl && lost && req.aim) return Promise.reject(new Error("its WebGL context was lost, and " + why));

Tried in a copy: that picture is refused in words. Without `lost &&` it mends the trunk's own too, where the browser never gave a context at all (below).

## (4) No other telling is open to the stale read (READ)

I went through every `drawImage`, `getImageData`, `toDataURL` and `readPixels` of the client. The WebGL's canvas is copied in one place only, for the picture kept, once, straight after its first drawing and before the telling draws on it again; so the first copy is the right one. Each picture has a canvas of its own, a second drawing after a loss among them. The others copy ordinary canvases. **One word is not exact:** the chart's canvas is not drawn on once, but is the painter's one canvas, drawn on again for every chart. Its picture is read from it directly, with no copy between unless it must be made smaller, and each in a task of its own; I see no fault in it.

## FOR LATER (the same on the trunk)

- With no WebGL2 to be had, a picture asked from her deck is the ship seen from off her, under her deck's words. The builder has it in the report. In my trial, after two deaths of the graphics process every later picture of that page was so.

## What I did not check

Windows, a card, a browser that has never drawn (the test's stand-in for it only); the picture's budget test; a picture with the guns' smoke; the other files.
