4b6f5967 (439 whole, with 442): NOT YET. Two musts, both about prizes, both ruled on already. Three shoulds, one of them a line of your ruling carried a step further.

# A ship left lying by her captain, and signals of long before

Read and run at f6bc02c7..4b6f5967, Python 3.11, each run under a time limit. Every model in it is a script; no agent program or desktop client was started, and no model's API called. My scripts are in `kept-38/`. Most scenes were sailed at 65d8d899; the one commit above it touches a few lines of the letting go, and I ran both musts and S1 of VERDICT-37 again on 4b6f5967.

## MUST

**M1. Our own officer's prize, left hove to, is taken up a minute after that officer comes aboard us.** (Sailed, `ours.py`; sent early.) A French brig strikes; our officer, a model, is her prize master; "send the boat to the X for Mr Ward". Her log: "a hostile stranger is near; he takes her up". The stranger is our own frigate: a prize is French still to her own judgement (`Dealings.ship_nation`), and the watch asks it every minute. By your ruling the watch alone judges by the nation she was given.

**M2. A prize is kept hove to for a captain who is our prisoner.** (Sailed, `prize.py fetched`; sent early.) A rules' officer of ours is her master; her old captain, a model, is fetched aboard us by our boat. The hold is laid on our prize "till her captain is back". Only M1's error frees her. **With M1 alone mended she lay hove to all the eight hours I ran, 17 miles off by the end,** her intent "carry the prize to Falmouth". So both go in one commit.
*Mends (1) and (2), tried (`mend38.py`):* both scenes come right, and so does the third, a ship possessed while her captain is already aboard us.

## SHOULD

**S1. What he is told at his coming home can be untrue, twice over.** (Run, `book.py`, `keep.py silent`.)
- "Your book stands as it was": it had gained "the leg", which shapes a course for Falmouth every hour. He did not leave it there, and it works under him.
- "The deck is yours again": said also to one who fell silent aboard us. He comes home without the deck, and the rules' captain commands still.

*Least mend (not tried):* "Your book has the lines of the rules-based captain's state in it as well", and the deck's half only where `a.deck`.

**S2. A ship aground at her anchor is said to be "at anchor no longer".** (Run: Falmouth, 24 hours, low water.) She was at her anchor all the time, and afloat at 30 hours; she was not sailed from port. `_left_lying_no_longer` asks whether she lies before it asks whether she is aground. *Least mend (not tried):* ask `p.aground` first.

**S3. The new question, who else has her station, should ask what mend (1) asks.** (Read.) It counts any visitor whose own post is her captain's, and so counts her old captain, our prisoner. Our officer let go aboard us would then mark nothing, and she would be kept as held for the prisoner. Fault 446 hides it today: the two are bound one over the other, and the prisoner is off the list. The day 446 is mended it shows. *Least mend (not tried):* count only one who is the person that holds her captain's post.

## WHAT WAS ASKED

- **(a) My three scenes: cured.** "Steer south", "heave to": hove to for 26 hours, kept awake. "Heave to" alone: hove to at 20 hours; taken up before the 22nd, "the land is close under her lee". Her captain sent home in our boat: held till he steps aboard, and hove to as he left her.
- **(b) The watch.**

| the scene | what she does |
|---|---|
| wind 31 knots on the shore, awake | kept; the land is never within a mile and a half of her lee in five hours |
| the same, asleep | taken up with the land close under her lee; not ashore in six hours |
| 45 knots | taken up at once for the gale, and beats. Half a mile off the land at three hours; I stopped there. That is his judgement, not the hold |
| a French privateer from nine miles, by night | taken up before she is within a mile, and she hauls off; not struck in six hours |
| the same by day | she did not come near in six hours, and nothing stirred |
| at anchor in port, 30 hours | at her anchor; S2 |

  An anchor that drags is no reason to him till she is aground or adrift (read); his book had none before either. **Taken up, she goes:** three miles off in half an hour in the signal's scene, beyond a boat's pull; her captain may have no way home. The report says so.
- **(c) 442.** One who commands looks every minute, so six minutes lose nothing (read). The stand-in lets be what is long down. One held by a director's order loses now what came down during the hold; the report says so, and I think it right.
- **(d) A ship whose captain is not away:** nothing else that I found. The hold is laid only from a visitor's road, and the watch is kept only in that hold (read).
- **(e) The word at home** is given once, in the captain's first sample there, and names the true cause and time. For the prize of M2 it was kept ready for our PRISONER: "You left her hove to". Mend (1) ends that.
- **(f) A signal left flying** (`flag.py`). It comes down of itself after a glass, so none flies for hours. Made once before the captain left, it was never obeyed or answered: not in four hours, nor at home, nor after a pause. Her captain had it in the ship's log before leaving; the commander has only the want of a pendant. The order is lost unless it is made again. By your ruling that is as meant. Made again it takes her up (the builder's test).
- **S1 of VERDICT-37:** her old captain let go, she is held still; both let go, the rules' captain has her. A director, and a model aboard a third ship on business of its own, are not counted: it asks for a visitor whose own post is hers (read).
- **My wider tests on my three mends found nothing:** `test_captain_away`, `test_signal_long_past` and the prize tests, on 65d8d899: 45 passed. The third mend was among them; you have ruled it out of this piece, and I did not run the rest of the suite on it. A second frigate of ours, and an enemy of her captor's, I have not sailed.

## WHAT RAN

- 65d8d899: `test_captain_away`, `test_signal_long_past`, `test_visitor_ashore`, slow ones too: all passed.
- 4b6f5967: the same with `test_captain`: 70 passed and none failed when I wrote this; not yet at its end.
- Plants: the new lines of the letting go out: its test fails, and only it. The hold not laid: eleven fail. Five more are running; I send word if any is not caught.
- `ruff` clean on the seven Python files.

## NOT CHECKED

- The save's side (`Captain.left` in a save), by your brief. The rest of the suite.
- A ship dragging in an open road; a gale coming on a ship asleep; a ship lying a-try as she is left.
