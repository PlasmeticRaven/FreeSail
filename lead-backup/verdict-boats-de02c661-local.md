# Verdict: the one joined tip de02c661 (stage cfc28934, tree 5667084d)

**FAIL, on two musts.** Both are older than this tip: the trunk does the same. Everything asked to be
closed is closed, the loads are sound, and the three "machine's" failures do not occur here.
The musts stand because they are in the very thing these commits set out to make right (whose seat a
prize's captain holds), and because the claim made for the guard is not true of them.

TRIED means I ran it by a probe of mine or by the tests; READ means I only read the code.

## MUSTS

### M1. A prize's captain fetched aboard us by our boat, his seat held, loses his ship. TRIED
Scene (orders only; `fetched.py`, `fetched3.py`): the X is taken, Mr Ward (our officer of the watch,
a seated model) has her. "send the boat to the X for Mr Ward", then "send the boat to the X with Mr Ward".
- Aboard us he is told he stands "as the officer of the watch, of the X". He is her captain.
- The desk lists him as "The officer of the watch, of the Amazon, aboard the Amazon", so his seat counts
  as the one for OUR watch: another model asking for our watch is refused (409, "held by ... Stand it
  down first"), while another model asking for the X's captain is seated.
- Sent back, he is "officer of the watch" in the X with the officer's brief. The helm is refused him.
  Nobody is at her captain's station, though the ship's own record of her master still names him.
- The same on 24eda90b and on the trunk. It goes against ruling 530.

Cause: the visitor branch of `movement.put_aboard` takes `h._home or (from_hull, h.station)`. A prize's
captain still keeps `_home` = (our ship, officer of the watch), so his old post is used, not the one he left.
The loads of this scene: checkpoint right; by acts, seats right, but the X's log lacks one line (the
handing over of the deck to him) that was in play (`last.py`).

A mend I tried in the probe's own process only (`mend.py`): in that branch use `_home` only if the man is
a visitor already, else (from_hull, his station now); and let `Seat.gone` ask a visitor's home hull, else
the hull he is in. With it he is "captain, of the X, aboard the Amazon", our watch is free and given, and
he goes back as her captain with the helm; checkpoint and acts right. **It is not enough alone:** the
load by transcripts then parts (seats and logs), as the save keeps the seat's station of now and not its first.
The seat's first station has to be kept in the save as well.

### M2. The prize burnt while her captain visits us: he belongs to a ship that is gone. TRIED
Scene (`burn.py`): as above, and with him aboard us "burn her". The log says the prize crew is home again.
- He is still of the X: `where am i` "no people are kept: the ship is not in a world"; `come aboard`
  "there is no person to go anywhere"; a visitor's brief; a director's order "Nobody named Mr Ward is
  among the people". I found no order that mends it.
- His seat stays held and shuts our watch.
- The same on the trunk.

Cause: `prizes.burn` makes the master ours again only if it finds him aboard the prize. With him aboard
her, all is right (seat let go, he is home, our watch is given). The mend for M1 frees our watch but
does not mend his state; `burn` must bring home her master wherever he is.

## SHOULD
- S1. The prize retaken while her captain visits us (`prizes._free_people`, **called by hand**, not by a
  fight): his seat is let go, but he is "aboard the Amazon, in the cabin, a prisoner" in his own ship, and
  the next to ask for our watch is given that visitor's seat ("officer of the watch, of the X, aboard the
  Amazon"). The same family as M2, and best mended with it.

## MAYS
- A trunk checkpoint taken after two boats are sent for two visitors, before either comes alongside, does
  not say whose man each fetches. On the stage each then carries the wrong captain (they are changed
  over). It is the old build's fault carried on, and no one is lost; a boat could prefer her own ship's
  man when the ship is not told.
- The man without a post is "the mr pearce": "You: Mr Pearce, the mr pearce". Drop the "the" and keep the capital.
- "a passenger gives no order of the ship. The captain allows it with 'tell the mr pearce to set the
  royals'": the way named does work (tried), so the first sentence is more absolute than the game is.

## THE FIVE ANSWERS
1. **All four closed. TRIED** (`musts.py`, `waits.py`).
   - My must: with our officer in a prize, held or let go, our watch is given through the desk to another
     model and to the same one. Each door's key finds its own seat. A third asking for the X's captain is
     refused. "stand down the officer of the watch" stands down the right one.
   - From S2, a man home without a post (made by hand): he is told so in the brief, `where am i` is right,
     his orders are refused, and he shuts nobody out; when the watch falls free it is given.
   - The waiting seat: Mr Pearce, given our watch, visits the X, comes back and is seated; both roads of
     load right, no partings.
   - The desk's list says "The captain of X".
2. **Agreed as far as it goes, but the claim is too wide. TRIED** (`homeby.py`). No order I tried (the player's
   transfer, boat and recall; his own transfer and boat; the director's) brings him home as one of ours with
   the seat held. Reached by hand, the guard does what it says and its checkpoint opens the same. But
   "fetched by our boat he comes as a visitor" is M1 (a visitor with the wrong post), and "his prize
   burnt, his seat is let go first" is untrue when he is not in her (M2).
3. **Sound. TRIED** (`saves.py`, `broken.py`). Six saves (prize; leave; lieutenant, officer and captain in
   no boat, each with leaves; boat out), made on the trunk and on 24eda90b, opened on the stage by
   checkpoint, transcripts and acts: seats, people and leaves right, no partings, the game runs on.
   A man in no boat AND a leave: the leave stands, he is put aboard with his line said, and he can order by it at
   once. With the hearing of the leaves made to fail: replay allowed, it is replayed and says so; replay
   refused, the checkpoint opens, says that nothing told or allowed stands, and he is still put aboard.
4. **Loads and loses nobody; each boat sets down her own man. TRIED** (`boats2.py`, two ships whose captains
   have the same id). Outward and homeward right, and after a checkpoint and a transcripts load. A
   trunk checkpoint loses nobody; see the first may for the one case that goes wrong.
5. **I do not see them. TRIED**, Python 3.11. tests/test_company_moved.py whole: 87 passed on the stage and 87
   on the trunk, the xebec cases among them. `-k truth_7_905`: 19 passed on each. So they are not failures of
   the commit here; that they are the other machine's is likely, but I have not seen that machine.

Also: tests/test_between_hulls, test_visitor_ashore, test_door_follows and test_boat_names, slow ones too,
on the stage: 98 passed.

## READ ONLY
The causes named above, apart from what the tried mend bears out.

## NOT CHECKED
The whole suite; Python 3.12 and later; the command-line and MCP doors themselves (the desk was called in
process, with a stand-in model); harbour launches; any save of the owner's; the wording of the officer's
leaves, beyond their loads; the player's own seat as a prize's master; a prize retaken by a fight.

## KEPT
Scripts (*.py) and logs (*.txt) are in this folder. The bulky saves are removed; `saves.py` and `boats2.py`
make them again.
