# VERDICT-58: 8d06fb8c (`claude/ships-boat-look`): the view in the boat

**NOT YET on 8d06fb8c7f2c8338eeb69f8f7bde9d78565108f7: one must, cured by one condition.** All else I was asked of is right. Second reader; read 1 January 2027, Python 3.11.18, Linux, in a browser, beside the trunk at 24bb47386.

## THE MUST (TRIED on both): the clock held, `go to the launch`, and the picture is the frigate stripped of her sails
- **Played:** the frigate hove to, the clock held, the order typed in the page's own box. The caption says "the Amazon's launch". The picture is the frigate, every sail gone from her and her ensign on the wrong staff. It stands until time runs: ten seconds watched.
- **Trunk:** nothing is drawn, and the words say why.
- **From the deck,** after a single tick: the eye is put at the launch's height, under the frigate's bottom.
- **Coming back aboard,** where the change is in the last picture before a hold: the launch under the name "Amazon", with a mast, a yard and a pendant.
- **How long:** with time running, until the next picture, so a second at most at 1x. The `tick 60` button, which brings more than one picture, shows her rightly.
- **Why:** `client/app.js:660`, `var same = ...`. The last skeleton is kept where the snapshot is the same one. The new ship's drawing (`takeFollowedShip`) comes after the snapshot and asks to be drawn, and the old skeleton is drawn again.
- **The cure is proved:** in a scratch copy, one more condition, that the ship is the one last drawn. Held, in orbit, from the deck, going down and coming back: right each time.
- **The new test** gives the order and 60 ticks with it, so it did not meet it. The held clock is the case to add.

## 1. The view in her (TRIED): right
Once drawn: in orbit and from her stern sheets, her oars laid in, out, and at the stroke; her mast stepped and her lug; her ensign on its staff; her boards, thwarts and sides with no sea inside her; her ship beside her, in her own sails. The words say "you are in the Amazon's launch".

## 2. Smoke, flashes, lanterns and the roll (TRIED)
My probe of verdict 47 with the view in the launch and the frigate firing and showing lights, in a four-metre sea: at seven moments, in orbit, from the sheets and through the glass, her smoke, her flash and her lanterns stand where her hull puts them, to the millimetre, while we roll 2 degrees each way and she 2.4. The smoke does not follow the boat's roll.

## 3. The page's cost (TRIED)

| Launches pulling about the frigate | Trunk | Hash |
|---|---|---|
| none | 15.9 pictures a second, 5.3 ms of script each | 16.6, 5.4 ms |
| twenty, all drawn | 11.0, 23.6 ms, snapshot 143 KB | 11.4, 21.4 ms, 145 KB |

No cost shows. By the default setting five of the twenty are drawn. (Software drawing on this machine, tests running beside: to compare, not to quote.)

## 4. Hoisted out and in; the old stand-in (TRIED)
- **Astern on her painter** she is drawn once, by the towed boat's own figure, before and after she was manned. Manned, she is the hull alone; her ship's own list says "away", and nothing of her is drawn astern.
- **Hoisted in with the view in her:** the view goes back to the ship, orbit or deck, and no error.

## 5. The frame's test, old beside new (READ)
`test_with_no_rig_to_draw_neither_view_keeps_the_last_ship` protected that the canvas, its caption and its buttons go when a hull is not drawn. It does still, by a hull asleep, which is the case that is left. The same for truth 7-544, `test_mends_109` and the browser plan: each now says what is drawn in the boat.

**Run here:** the boat's and the frame's tests, the mends, the deck places, the ships in sight and the pictures: 129 passed.

## Edges
- **Older, the same on the trunk:** hoisted in, she is served as a boat in sight for up to a minute more, with her mast standing though it was never stepped. She is seen beside her ship, and on the booms at once. And the ship is not in sight of a boat just manned until the next minute, so for that minute the launch lies alone on the sea.
- **Back aboard** from a view from the deck, the view is "from her forecastle", where it was from the quarterdeck.
- **The oars are still:** one pose for the stroke and one for lying on them. They do not move between seconds.

**Not checked:** the picture given to a model, a boat lost with the view in her, boats by rule (they come by 9c68a67f's successor), the plain SVG view.

Probes: `reader/probes/p61/`.
