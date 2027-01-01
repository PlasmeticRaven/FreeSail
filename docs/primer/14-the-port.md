# 14. The port

Chapter 13 brought her to an anchor in the outer road and left her riding there. This chapter takes her in: the pilot who comes off in his cutter, the roads and the mooring, the boat sent ashore, the market and the yard, and getting under way again as Luce has it, with the tide. It also gives the ship her people by name and her papers by handle, because the port is where they are wanted. Two rules run through it. **Everything inward is reached by an order or a reading**: there is no menu of the port; you send the boat and read what it brings back. **Everything outward arrives through something the ship models**: a letter comes aboard in the boat or in the pilot's pocket, is carried aft by a person, and is read where the captain is, and each of those is a line in the log. Nothing arrives from nowhere.

The port is data. Falmouth, Plymouth, Brest, St Mary's and Roscoff are five files in `data/ports/`, each the same shape: the roads, the anchorage and the mooring as the chart's features; the pilot, his cruising ground and his words; the market with its goods; the yard or the chandlers; the hands to be had. Another port costs a file and nothing else (St Mary's and Roscoff, the last two, have sections of their own before the forms table). Which nations are at war is another file, `data/nations.yaml`, and the ship's nation is her company's names unless the scenario says otherwise: the frigate is British, the schooner American.

## The people aboard

The muster of chapter 6 gives the ship her hands by rating and station. The port needs a few of them by name: the captain, the lieutenants, the master, the standing officers, a midshipman or a boy to carry the word. These are the people, each one a sailor of the muster, so the counts are what they were and the names are the muster's. The master is chapter 10's master, one man with one place.

```orders frigate plain-sail
the people
where is the master
where is the carpenter
send for the carpenter
retire to the cabin
come on deck
# rejected: send for the chaplain
```

```
The people: Captain Bowen: on the quarterdeck. Mr Pearce, first lieutenant: on the
quarterdeck. ... Mr Harvey, master: on the quarterdeck. Mr Kemp, boatswain: on the deck.
... Mr Gardner, purser: in the gunroom. Mr Davies, sailmaker: in the sail room. ... Mr
Jarvis, midshipman: on the quarterdeck.
Where is the carpenter: Mr Chambers, on the deck.
Passed the word for Mr Chambers by Mr Jarvis; he is on the deck.
Mr Chambers came aft, sent for.
```

`send for` (or `pass the word for`, or `call the carpenter`) sends the messenger; the man comes to where the captain is a minute later, which is the time it takes to pass the word along a frigate's deck, and the log says he came. Send for him again while he is on his way and you are told he is sent for already; send for a man who is at a task (the master at his day's work, chapter 10) and you are told when he will be free. `go below` (or `retire to the cabin`) puts the captain in his cabin and leaves the deck to the officer of the watch; `come on deck` brings him up. A man sent for comes to the cabin when the captain is below. (At the console `go` alone runs the clock; `go below`, with words after it, is an order.) At night a watch-keeper in his watch below is asleep by the bill, and `where is` says so; sent for, he is up, and does not turn in again that watch.

A person is a name, a role, a skill, a place and a state, and no more. There is no sickness model yet beyond a flag, and no character.

**Where you are is what you can do.** You are a person too, and one person: the captain at the prompt, on the quarterdeck unless you went elsewhere, or the person of the station you are seated at; the prompt and the log are that person's, what reaches him where he is, and the prompt follows his body into the boat and aboard another ship (`follow` is the owner's eye, a driver's command for looking on, never the player's road). Anyone goes where his duty allows: `go to the gunroom`, `go to the hold`, `go aloft`, `go below` (the captain to his cabin, an officer to the gunroom), `come on deck`; the captain's cabin is his own, and another man comes to it when he is sent for. (The blocks of this book show `walk to the gunroom` and `lay aloft`, the same orders, since its checker takes a line beginning `go` for the console's.) **The deck's orders are given from the deck**: the sails, the yards and the lines, the helm and the course, the anchors and all hands, the colours and the signals (a hail across the water and the lights with them), from the quarterdeck or the waist; from below and ashore they are refused in words that say how to get back. Word is had from anywhere in the ship (`send for the master` brings him, `say to the master: ...` is his wherever he is); a word passed from the cabin to the deck to make an order there is a later step's. **What you say, ask and are refused is always yours**: wherever you stand, below, aloft, ashore, asleep and woken, a prisoner or seated at a station, your own readings, your own word and the refusals of your orders are answered in your log; what is done in the world out of your sight is not, and is not reported of itself.

```orders frigate plain-sail
walk to the gunroom
# rejected: set the royals
# rejected: steer south-west
where is the captain
the people
send for the master
come on deck
set the royals
lay aloft
come on deck
# rejected: come on deck
```

```
Captain Bowen went below to the gunroom.
Order not carried out ('set the royals'): You are in the gunroom; go on deck to make or
take in sail.
Where is the captain: Captain Bowen, in the gunroom.
```

The muster ends with where each of the people is, and `the people` and `where is` say it in the same words ("off watch, in the gunroom" for an officer at his station who went below). Nothing moves a man by himself but the boat and the watch's routine: the bill's sleepers, the man sent for, the officer coming up to take the deck.

## The places and the papers

A place is a name and a description: the quarterdeck, the deck, the cabin, the gunroom, the tops, the sail room, the hold, the boat, the shore. Nothing moves in a place and it has no layout; it is where a person is said to be and where a paper is kept. `the places` lists them. A place is also what reaches a person there. On deck he has the deck's readings and the deck's lines; aloft the horizon and the heading, the deck by hail; in the cabin the glass, the tell-tale compass, the chart and the reckoning, and of the deck's work the sounds alone (sail handled overhead) and what is reported to him; in the gunroom the master's slate and the chart; in a room below what is kept there; asleep, nothing until woken; ashore, nothing of the ship but what comes by the boat or a letter. The bell, the pipes, the drum, a gun, the ship striking and a spar carried away reach every man awake aboard. A reading asked where it is not to be had is answered with where it is ("The depth: the lead is cast on deck; you are in the cabin."), the same for you at the prompt and for a station, and a station's sample says in one line what is not to be had where it stands. The scenario's `knowledge: all` turns the rule off for everyone; the director always sees everything.

