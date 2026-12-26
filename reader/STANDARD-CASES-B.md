# The standard cases, played: 7 to 13 and 18 to 20

*Player-reader B, 26 December 2026, 09:47 to about 10:35 UTC. Played on the trunk as found checked out, commit 10f971778 (the clone is shallow, so I could not check it against 0335b5bfd). Nothing of the game was changed.*

| Case | Played | Worked or broke | The first break | Bin |
|---|---|---|---|---|
| 7 Into port and ashore | Falmouth, three times | BROKE the first time; worked twice after | The pilot, given the conn to take her out, puts her aground | 1, 2 |
| 8 A person ashore found again | Falmouth, twice | BROKE | A second order for the boat is refused, and two people are "in the boat" for good | 1, 2 |
| 9 A passage | Falmouth to Plymouth; Falmouth to Brest | WORKED in both; BROKE in a third scenario | The ship's own rules captain takes the deck and runs her aground | 1, 2 |
| 10 A ship met | The encounter, five starts | BROKE; got past by steering by hand | `chase` is lost, or steers away from the chase | 1 |
| 11 A ship taken | The first action; a French brig | BROKE; possession can be had by hand | She strikes and is never taken; or is taken with "0 hands" and lost | 1, 2 |
| 12 A prize brought home | The shipped prize-home, three times; my own prize, twice | BROKE; not got past | The prize never comes into port: no court, no landing, no money | 1 |
| 13 Our own ship taken | The captive, parole given, and refused | BROKE after a good start; not got past | The captor never reaches Brest | 1 |
| 18 Saved and opened | In 1 (the boat), 7, 11 | WORKED | None. Middles of 2 and 15 not played | none |
| 19 An older save | Six kept saves | WORKED | None, on 10 to 30 minutes each | none |
| 20 The first hour | From the start page | Under way: worked. The rest: BROKE in part | The page has no `help`, and the plain words for the boat lead nowhere | 1 |

**How it was played.** Cases 7 to 13, 18 and 19 at the console, in a pty, by typed lines alone; case 20 at the harbour page in a browser. The clock was held and moved by the console's own `tick N`, so the console games play again to the same words. `reader/play/play.py run reader/play/case07.play` plays one again; `case20-page.js` does the start page. Play `case18a` before `case18b`, and `case18c` before `case18d`, `case11h` and `case11i`; `case18e` before `case18f` (they open its saves).

**Where a scene was set.** `prize-home` and `captive` are shipped scenarios whose own world order makes the prize, or strikes our colours, two minutes in. For a brig a frigate could take I used `reader/play/french-brig.yaml`: prize-home with that world order, the intent and the director taken out. I gave no director's order myself.

**A correction to my early word.** It was stamped 10:25 UTC; the clock said 10:19. It also gave case 7 only its first playing with the pilot. Played again with topsails set before weighing, the pilot took her out well. The captor in case 13 was given as 18 hours at sea; I followed her for 40.

## Across the cases: the captain who takes the ship

This met me in 9, 10, 11 and 12. In a scenario with an `intent`, five minutes after the start the rules captain, who is **the player's own person by name**, takes the ship over. He does it although the player has already given orders, and he replaces them. He stands aside only at the next order after that.

- In the encounter I ordered `chase the cutter` at 10:00. At 10:05: "Captain Bowen: keeping station ... shaping a course for 49 53.7 n 5 26.7 w", and she wore away from the cutter, which was then two miles off.
- Nothing at the start says that he will. `captain: carry on` is named only when he stands aside. `captain: stand aside`, the natural answer, is refused as "an order to the world, not to the ship".

**BIN 1.**

## Case 7. Into port and ashore

**BROKE at the last step the first time. Worked end to end on the third playing** (`case07`, `case07b`, `case07c`; lesson-falmouth, the frigate).

Took the pilot, gave him the conn, anchored in the outer road by my own order, went ashore, visited the tavern and market, bought a ton of tin (`case07c`; it was in the hold afterwards), came back aboard, weighed and sailed.

**The first break.** I weighed with no sail set, and half an hour later set plain sail and typed `let the pilot take her out`:

> The pilot: port 2 points; steer SSW for Falmouth outer road, as near as she will lie.
> The pilot warns: shoal water, two fathoms, two cables ahead; the deeper water is to starboard.
> She has taken the ground aft, on mud ... She took the ground on the flood; the master thinks she will float as it makes.

