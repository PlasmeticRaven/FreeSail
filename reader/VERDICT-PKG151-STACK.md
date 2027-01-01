# Player A, reading: package 151's stack of five

Played on the top, `3288567164544c4979697b66784f831eb65aeccd`, beside the trunk's code `be78f8265`; the must was
then played on the lower hashes to find where it came in. Python 3.11.18. Typed at the console through a pty, or by the
game's own stand-in (`Fake`) at a captain's or an officer's station: no model, agent program or desktop client.

| hash | piece | verdict |
|---|---|---|
| 5a1cf7c84d8030ec5bf661ae5d6fe12845b6c989 | people and things known by their ship | **PASS** |
| e701175abbd313ae1af3e53bfc2b94c569e7b3b8 | 541, a tow's bearing | **NOT YET: one must** |
| f5cc130faebfeba0c5390c107a4ba8a89181434f | 514, the lookout's words; the boat recalled | its own piece **PASS**; as a hash NOT YET, the must below it being in it |
| f733cb427f12a7182843955b27d185f2f3a38a93 | 530, people parted from their ship | its own piece **PASS**; the same |
| 3288567164544c4979697b66784f831eb65aeccd | 516 S-A, the director moves a person | its own piece **PASS**; the same |

## THE MUST (e701175ab, and so in the three above it)

**The starter book turns the towing boat off the bearing the player ordered.** `p15`: the `convoy` scenario with its wind
lowered to 3 knots from the NE, the shipped starter book in force, all sail in, `tow her with the boat to the NE`. Within
a minute: "By standing order 'keep her full': bearing away one point. ... she pulls to the NE by E (56°) now", and more
than an hour later "towing ahead to the NE by E (56°)". To the NNE she pulls NE by N (`p16`, with sail set), to the N she
pulls N by E (`p17`). On the trunk and on 5a1cf7c84 the same routine fires and the boat keeps her bearing. Cause, read:
`_helm` in `orders/verbs.py` passes every helm order in tow to the boat, whoever gave it. Small: one point, said in the
log, and the order given again held (`p20`). But it is worse than the trunk, on a tow towards the wind.

## What was played, and what the game said of each man and thing

- **Letters, two frigates** (`p02`, `p12`, `p21`). Ours goes to the Lynx with a sealed letter, and gives it; her captain (a
  stand-in) comes to us with his own, gives it, and takes two in exchange. Each letter was said to be in the hands it was
  in, in both ships' lists; none lost or doubled. THE TRUNK: our officers' and captain's letters listed in HER officers'
  hands by their posts, and our captain in his own cabin READS her captain's letter ("Off Ushant.") lying in hers (`p21`).
- **A visit each way** (`p02`, `p12`): right; ours came home in `p02`. In `p12` her captain could not go home: the ships had drawn a mile
  and a half apart, said truly. His going home with letters in hand was therefore not played;
  nor ours, from the Lynx with Lord Hood's letter given him (`p25`), for the same reason.
- **People sent and called back** (`p04`, `p13`): `recall the boat`, half a minute out and near seven minutes out:
  she comes back, her people come aboard. Said twice: "is recalled and is pulling back to the ship already".
- **A boat by the lookout's words** (`p08`, `p13`): four merchant brigs: "Four sails in sight answer to 'merchant brig'", each
  with bearing and distance; with her distance the boat goes to that one. THE TRUNK sends it to the nearest, unasked.
- **A tow and a course** (`p06`, `p07`, `p19`): `steer 15`, `steer W`, `come up a point`, `luff` turn the boat, and her head
  follows, for us and for a stand-in captain of a consort; `recall the boat` ends the tow. The trunk refuses or ignores all.
- **People left in a consort** (`p23`): "Mr Kemp, boatswain, and Mr Porter, gunner, are aboard the Lynx still; she is a mile off
  now, beyond a boat's pull." Once. The trunk says nothing. Not said of the carpenter in our prize two miles off (`p10`).
- **People into a prize** (`p10`): sent and placed rightly. Sent for (`p26`),
  the boat goes "for Mr Chambers", ours, and he is in her. THE TRUNK goes "for Mr Hoffman", the prize's own carpenter.
