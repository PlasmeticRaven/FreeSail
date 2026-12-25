# Verdict: the boats and the visiting captains, as mended

Read on the stage c3fe2e17 (tree 6382861a), and for the edge piece also on 6c0466fc (the stage + 4fb3889f).
Everything below is TRIED unless marked READ.

| Piece | Verdict |
|---|---|
| The boats and the visitors, by **312261d2** | **PASS** |
| (a) my two musts of de02c661 | closed |
| (b) where the lines met (body record, acts that bring a man home, 391) | holds |
| (c) the player as the visitor | holds for our captain; at an officer's seat, one line FOR LATER |
| The edge piece as on the stage (1d6a3639) | NOT YET: one must, sent early |
| The edge piece by **4fb3889f**, on 6c0466fc | **PASS**, one small should |

## MUST (on the stage; mended by 4fb3889f)
`Vessel.put_out` promised that no ship goes out while anybody holds a station in her, and did not count the
player's seat. By ordinary orders (`natural.py`): the player, seated as our officer, sent to the X by boat; she
sails home to Falmouth; at her voyage's end she is out of the world with him in her and his seat gone. The same
at the region's edge, and, at her voyage's end or her course's, for our captain with no seat while the page
follows his own ship (`edge.py`). A model on the same visit was kept. The trunk loses the ship too.

**A correction to my early word:** I said that after the loss the prompt is the Amazon's. It is so BEFORE the loss
as well, and on the trunk (first line of FOR LATER). The loss itself stands as I said.

## (a) MY TWO MUSTS: closed
- **M1** (`fetched3.py`, `quiet.py`, `roads.py`). Fetched aboard us, the prize's captain is "the captain, of the X,
  aboard the Amazon". Our watch is free, and given to another model; the X's captain's is refused to a third.
  Sent back, he is her captain with her brief, and his orders are taken. Let go abroad, he is found again in her.
- **M2** (`burn.py`, `roads.py`). Burnt while he visits: he is ours, "without a post", answers `where am i`, holds
  nothing of ours; our watch is given. The same for the retaking (the game's function, called by hand).
  With him in the boat, "burn her" is refused: the boat is away.
- **Loads.** Visiting; our watch manned; back; burnt; let go; taken again: by checkpoint, transcripts and acts
  the same seats, people and logs, no partings. The parting I had by transcripts at de02c661, and the line
  missing by acts (`last.py`), are gone.

## (b) WHERE THE LINES MET: holds
- **The body record.** The moves written are right in the boat, aboard her, home again, with the page
  following his own ship, and at a seat; the same after each road of a load (`visit.py`).
- **An act that brings its man home.** A prize's captain, a model, comes home by his own "come aboard": the same
  seats and logs by all three roads, and an hour on where I ran on (`acts.py`, `seated.py`).
- **391.** A visiting captain lets go aboard us: the rules' captain takes his ship up and fills away; the next
  holder has her; all three roads the same (`acts3.py`). Under a director's order to heave to, he waits until that
  order runs out.
- **399, a model visitor** aboard a ship the business drew: kept at the edge, at her course's end and at her
  voyage's end.

## (c) THE PLAYER AS THE VISITOR
Our captain, gone by boat, saved in the boat, aboard her, after words said there, and home again: by checkpoint,
by the file alone, by transcripts and by acts he is where the save has him, the ship followed with him. "say",
"go below", a refused "steer west" fall in HER log; the same words after each load do the same; he comes home the
same from each. At an officer's seat the body, the seat and the moves load right by each road; see the first line below.

## THE EDGE PIECE BY 4fb3889f, on 6c0466fc
- **She is on the sea with him in her:** at a seat and with none, at the voyage's end and at the edge (`keep.py`),
  and by ordinary orders at Falmouth, at a seat and with none, some eleven hours of play on (`natural.py`).
  The seated one loads the same by all three roads (`natload.py`).
- **Where the two functions meet:** seated aboard a ship not followed, and aboard with no seat while the page
  follows his own: the right ship is kept. A second ship, nobody in her, is put out beside her each time.
  The player's own ship is not kept by it when he is out of her (she is never put out in any case).
- **When he is home** she is put out, if far off and her voyage over. Awake near us, with her voyage over, she does
  not vanish as he is fetched off: she was there a quarter of an hour on (`fetchhome.py`).
- **SHOULD (small).** One ship IS kept by mistake: the player seated as our officer in one ship, and our captain,
  whom nobody plays, a visitor in another. `players_person` then takes our captain for the player, and that
  ship is kept too. Nothing is lost; she only stays. Least mend, tried in the probe alone (`keep2.py`): ask
  `knowledge.the_player` in `_has_the_player`. The other scene I tried it in (no seat, the edge) stays right.

## FOR LATER (the same on the trunk)
- The player seated as our officer and gone aboard another ship has our captain's prompt at the page: `where am i`
  says the Amazon, "come aboard" says he is aboard already, and `follow` is refused, so I found no order that
  brings him home. (The deck's orders are then judged as our captain's.)
- A prize's captain who is a model: the rules' captain is marked `seated` False in play and True after a load by the
  acts. The logs were the same, an hour on too.
- A man of ours whose station is let go goes out of the world with the ship he visits (met on the stage).

## WHAT I RAN
My scenes of de02c661 again, and the new probes named above, all under time and memory limits. On the stage:
tests/test_door_follows.py and tests/test_visitor_ashore.py, slow ones too: 55 passed.

## NOT CHECKED
The whole suite; tests/test_crews.py (the lead's run); Python 3.12 and later; the doors themselves (the desk in process,
with a stand-in); a prize retaken by a fight, or sentenced in port, with her captain on a visit; the player's own
seat as a prize's captain; the one sale of cargo in the edge piece's later commit (merged in 6c0466fc: READ only); a save
of the owner's. The ship drawn by the business was entered by the game's own function, not by a boat.