Twelve and a half hours later she was still there. `heave her off` and `kedge her off` are not understood (the second does suggest `lay out a kedge`, which I did not try). Got past only by playing again: once on my own helm orders, once with the topsails set before weighing, when the pilot took her out properly.

Other things in the way:
1. BIN 1. The pilot stands on into shoal water he has himself just warned of.
2. BIN 1. `weigh anchor` with no sail set is taken without a word, and she drifts up the harbour on the flood.
3. BIN 1. Coming in, the pilot's courses put her aback twice, with the Black Rock four cables ahead.
4. BIN 1. `come aboard` is refused while the launch is on her way back to the ship ("wait for her at the quay"). She does not come back by herself, nothing ashore says when to ask again, and I waited hours. `hire a waterman` is the other way off; that refusal does not name it.
5. BIN 1. `go back to the ship` is answered "'go' is a console command, not an order to the ship".
6. BIN 3. The tavern says "the talk of the port is heard", and none is; I found no words that asked for it.

**Never said:** set sail before you weigh; `the places ashore` lists where one may go; the boat takes about an hour and a quarter there and back.

## Case 8. A person ashore found again

**BROKE** (`case08`, `case08b`). `send the boat ashore with Mr Ward` works, and he comes back in the same boat. I found no words that leave a man ashore: `send Mr Pearce ashore`, `land Mr Ward` and `send Mr Ward ashore in the boat` are not understood. So the case as written could not be begun, except by going oneself.

**The first break**, in both games:

> `send the boat ashore with Mr Morris` ... Order: send the boat ashore with Mr Morris.
> `send the boat ashore with Mr Ward` ... Order not carried out: The launch is away already.
> *(two and a half hours later, the launch back and hoisted in)* Where is Mr Ward: Mr Ward, in the boat. Where is Mr Morris: Mr Morris, in the boat.
> `send for Mr Ward` ... Mr Ward is in the boat; he cannot be sent for.

The refused order has moved the man, and the officer properly sent is stranded with him. Not got past. **BIN 1 and BIN 2: two people lost to the ship by an ordinary slip.**

Others:
1. BIN 1. While Mr Ward was really ashore, `send for Mr Ward` said "he cannot be sent for", and not how he comes back.
2. BIN 1. `send the boat ashore with Mr Pearce to buy one ton of tin` is taken, and the boat goes "for the prices". No tin is bought and nothing says so.
3. BIN 3. `send the boat for Mr Ward`, with him on the quarterdeck, sends the boat ashore for the prices.

## Case 9. A passage

**WORKED** twice.
- Falmouth to Plymouth in the frigate by my own orders (`case07b`): under way in the evening, anchored in Plymouth water at 01:46, stores and people as they should be.
- Falmouth to Brest in the merchant passage under its own book (`case09d`): 40 tons of tin aboard, the pilot taken, anchored in the Bay of Brest.

**BROKE** in `dispatches-falmouth` (`case09`, `case09b`), a cutter under way in Carrick Road. The scenario is written for a model captain, but the harbour offers it to anybody. I gave a course and sail; at 05:05 the rules captain took her, and "She has taken the ground forward" at 05:10 in one game and 05:22 in the other. In a third I took her back at once and stopped with the land still close ahead, so I cannot say she is easily saved. **BIN 1 and BIN 2.**

Others:
1. BIN 1. `shape a course for Plymouth` lays a line across the land, says so inside a long sentence, and steers it. The same order for Falmouth put my damaged cutter ashore (case 12).
2. BIN 3. The account was four miles out on arrival at night, with the Knap two cables off.

## Case 10. A ship met

**BROKE on the ordinary word, `chase`; got past by steering by hand** (`case10`, `10b`, `10c`, `10d`; the last is the one to play).

**The first break.** `chase the brig`, given while she was wearing, is taken: "Gave chase to a brig ... bearing SSE. Helm ordered: steer SSE". Five minutes later, with nothing said of the chase, a standing order of the starter book puts her on N by W, and she stands away for half an hour.

**The second.** Given again later, `chase` steers wide of the ship:

> Gave chase to a brig **right ahead, bearing SE by E**, drawing aft 7 degrees since the last, the course led 60 degrees to larboard of her. Helm ordered: steer **ENE**.

It happened with the brig in case 11 too: brig SSE, the course led 70 degrees to starboard. From the code, the lead is worked from the bearing at the last `chase` order, however long ago and whatever the ship did between; I read that and did not test it.

With `steer SE by E` and `steer E` I closed her within the hour. She answered "The Two Brothers of Falmouth", and `hail the Two Brothers` and `chase the Two Brothers` then worked.

