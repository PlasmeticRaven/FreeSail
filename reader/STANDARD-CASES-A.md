# The standard cases, played: cases 1 to 6 and 14 to 17

*Player A, 26 December 2026, 09:47 to about 10:05 UTC. Played on commit 10f9717, which the lead's brief gives as code 0335b5bfd.*

## The table

| Case | At the prompt | By a stand-in station | Worked or broke | The first break | Bin |
|---|---|---|---|---|---|
| 1. The captain in the ship's own boat | played | played | **WORKED** for the player; **BROKE** for a seated captain | Seated captain: he goes down into the boat and may not `give way` or `come alongside`. He is stuck there | 1 |
| 2. A visit to another ship | played | see 15 | **BROKE** | In the convoy scenario: "The Nancy has no captain of her own to receive a visitor; there is no going aboard her." In the tender scenario the going and coming work, but nobody aboard says a word | 1 |
| 3. An officer sent across | played | see 16 | **BROKE** | No message can be delivered and no answer comes back; the officer aboard her is said to be on our own quarterdeck | 1 |
| 4. A visitor received | played | see 15 | **BROKE** | Nothing a player orders brings her captain in her boat; fetched in ours, he "came aboard" and then "Nobody aboard answers to 'Mr Wheeler'" | 1 |
| 5. A person moved for good | played, the taking set by the scenario or a director's order | not played | **BROKE** | The prize master is said to be on our own quarterdeck, and is not found in the prize | 1 |
| 6. Two boats out at once | played, her boat set going by a director's order | not played | **BROKE** (the boats are sound, the people are not) | As 3 and 4: Mr Pearce, aboard the Raven, is said to be on "the quarterdeck"; Mr Green, aboard us, is said not to be | 1 |
| 14. An officer of the watch | n/a | played | **WORKED** | none | |
| 15. A captain of a ship in company | n/a | played | **BROKE** | As case 1: "may not come alongside the Amazon without the captain: level 1 is beyond the station" | 1 |
| 16. A station that leaves its ship | n/a | played | **BROKE** in the captain's own boat and when the ship is taken; **WORKED** for an officer sent in the boat, aboard another ship, and ashore | The captain's own boat, as 15 | 1 |
| 17. A station let go and taken again | n/a | played | **WORKED** | none | |

**Three of ten worked whole or for the player (1, 14, 17). Seven broke.** The seven have few causes: see the order of mending at the end.

## How it was played

- **At the prompt:** the game's own console, `python3 -m freesail.ui.console`, typed at through a pty by `reader/play/play.py`. The time was moved with the console's own `tick`. The scripts are `reader/play/caseNN*.txt`; `reader/play/round.sh 01 02` plays them again. **The browser page was not played.**
- **The stations were a STAND-IN's, not a model's.** The game's scripted fake (`freesail.agents.fake.Fake`) was seated by `reader/play/station.py` and gave its orders through the station's own tools. No real model, door, command-line agent or desktop client was started, and no consent conversation was held. The player's lines went through the console's own line handler, in the same process. So nothing here tests the doors, or the conduct of consent. The scripts are `reader/play/stationNN*.txt`; `reader/play/stations.sh 14` plays them again.
- **What the game said** is kept in `reader/play/out/`.
- **Scenarios:** `tender` (the frigate *Amazon* at anchor, the cutter *Raven* two cables off) for most; `convoy`, `squadron`, `prize-home`, `encounter`, `captive` and `first-passage` for the rest.
- **What was set by the director's forms, and why:** in case 6 (and one try of 4), `person: "Mr Green" goes aboard the Amazon by the boat`, because no order of a player's sends for her boat. In case 5, `ship "Renard": struck to the Amazon`, to avoid a fight that is case 11's; `prize-home` makes its own prize by a scenario order. `captive` takes our ship by its own.
- Causes marked *(read)* are from the code; everything else was met in play.

---

## Case 1. The captain in the ship's own boat: WORKED for the player

`go to the launch`, `give way`, `pull for NE`, round by S and SW, `lie on your oars`, `step the mast`, `set the lug`, `steer north`, `take in the lug`, `come alongside`. The launch was hoisted in, the cable was as I left it, and the deck was mine again: "The captain has the command again; Mr Pearce gives it back." The first cutter did as well.

