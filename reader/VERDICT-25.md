**NOT YET: TWO MUSTS.** One is new with d0ee5acf: a model that asks for a prize's captain's station is seated at another post, in another ship. The other is of the first commit, f8be637e, which I passed, and I missed it there: loaded by its acts, an older game can forget that a model left it for good.

What 059ffd13 was made for holds. A man home from the shore has his station, let go or held, by the checkpoint, by the transcripts and by the acts, at the first load and at the second and third.

Read: 059ffd13 and d0ee5acf, played on your stage 8e9589ca. Older saves were made by me on 5301c3f9 (the merge before them) and on 3fbe49be (the trunk before fault 318's mend). Python 3.11, four cores, scratch copies. Stand-in seats only: no command-line agent program and no real model was started. TRIED = I ran it and saw it. READ = I read it and reasoned. "The three roads" = checkpoint, transcripts, acts, each compared on every ship's log, seats, deck, list of stations and who is bound.

## MUST

**M1. Asked for the prize's captain's station, the door gives our officer of the watch's, in the other ship. TRIED, by the harbour's own door.** `freesail/world/movement.py`, `station_with_its_person`; `freesail/agents/remote.py`, `home_harness`.
- The Amazon's officer of the watch, held by a model, goes to the X as her prize master. His seat goes with him, and is the X's captain's. His client goes: it is let go, and the page lists it in the X.
- Another model asks for the X's captain's station; consent, a yes, the drill. It is seated at **the Amazon's** officer of the watch's. "Heave to" is answered "The officer of the watch has not the deck".
- Asked for again, the X's captain's station is refused to everybody, "held by TWO". Nobody holds it, and her prize master stands in her with no model.
- On 5301c3f9 the same scene, by the program's hand, gives the X's captain, and she heaves to.
- The ruling is right for a *visitor's* voice, and for one who asks for the Amazon's watch. But this seat, let go, is at a post of the ship he now belongs to, and he is bound to it. By the ruling's own words the captain's station is the X's.

*Mend, tried and not whole.* (a) Such a seat stays where it is; and (b) one who asks for the Amazon's watch is given a new seat there. With both, the door's scene is right by the three roads. But when both seats are taken, **the load by the transcripts stops with an error**: "a game has one harness to a station" (two seats with one home). So do not take it as I made it. The simpler way, not tried: let the seating carry which station was asked for, and move the seat only where it was the one at home.

**M2. An older game, loaded by its acts: one that left for good may be seated again. TRIED.** `freesail/core/acts.py`, `give`.
- On 3fbe49be: our officer's seat is let go aboard the X, he goes home, and a third model is seated in the dead seat, as fault 318 had it. It leaves for good.
- That save, with no checkpoint, is loaded here. The loader takes the acts' road, it being another build's. The man's station goes home with him, as is now right. But the third model's acts are written under the station's old name, in the X, where no seat is now. They fall away without a word: its seating, and its leaving.
- `seating` then says that it **may be seated**. By the checkpoint and by the transcripts it may not.
- Where it had not left but was *held* at the save's end, it is not at the station at all. The station is shown let go, by the model before it.
- The loader says that the replay parted, and nothing of the model. It is so on f8be637e too.

*Mend, tried:* the move writes on the seat where it was let go, and `give` hands a state for a station that is not there to the seat that was let go under that name. It is barred again, and in the other case it holds the station. I ran my own scenes with it, not the tests.

*With package 138 (8341a5d1, joined by me in a scratch copy; one conflict, in `acts.py`):* it is barred, by 138's own rule. But the held one is lost still, and the loader says something false: "the Amazon's officer of the watch **was never aboard the X** in the replay". He was, and had gone home. If 318 goes in before 138, this is a must for 318. If after, the false sentence is one for the joining.

## SHOULD

None.

## MAY

- **Y1. The visitor's voice stays when he is made prize master from the visit. TRIED**, held, and let go after. The X's list keeps "officer of the watch, of the amazon, aboard the x", though his seat is the captain's. READ: `_station_follows` does not unbind it. Older, I think.
- **Y2. The owner's hand and a man whose seat is held. TRIED.** "person: Mr Newton comes aboard the Lynx" brings the Lynx's officer off the shore with his seat held. "person: Mr Pearce comes aboard", for our own, is refused, "held by a model". The two ships are not treated alike. He can say `come aboard` himself.
- **Y3. While a model holds the prize as her master, the Amazon's watch is refused. TRIED:** "held already". Older. But by "a station is its ship's post" she might be owed one.

## What you asked

**1. 059ffd13, by the three roads.**
- *The Lynx's officer*, let go on the way or ashore, by his own word or by his client gone; home by the director's `person:`; taken again. **The same by all three**, and at a second and third load. TRIED. *Our own officer*, ashore from the Lynx, home by `person:`: the same.
- *The act made twice:* the scenes in which the act is truly made (another man bound; the prize) load the same three times over by the acts. One act in the record, and never a second. TRIED.
- *A save of before, with no such act:* by its checkpoint, always as it was. By its acts, the road the loader takes for it: the same for another man bound and for the prize. For a man who went home, M2. From 5301c3f9 a man home from the shore parts in one ship's log, and the loader says so; his seat and his deck are right.
- *A save of before by the transcripts:* it parts, as the seat is moved at the seating where it was not in play. The loader says so. It takes that road only where I force it.
- *Can the act part a replay that did not part before?* I found none. Where the man is where he was in play, it makes the same move; where nothing is to be moved it does nothing. READ: a build before this one passes over the act without a word, and leaves the seat in the other ship.

**2. The post.** By the three roads, second and third loads too, but for M1:
- The visitor's seat, taken again abroad and then at home: right. TRIED.
- The Amazon's watch manned in the Amazon after her officer has gone as prize master, let go before he went or after: right. TRIED, with a real "take possession of her".
- Another man bound to the watch while the first visits, his seat let go or still held then: right, and the first man's coming home moves nothing. TRIED.
- *Made prize master from the visit:* let go before, or after, the Amazon's watch is manned in the Amazon with the deck; held, his seat becomes the X's captain's. TRIED, but the X had drifted out of a boat's pull, so I had the prizes' own function make him master and not the order.

**3. Held, and brought off the shore by the director.** The Lynx's officer: his seat goes home with him, still held, and has the deck; let go and taken again there, it is good. **The same by the three roads**, saved ashore, at home, and after. TRIED. For our own, Y2. *The builder's test, c76cb63a, is that scene* (it puts him in the other ship by the program's hand, where mine sent him by the boat), and it fails when the mend is undone. It saves and loads nothing; my scene is what stands for the three roads.

## What ran

- `pytest --slow -n 2`: visitor_ashore, between_hulls, consort_leaving_saved, replay, checkpoint: **107 passed, none failed** (32 minutes).
- c76cb63a's test, alone: passes. With the mend in `orders.py` undone it fails, on the seat being a visitor's still.
- My own scenes, as told.

## Not checked

- `_aboard_again` by a real boat from the shore for one let go, but by the commit's test.
- The player's own prompt on these roads.
- A passenger, a captive, a man dead or his ship lost, with his seat let go abroad.
- Two people of one name: a seat finds its man by his name (READ).
- 303's commits, which others read; the rest of the suite; Windows; the page in a browser.
- Any real model, and any saved game of the owner's.
