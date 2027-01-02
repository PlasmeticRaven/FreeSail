# VERDICT-79: the frigate's rooms, cfc7b9a0369910a138860531661d2e8427786aa4

**NOT YET, by two musts, both of the glass and what is named from below.** All else asked by name passes.

Read: the delta 0a9fe775c..cfc7b9a03. Ran on Python 3.11.18, Linux, the cloud's Chromium, by software (and the browser as downloaded, for the times).

## The musts

1. **From the cabin a model is refused a ship on the beam that a player there sees.** TRIED. A brig five cables off at 110, 90, 60 and 0 degrees from the bow: "Nothing in sight answers to 'the brig'". At 172, 150 and 125 the model has her. On the page a player in the cabin steps into the starboard quarter gallery and has the brig abeam with the naked eye (bearing 86, 783 m). Cleared for action with the guns run out it is the same: the model's own picture from the cabin to starboard shows open gun ports with daylight in them, and the brig square on the beam at 700 m is still refused by name, while the galley gives her. Where: `looks_out` (`freesail/world/stands.py`, `ASTERN_BY` 60 for the cabin, whatever else is open) and `cabinOf(...).window` (`client/below.js:703`, the stern panes alone). The owner's word is "the model should get the same view a player does below". The mend, as words: give the cabin its gallery windows always, and the open ports of the coach and bed place when they are open to it, both in what it may be asked and in where the glass is put. (0 degrees is rightly refused; it is no part of the must.)

2. **From the sick berth, with her guns out, the glass is put inside a gun.** TRIED. Every picture is black: to starboard and to larboard by `facing`, and the brig by name at ten bearings (60 to 120, 240 to 300): mean light 14 to 24 of 255, where the galley's are 182 to 224. Cleared and not cleared alike. The words say "What is seen from her sick berth, looking at a merchant brig, to starboard, through the glass (8 times)", and nothing says that a gun hides her. Where: `window` of the forecastle's space in `client/below.js:632` gives the middle of the open port, two centimetres within her side, and a gun run out square fills the middle of it. (That the eye is within the barrel is my reading of the place and the picture; that the pictures are black is tried.) From the galley the nearest port's gun lies to one side of the picture and the glass is good. The mend, as words: put the glass beside or over the barrel, or at the next open port that is clear. No test looks at a picture taken through a port.

## What was asked by name

- **(1) The four lines of `painter.py`: PASS.** TRIED. The four are in the pictures' captions and words from the four rooms. A ship with no rooms says what she said, to the letter: every other ship (20), seven places, five ways of asking, 700 answers on each tree, and a comparison of the two lists shows no difference. **The owner's word is kept** astern by the windows, and in nothing hidden that I found but by the two musts.
- **(2) The budget, 1.5 to 3 seconds: PASS, what it protects is kept.** TRIED alone on a quiet machine: it passes, and so does the new ten-second test from her deck. What it protects is that a picture comes within the owner's figure, and 3 seconds is the owner's. The rooms cost her under two tenths of a second from off her, and nothing I can measure from her deck. Medians of five, base then this hash:

  | | the cloud's browser | the browser as downloaded |
  |---|---|---|
  | from off her | 0.48 s, 0.66 s | 1.47 s, 1.51 s |
  | from her deck, second run | 0.64 s, 0.63 s | 2.00 s, 1.97 s |

  What is given up: a picture grown to twice its time now passes unseen.
- **(3) Fault 689: PASS, closed.** TRIED by my own crash under the ship, the deck and the chart: each had back to the byte (4.2, 3.9 and 1.9 s), and the next ones too. The painter's own renderer killed 0 and 0.25 s into a drawing: the same picture to the byte in 3.7 s; on the base every picture after it was refused to the end.
- **(4) Below, cleared and not, by day and by night: PASS but for the musts.** TRIED, all four rooms on four facings by a model. Cleared: walls, doors, table and cot gone, the gun deck open from the stern windows forward, the sick berth struck, the galley fire out, the gunroom beneath left as it was. By night: lamps lit, windows dark. On the player's page the cabin was entered while she was being cleared, by day and by night, then the guns run out, the galley and the gunroom: the page follows, and it raised no error.

## Tests

The twelve files that bear on it: 521 passed, 1 failed. The one is `test_the_picture_from_her_deck_comes_within_the_owners_ten_seconds`: its first picture took 10.64 s with my own probes running beside it. Alone, it passes. The changed tests are passed by name as moved: the budget, `test_the_tool_asks_the_picture_from_where_the_station_stands`, the holes of her inside (11 to 13), the cabin's place in the deck's places, and the frigate's lights.

## Shoulds and edges (they hold nothing)

- A glass asked for from a room towards no window is left out without a word: the picture comes without it.
- In the sick berth, uncleared, a model looking to larboard has nothing but canvas close to.
- The ten-second test counts the browser's start: beside other work it can fail for that alone.
- The renderer killed twice running: that picture is refused in words, the next drawn. The whole browser killed: every picture refused after, as on the base.
- By reading: another frigate cleared for action is drawn with her cabin walls up.

## Not checked

The player's own glass at a gun port in the sick berth. Windows. A browser with a card. The saves (the door's reader has them). The time of the pictures from the rooms themselves. The whole suite.