In a player's way:
1. BIN 1. Under the lug and making four knots, `where am I` says "10 oars out, lying on their oars". Untrue.
2. BIN 3. From the boat, `where is the ship` and `where is the Amazon` are refused: "Nobody aboard answers to 'the Amazon', and the chart has no mark of that name". The lookout calls one's own ship "Sail ho! A frigate". `come alongside` finds her regardless.
3. BIN 3. Nothing says that I am alongside and hoisted in; I learn it from Mr Pearce's giving back the command. I left the quarterdeck and come back "on the deck".
4. BIN 3. Going down into the boat is logged "Captain Bowen went aboard the sail."

Never said: that the ship's own name is no use from the boat, and that the primer's reading `in sight` must be typed `what is in sight` (`in sight` alone is refused as "not an order this ship understands").

**For a seated captain it broke: see 15.**

## Case 2. A visit to another ship: BROKE

**In the tender** the road itself is good. `go to the boat`, `come alongside the Raven`: "The Amazon's launch alongside the Raven; Captain Bowen went aboard her, the boat lying on her oars alongside." Her people are listed, her deck's orders are refused in clear words, and `go to the boat`, `come alongside` bring me home.

**In the convoy** (`convoy`, four merchantmen under my orders) I signalled them to bring to, hove to, went down into the launch, and only then was told: "Order not carried out ('come alongside the Nancy'): The Nancy has no captain of her own to receive a visitor; there is no going aboard her." No way past it was found. The other three ships of that scenario are written the same way (read), so there would be nobody to visit in it. The brig's own readings call each of them a merchant brig in company, with nothing to tell the player.

In a player's way, first thing first:
1. BIN 1. A ship put in company without an intent cannot be visited, nor sent to. (Above.)
2. BIN 1. **Nobody receives me and nobody answers.** "Good morning, sir", `ask the captain what water he has` and `tell the captain to weigh and follow me to Plymouth` are each logged as said, and there is no reply and no word that there will be none. She did not weigh. A visit has a going and a coming and no middle.
3. BIN 2. `come aboard`, which the refusal on her deck recommends, takes me home in HER boat and leaves my own launch and her crew lying off the Raven. `the boat` then says "the launch manned and away as a hull of her own", and every errand is refused "away already". `come alongside`, typed from the ship, does recall her; nobody says so until `go to the boat` is tried.
4. BIN 3. The tender, hailed, says "The Raven of Bristol, from Bristol for Torbay, in ballast", whatever was called to her.

Never said: that her captain cannot speak unless a model holds him.

## Case 3. An officer sent across with a message: BROKE

`send the boat to the Raven with Mr Pearce` sends him. The rest fails.

1. BIN 1. **The message cannot be delivered.** `... with Mr Pearce with a message: weigh at six ...` is refused: "Nobody aboard answers to 'mr pearce with a message weigh at six'". `send the boat to the Raven with the letter` is refused: "Nobody aboard answers to 'the letter'", though the same words serve for a boat to the shore. Written, given into Mr Pearce's hand and carried across, the letter stayed "in his keeping" aboard her. Carried by the captain himself and given to her captain, it "lies before Mr Wheeler, for his own hand to take", and he had not taken or acted on it five minutes later, when I left.
2. BIN 1. **The officer is said to be at home when he is not.** With Mr Pearce aboard the Raven, `where is Mr Pearce` says "Mr Pearce, on the quarterdeck", and `the people` lists him among those on our quarterdeck.
3. BIN 1. **The boat comes home without him, and no answer ever comes.** He has to be sent for (`send the boat to the Raven for Mr Pearce`). That worked once: "Mr Pearce came aboard from the boat". `ask Mr Pearce what the captain of the Raven said` was refused: "There is no officer of the watch at the station".
4. BIN 2. **She drifts off with him.** The Raven, whose whole duty is to lie in the road in our company, heaves to and drifts: seven cables off in half an hour, over two miles in an hour and a half. In case 6 the second boat was refused: "The Raven is a mile and a half off, beyond a boat's pull (1 mile); close her first", with Mr Pearce in her and ourselves at anchor.

Never said: that "with" leaves him there and "for" fetches him, at the time he is sent. The primer says it.

## Case 4. A visitor received: BROKE

