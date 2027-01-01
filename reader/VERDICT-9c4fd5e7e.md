# Player A, reading: 9c4fd5e7e, which sail is meant (carried fault 565)

VERDICT: **NOT YET. Two musts.** The gain is large all the same: in the same fights the guns went to a friend once in 330 orders,
where on the trunk they went 39 times in 246.

Played as second reader, on `9c4fd5e7e20e561cf34b0ca26267c6bd1b4c8390` beside the trunk `be0302cb0`. Python 3.11.18. At the console by
hand, and by `reader/play/fight.py`, a script of mine that gives a captain's orders each few minutes and answers the game's
question in the question's own words. A seated officer was the game's stand-in: no model, agent program or desktop client.

## MUST 1. The plain `lay her aboard` asks nobody and goes to a friend

`ff1`: the Lively, a true British frigate, six cables off abeam; the French Gloire under British colours, six cables off on the
bow. `engage the frigate on the starboard bow to starboard` lays the guns on the Gloire. Then `lay her aboard`: "To lay her
aboard (abeam to starboard, bearing W, distant six cables, under British colours)": the Lively. So with `lay the enemy
aboard`, `stand by to board`, `board and carry her`. `lay her aboard: the frigate` asks, rightly, in the same second. The trunk
does the same. Cause, read: `orders/fight.py` asks only where a sail is named; with none it takes the nearest stranger, and
does not look at the mark. What limits it: the reply says where she lies and her colours; `grapple her` goes by the
mark; a consort known for ours is not taken; it needs an enemy under false colours, or none in sight.

## MUST 2. The enemy's old line still goes to our friend, unasked

The builder's own worse case (`hole.py`, its test's scene): an enemy and a friend, both frigates, the enemy closed since the
words were read.

| the enemy since | the hash | the trunk |
|---|---|---|
| closed, French colours flying, the same quarter (the test's) | asked | the friend |
| closed, under BRITISH colours | **the friend** | the enemy |
| closed, French colours, drawn abeam | **the friend** | the friend |

`engage` and `lay her aboard:` alike. Met in play twice: in `fa`, by a line two minutes old, "the mark a frigate (right ahead, bearing
SSW, distant seven cables, our own consort)"; in `fc1`, `engage the brig on the starboard bow to starboard` took the guns off the
French brig-sloop and laid them on a merchant brig of our own convoy, and they fired. Cause, read: `which_of` asks only where
another is not `_no_enemy`, and an enemy under our colours is `_no_enemy` to the deck; and its looser reading drops the bearing
and the distance but keeps the quarter, which our own helm changes.

## The count of the askings: would a captain bear it?

Seven scenes, eight ways of saying her, forty minutes each, an `engage` every four minutes within twelve cables: 56 fights on each tree.

| how he names her | `engage` and boarding orders | asked | on a friend | on a friend, the trunk |
|---|---|---|---|---|
| "the frigate" | 64 | 32 | 0 | 11 |
| "the ship" | 64 | 32 | 0 | 11 |
| with her quarter | 46 | 14 | 0 | 8 |
| the lookout's line, just read | 32 | 2 | 0 | 6 |
| the lookout's line, two minutes old | 34 | 4 | 1 | 3 |
| by her colours, "her", "the enemy" | 90 | 0 | 0 | 0 |

- **The first asking he would bear, and thank them for it.** The question names each sail rightly, and answered in its own words she was
  taken 74 times in 79 (the other five askings of the 84 are the same question over again); those five were one moment when the two lay alike in quarter, point, distance and colours.
- **The repeated asking he would not. SHOULD:** of 84 askings 60 came with the guns ALREADY on the enemy. "The frigate", said again of
  the ship he is fighting, is asked about every time; in `fd` and `ff` ten times in forty minutes, the friend two miles off
  and the enemy at five cables. The answer is then "She is engaging a frigate ... already." Where the mark in hand answers the
  words she might be taken as meant. My script says it every four minutes; a player would say it less.
- Two enemies with a consort (`fb`): asked three times in forty minutes at most.
- With the enemy under our colours "say which, by her colours" cannot help him: both read "under British colours".

## The rest, as a captain gives it

- **The one taken is named** by every `engage` and `lay her aboard`: quarter, bearing, distance, colours, "our own consort", "our own prize".
  The trunk says "a frigate".
- **Colours as she shows them now:** `engage the French brig` with our French-built prize beside her: the enemy, rightly. The trunk took
  our prize (`fg1`).
- **The escort** (`fc1`): `engage the brig` with three of the convoy about us: asked, each called "our own consort". The trunk lays the
  guns on one of them.
- **The prize** (`fg1`): `engage the brig`, `lay her aboard: the brig`: asked, "our own prize". The trunk steers to board her.
- **The chase, the glass, the hail, the boat** take the nearest by the lookout's estimate, unasked, as ruled. The chase went to a friend 17
  times in 78 (the trunk 37 in 77), the glass 17 in 65 (33 in 64). SHOULD: the chase's reply does not tell which: "Gave chase to a
  frigate on the starboard bow, bearing SW by S" of the Medusa, our consort, whom the lookout calls by her name.
- **The dusk** (`fi1`): two alike at six cables: asked. After sunset, one left in sight: taken, "her colours not made out".
- **A seated officer** (`fo2`, `fo3`): with `you may engage the frigate to starboard` he is asked which in the same words as the captain; the
  asking does not spend the leave, and his answer, "the frigate on the starboard bow", is taken under it. SHOULD, both trees: by
  `tell the officer of the watch to engage the frigate` his leave is for those words alone; asked which, or to which side, his
  answer is refused: "has not the deck".

## Edges, on both trees

- "Engage a frigate to which side? Say 'engage her to starboard'", and that is then refused, "There is no enemy in sight to engage", while
  she flies false colours; yet the refused order has laid the mark on her.
- `hail the frigate on the starboard bow, bearing SSW, distant three cables: ...` shouts the bearing and the distance across too.

## Plants and tests

- **Plants** (`plant565.py`, against `tests/test_sail_by_name.py`): nine of eleven RED: the guns never ask; the boarders never ask; a friend
  near is taken; the friend who fits the old line; "twice as far" made 20 and made 1.05; the colours she was first made out under; the
  reply names none; the true distance. GREEN, held by no test: a struck ship counted among those asked about; a ship of ours not
  known for ours (her British colours still save her).
- No test held either must.
- **Tests on the hash** (`--slow`): the twelve files nearest the change (sail by name, sail keys' orders and pairs, fights, far action, boarding,
  hails, prizes, friend and foe, standing by, the lookout, squadrons): still running when this was sent, some hundred passed
  and none failed. `test_sail_by_name.py` itself was whole under two of the plants.

## Not played

A fight carried to grappling and boarding with a friend by: my script's ships seldom came within three cables; the page; a real
model; an enemy's prize beside her; three or more enemies.
