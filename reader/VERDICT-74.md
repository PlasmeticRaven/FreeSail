NOT YET for `c2f88ff41b6e0e05fd06e81c00b63d2f06a43bae` (package 152's bundle, carried fault 627): ONE MUST, new with the mend. The fault itself is mended.

One reading, 1 January 2027, the three commits above the trunk `361853dea`, by a scripted model; no real program. Scripts and the tried mend: `reader/asked-again-74/`.

## MUST. A yes that seats nobody

One model holds two stations and leaves both in one second (the clock held). It is asked, and says yes at either of the two: the door raises an error, and nobody is seated. And so on: each new program of it is asked, says yes, and is not seated (`raises.py`). On the trunk it is seated. With a second between the leavings, or the yes said at a third station, all is well.

Why: the yes is written at one of the two leavings. The new rule of two at one tick finds the other with no answer, and `reseat` refuses.

**Least mend, tried** (`one-yes-mend.diff`, some ten lines in `_after_consent`): the one answer, be it yes or no, is written at every leaving of that model that was waiting. All twelve short scenes then seat it. The package's two files of tests and `test_consent_promises.py`: 307 . passed. Test wanted: two stations left at one tick, yes at each.

## What holds

- **The fault as found** (`again.py`): it leaves the officer's station, says yes at the captain's, is seated, stands down, and the word is said again, there or by the officer's old chat: asked before it is seated, at all three stations, in the same program and from a save by all three roads. On the trunk the old chat's word was "already kept", and the model was seated unasked.
- **Random walks** (`walk.py`): leavings, yeses, standing down, old chats, saves opened in the program and by another. The bundle: 28 walks, 353 askings, never unasked; seven ended in the must's error. The trunk: 14 walks, 184 askings, three unasked, one error. With the mend: 32 walks, 419 askings, never unasked and no error.
- **After a no** the word said again changes nothing. **For good** is for good. A station it holds elsewhere it goes on holding.
- **An officer with the deck who leaves in mid-watch:** the log says so once, the deck and his leaves are the captain's at once, the ship stands on. Under a director's seat (`director.py`): the seat ends; the director may give it again; its door is asked first, and after the yes the officer has the station, and not the deck, till the captain gives it. He leaves again and is asked again, as often as he does. The same over a save.

## Not checked

The whole suite; the door's words; plants; a leaving in a broken second (read, and its tests run with the mend).