1. BIN 1. **A player cannot bring her captain across in her boat.** The hail "captain, come aboard" is answered with her name and port. The signal book has No. 91, "the captain to repair on board"; it goes up, "The cutter hoists the answering pendant", and nobody comes.
2. BIN 1. **Fetched in our own boat, he is aboard and nobody can find him.** After I had visited the Raven, `send the boat to the Raven for Mr Wheeler` worked: "Mr Wheeler came aboard from the boat." At once: `where is Mr Wheeler`: "Nobody aboard answers to 'Mr Wheeler'"; `the people` leaves him out; `say to Mr Wheeler ...`: "Mr Wheeler has no station here". When a STAND-IN held her captain, `say to Mr Powell ...` did reach him and "Heard by Mr Powell" was printed, but `where is Mr Powell` still said nobody.
3. BIN 1. Before any visit, her captain does not exist: "Nobody aboard the Raven answers to 'mr wheeler'". A player who has never been aboard has no way to send for him.
4. BIN 2. Sent for, he could not be sent home in one of two plays: she had drifted a mile and a half (case 3, item 4). In the other our launch carried him back to her; I did not get aboard to see him in command.

Never said: that a captain must be visited before he can be fetched, and that signal No. 91 brings nobody.

## Case 5. A person moved for good: BROKE

In `prize-home` the reading is good: "the Deux Frères, taken, under Mr Ward with a prize crew of eight and 16 prisoners, for Falmouth, in company". Hailed within four cables, `hail the Deux Frères: Mr Ward, heave to` was answered "Aye aye: heaving to." and she hove to. That is the best thing in the case.

1. BIN 1. **The prize master is in both ships and in neither.** `where is Mr Ward` says "on the quarterdeck", ours; `the people` lists him with us. I went aboard the prize: her people are "Mr Winslow, master: in command", a mate, a second mate, and no Mr Ward; `the ship` there says "Commanding: Mr Winslow, prize-master", while `the prize crew` says "under Mr Ward". `send the boat to the Deux Frères for Mr Ward`: "Nobody aboard the Deux Frères answers to 'mr ward'".
2. BIN 1. **The prisoners are nowhere.** Our reading says 16 prisoners in her; aboard her, `the prisoners` says "no prisoners". The prize crew is eight by our reading and sixteen by hers.
3. BIN 1. **Nobody can be moved to a ship in company.** `transfer Mr Russell and six hands to the Deux Frères`, my own prize: "The Deux Frères is not yours to man". `transfer Mr Russell to the Raven`, two cables off: "The Raven lies beyond a boat's reach of you", which is untrue. Sent in the boat, an officer is only a visitor, and is listed at home as in case 3.
4. BIN 3. The prize for Falmouth answers a hail "from Guernsey for Brest", and answers `steer for Plymouth` the same way.

## Case 6. Two boats out at once: BROKE, by the people and not the boats

Our launch took Mr Pearce to the Raven while the Raven's boat brought Mr Green to us (the director's form). They crossed, both arrived at 05:23, and our launch came home to the booms; hers was seen to bring him, and nothing I read says when she got back.

1. BIN 1. Mr Pearce is given as "on the quarterdeck" and Mr Green as nobody aboard (cases 3 and 4).
2. BIN 2. Mr Pearce could not be fetched: she had drifted a mile and a half (case 3). The director's form then took Mr Green back over that same mile and a half.

---

## Case 14. An officer of the watch aboard us (a stand-in): WORKED

He took the station, was given the deck, reported aloud ("All plain sail is set, sir, and she goes along well"), took `tell the officer to steer west by north` and steered it, took in the topgallants on the captain's word, answered a question, and handed the deck back with a note. After that `steer south` was refused in good words. This is the soundest thing I played.

1. BIN 3. A line the model writes without `say to the captain` goes to its journal and the player hears nothing. By design *(read)*; a player waiting for a report would not know it.
2. BIN 3. `who has the deck` still reads "told: take in the topgallants; by the captain's word may take in the topgallants" after it is done and the deck is taken back.

## Case 15. A captain of a ship in company (a stand-in): BROKE

What works: she hears a hail and answers it by voice; she reads signal No. 91; in `squadron` the *Medusa* hoisted the answering pendant and hove to on ours.

