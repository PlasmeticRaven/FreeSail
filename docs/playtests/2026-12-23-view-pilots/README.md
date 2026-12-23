# Pilots of the view, for the owner's play (23 December 2026)

Built by the ships session on the owner's word (Part F, V-g61), after the owner's notes 6 and 7 of
10 December. Gated by nobody; on the trunk nowhere. `claude/ships-scratch-view-pilots` is on the
trunk and the ships in view; `claude/ships-scratch-owner-play-view` is the same on the gate's build,
as the owner plays it.

- **The page, "from the deck":** the eye fixed on her quarterdeck at a man's height, turned freely by
  dragging and held short of straight up and down; the wheel takes up a glass of 8 and of 20 times,
  with a tube drawn round the view; a double-click looks ahead again.
- **A model, by `ship_view` under `--picture orbit`:** `from_deck` with any degrees from her bow;
  `focused_on` a sail or a mark in sight, named as for a bearing; `glass` low or high. Looking at a
  thing from her deck, the eye goes to the rail on its side, and up on the poop for one abaft the
  beam. With `focused_on` alone she is seen from off her on the far side, raised above her trucks.
- **The plain request** under the same switch is the page's orbit, its height (8 degrees) and
  distance fixed, 1,280 by 720 pixels, and says how many of the ships in sight are in it and where to
  stand for more.

Measured on the owner's machine, six ships in sight: a picture 0.5 to 1.4 s in the page; 40 KB to
1.05 MB. One past the bound of 1.5 MB is drawn smaller.

Judgements of the builder's, the owner's to change: the glass's two powers (a source is owed), the
eye's height (1.65 m), its place on each ship, the height of view (45 degrees), the orbit's height
and distance.

Seen and left: a furled sail is a thin grey strip on its mast close to; from a two-decker's or a
three-decker's quarterdeck the poop hides what is astern, from the page's fixed place as in life; in
that morning's rain the land is hardly seen, by the glass or without; a ship other than the player's
has a flat sea about her (fault 260). Not tried: night, a fight, a gale, every ship's deck.

## The owner's hotfix (the same day)

"Sending back for a hotfix: certain nearby elements are culled out while the view looks directly at
them." (V-g63), with three pictures from the San Josef's quarterdeck, looking down
(`owner-hotfix-1.webp` to `-3.webp`). The deck underfoot was not drawn, and the gun decks were seen
through it. A face that ran from before the eye to behind it was let go whole: a point behind the eye
was given a false depth. Mended at that cause in the view's shader, for every face
(`4-the-hotfix-from-the-same-places.jpg`); a test stands on every ship's deck and poop and looks
down in 72 ways, and failed on many ships before.
