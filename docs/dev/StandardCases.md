# The standard cases

*Begun by the lead, 26 December 2026, on the owner's word of that morning. The owner amends this list; it is the owner's game.*

## Why this page

The owner, 26 December 2026, about 09:33 UTC, word for word:

> "Man, you really are checking some edge cases, huh. Is it perhaps not more important to make sure that the standard cases work before tracing every edge case for every feature? I mean this mostly in reference to things like boats and travel between ships or to various places in the world being extremely brittle, and people and stations not being very durable or generalized in the world, and these problems existing whilst hundreds of "faults" are found and stacked up. It seems like we should be able to solve these things fairly rapidly at a basic systematic level so that they function in their standard cases, without worrying about all the edge cases first. Could we figure out where this obsession with very dubious faults comes from? Are you truly using your judgement to decide what is and isn't a fault? Feel free to push back if you don't agree."

And, about 09:43 UTC, to the lead's four proposed changes, word for word:

> "I like your idea there for a standard-cases list, and, even further, I think we should organize real playtests besides myself including seated models where relevant, as it is true that I am the only one for the most part seeing "real play", and that is clearly where things are showing up that aren't evident or prioritized just from design and contained testing. At the least, a reader should actually play these standard cases today and give a bucketed list of the faults it finds most important in actual play in each standard case.
>
> Otherwise, your changes are approved as proposed."

So: the ordinary things a player and a seated model do are written down here, played from end to end, and kept working before any corner is chased. A fault that breaks one of them outranks everything else on the list of carried faults.

And, about 10:16 UTC, on how the gaps are to be mended: by "focused condensation of parts of the code which are duplicated functionally or are being held in a specific, incorrect shape for adherence to tests", and not by more large refactors (word for word in `docs/dev/CarriedForward-M7.md`; the working rule is in rule 10 of `docs/gates/README.md`).

## What a standard case is

An ordinary journey of play, begun and ended as a player would begin and end it, by the game's own door and its own orders, with nothing done by a test's hand. Not one behaviour: the whole of it, there and back. It is PLAYED, and it has a scripted end-to-end test that plays it the same way.

## The three bins for anything found

1. **BREAKS A STANDARD CASE:** a case below cannot be carried through as a player would carry it, or the game says something untrue on the way.
2. **LOSES SOMETHING, IN ORDINARY PLAY:** a ship, a save, a purse; or the conduct of a model's consent goes wrong on a road that ordinary play takes.
3. **EDGE:** everything else, however true. It is written down in one line and holds nothing; it is not scheduled, not put to the owner, and gets no reading of its own.

Only the first two are scheduled or hold a hash.

## The cases

Each is played for the player at the prompt and, where it says so, for a seated model. "A model" here is played by the game's own stand-in model in a reader's hands; a real model is seated only by the owner, or by a plan the owner has agreed.

### People and boats

1. **The captain in the ship's own boat.** Go down into the boat, command her (oars, sail, helm), pull clear and round, come back aboard. The ship is as she was left, the deck the captain's again.
2. **A visit to another ship.** Be pulled to a ship lying near, come alongside, come aboard as a visitor, be received, speak with her captain, take leave, and be back aboard one's own ship.
3. **An officer sent across.** Send an officer in the boat to another ship with a message; it is delivered; the officer and the answer come back.
4. **A visitor received.** Another ship's captain comes to us in that ship's boat, comes aboard, is received, speaks, leaves; that ship has its captain back.
5. **A person moved for good.** A prize master and prize crew put into a prize; an officer or a passenger moved from one ship to another: then of that ship: named, placed and obeyed there, and gone from the first.
6. **Two boats out at once.** Ours to her and hers to us in the same hour: each carries its own people and both come home.

### Ports and places

7. **Into port and ashore.** Come in, anchor, go ashore (or send the boat with somebody), go to a place there (the quay, the agent, the tavern), do its business, come back aboard, weigh and sail.
8. **A person ashore found again.** Somebody left or sent ashore is found, sent for, and brought back aboard.
9. **A passage.** Sail from one port to another and arrive where the game says, the people and the stores aboard as they should be.