The ship's papers are things with a keeper and a place, and they are served by handle through the library's `papers` topic (`library(topic='papers', section='manifest')`), to the captain, the watcher and the browser's pane alike, the same page, each read where it is kept: a paper asked for from elsewhere says where it is and the walk ("The manifest is kept in the hold, with the purser; go to the hold to read it"), the listing says which are to be had where you stand, and the keeper carries his paper with him while he is at it. The handles are the sailmaker's account (in the sail room), the manifest (the hold's room and the cargo, with the purse), the purser's books (the water and the provisions), the boatswain's store book (the cordage), the booms' list (the spare spars), the establishment of ground tackle, the epitome's table of the establishments (in the cabin), and the price list, which is empty until the boat has been ashore. In a merchantman the mate keeps the purser's papers. A paper is only as current as its last entry: each is dated by the muster at the start and by the keeper's hand after, and the log says when a keeper writes one up ("The manifest written up by the purser: ten tons of tin bought at Falmouth").

Four of them are also readings at the prompt, for the figures without the page:

```orders frigate plain-sail
the places
the manifest
the purse
the stores
the epitome
```

```
The manifest: empty, room for 93 tons.
The purse: £200.
The stores: water 100 tons for 95.5 days, provisions for 120 days.
```

**The stores are eaten.** The company eat and drink at the meals the watch bill keeps, breakfast at eight, dinner at noon and supper at four, and at each the purser's books fall by a third of the day's ration for the company mustered: the provisions by the day at full allowance, the water by a gallon a man a day for his drink, his grog and the coppers, at 252 gallons to the ton (a tun of wine measure, the Regulations' gauge). The ration is the Navy's table of the Regulations of 1806 (Sect. IX, Chap. I, Art. I), as data in `data/crew/ration.yaml` and named in each ship file's `crew.ration`: every day a pound of biscuit and a gallon of beer a man, two pounds of beef on Tuesday and Saturday, a pound of pork with half a pint of pease on Sunday and Thursday, and on the banyan days oatmeal, butter and cheese. Nothing of the fall is a line of the log: `the stores` and the purser's books say what remains and for how long (the frigate's hundred tons of water last her 264 men some ninety-five days, her provisions a hundred and twenty), what has been expended since she was stored, and the day's proportion a man. The log hears of the stores only when one runs out ("The last of the water started at supper: the ground tier is dry"), and then the hands, served nothing, tire half again as fast and rest half as well.

`short allowance` is the captain's order (Art. III leaves it to him "in cases of absolute necessity", every man alike, the officers with the hands, and the men paid for what they go without): the ship's company at half the whole, the stores falling half as fast and lasting twice as long, said in a notable line with the people's temper ("The people take it sullenly"); and the hands tire a quarter faster and rest a quarter less while it lasts. `whole allowance` puts them back. The water found foul (the director's `aboard:`, chapter 20) is drunk in the grog and the coppers at a cost to the hands, a quarter of the same; fresh water comes from the yard or the chandlers as before. The named few eat and drink with the company by the routine, and a person at a station held sees to his own (chapter 19).

The hold's room comes from the ship's file by the generator's rule (a tenth of the burthen in a ship of war, half in a trader: the frigate's 93 tons, the schooner's 112), as the boats do: the frigate carries a launch of thirty-one feet, a barge, a pinnace, two cutters and a jolly boat, the schooner a long-boat and a yawl. `the boats` lists them; `the boat` is the largest, the one that goes on errands.

## The pilot

Standing in for Falmouth under sail in daylight, within six miles of Carrick Road, you will have a sail reported on the bow: the pilot cutter, coming off. She is a vessel of the world (chapter 15), moved once a minute, seen by the lookout at the distance his horizon and the weather allow, and made out as she closes: first "a sail", then "a cutter standing out from the land", then the Falmouth pilot's cutter. Within four cables she hails, and **the hail is yours to answer**: a pilot comes aboard only when the captain takes him.

```
Sail ho! A sail on the larboard bow, bearing N by W, distant six miles.
The cutter hailed: a pilot for Falmouth; shorten sail and he will come aboard.
Answered the cutter: we will take the pilot for Falmouth; shorten sail, as she asks.
The cutter keeps company: she cannot put the pilot aboard at 8 knots, and waits for her
to shorten sail or heave to.
The pilot, Mr Tregenza of Falmouth, came aboard from the cutter to pilot her in.
The pilot says: Keep the fair way and the lead going; there is a narrow deep channel of
sixteen or eighteen fathoms all the way into Carrick Road. The Black Rock lies nearly in
the middle of the entrance and shows itself at half tide; the eastern channel is the
better ...
The pilot's news: Britain at war with the Batavian Republic, France and Spain; the
United States, Portugal and Denmark at peace with all.
```

That log is one pilot's, from the voyage it was copied from: the war's state in your own voyage is never to be read from an example in this book. The reading `the war` gives it, as your ship knows it: the nations' table she sailed with, and every change the news has since brought her (below, *The news of the war*).

`take the pilot` (or `we will take the pilot`, `take him aboard`) answers the hail. He boards from his boat within two cables of a ship making six knots or under over the ground; a ship faster than that is hailed to shorten sail, and `take the pilot` shortens it as the hail asks. The boat then keeps company with her at her own pace, a cable and a half off, saying what she waits for, until she is slow enough: she is no longer left astern by a ship that stands in at seven knots. A hail to a ship already slow enough asks nothing but whether she will take him ("a pilot for Falmouth, if you will take him"), and a hail to a ship at anchor never asks her to shorten sail. `decline the pilot` (`we need no pilot`, `wave him off`) sends the boat back to her station, and none comes off from that port for six hours. **Unanswered**, the boat keeps company, hails once more ten minutes later (at that hail she asks a ship still too fast to heave to), and ten minutes after that bears away for her station, the log saying so: the end of the pilots who boarded outward-bound ships unasked and were paid for no pilotage. `hail the pilot` hails a pilot's boat in sight that has not yet hailed, and takes him; with no boat in sight it is refused in words. A book answers the hail as the captain does, and the shipped passages' books do:

```
standing order "the pilot boards": at the pilot's hail then take the pilot
```

Taking or declining a pilot is the port's business: an officer of the watch with the captain's general authority may not do it (chapter 16), unless the captain names it.

```orders frigate plain-sail
standing order "the pilot boards": at the pilot's hail then take the pilot
```

He is a person from then on, with a name from the port's list and his port's knowledge, and `the people` has him on the quarterdeck, "pilot of Falmouth". **He does not con her unless you give her to him**: the helm and the sail are yours, as the Regulations of 1806 left them to the captain, and he answers what you ask; `let the pilot take her in` (and `let the pilot take her out`, from the berth to the sea) gives him the conn, and he takes her along his port's track from where she lies, mark by mark, each course a helm order of his in the log (`The pilot: port 2 points; steer NNW for Carrick Road, leaving the Black Rock to starboard`), a danger on his line kept off on the hand he names, until he says `this is the berth; let go when you please`; `I have the conn`, or any helm order of yours, takes her back and he says so. While he is aboard in sight of his marks he **fixes** her as well: the account brought to where she is within a cable, said once, and kept there every five minutes. What he does besides is **warn**, naming the hand to leave the danger on. He knows his own water as the chart does not know it for you (he is a carrier of the truth, where a reading is not), and within his port's ground he names a charted danger ahead on her track, in time to act (ten minutes' run, and three cables at the least), and the water where it shoals to less than a fathom under her keel, saying on which hand the deeper water lies. Each is an urgent line, so it wakes a station standing by, and an event for the book (`at the pilot's warning`):

```
The pilot warns: the Black Rock five cables ahead, right ahead; the deeper water is to
starboard.
The pilot warns: shoal water, three fathoms, four cables ahead; the deeper water is to
larboard.
```

He names each danger once while he is aboard, and the shoal water at most once in ten minutes. His warnings are never put into a reading: `the dangers` is still the captain's chart against the captain's account (chapter 10). In thick weather, under a mile, he cannot see his marks and says so once, and warns by the lead and the time run instead: nearer, five minutes' run, and without the danger's bearing.

His warning is a word the book can obey: `at the pilot's warning` comes at every one. Without such an order nothing aboard answers him: she stands on as her course and her other orders have her, and a ship coming to her anchor stands on some five minutes, while the sail is shortened and the anchor made ready, which at five knots is as far as he warns. Standing in for her road with way on her, his warning is his "let go":

```orders frigate plain-sail
standing order "let go at his warning": at the pilot's warning, if the distance to Falmouth is under 3 miles and the speed is over 2 knots then come to an anchor
```

The speed is the line's guard, and a book that leaves it out lets go again where it does not mean to. He is still aboard when she lies at her anchor, and when she casts off from it on the next tide he warns her again before she has way on her. The bare line answers that warning too, and brings her to an anchor again in the berth she is leaving. A standing order cannot belay another, so the guard is written in the line itself.

A book that hauls off at his warning (`then steer four points to starboard`) must also say how she comes back to her course: a book that shapes its courses as she passes its marks has nothing to shape the next one for a ship hauled off them.

```
The pilot cannot see his marks in this weather; he will warn by the lead and the time
run, and asks for the lead kept going and the anchor ready.
The pilot, by the lead and the time run: the Black Rock three cables ahead; the deeper
water is to starboard.
```

`ask the pilot about the channel`, `... for the marks`, `... about the anchorage`, `... when the tide serves` and `... for the news` each give the port file's words for it; the tide's answer is the world's high water at the port in the ship's clock, and the turn of the stream in his road to the flood he goes in on, which is what a pilot knew and the captain's epitome did not. `the pilot` reads him and the tide at once; with no pilot aboard it says what his boat is doing:

```
The pilot: Mr Tregenza of Falmouth aboard; high water at Falmouth about four o'clock in
the afternoon, the tide rising some 16 feet; the flood is making now and serves.
The pilot: no pilot aboard; the Falmouth cutter has hailed and waits for an answer ('take
the pilot' or 'decline the pilot').
```

**His leaving and his fee.** Brought up in his port's anchorage or mooring, his charge is done: he asks for his boat once, waits at the gangway, and leaves in her from the quay. Anchored in the outer road he stays aboard, since a ship from sea waits there for her tide to go in. Outward bound he leaves her a mile beyond the outer road, asking for sail to be shortened as his boat comes off for him (`at the pilot asks to be put off`), and the boat keeps company until she is slow enough. Either way the pilotage is paid from the purse at his port's rate as he goes, once, and the log says so:

```
The pilot asks for his cutter: she is brought up in Carrick Road, and his charge is done.
Mr Tregenza left her in the cutter, at the anchor in Carrick Road; the pilotage, £5, paid
and his certificate signed.
```

```orders frigate plain-sail
the pilot
the port
a sail in sight
# rejected: ask the pilot about the channel
```

The first two are answered at sea with no pilot aboard ("no pilot aboard"; the nearest port and how far), the third is the lookout's, and the fourth is refused until there is a pilot to ask. No pilot comes off by night (the file says so, and it is judgement: no pilot's light at the Roads in 1805), to a ship at anchor, to a ship under bare poles, or to an enemy. What he does when he comes depends on the port's stance to her, which is the nations table's: **open** to her own nation, **hostile** to one at war with the port's (no cutter comes off, and a boat sent in would be taken), **neutral** otherwise ("American colours being no bar at Falmouth"), and **closed** when the scenario shuts the port to her nation by a decree or a quarantine, in which case the pilot hails his refusal from the cutter and bears up for the land. The news he brings is the table's wars, and the table can move by the news: a peace made or a war declared is a line of news from the pilot or the boat, never a line from nowhere, and the market reads it the next time a price is asked.

**The news of the war.** What the ship knows of the war is two things, and the reading `the war` (also `the war's state`, `who is at war`) gives both: the nations' table as it stood when she sailed, which is the knowledge she sailed with, and every change the news has brought her since, each with where and when it came (the pilot's word off Falmouth, the boat's from the quay). A change is entered in the ship's papers as a price is, in the paper `the news of the war` (kept by the captain in the cabin; `library(topic='papers', section='the news of the war')`), with the pilot who brought it and the time, and the log says the paper was written up; so a station seated later reads what the ship was told and when. With no news received the reading says so, and gives the table she sailed with.

## The anchorage, the moor and the kedge

`the port` says where she is against the port: at sea, the nearest port and its roads bearing and distance; in port, which road she lies in, the port's stance, the pilot, the cutter and the boat.

```
The port: at anchor in Falmouth, the outer road; the port open to the English; the pilot
Mr Tregenza aboard; the pilot cutter standing out toward her; the boat at the booms.
```

The port has three places to lie: the **outer road**, where a ship from sea first brings up and where the pilot leaves her outward bound; the **anchorage**, where he takes her (Carrick Road, "the usual anchorage for ships of war"); and the **mooring**, the inner harbour where she lies with two anchors. Each is a feature of the chart with its depth and bottom, and the port file says how much a ship may draw to use the mooring: the frigate, drawing fifteen feet, moors in Carrick Road and not off the town. Coming to an anchor in any of them is chapter 13's evolution.

`moor` is Luce's: from single anchor she veers to twice her riding scope, lets go the second bower where she has dropped to, then heaves in on the first and veers on the second until she lies midway with a cable's length on each, the hawse open to the quarter the worst wind comes from. It takes a frigate a quarter of an hour, and `the anchor` says she is moored. `unmoor` heaves up the lee anchor and leaves her at single anchor, twenty minutes. A moored ship will not get under way: unmoor first, and the refusal says so.

```
Moor ship! Veer away on the best bower cable; clear away the small bower.
Veered to a hundred and twenty fathoms; stand clear of the small bower's cable!
The small bower let go in eleven fathoms, the second anchor of the moor.
Bring to on the best bower's cable and heave in; veer away on the small bower's.
Moored with the best bower to the WNW and the small bower to the NNE, sixty fathoms on
each; the hawse open to the SW.
```

`lay out a kedge to the NE` hoists out the boat with the kedge slung over her stern and a hawser coiled in her; she pulls out at four knots paying it out, lets the kedge go three-quarters of the hawser off on the bearing given, and comes back; the hawser is taken to the capstan. Twenty minutes, and the kedge is down on the ground tackle's list. Warping her up to it is not yet modelled: the kedge holds, as any anchor down does, and `weigh` takes it up again. Aground it is laid out the same, and hove taut it heaves her off as the tide makes (chapter 13, taking the ground). The game keeps the two cables of a moor as two anchors down and does not yet foul the hawse.

```orders frigate plain-sail
# rejected: lay out a kedge to the moon
```

The words are checked before the hands are called: a bearing the ship does not know is refused at once. At sea, with no anchor down, `moor` and `lay out a kedge` are refused by the evolution itself when it is called ("no anchor is down to moor from; come to an anchor first"), which this book's parser-only test cannot show.

## The boat, the market and the yard

In port, at anchor within two miles of the roads, `send the boat ashore` hoists out the boat and sends it to the quay. It pulls at four knots, is a quarter of an hour at the quay to land a passenger or half an hour for the purser's business, and comes back with the prices, the letters waiting for the ship, and whoever went in it; a frigate's launch is an hour and a quarter about it from the outer road. `send the boat ashore with the mate` (or the purser, or any person; or several, `with the mate and the boatswain`) puts each in it, and `where is the mate` says he is in the boat, then ashore, then aboard again; a name nobody answers to, or the captain (who goes ashore by his own `go ashore`), refuses the order in words and the boat stays. A thing put to lie `in the boat` is landed on the quay when she goes ashore. **A waterman**: `hire a waterman` takes you ashore from the ship lying at a port, or off to her from the quay where you stand, for a shilling a head from the purse, whether her own boat is away or not; you are in his boat for the pull (some forty minutes from Carrick Road to Falmouth quay) and land, or come aboard, when it is done. A letter waiting at the port comes off in the boat, is carried aft by the messenger, and is read where the captain is: on the quarterdeck, or through the cabin door a minute later; a letter directed to another of the people is carried to him sealed instead, and the captain does not read it (chapter 26).

**Taking the boat yourself.** A boat that has a file of her own (the ships' lists say which) can be commanded as a vessel: `go to the boat` (or `go to the launch`, by her name), with the ship hove to or at anchor (a boat is not hoisted out with way on her), hoists her out and manned, her coxswain at the yoke lines and the oarsmen at their thwarts, and puts you in her; your prompt is then hers and the readings are hers (her way, the wind at her, your ship a sail in sight), and `where am I` says so. Her orders are a boat's: `give way` (the full stroke; `give way together`) pulls her at three to four knots fresh and slower as the men tire by the hour; `easy all` is a light stroke; `lie on your oars` holds her with the oars out; `boat your oars` lays them in and `out oars` ships them again; `pull for the quay`, `pull for the ship`, `pull for the Medusa`, `pull for NE` or a position gives the coxswain his mark, and he steers for it as it bears. She carries a mast that lies along the thwarts: `step the mast` and `set the lug` sail her (the oars cannot be pulled with the lug drawing, nor the lug set with the mast down, and the refusals say so), `take in the lug` and `unstep the mast` give her back to the oars. `come alongside` brings her back to the ship: within a boat's length she is hoisted in, her people aboard, you at your own station again with the ship's readings, and the lines of her log kept in the ship's under her name. **The tow.** Becalmed, or in an air too light to steer by, `tow her with the boat` (`tow her with the launch`; `to the NE`, or a bearing, for the direction; ahead when none is said) hoists the boat out and manned for the tow, the hawser's bight to her stern-sheets, and she pulls ahead with every oar: the ship's head comes round first, the helmsman following the boat, and she gathers way against her resistance, about a knot for a cutter or a lugger and under a knot for a frigate by her launch, falling as the men tire by the hour (the log says so once an hour); `the boat alongside` ends it, the line cast off and the boat hoisted in, her way left to die. It is refused in a sea the boat cannot work in, at anchor (weigh first) and aground. A sea above her weather swamps her with her people; from the ship, `cut the boat adrift` loses her by order; a boat lost is sent on no errand and manned by nobody until `demand a boat of the yard` puts a new one at the booms in two days.

```
Away the long-boat's crew! Hoist out the long-boat.
The long-boat away for the quay at Falmouth with Mr Ray, for the prices and what news
there is.
The long-boat landed at the quay at Falmouth.
The long-boat shoved off from the quay.
The long-boat alongside from the shore and hoisted in.
Mr Ray came aboard from the boat.
The mate's list of the prices at Falmouth is aboard: tin £120, copper ore £9, pilchards
£17, salt £25 a ton, and the rest.
```

Until the boat has been ashore the prices are not known and `buy` is refused in those words. After it, `the prices` reads the list, and `buy ten tons of tin` or `sell five tons of tin` makes the bargain at the port's price now, moves the purse at once, and sends the boat for the goods, which go by the port's lighter while the boat is at the quay, three minutes a ton; the hold changes when the boat is back and the manifest is written up. The hold's room and the purse bound the bargain, and the refusals say which.

```
Bought 10 tons of tin at Falmouth at £120 a ton, £1200 paid; the boat goes for it. The
purse: £800.
10 tons of tin hoisted in and struck down into the hold; the manifest 10 tons of tin;
room for 102 tons.
The manifest written up by the mate: 10 tons of tin bought at Falmouth.
```

The prices are the port file's figures, which are **from memory** of the period's price currents and say so in the file (Cornish tin about £120 a ton in the war years, French brandy at a smuggler's price in England, English tin dear in a French port under the blockade), moved by three rules and no more:

| Rule | What moves the price | Figure |
|---|---|---|
| the season | the file's factor for the month (pilchards dear in spring, coal in winter, wine at Christmas) | the file's, 0.8 to 1.3 |
| the war | the good's nation at war with the port's nation, by the nations table | one and a half (`WAR_FACTOR`) |
| the supply | each ton sold to the port takes a hundredth off, each ton bought from it puts a hundredth on, between a half and double; the glut or the want clears by a seventh a day | `SUPPLY_PER_TON` 0.01, a week to clear |

So the five tons sold back at Falmouth above fetched £132, not £120: ten tons bought from the port had made tin a tenth scarcer. The figures are judgement; the shape is a captain's: a price list, a day's news, a glut you made yourself.

The yard is the other half of the quay. At Plymouth the King's yard supplies a frigate by demand, surveyed and vouched, for no money (the Regulations of 1806); at Falmouth there is no yard and the chandlers sell at a price; at Brest the arsenal sells to a neutral. `demand a topmast from the yard` brings a spare spar off in eight hours and puts it on the booms' list; `buy a suit of sails from the chandlers` is two days and the sail room; `demand cordage` the boatswain's store; `take in twenty tons of water` and `take in provisions for thirty days` the purser's books, by the ton and the day. `enter six able seamen` takes hands from the port's pool at its bounty, and they come off in the boat after the pool's delay (twelve hours at Falmouth, a day at Plymouth where the press takes most) and are mustered into the company by name.

```
Demanded a spare topmast by demand on the King's yard, surveyed and vouched at
Plymouth; it will be alongside in 8 hours.
A spare topmast came off and was got in on the booms.
The booms' list written up by the boatswain: a spare topmast came off and was got in on
the booms.
Entered 4 able seamen from Falmouth, come off in the boat: Nathl. Dawson, Lawrence
Tucker, Robt. Higgins, Jno. Brown; the company is 44.
```

```orders frigate plain-sail
the prices
the boat
the boats
# rejected: send the boat ashore
# rejected: buy twenty tons of tin
# rejected: enter six able seamen
```

At sea every one of the port's orders is refused in words: she is not in port, and the boat has nowhere to go.

**Ashore yourself.** At anchor in a port, `go ashore` hoists out the boat with you in it and lands you at the quay; she comes back without you. Nobody aboard hears you from there: her orders, a standing order among them, and your words to her officers are given aboard, and what you ordered before you left is done without you. `come aboard` calls the boat, and `hire a waterman` brings you off in his. The port has its places, each a name with what is done there and who is found there: the quay, the market, the counting house, the tavern and the pilots' office at every port, and a port's own beside them (Falmouth's packet office; Plymouth's dockyard and the port admiral's office; Brest's maritime prefecture). `the places ashore` (or `the port's places`), asked in port or ashore, reads them, with anyone of the story's people ashore there by name. `go to the market` takes you there, and there you **buy in person**: `buy ten tons of tin` is struck on the spot, at the prices you read on the stalls (the price list is yours to bring off), the purse is paid at once, and the tin comes off by the port's lighter, the log saying when it is in the hold; the boat stays at the booms. Aboard, the market is by the boat as above. Ashore the deck's orders are refused (*You are ashore at Falmouth, on the quay; come aboard to make or take in sail.*), and so is the boat, which is the ship's; the ship's people are out of hail (`tell the mate ...` is refused: a letter by the boat reaches him). `come aboard` sends the boat from the ship for you; you step into her at the quay and come aboard with her.

```
The long-boat away for the quay at Falmouth with Mr Travers, to land a person who stays
ashore.
Mr Travers landed at the quay at Falmouth.
Mr Travers went to the market at Falmouth: the port's goods are bought and sold in
person at the prices of the day, and carted to the quay for the lighter.
Mr Travers at the market of Falmouth, in person: bought 10 tons of tin at £120 a ton;
£1200 paid; the lighter brings it off. The purse: £1800.
10 tons of tin came off by the lighter from Falmouth and were struck down into the hold;
the manifest 10 tons of tin; room for 102 tons.
```

**Books drafted.** A captain writes things down: night orders, a note for the ship's papers, a list of goods for the purser to buy and sell. `draft a book "<its title>": <its lines>`, with `;` between the lines, writes a book in the library with your mark and the hour; the writing is done in the cabin, so a captain drafting from the deck goes below to write it (one line in the log, as `go below` writes it), is at his writing for five minutes and stays there until he comes on deck. Every line a standing order (chapter 9's dialect; the words `standing order` may be left off) makes a **sheet**; every line a bargain a **manifest**; anything else a **note**. A line the ship cannot read refuses the draft, and says which. `post the book "night orders"` makes a sheet's orders standing orders, in your rank; `give the book "cargo" to the boat` strikes a manifest's bargains together at the port's prices and sends the boat once for them all, every bargain weighed before any is struck. `the books` lists them and `show the book "cargo"` reads one; a station reads them in the library under `books`, on the quarterdeck and in the cabin, where the book of standing orders is.

```orders frigate plain-sail
draft a book "night orders": standing order "lead": every glass then heave the lead; "dusk": at sunset then take in the royals
draft a book "cargo": buy 20 tons of tin; sell 5 tons of salt
draft a book "the passage": We made the Lizard at noon and spoke the Falmouth packet.
the books
show the book "the passage"
post the book "night orders"
the standing orders
# rejected: give the book "cargo" to the boat
# rejected: post the book "the passage"
# rejected: draft a book "worse": buy tin
```

**Things, and the free lines.** A thing is a sealed packet, a cask of brandy, a letter: a name, a few words of what it is, and where it is, nothing more. It lies in a place aboard at the spot the words say ("on the table" in the cabin), or at a place ashore, or it is in somebody's keeping, and then it goes where he goes: into the boat with him, ashore to the counting house, back aboard. The scenario puts things aboard at the start (`things:` in its file; the dispatches give the captain the Custom House's packet), and the director, or you as the owner, makes them (chapter 20). You meet a thing where it is: `the people` ends a man's words with what he keeps (*Mr Veale, clerk: ashore at Plymouth, at the counting house, a sealed packet in his keeping.*), `the places` says what lies in each place aboard (*In the cabin: a sealed packet on the table.*), `the places ashore` what lies at each place of the port.

What you do with a thing you say in your own words, after one of a short list of verbs: `give <a thing> to <a person>` (or `hand ... to ...`, or `give Mr Veale the packet`), `show ... to ...`, `take <a thing>` (or `pick up`), `stow <a thing> in <a place>`, `hide ...`, `put <a thing> on the table`, `open ...`, `read ...`, `throw <a thing> overboard`; `eat` and `drink` are of the same kind and work as they always did. The words after the verb are taken as said. **Where they name a thing the world knows within your reach** (in your keeping, or lying where you are: your place aboard, or within earshot of it on the open deck; ashore, your place of the port) and, for a giving, a person within the same reach, the thing moves and the log says where it is now. **Where they name a thing the world knows but it does not move**, the log takes the line as said and moves nothing, saying so: *as said; nothing of the ship's changed*, with the reason (it is in the cabin and you are on deck; he is ashore and you are aboard). **Where the words find no thing at all**, the order is refused, and the refusal says what was not found and what is known by that name: a thing gone over the side, a person who is no thing, an order of the ship's the words were near (`take posession of her` is near `take possession of`), and what is in your keeping and lying where you stand, by the names they are listed by. A thing is taken by the name it is listed by, with or without the words of its state (*the sealed letter from Mr Weston to the master*, *the letter from Weston*). Where the words name two things within your reach (two letters to the captain), the refusal names them apart, by their writers, their hours, where they are and the first words of one you may read, and you say which: by its writer, or `the first`, `the second`, `the other`. Words that are an order of the ship's in another form go to it (`take a sight for the latitude` is the noon sight), and words that name what happens of itself are answered so (`open the gunports`: the ports open as the guns are run out). `my keeping` (or `what I have`, `inventory`, `the things`, `the letters`) reads what you keep and what lies where you stand. A thing handed to a person a model or another player holds lies before him until his own hand takes it. Each line is a notable line of the log in your words, heard by whoever stands within earshot.

```
By the captain, on the quarterdeck: gave the packet to Mr Veale, as said; nothing of
the ship's changed (Mr Veale is ashore at Plymouth, at the counting house, out of your
reach).
The captain went below to his cabin; the deck is the officer of the watch's.
By the captain, in the cabin: took the packet; the sealed packet is in the captain's
keeping.
Mr Bowen landed at the quay at Plymouth.
Mr Bowen went to the counting house at Plymouth: the merchants' business: freights,
bills and cargoes for another port.
By the captain, ashore at Plymouth, at the counting house: gave the packet to Mr Veale;
the sealed packet is in Mr Veale's keeping.
```

**Letters, and things with words.** A letter is a thing like the packet, with words in it, a writer, the person it is for and, when it is closed, a seal. `write a letter to the port admiral: "I have the honour to report ..."` writes it as a book is drafted: in your hand, at the hour, at your table (from the deck you go below to write it, are at your writing for five minutes, and stay below until you `go on deck`); it is in your keeping, to be carried, given, put down and hidden as any thing is. The log says that you wrote a letter and to whom; its words are shown to you alone (*Your letter to the port admiral, as written: "..."*), and to nobody else until somebody reads it. `seal the letter` closes it. `read the letter` shows its words to the one who reads it, and to nobody else, wherever it lies within his reach; whoever stands by sees only that he read it. A sealed letter is read only by breaking its seal (`open the letter`, or `break the seal of the letter`), and a broken seal shows ever after: *a letter to the port admiral with its seal broken*. `look at the packet` (or `examine`, `inspect`) shows a thing as anyone there sees it: its name, the few words the director gave it, where it lies, and a letter's direction and seal, never its words. A paper is destroyed by your own act: `burn the letter` (aboard or ashore, not in the boat, where there is no fire), `tear up the letter`, or `throw it overboard`; it is gone, and the log says so. A cask is no paper, and is thrown overboard or kept.

```orders frigate plain-sail
write a letter to the port admiral: "I have the honour to report the Harpy in sight off the Lizard."
seal the letter
read the letter
look at the letter
open the letter
read the letter
burn the letter
# rejected: write a letter to the port admiral
```

**Money is paid, not said.** Mr Veale may say he pays twenty guineas; the purse is what it was until the sum is paid, and the purser's books then say who paid it and what the purse holds after (*Paid into the purse by Mr Veale, twenty guineas (£21); the purse £55.*). A freight comes off by the port's lighter at no price and is written in the manifest with whose it is and where it goes; a debt is entered in the purser's books and moves no money. These are the director's to give (chapter 20), never a figure set: `the purse` reads the pounds, and the sums and debts with their causes once there are any.

```orders frigate plain-sail
# a ship with no thing aboard: each line names nothing known, and is refused saying so
# rejected: give the packet to Mr Veale
# rejected: hand the letter to the master
# rejected: take the packet
# rejected: put the packet on the table
# rejected: hide the letter in the bread locker
# rejected: stow the cask in the hold
# rejected: show the chart to the master
# rejected: open the packet
# rejected: read the letter
# rejected: throw the empty bottle overboard
eat a fine meal
drink three cups of wine
# rejected: give
```

## Powder and shot

The magazine is filled again in port. At anchor, `take in powder and shot` (or `complete the magazine`, `demand powder and shot`; `take in powder` or `take in shot` for the one alone) completes it to her fit's allowance: the barrels of powder below, from which the gunner fills the cartridges, and the round, grape and chain shot the lockers want. A number takes so much, and never more than the magazine has room for, which the answer says: `take in two barrels of powder`; `take in 30 cartridges for the carronades`, the powder for so many at their charge, in whole barrels; `take in 100 round shot for the 12-pounders`; `take in two tons of shot for the long 18s`. Guns are named by calibre or kind or both (`for the long 12`, `for the swivels`, `for the pivot gun`, `for the long Tom`, `of 12 pounds`), and a ship of several calibres is asked which guns a number of shot is for. `buy` and `demand` whose words name powder, shot, ball, cartridges or ammunition are the same order; no market trades powder.

Who supplies it is the port's own, in its file. At Plymouth and Gibraltar the storekeeper of the Ordnance issues powder and shot to the King's ships of the port's nation, free and vouched, and the purse is not touched (the Regulations of 1806, the Gunner, Art. I). At Plymouth the powder is taken in at the roads alone, Cawsand Bay or the anchorage in the Sound and never the Hamoaze ("Plymouth Sound or Cawsand Bay", Art. VI): a ship moored in the harbour is told to weigh and bring her to the road first. The merchants sell at Falmouth, St Peter Port, Brest, L'Orient, Rochefort, St Malo, Cadiz, Ferrol and Lisbon, and at Gibraltar beside the Ordnance; Lisbon, neutral, sells to both sides. The other ports have none to be had, and a port hostile or closed to her serves her nothing, as its yard does not. A King's ship buys of the merchants only of necessity, for a captain is "strictly charged not to purchase Stores of any description without an absolute necessity" (the Captain, Art. VII): she says so (`buy powder of necessity`), and the lines keep the captain's word. A sale is paid from the purse when the hoy comes alongside, not when it is ordered; the hoy that finds her gone from the road, or the purse spent in the meantime, goes back with nothing paid.

The hoy comes off in three or four hours. While the powder comes aboard the galley fire is put out, no light allowed but in the light room and no man to smoke (Art. V): a meal eaten then is cold, biscuit and cheese, the company's meals are counted cold in the purser's books, and `the stores` says the fire is out. After the taking in, at twenty barrels and two tons of shot an hour and never less than an hour, it is struck down and stowed, the magazine secured and the keys to the captain, and the fire lit again; at the Ordnance's the gunner returns his empty barrels at a shilling apiece, his own (Art. IX). The gunner's account, a paper in the gunner's keeping (the boatswain's in a ship with no gunner), is written up with the receipt. `the port` says the hoy while it is coming off or alongside, and `at the hoy alongside`, `at the powder stowed` and `at the hoy turned back` are events a standing order may wait on. One hoy comes at a time to a port. If she weighs while it is alongside, it goes back as soon as her anchor is up, nothing taken in and a sale's money given back, and the galley fire is lit again as she goes.

| The ship | At the Ordnance's port of her nation | At the merchants', or the Ordnance's port whose town sells |
|---|---|---|
| a King's ship | issued, free and vouched; at the roads where the port names them | refused, unless it is of necessity; then bought at the port's price from the purse |
| a privateer or a merchantman | refused, unless the town's merchants sell | bought at the port's price, paid when the hoy is alongside |
| any ship, at a port hostile or closed to her | refused | refused |

The prices are the port file's, £5 a barrel and £12 a ton of shot at home and £6 and £14 abroad, from judgement: none of the period's texts in the library gives one.

## Getting under way, with the tide

Chapter 13's `weigh` is the anchor and nothing else: heave short, break out, cat and fish, and she lies with the anchor at the bows and no sail set, which is what the word meant. `get under way` is Luce's whole sequence (ch. XXI): all hands up anchor, the messenger passed and the bars shipped; heave short; the sail-loosers aloft and the topsails let fall, sheeted home and hoisted; the after yards braced for the tack she is to cast on and the head yards abox; heave round until the cable is up and down and the anchor is aweigh; the jib hoisted and the helm a-lee for the stern-board; and when she has paid off seven points, the head yards braced round and the spanker set, the anchor catted and fished as she gathers way. From the outer road a frigate is twenty-five minutes about it and comes out under topsails and jib at four knots. **A lugger is got under way as a lugger**: her cable hove at the windlass, no hand sent aloft and no topsail set, her lugs made ready on deck with their tacks to the lee side of the tack she casts on; at the aweigh her fore lug is hoisted on that side with the jib, its sheet to windward, and the helm a-lee; when she has paid off the jib is drawn, the main lug hoisted on the same side and the mizen set, and she comes out under her three lugs and the jib at five knots and more. Cast the other way, her lugs are dipped round to the new lee side and the line says so.

```
All hands up anchor! Pass the messenger, ship the bars; send the ready-men aloft to get
the sails ready for loosing.
The messenger passed, the bars shipped and swiftered; heave round!
Pawl the capstan; stopper the cable. Stations for loosing sail! Lay aloft, sail-loosers!
Man the topsail sheets and halliards.
Let fall! Sheet home! Hoist away the topsails! Brace up the after yards for the
starboard tack, the head yards abox. Man the bars; heave round!
The cable is up and down. Man the jib halliards!
The best bower is aweigh.
Let go the downhauls, hoist away the jib! Helm a-lee for the stern-board.
The best bower up to the bows; avast heaving, pawl the capstan. Hook the cat.
She has paid off; right the helm, brace round the head yards, set the spanker.
Under way on the starboard tack, under topsails and the jib; the best bower catted and
fished; full and by (S by E (169°) lying too near the wind to be laid).
```

`get under way on the larboard tack and steer SW by S` says the cast and the course; said bare, with a pilot aboard, the cast and the course out are his (Falmouth's by the eastern channel, S by E; Plymouth's by the western, S by W), and the log says so. A course that lies closer to the wind than she will sail is not steered: she is kept full and by and the line says why, because a helm held to a course she cannot lie pinches her into irons with no way on. **A tack she does not lie to.** In a stream a square-rigged ship may lie with the wind four points or more on one bow, and will not cast on the other without a long stern-board towards whatever is astern of her. Ordered so, the hands hold her at a short stay and say how she lies and which order casts her as she lies; the same order given again casts her for the tack you named all the same. With no tack named she is cast as she lies, and so she is by a standing order, by the pilot and by a captain who sails her by rule; the log says it. **Where either tack is open to her**, the wind nearly ahead, or on her beam and abaft it so that her head has paid off already, nobody holds her: she is cast on the tack you name; with none named, on the one your course is on; with no course either, on the one that has the more water before her by the chart, which the log says. Name the tack that stands her into the land and you are told how much water each has, and obeyed: there are some twenty minutes before the anchor is up in which to think again. Where neither tack has a mile, a plain `get under way` is answered with the water on each and the point of the compass that has the most: take it, with `belay that` and then `get under way and steer SSE`, for in a narrow road a ship cast full and by is soon ashore. Your people go by the land they can see; with none in sight, by the account. The tide serving is the pilot's word (`ask the pilot when the tide serves`): the ports take a ship in on the flood and let her out on the ebb, and the world's stream in the roads is a knot and a half at springs, which chapter 13 says she stems or does not.

Outward bound, once she is clear of the outer road and a mile beyond it and standing away, the cutter comes off again for the pilot; he leaves her within two cables, his pilotage is paid from the purse and his certificate signed, which is the Regulations' article, and the log has it:

```
The cutter hailed: she has come off for the pilot.
Mr Tregenza left her in the cutter, clear of the outer road; the pilotage, £5, paid and
his certificate signed.
```

```orders frigate plain-sail
# rejected: get under way on the moon
```

A tack or a course the ship does not know is refused in the words; at sea, with no anchor down, `get under way` is refused when it is called ("no anchor is down: she is under way already, or adrift").

## St Mary's, in Scilly

St Mary's is the first port of the Approaches and the natural start of a passage up Channel, and the port a King's ship puts into when the Atlantic has used her hard. It is a file like the others (`data/ports/st-marys.yaml`) on the Scilly patch the chart already carries. White's word for strangers is "not to attempt the harbours of Scilly without pilots", and the pilots are worth having: they come off "from one quarter or the other, even in the worst weather, as soon as the signal for that purpose is made". The isles' pilots came off in gigs, six oars and a lugsail; the file says so, and the game brings him off in her, so the log calls her the gig. The Woolpack, the Spanish Ledge and the Bartholomew he names are drying rocks, named on the captain's chart as the other rocks are. One thing to know before you take the Sound: the chart's soundings agree with his words in the fair way between the Woolpack and the Bartholomew (six fathoms at low water, where he says six and seven off the Woolpack) and off Peninnis (fifteen to eighteen fathoms two cables to the south, his fifteen), but the chart has the Spanish Ledge to the eastward of the Woolpack, where his words put it on the larboard hand going in, and the water between those two is two fathoms. His warnings read the same chart as the lead, so he and the lead agree with each other.

The way in from the Channel is St Mary's Sound, between St Mary's and St Agnes, "by far the best and safest channel" (Imray): the Great Minalto in one with the north-east side of the Great Mincarlo carries a ship between the Woolpack to starboard and the Spanish and Bartholomew ledges to larboard, and when the daymark on St Martin's opens west of Bants Carn she steers north by east for the anchorage. **St Mary's Road**, between St Mary's and Samson, is the one anchorage for a large ship, four and five fathoms on loose sand that does not hold well, sheltered from every wind but those between west-north-west and south-west; in those, White says, run to sea through Crow Sound at a proper time of tide. **The Pool** off Hugh Town is for small craft: a ship drawing more than nine feet lies in the Road, so the frigate, the schooner and the brig anchor there and only the cutter takes the Pool. The outer road is the mouth of the Sound, and the pilot leaves her a mile beyond it outward bound.

Standing in for the Sound from the south-east of Peninnis with the wind at east-south-east, the frigate has the pilot aboard in a quarter of an hour and is brought up in the Road in three-quarters:

```
Sail ho! A cutter standing out from the land on the starboard bow, bearing N by W,
distant two miles.
The gig hailed: a pilot for St Mary's; shorten sail and he will come aboard.
Answered the gig: we will take the pilot for St Mary's; shorten sail, as she asks.
The pilot, Mr Woodcock of St Mary's, came aboard from the gig to pilot her in.
The pilot says: Strangers do not attempt the harbours of Scilly without a pilot. St Mary's
Sound, between St Mary's and St Agnes, is by far the best and safest way into the Road ...
Anchor in St Mary's Road with Hangman Island its own breadth open north of the Nut Rock, a
third of a mile south-east of it, in four and five fathoms ...
All hands, bring ship to anchor! Stand by to take in the light sails.
The best bower let go in six fathoms.
```

There is no yard at St Mary's in 1805 (Imray's spars and rope-walk are the 1870s'), so `demand a topmast from the yard` is refused there in words; the chandlers have water, fresh provisions and a little cordage. The market is the isles' produce, kelp, salt fish, pilchards, potatoes and barley, with what the islands bought in, and French brandy at the war's price as everywhere in England. The hands to be had are few: the young men of the isles pull in the gigs.

## Roscoff, behind the Isle of Bas

Roscoff is a small French harbour at the eastern end of the narrow channel between the Isle of Bas and the main. Faden (1793) says what it lived by: "a kind of free port for the exportation of rum brought from their colonies, which was there deposited, and sold to our smugglers"; the King's council had allowed the rum to be warehoused there for a year for export in 1769. The harbour dries at low water and is for vessels that take the ground; a ship lies in **the road of the Isle of Bas**, over against the great cove with its houses in the middle of the island, in three or four fathoms on sand. The chart there is Bellin's sheet of 1764, in brasses, georeferenced by the church of Roscoff and the island's marks (`data/charts/overrides/channel-west/roscoff.yaml`).

The western passage is the easier. Come to the end of the island within cannon-shot, where the Lavandière stands a third of the way to the main; keep it close aboard to starboard, for the Couillon lies under water twice a ship's length from it on the other hand. The eastern passage, by the town, is for high water and a pilot only: at low water there is no passing at all. The tide sets west a quarter south and east a quarter north through the channel, and the springs rise twenty-three feet, so the road that has three fathoms at low water has seven at high.

What Roscoff does when a ship stands in depends on her colours, which is the nations table's word. To a King's ship in June 1805 it is **hostile**: France and Britain are at war, no pilot comes off, and every order of the port is refused ("Roscoff is hostile to her; a boat sent in would be taken."). To a neutral it is open to trade and the town's pilot takes her in on the flood:

```
Sail ho! A sail right ahead, bearing E, distant three leagues.
The boat hailed: a pilot for Roscoff, if you will take him.
Answered the boat: we will take the pilot for Roscoff.
The pilot, Mr Cabioch of Roscoff, came aboard from the boat to pilot her in (American
colours being no bar at Roscoff).
The pilot says: The western passage is the easier. Come to the end of the isle within
cannon-shot, where a single rock stands about a third of the way to the main: that is the
Lavandière ...
The best bower let go in five fathoms.
```

The market is the trade the port lived by, brandy, geneva, rum, tea and tobacco priced for the Cornish run, beside the wine, the salt and the canvas of the coast. Those prices are judgement and the file says so; no price current of Roscoff is in the references. The English smugglers who bought there came under false colours or by licence; the port reads a ship's nation and not the colours she shows (chapter 23), so an English ship that stands in for Roscoff is met as an enemy whatever she hoists.

## Taking command of another ship

A ship can be given you in the running game: the director's appointment ("Captain Bowen is
appointed to the merchant brig Fly, lying at Falmouth") makes her yours to take, where she lies.
Go aboard her in your own boat (`go to the boat`, then `come alongside the Fly`), and once you
stand on her deck say `take command of her`. From that order she is your ship: her people's
captain is you, your journal and your record come with you, the prompt and the play log are hers,
and both ships' logs say so. Your old ship is left to her senior officer, the first lieutenant in
a King's ship, unless you lay her up at the port's anchorage (`take command of her, and lay the
Amazon up`) or name whom she is left to (`take command of her, and leave the Amazon to Mr
Pearce`). Lying at her anchor she stays there in his charge, for nobody aboard her weighs of his
own accord; under way you may give her an errand as well (`..., and leave the Amazon to Mr Pearce
to cruise off the Lizard within 10 miles`). Her purse, her hold, her
papers, her stores and her standing orders stay with her: they are hers. A ship not given you,
a ship in a squadron, a ship whose captain's station is held, and a ship you are not aboard are
refused in words. The save keeps the game as it began, and the change is your order in it, so a
replay takes command of her again at the same minute.

Her people are hers, but men can be moved between two ships of yours lying within a boat's pull:
`transfer fifteen hands to the Fly`, `transfer six able seamen and four ordinary to the Fly`,
`transfer Mr Cannon and two hands to the Sherbourne`, or `transfer the people and the hands to
the Fly` from a ship laid up, which leaves her ship-keepers. The boat takes them across, twelve
to a load, at her own pace as she goes to any ship (hoisted out, the pull, five minutes
alongside, the pull back); every man told off leaves his ship's watch at the order, and each load
joins the other ship's watches as they stand and is said in her log as it comes up her side.
Lying alongside, they go over the gangway at once. A King's ship's people are borne on the King's
books and turned over by the Admiralty's order, not by her captain's, and are refused in words;
so is a ship left unable to be worked, a ship past her berths, a name nobody answers to, the
officer a ship is left to, your own ship laid up under you, and a transfer while the boat is
away or lost.

## The forms, in a table

| Form | Also taken | What it does |
|---|---|---|
| `the people` | `who is aboard`, `the officers` | each person by name and role, with his place and state |
| `where is the master` | `where is the carpenter`, `where is the pilot` | one person's place and state; refused in words for a name not aboard |
| `where am I` | | where you are: aboard and your place, in the boat, ashore at the port's place, or aboard another ship as a visitor |
| `send the boat to the Medusa with Mr Veale` | `send the boat to the Medusa for Mr Veale` | the boat to another ship lying within a boat's pull (a mile): whoever is named goes aboard her, or steps into the boat there to come back; a person who goes keeps his station, as a visitor's voice in her, and has it again when he comes home |
| `take command of her` | `take command of the Fly`, `shift into the Fly`, `take command of her, and lay the Amazon up` | aboard a ship given you: she is your ship from here, the old one left to her senior officer or laid up as the tail says |
| `transfer fifteen hands to the Fly` | `transfer six able seamen and four ordinary to the Fly`, `transfer Mr Cannon and two hands to the Sherbourne`, `send across twelve hands to the Fly` | men moved by the boat between two ships of yours within her pull, twelve a load at her own pace, or over the gangway alongside; refused in words for a King's ship's people, a ship left unworkable, a ship past her berths |
| `send for the master` | `pass the word for the carpenter`, `call the surgeon` | the messenger goes; he comes to where the captain is a minute later |
| `call the captain: land close ahead` | `call the captain`, `send for the captain` | the officer of the watch's order: he sends for the captain below or asleep, and the line wakes him; refused from the captain himself, and when the captain is on deck (he sees it: say it to him) |
| `go below` | `go to the cabin` | the captain to his cabin; anyone else to his berth below |
| `come on deck` | `come up`, `go on deck` | to the quarterdeck (the deck for the boatswain and the idlers' chiefs) |
| `go to the gunroom` | `go to the hold`, `go into the tops`; ashore `go to the market`, `go to the tavern` | anywhere aboard but the captain's cabin; ashore, the port's places |
| `go aloft` | `go up aloft` | into the tops; a vessel that has none says what she has |
| `go ashore` | `step ashore` | by the boat, landed at the quay in port |
| `the places ashore` | `the port's places`, `what is ashore` | the port's places, what is done in each and who is found there |
| `come aboard` | `return aboard` | the boat sent for you at the quay |
| `draft a book "<title>": <lines>` | `write a note "<title>": ...` | a sheet, a manifest or a note in the library with your mark |
| `post the book "<title>"` | `post the night orders` | a sheet's orders made standing orders, in your rank |
| `give the book "<title>" to the boat` | | a manifest's bargains struck together, the boat sent once |
| `the books` | | the books drafted, with their marks |
| `show the book "<title>"` | `read the book "<title>"` | one book's page |
| `give the packet to Mr Veale` | `hand the packet to Mr Veale`, `give Mr Veale the packet` | a thing within your reach into his keeping, he within it; else "as said; nothing of the ship's changed" |
| `my keeping` | `what I have`, `inventory`, `the things`, `the letters` | what you keep and what lies where you stand, by the names they are listed by |
| `take the packet` | `pick up the packet` | a thing lying where you are into your keeping |
| `put the packet on the table` | `stow the cask in the hold`, `hide the letter in the bread locker` | a thing within your reach put down where you are, or in a place within earshot |
| `throw the packet overboard` | `toss the bottle over the side` | a thing within your reach over the side |
| `write a letter to the port admiral: "<its words>"` | `write to Mr Veale: "..."`, `pen a letter to ...` | a letter in your hand, at your table, in your keeping; its words shown you alone |
| `seal the letter` | `seal up the letter` | the letter closed by a seal |
| `open the letter` | `break the seal of the letter`, `unseal the letter` | its seal broken, which shows ever after |
| `read the letter` | `read the letter from the agent` | its words shown to you alone, a sealed letter read only once its seal is broken |
| `look at the packet` | `examine the cask`, `inspect the letter` | a thing as anyone there sees it, with its description; a letter's direction and seal, never its words |
| `burn the letter` | `tear up the letter`, `destroy the letter` | a paper within your reach gone, and said; no fire in the boat |
| `show the chart to the master` | `open the packet`, `read the packet` (a thing that is no letter) | said; nothing moves |
| `ask the pilot about the channel` | `ask the pilot for the marks`, `ask the pilot about the anchorage`, `ask the pilot when the tide serves`, `ask the pilot for the news` | the port file's words, and the world's high water at the port |
| `the places` | | the places aboard, each a name and a description |
| `the manifest` | `the cargo`, `the hold` | the cargo by tons and the room left |
| `the purse` | `the money` | the pounds in hand, and the sums paid in and out and the debts with their causes |
| `the stores` | | the water by the ton and the provisions by the day, and for how long at the allowance she is at |
| `short allowance` | `put the people to short allowance`, `half allowance` | the company at half the whole, every man alike; the stores last twice as long and the hands tire the faster |
| `whole allowance` | `full allowance`, `back to full allowance` | the company back at the whole allowance |
| `the epitome` | | the table of the establishments the captain carries |
| `the port` | | the nearest port, its roads, its stance, the pilot, the cutter and the boat |
| `the pilot` | `the pilot's words` | the pilot aboard and when the tide serves; "no pilot aboard", and what his boat is doing |
| `take the pilot` | `we will take the pilot`, `take him aboard` | the answer to the pilot boat's hail; she shortens sail or heaves to as the hail asked |
| `decline the pilot` | `we need no pilot`, `wave him off` | the boat sent back to her station; none comes off for six hours |
| `hail the pilot` | `hail the pilot boat`, `hail the pilot's cutter` | a pilot's boat in sight hailed, and the pilot taken |
| `a sail in sight` | `the pilot cutter` | the other sail the lookout sees, nearest first |
| `the boat` | | the boat and its errand |
| `the boats` | | every boat she carries, by length, oars and crew |
| `the prices` | `the market`, `the price list` | the last list the boat brought off |
| `send the boat ashore` | `send the boat ashore with the purser`, `send the boat ashore with the mate and the boatswain`, `send the boat ashore with a letter`, `away the boat` | the boat to the quay and back with the prices, the letters and whoever went; a name nobody answers to refused in words |
| `go to the boat` | `go to the launch` | the boat hoisted out and manned, you in her, her readings yours |
| `give way` | `give way together`, `easy all`, `lie on your oars`, `boat your oars`, `out oars` | the stroke, the oars out or in; the men tire by the hour |
| `pull for the quay` | `pull for the ship`, `pull for the Medusa`, `pull for NE`, `come alongside` | the coxswain's mark; alongside the ship she is hoisted in and her log kept in the ship's |
| `step the mast` | `unstep the mast` | the mast up for the lug (then the sail orders set and take it in), or down for the oars |
| `tow her with the boat` | `tow her with the launch`, `tow her with the boat to the NE`, `the boat alongside` | the boat ahead on the tow-line in a calm, about a knot and falling as the men tire; alongside ends it |
| `cut the boat adrift` | `demand a boat of the yard` | the boat lost by order; a new one of the yard in two days |
| `hire a waterman` | `take a waterman`, `hire a shore boat` | a shore boat between the ship and the quay for a shilling a head, her own boat away or not |
| `buy twenty tons of tin` | `sell twenty tons of tin` | the bargain at the port's price; aboard, the boat for the goods; ashore at the market, in person, the goods by the lighter |
| `demand a topmast from the yard` | `buy a suit of sails from the chandlers`, `indent for cordage` | the yard's job, with its time and its cost |
| `take in water` | `take in twenty tons of water`, `water ship` | the water completed, or so many tons |
| `take in provisions` | `take in provisions for thirty days`, `victual the ship` | the provisions, by the day |
| `enter six able seamen` | `enter ten landsmen` | hands from the pool at a bounty, come off after the pool's delay |
| `get under way` | `get under way on the larboard tack and steer SW by S`, `weigh and make sail`, `up anchor and away` | Luce's whole sequence; the pilot's cast and course when he is aboard |
| `moor` | `moor ship`, `moor with the small bower` | a second anchor laid, a cable each way, the hawse open |
| `unmoor` | `get to single anchor` | the lee anchor hove up |
| `lay out a kedge` | `lay out a kedge to the NE`, `carry out the kedge` | the kedge carried out by the boat and let go on the bearing |
| `at the pilot aboard` | `at the pilot's hail`, `at the pilot's warning`, `at the pilot's boat gone`, `at the pilot asks for his boat`, `at the pilot off`, `at the pilot refused`, `at the boat alongside`, `at a message`, `at a sail sighted`, `at moored`, `at got under way`, `at the hands entered` | the events, for the book |

## Where it comes from

The pilot is the Regulations of 1806, the Pilot's articles (borne as a supernumerary, the captain's certificate, the hand lead kept going in pilot water) and the Master's art. XXIX; the roads are White 1835 ('Coast of England', Falmouth pp. 26 to 27 and Plymouth pp. 31 to 35), Imray 1874 (pp. 78 to 90) and Moore 1799's catechism for Falmouth, Faden 1793 for Brest; St Mary's is White 1835 pp. 13 to 17 and Imray 1874 pp. 104 to 108, Roscoff Faden 1793 pp. 45 to 46, La Barre 1825, Norie 1839, Imray 1874 pp. 211 to 212, the King's council's arrêt of 3 September 1769 on the rum warehoused there, and Bellin's sheet of 1764 for its chart; the pilot's words in each file are those pages' directions. Getting under way is Luce 1866 ch. XXI, 'Remarks on Casting' and 'To get under way and stand out on a wind'; mooring and unmooring Luce ch. XXXIV and Lever 1808, 'Mooring' (the open hawse); the kedge Falconer 1780, KEDGE, and Lever p. 100; the boats Luce 1866, 'Boats', and Falconer, LONG-BOAT and YAWL; the yard's supply the Regulations' Captain's art. XVI and the standing officers' expense books; the ration and short allowance the Regulations' Sect. IX, Chap. I, Art. I to III. The nations table's dates are from memory and say so; the market's prices are from memory and say so; the rules that move them, the pilot's distances, his warnings' reach and the boat's times are judgement, each named so in its file.
