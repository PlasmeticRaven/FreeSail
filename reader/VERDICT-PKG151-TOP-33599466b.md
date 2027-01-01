# Package 151, the stack of seven, its top 33599466b333c816288a4d07e4a27491e3269ed4, beside the trunk 24bb47386

Player A, 1 January 2027. Played at the console and in-process; the stations were a stand-in's, no model was started.

**NOT YET: two musts, both of (7) S-B. (1), (2), (5) and (6) PASS for what I was asked of them.**

## The musts, both new with S-B (`hands4.py order`, `rescue`, `prize`; `prize151.py`)

1. **Hands lent may be the other ship's men, and stay on the wrong books.** Us and the Juno, 264 each. `for twenty hands`,
   `with twenty hands`, `with her hands`, `for our hands`: all home by the words; the musters are 274 and 254 for good.
   In the middle "Twenty hands of the Amazon's" are ten of ours and ten of the Juno's own. In a rescue, of ten "Amazon's" lent
   on to the Juno eight were the sinking Nancy's. `lend_hands` draws down our muster and does not pass over the men in
   `hands_of`.
2. **A prize's crew is not counted, and ours in her are called hers.** Ten hands lent to a prize with eight: `the prize` still
   says eight. `for her hands` brings off our own eight as "Eight hands of the Fly's". `for her people` takes the prize master
   too, and `the prize` says "under Mr Ward with a prize crew of eight" of a ship with none of ours in her. I found no order on the
   trunk that changes a prize's crew.

## What was asked

- **(a) The tow: my must is ANSWERED** (`t1`, `t2`). `keep her full` and my own standing `steer W` are refused in true words and the
  boat holds NE; `keep her away`, `luff` and `bear away a point` by the captain turn her. The passage book, TRIED: it never turns
  the boat; the ship's helm goes its own way under it, the same on the trunk. `steady`, `steer full and by`, hove to: the boat is
  not turned.
- **(b) My shoulds and plants.** Answered: the ordinals aboard a consort (`p22`, all seven forms); hers in her boat at her end;
  `recall the boat` with the boat ashore (`p24`, true words at each stage). Answered in part: our letters on a visit: "the
  Amazon's cabin" is said, but "in Mr Pearce's keeping, on the quarterdeck" is not placed, and the Lynx has a Mr Pearce (`p02`, `p27`).
  NOT answered, still SHOULDS: `take the letter from the admiral` is refused with "say 'the letter from ...'" (`p27`, both
  trees); after we strike, "Mr Rose is the captain's, held by the player at the prompt ...; the stations held now: none" (`p14`).
  The five plants that were green are all RED now (`plant151.py`, `plant151b.py`).
- **(c) She founders with her boat away** (`hands5.py`). Pulling for us with two of hers: they come aboard, the deck is told of them and
  of her end, each is listed once, `where is` and `send for` find them. Away for the SHORE: the man in her stays "in the boat" for
  good, `where is` finds nobody and the director cannot bring him aboard (the edge the builder names). Our boat pulling for HER
  with eleven hands and Mr Pascoe: "found no ship", and all are home.
- **(d) Hands, every man followed by himself.** A loan in two loads, a recall half way, part called home, all called home: nobody
  twice, nobody lost, 264 and 264. People taken off a brig in three trips, her master last; she founders with fifteen of ours in
  her: "lost with her", said to our deck. **Saves** at four middles (first load at her side; second load away; a taking off;
  ours called home), by checkpoint, transcript and acts: the middle and the end are the same in all twelve.
- **(e) An ordinary evening.** A frigate's and a schooner's boats (`b-frigate-36`, `g-topsail-schooner`): the same log on both
  trees. Visits, letters and boats (`visit1`, `p02`, `p04`, `p25`): the differences are the ones meant, and one is a
  mend: "send the boat for the master" now fetches OURS, where the trunk brought the other ship's.

## Shoulds, new

- **Hers in her own boat, if they are HANDS, vanish without a word.** Her boat with twelve hands on loan is pulling for us when she
  founders: our muster stays 264, no line tells of them, while two NAMED people in the same boat would come aboard. It is (6)
  and (7) together.

## (6) by itself, at 7db3ffae26f625f1fce5791dc2e92c12678b4205: PASS (`six.py`, nine scenes, at that hash)

Her boat pulling for us, or recalled and pulling back to her, when she founders: her two people are aboard us, our deck is told, each is
listed once, and `where is`, `send for` and the director find and move them. Pulling for a third ship: aboard her, and HER deck
told. She leaves the sea without sinking: the same, "is gone from these waters". Sunk by the sea, her pumps lost, her mate already
aboard us: he stays ours to speak to. Her gunner in OUR boat: brought home. A save half a minute after, by checkpoint: the same,
and fifteen minutes on.

- **SHOULD, the trunk's too: OUR man in HER boat is left "in the boat" for good.** She fetches Mr Pascoe, or brings him home, and
  founders: no order reaches him, nor the director, and no line tells of him. With her gunner beside him the deck is told "The
  Juno's boat is alongside: Mr Freeman, gunner, comes aboard", and our own lieutenant in the same boat does not. The mend asks
  only for those whose ship she was (`p.home == self.hull_id`).
- SHOULD, both trees: `send the boat to the Juno for ...` after the Juno is gone is accepted, and the launch goes to the quay at
  Falmouth "for the prices and what news there is".

## Tests

The boats, tows, people, visits, letters and prizes files and the seven new ones, `--slow`, two workers, 521 tests in two runs,
neither finished: the first stopped by my own time limit at 397, the second, of the later files, stopped by me at 150 of its 217. None failed in either. Not
reached: `test_tow.py`, `test_visitor_ashore.py`, `test_visitor_name.py`.

## Not played

A real model; the page; a loan in a seaway or a fight; a loan to the tender in port; three ships' loans at once; the owner's saves.
Of (3), (4) and (5) only what `p04` and `p14` touch: player B reads them.