1. BIN 1. **He goes into his own boat and is stranded.** `go to the boat` is accepted. Then `give way`: "The captain, of the raven, aboard the the raven's boat may not give way without the captain: level 1 is beyond the station." So with `pull for the Amazon`, `come alongside`, `easy all`. `come aboard`, which another refusal tells him to try: "She carries no boat: the ship's file lists none." In the same minute `the ship` tells him "Her orders are the boat's (give way, easy all ...)". He found no way out, and could give his ship no order from there. The same befell a stand-in captain of our own ship; there the player's `come alongside` brought him back. The game gives a station in a boat the reach of a visitor aboard a stranger *(read: `movement.visitor_station`)*, so this is not my script's doing.
2. BIN 1. **The visit can be made only by a road nobody names:** `send the boat to the Amazon with Mr Powell`, himself, works, and so does `come aboard` home. Aboard us he can speak and be spoken to: "The captain to the captain, of the raven, aboard the amazon: Weigh at six and follow me."
3. BIN 1. **He cannot keep company with us in the tender**, the scenario made for it: `keep station on the Amazon` is refused, "Her hull sleeps (she is at far detail)", while she lay within a boat's pull of us. The scenario's own cap of nought does this *(read)*.
4. BIN 3. The names read badly: "aboard the the raven's boat".

Not played from his side: receiving a visitor (case 4) with a stand-in in her captain's place.

## Case 16. A station that leaves its ship (a stand-in)

- **An officer sent in the boat, aboard another ship: WORKED.** `where am I` was right at each step ("aboard the Raven, on the quarterdeck, a visitor, of the Amazon ..."), he spoke there, `come aboard` brought him home, and he took the deck again.
- **Ashore: WORKED.** "Where am i: ashore", home by the boat, the deck again. BIN 3: his `come aboard` was answered "The ship does not lie at this port", untrue while she lay there.
- **A captain in his own boat: BROKE.** Case 15.
- **His ship taken: BROKE.** BIN 1. In `captive`, "The officer of the watch's station is unbound: taken in the prize"; the station is released and the game saved. The person is a prisoner somewhere, and the station can no longer read, speak or be there. The primer (chapter 27) says a captive's station stands down, so this may be the game's intention; it is not what this standard case asks, and the player, taken in the same minute, goes on: reads, speaks, gives his parole. **The owner's to settle.**
- BIN 2, WITH A CAUTION. Seated again after the taking, the station came back not to Mr Pearce the prisoner but to the watch of the taken ship, and "the deck, given by Mr Gordon", the captor's prize master. `where am I`: "no people are kept". My script seated him directly; a real door might refuse. Worth one look, since it is a model's seat.

## Case 17. A station let go and taken again (a stand-in): WORKED

A captain of the Raven stood down with a note: the game was saved, the Raven went on under her own captain, and he came back to the same quarterdeck with his journal kept. The officer, stood down by the player with the deck in his hands, did the same: the deck went to the captain, and the second seating was said in the log.

1. BIN 3. The player is told nothing in our log when the other ship's captain leaves or returns.

A PAUSE was not played.

---

## What I did not play

The browser page; the doors and consent; any case at night; case 1 in the brig, cutter or lugger; case 2 to a stranger or a foreigner; case 5 by a real fight, or carried to port; cases 5 and 6 from a station; the pause in 17; saves. The variations played were: another boat (the first cutter), and case 2 at sea in the convoy.

## What to mend first

1. **A seated captain must command his own boat, and be able to come home in her.** Going down into the boat is an ordinary act, and today it takes a model out of the game with its ship left behind.
2. **Say truly where people are.** One mend of `where is`, `the people` and the words said to a named person: ours aboard another ship are "aboard the Raven", visitors aboard us are listed. It is the untruth met most often: cases 3, 4, 5 and 6 all fail on it.
3. **Let any ship in company be visited and sent to.** In the convoy, the most natural place for it, there is nobody aboard any of them.
4. **Give the captain nobody holds a few plain words and deeds.** Receive a visitor, answer a question or say he cannot, take a letter handed to him, and do the few things his ship already does by hail or signal. Without it cases 2 and 3 have no middle, however well the boats run.
5. **Make an errand to another ship a whole errand.** `with a message` and `with the letter` accepted, delivered into her captain's hand, the boat waiting a little, the officer home with the answer.
6. **Make the prize one ship with one company.** Mr Ward in her, in command, out of ours; her prisoners in her; the counts the same from both decks; and men able to be moved to her.
7. **Have her captain come when he is bidden.** Signal No. 91, or the hail, brings him in his own boat and sends him home in it; it is the only way case 4 can begin as a player would begin it.
8. **A consort told to lie in the road should lie there.** The Raven's drifting off turned three good boat trips into people left behind.
9. **`come aboard` from another ship should use one's own boat when she lies alongside**, or say that she is left and how to recall her.
10. **Settle what a captured officer's station is** (case 16): stood down, as the primer has it, or a prisoner who can still speak, as the player is.