- **The director moves a person** (`p05`, `p11`, `p14`): on deck, to the cabin, to the gunroom, in our ship and in another, a
  minute on the way. Refused, each in words that are true: the captain, a held officer, one already there or on his
  way, the sick, one in the boat, a prisoner confined, no such place (it lists the places), nobody of that name.
- **She founders** (`found.py`, by the game's own function): two of hers aboard us are aboard still, "boatswain of the Lynx".

## Saves and replays (`saves.py`, `saves2.py`: four scenes)

- **Trunk saves on the top, by the checkpoint:** the same logs in all eight read, ours and the Lynx's, and the same 600 seconds
  on but for one line that is meant: 530's word of two men left in the Lynx, now said. The game says the build is another.
- **Trunk saves on the top, replayed** (transcript, acts, and the ordinary load with no checkpoint): they part, and the ordinary
  load says so each time I read it, whose log and between which ticks, and the first difference lay there. What parts:
  (i) the director's order or voice for a captain nobody holds, refused then, carried out now (164); (ii) another ship's captain's
  `read the letter`, which no longer lists OURS (the one you found); (iii) `the people` and the givings of letters, now by the ship; a letter
  given a captain nobody holds goes into his hand, and no longer lies before him; (iv) 530's word, and the director's
  `goes on deck`, which was no order. Each new line is the true one.
- **The top's saves on the top:** the same by all four roads, at the save and 600 seconds on.

## The builder's named edges

1. `read the first letter` aboard a consort: **SHOULD.** `p22`: on the Lynx's quarterdeck the refusal lists HER two letters as the
   first and the second; `read the second letter` then answers of OURS, "the letter from the admiral to the French
   admiral is on the table in the cabin": untrue there, and our errand told to another ship. Nothing is read or moved. The
   trunk tells the same and more. `read the first`, with no noun, is right.
2. One of hers in her own boat when she founders: **SHOULD.** Two men pulling to us stay in the game "in the boat" for ever: the
   boat never comes, `where is Mr Walker` finds nobody, and the director can neither move him nor bring him aboard. It is
   a rescue's own road. By 508's entry the trunk drops her whole company; I did not play it there.
3. After we strike, the enemy's prize master: **SHOULD** (case 13). `p14`: "Mr Rose is the captain's, held by the player at the
   prompt ...; the stations held now: none": it contradicts itself, and the director has no voice for him. The captor's own
   captain now speaks; on the trunk he was refused too (`p09`).

## Other things seen

- SHOULD: on a visit, one's own letters are placed as if here: "on the table in the cabin", "in Mr Pearce's keeping, on the
  quarterdeck", when that cabin and that deck are another ship's (and she has a Mr Pearce too). The same on the trunk.
- SHOULD: `take the letter from the admiral ...` is refused and told to say "the letter from ...", which was said. Both trees.
- SHOULD: with the boat gone ashore, `recall the boat` answers "No boat of hers is away as a vessel" (`p24`), when `the boat` says she is away.
- EDGE: the refusal of two sails names none of them, though the deck knows them ("The Nancy, a merchant brig").
- EDGE: hove to, the bare tow order says to "give the helm a course to turn her"; the helm then refuses, "She is hove to".
- EDGE: in tow, `steady` and `steer full and by` change the helm and not the boat.

## Plants (`plant151.py`, one broken at a time, on the top)

- **514:** seven of eight RED (two sails, her distance, where she lies, the recall, its stages, alongside already, the hail).
  Green: the recall's clearing of who was to be landed.
- **530:** never told, and told every minute: RED. GREEN, so held by no test: told again after she has been near; prisoners
  left out; **people in a prize left out** (the one the builder names).
- **S-A:** the form, the captain, the confined, the sick, a visitor about our ship: RED. GREEN: the refusal of a HELD person's
  move (played in `p05` and `p11`, it is refused).

## Tests (`--slow`, two workers, on the top)

776 passed, 6 skipped, none failed: the five new files, and the files of boats, tows, letters, people, visitors, prizes,
captives, hails, the lookout's words, world orders and the standard cases of people. No test holds the must. The pinned days
and the rest of the slow tier were not run.

## Not played

A real model; the page; a boat in a seaway; an enemy's captain visiting; the owner's own saves, which are not in the
repository; the word of 530 said a second time; a boat sent by words between two sails of the SAME bearing (the test has it).