### Ships in company, and prizes

10. **A ship met.** Sight her, close her, hail her, learn who she is, and deal with her by that name afterwards (an order, a question, a signal).
11. **A ship taken.** Chase, fight, she strikes; take possession; a prize master and crew are aboard her; her people are prisoners where they should be.
12. **A prize brought home.** Send her to a port, or keep her in company; she arrives; her prisoners are landed; the court sits; the purse changes.
13. **Our own ship taken.** The player's person is a prisoner, and the game goes on truly from there (carried aboard the captor, parole, landed).

### Stations: a seated model

14. **An officer of the watch aboard us.** A model takes the watch, reports, takes an order from the captain and carries it out, hands the deck back.
15. **A captain of a ship in company.** A model commands a consort: keeps company, answers a hail and a signal, and does cases 1, 2 and 4 from its own side.
16. **A station that leaves its ship.** The model's person goes into a boat, aboard another ship, or ashore; or its ship is taken: the station is still that person's and can still act truly where the person is.
17. **A station let go and taken again.** The model leaves or is paused; the ship carries on under her own captain; the station comes back to the same person.

### Saves

18. **Saved and opened in the middle.** In the middle of cases 1, 2, 7, 11 and 15: save, leave, open: the same place, people and logs, and the journey can be finished.
19. **An older save.** A save of the last gate's build opens on today's trunk and plays on.

### The first hour

20. **A new game from the start page.** Start a game, get under way, and begin one case from each group above, with nothing the player needed to know that the game did not say.

## The open faults against these cases

`docs/dev/FaultBins-2026-12-26.md` (the index's drafter, 26 December 2026, from the entries, nothing played) sorts the 343 faults then open or in hand: 84 break a standard case, 25 lose something in ordinary play, 222 are edges, 12 unsure. By the case each breaks first: into port and ashore 18; our own ship taken and a captain in company 7 each; a visit, a ship taken and an officer of the watch 6 each. Its judgement: four pieces of systematic work would clear about 46 of the 84: one record of where every person is with one mover; a station that stays with its person and a ship always commanded; a ship under her own captain going out, finding her way and anchoring; one true account of what the ship is doing. What the players find in play outranks that page.

## The table

One row for each case as it is played. Filled by the readers who play them; the first playing is of the trunk's code of 26 December 2026 (0335b5bfd).

**Player A's playing (26 December 2026, 09:47 to 10:05 UTC; the console, typed at through a pty; the stations a stand-in's; the browser page not played):** `reader/STANDARD-CASES-A.md` on `claude/reader-standard-cases-a` at e50cb1d, with its play scripts and what the game said. THREE OF TEN WORKED (1 for the player, 14, 17); SEVEN BROKE, from few causes. ITS ORDER OF WHAT TO MEND FIRST: (1) a seated captain commands the captain's own boat and can come home in her; (2) `where is`, `the people` and the words said to a named person say truly which ship a person is in, visitors included: this one untruth runs through cases 3, 4, 5 and 6; (3) any ship in company can be visited and sent to; (4) a captain nobody holds receives a visitor, answers, and takes a letter; (5) an errand to another ship carries a message and brings the officer back with the answer; (6) a prize is one ship with one company, her prize master in her and her prisoners in her, the counts the same from both decks; (7) her captain comes when bidden, by signal or hail, in that ship's own boat; (8) a consort told to lie in the road lies there; (9) `come aboard` from another ship uses one's own boat when she lies alongside; (10) what a captured officer's station is (settled by the owner on 26 December: the station stays with its person).