Others:
1. BIN 1. **The false colours are told only when the rules captain has the deck.** In the two games where I had taken it, the cutter's reply to the private signal was logged and nothing said it was wrong. In the three where he had it: "The cutter answers the private signal wrong: a stranger under false colours, an enemy."
2. BIN 1. `steer for the cutter` is answered with a list of ports: "The chart has no place named 'the cutter'; it names Agadeer ... and 1141 more." No refusal named `chase`.
3. BIN 1. Her name does not hold everywhere: `where is the Two Brothers` is refused, no signal can be addressed to her by name, and the log goes on calling her "a merchant brig".
4. BIN 1. She says she is "from Falmouth for Falmouth".
5. BIN 3. The start page names the cutter as "Renard of france", which gives away the ruse.

## Case 11. A ship taken

**BROKE, in two ways** (`case11b`, `case18c`; the first action). The fight itself holds together: an hour and a half, much rigging shot away, and "A cutter has struck her colours!"

**The first break, leaving it to the captain.** With the enemy struck two and a half cables off, he could not heave to (no head sail left). From 11:57 to 15:00 he ordered the chase of the struck cutter 51 times, going into irons again and again. She sailed on, "23.7 cables right ahead, struck". She was never taken.

**The second, taking her myself**, three minutes after the strike:

> Possession taken of the Renard: Mr Pearce and **0 hands** put aboard her, 29 of her people prisoners.
> *(two hours later)* The Renard, our prize, is retaken (the prisoners rising).

The hands were all at work knotting and splicing, and only idle men are drawn. That is the state of every ship just after a fight. Waiting fifteen minutes gave six hands (`case11i`), but nothing says to wait. I found no words that send more men. **BIN 1 and BIN 2.**

Others:
1. BIN 1. My frigate could not catch the French brig, by `chase` (above) or by hand, in five games; she starts with no way on and the brig is soon miles off. Part of that may be my handling.
2. BIN 1. In prize-home, Mr Ward is prize master of the prize and at the same time "on the quarterdeck" of the frigate.
3. BIN 1. At noon after the fight my own person was in the gunroom, unordered, and `the enemy` and `the prize` were refused until I typed `come on deck`.
4. BIN 1. The boat's refusal tells the player to send "Mr Pope". I saw no Mr Pope in her muster.

## Case 12. A prize brought home

**BROKE, not got past** (`case12`, `case12b`, `case12c`; prize-home). The frigate anchors in Falmouth outer road and her captain is "in port". The prize, "for Falmouth, in company", sails about outside.

- In one game she obeyed `make the signal to anchor` and anchored three miles from the frigate. Seven and a half hours after the signal no court had been named.
- In the other two she hoisted the answering pendant to the same signal and was still under sail two hours later.
- In `case12b` I waited until the afternoon of the second day.

So her prisoners were not landed, no court was named and the purse did not change. **I did not see a court sit**: the primer gives it a week from her coming in, and she never came in.

My own prize, the Renard, fared no better: retaken once (above), and once left five miles astern as a "straggler".

Others:
1. BIN 1. **There is no plain way to send a prize in.** `send the prize to Falmouth`, `send the prize into Falmouth`, `tell Mr Ward to go in and anchor` and `say to Mr Ward: go to Falmouth` are all refused. Hailing her was refused each time I tried because she was too far off.
2. BIN 1. The frigate loses her on the way: "By the captain, on passage: shortening sail (the squadron's book)" takes her down to three reefs in a moderate breeze, and the brig still falls four miles astern.
3. BIN 1. `let the pilot take her in`, while she lies at anchor, is taken ("has the conn") and nothing happens. Weighed on the ebb, he worked at it for an hour and a half and ended further out.

## Case 13. Our own ship taken

**BROKE after a good start, not got past** (`case13`, `case13b`; the captive). The strike, the prize crew aboard us, the cabin, the question of parole in the captor's words, and both my answers were read rightly. `where am I` is always true.

**The break.** The Didon, "bound for Brest", never gets there. After 40 hours of game time she was still beating off the Isle Vierge, missing stays and taken aback again and again. With parole refused I followed her about eleven hours, and it was the same. So I was never landed.

In the longer game her own deck work was nine times refused in the words meant for the prisoner:

> Could not brace up for the helm: You are a prisoner aboard the Didon; her deck is not yours.

That line did not come in the shorter game, where she also got nowhere, so it is a fault but not shown to be the whole cause. **BIN 1.**