| Case | Player at the prompt | A seated model | What broke, first thing first | Bin |
|---|---|---|---|---|
| 1. The captain in the ship's own boat | WORKED | BROKE | A seated captain goes down into the boat and may not `give way` or `come alongside`: stranded there, the ship left behind (mended in package 151's boat piece, not yet on the trunk) | 1 |
| 2. A visit to another ship | BROKE | see 15 | In `convoy`: "The Nancy has no captain of her own to receive a visitor; there is no going aboard her." In `tender` the going and coming work, but nobody aboard says a word | 1 |
| 3. An officer sent across | BROKE | see 16 | No message can be delivered and no answer comes back; the officer aboard her is said to be on our own quarterdeck | 1 |
| 4. A visitor received | BROKE | see 15 | Nothing a player orders brings her captain in her boat; fetched in ours, the visitor "came aboard", then "Nobody aboard answers to 'Mr Wheeler'" | 1 |
| 5. A person moved for good | BROKE | not played | The prize master is said to be on our own quarterdeck and is not found in the prize; 16 prisoners by our reading, "no prisoners" by hers; nobody can be transferred to her | 1 |
| 6. Two boats out at once | BROKE | not played | The boats are sound; the people are wrong, as in 3 and 4 | 1 |
| 14. An officer of the watch aboard us | n/a | WORKED | none | |
| 15. A captain of a ship in company | n/a | BROKE | As case 1: "may not come alongside the Amazon without the captain: level 1 is beyond the station" | 1 |
| 16. A station that leaves its ship | n/a | BROKE in the captain's own boat and when the ship is taken; WORKED for an officer sent in the boat, aboard another ship, and ashore | As 15; and at a taking the officer's station is simply released | 1 |
| 17. A station let go and taken again | n/a | WORKED | none | |
**Player B's EARLY WORD (26 December 2026, about 10:22 UTC; the console through a pty and the harbour page in a browser; the trunk's code; the written report and its scripts follow on `claude/reader-standard-cases-b`, and some long runs were still going, so these rows are provisional):**

| Case | Player | What broke, first thing first | Bin |
|---|---|---|---|
| 7. Into port and ashore | WORKED in, anchored, ashore and back aboard; BROKE going out | `let the pilot take her out` put the frigate aground on the mud, and she had not floated twelve hours later; by the player's own helm orders she got out | 1 |
| 8. A person ashore | BROKE | No words were found that leave a man ashore. `send the boat ashore with Mr Ward` while the boat is away is refused ("The launch is away already"), yet he is "in the boat" for good and cannot be sent for, and so is the officer properly sent: two people lost to the ship | 1 and 2 |
| 9. From one port to another | WORKED by the player's own orders, Falmouth to Plymouth | In `dispatches-falmouth` the captain the rules give her put the cutter aground in Carrick Road within 10 and 22 minutes, both times he was let have her | 1 |
| 10. A ship met at sea | BROKE by `chase`; WORKED by hand | `chase the brig` given while she was wearing was acknowledged and lost; a repeated `chase` steered 60 degrees off a chase "right ahead". By hand: closed, hailed, her name got | 1 |
| 11. A ship taken | BROKE | The enemy struck; our own captain by the rules chased the struck cutter three hours, in irons again and again, and never took her. Taken by order just after the strike: "Mr Pearce and 0 hands" (all at work splicing), and two hours later "retaken (the prisoners rising)" | 1 |
| 12. A prize brought home | BROKE so far (still running) | The frigate anchored in the outer road and stayed; the prize sailed about outside, then anchored three miles off; no court named, no prisoners landed | 1 |
| 13. Our ship taken | WORKED the taking and the parole; BROKE after (still running) | The captor hardly gets on (eighteen hours later still beating off the Isle Vierge); her own work is refused with the PRISONER's refusal ("You are a prisoner aboard the Didon; her deck is not yours") | 1 |
| 18. Saved and opened in the middle of things | WORKED ashore, in the boat and in the fight (2,400 ticks after matched the unsaved game line for line) | Not played in cases 2 and 15 | |
| 19. Kept saves | WORKED: six opened and ran on | none | |
| 20. The first hour | WORKED getting under way from the start page; BROKE around it | `help` is refused on the page; most plain words for the boat are refused without the right ones being named; `come aboard` from the launch answers "You are aboard already, on the quarterdeck"; beginning another game from the harbour threw away an unsaved one without a word | 1; the last is 2 |

**Across all, what player B would weigh first:** in scenarios that give the ship an intent, five minutes after the start "the captain" (the player's own person) takes the ship over and overrides orders the player has already given; he stands aside only at the next order; the start does not say so.