Others:
1. BIN 1. `ask the captain when we shall reach Brest`: "Her captain here goes by his own orders, and answers no question". A prisoner has nobody to talk to.
2. BIN 3. The French captain is Captain Lowe, with officers Lane, Donovan and Burgess.
3. BIN 3. The captor stays at quarters for days, and the log fills with hands "taken from the guns".

## Case 18. Saved and opened in the middle

**WORKED.** Saved ashore in the tavern, ashore waiting for the boat, in the launch, in the fight, and just after the strike. Four of the five were opened: the same place and time each time, and the journeys ashore and in the boat were finished. The fight, saved and opened, gave its next 2,400 ticks **line for line** as the game that was never closed. The save made waiting for the boat was not opened.

Not played: the middle of case 2 (the other ships were three miles off and I did not get aboard one) and of case 15.

## Case 19. An older save

**WORKED**, on short runs. Opened by `--load`: the three m5c saves, the letter in hand, the m8a visit, and pkg138 with two stations. All opened at their own place and time, said plainly which build wrote them and what is new since, and ran on 10 to 30 minutes. In the letter's save, the letter was brought to the cabin and read. I did not play any of them to a journey's end. The five fixtures that are a checkpoint with no `.json` beside it were not tried.

## Case 20. The first hour

**Under way: WORKED. Beyond that, BROKE in part** (`case20-page.js`). I played the first game before reading the primer beyond its opening on the port. The later parts of case 20 came after the other cases, so they are kinder to the game than a true newcomer would be.

The begin page is good: one game to start with, what it is, how long it takes. `make sail` and `tack ship` worked at once. Saving, and taking the save up again from the begin page, worked.

What stood in the way:
1. BIN 1. **`help` is refused**: "'help' is not an order this ship understands. An order begins with a verb such as set, take in, furl ...". The console has a `help`. On the page the answer is the *library* button, which no refusal mentions.
2. BIN 1. **The boat.** `lower a boat`, `get in the boat`, `launch the boat`, `row`, `row to the ship` and `come back to the ship` all fail, and none of the answers names `go to the boat`, `give way`, `pull for the ship` or `come alongside`. "An order begins with a verb such as set, take in, furl" is said even to somebody sitting in a boat.
3. BIN 1. **Untrue:** `come aboard`, typed in the launch, is answered "You are aboard already, on the quarterdeck."
4. BIN 2. **Beginning another game from the harbour throws the running one away**, eighteen minutes past its save, without a word. *End the game* is meant to warn; *begin* did not.
5. BIN 1. The order line's own hint offers `follow "Medusa"`; typed, it is "not a line of play".
6. BIN 1. The first game has no other ship, coast or port, so nothing in groups two and three can be begun there. `lower the boat` is refused with "There is no port to deal with".
7. BIN 3. The library's first page speaks to a model ("as the model reads it", sizes in tokens).

Of the groups: a boat case was begun and finished; a port case begun; a ship was made out but not closed; no prize was tried from the page.

## What I would mend first

1. **The captain who takes the player's ship after five minutes.** He should not replace orders the player has given, and the start should say who has the deck. It spoils the opening of every scenario with an intent, and it wrecked one twice.
2. **`chase`.** It is the word for closing a ship, and cases 10 and 11 rest on it. It must hold through a manoeuvre, or say it is given up, and never steer sixty degrees off a ship right ahead.
3. **Possession after a fight.** A prize crew of none should not be possible; draw men from their work, or refuse and say why. The rules captain must be able to take a ship lying struck beside him. This is the reward of the longest thing a player does.
4. **The prize into port.** An order to send her in, a prize that anchors where the court can sit on her, and the prisoners landed. Without it no fight pays.
5. **The boat order that strands people.** A refused order must move nobody. It is small, certain, and costs officers for good.
6. **The captor who cannot reach port.** Being taken is meant to be a beginning, and now it is the end of the game. The prisoner's refusal must not fall on the captor's own hands.
7. **The pilot.** He should not take her into water he has warned of, and he should say that he needs sail set, and the anchor up, before he takes her.
8. **Refusals that name the right word.** `help` on the page; the boat's words when one is in or near a boat; `chase` for `steer for the cutter`; never "You are aboard already" to somebody in the launch.
9. **Warn before a new game replaces an unsaved one.** It is the one plain loss of a game I met.

## Not played

The middle of case 2 and of case 15 for the saves; a court's sitting and the prize money; landing as a prisoner, exchange and court martial; a second prize; a passage to any port beyond Plymouth and Brest; any of this with a model seated.
