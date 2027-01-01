# 63a381e1f: carried fault 559, a signal answered by night

*Player-reader B, second reader, 1 January 2027, 07:10 to 07:28 UTC. Linux, Python 3.11. Beside it the play copy 24bb47386 ("the trunk" below). The officer standing by is the repository's own stand-in; no model, no seat of mine.*

## Verdict: PASS, by play. Two shoulds, and one thing to say rightly

**The scene** (`reader/play/lights/`): the Amazon and the frigate Medusa, under her orders and her own rules captain, abreast and steering north, wind west, 12 June, 23:00. Orders only.

## 1. A consort on her station

`make the signal to heave to`. Each distance with both dark, ours lit, hers lit, both lit; clear, and on this hash again in rain with a few miles to be seen.

| Miles | Trunk | 63a381e1f |
|---|---|---|
| 0.8 | read and obeyed; "hoists the answering pendant" | read in two minutes, **"answers the signal: one light"** at five; she heaves to |
| 1.0, 2.0, 2.9 | read and obeyed only with OUR lantern lit; her answer reaches us only with BOTH lit | **the same as at 0.8, all four ways, clear and rain** |
| 3.1, 4.0 | nothing | nothing |

- **She does what is signalled:** hove to; over an evening of five signals at 1.8 miles each was read and answered.
- **Rain with a mile to be seen:** answered at 0.6 and 0.9, nothing at 1.6. The trunk is the same but for the pendant.

## 2. Standing by

| Until | What comes | Woken? |
|---|---|---|
| a signal seen | the Medusa, dark, 1.8 miles off, signals to us | **yes, at two minutes** (the trunk: not in twenty) |
| a signal answered | her answer to ours | **yes, as it comes** (the trunk: no) |
| a signal seen | her answer to ours | **no** |
| a signal read | her answer to ours | no |
| a signal seen | nothing; or her lantern and ours lit; or she too far off to answer | no, rightly |

**To say rightly:** whoever signals and then stands by "until a signal seen" sleeps through the answer. It is the same by day, on both trees, so nothing is broken by this hash; but the builder's words can be read otherwise, and a model will read them so. `a signal answered` is the word.

## 3. Others in sight of the answer, 1.5 miles from her

- **A French privateer, an American brig:** "The light makes a signal: four guns and two lights, one over the other, a signal we cannot read: not of our book", and then "A light shows on the starboard quarter, bearing S by E: one light." Neither puts her down as having answered, and neither does anything for it.
- **A British frigate of no company of ours** reads our signal and answers it too, and does not obey it. She and the Medusa each take the other's answer for one.

## 4. Guns and fog

- **Guns alone from a dark ship:** the warning is given, and it is true: nothing is read at 1.8 miles. With our stern lantern it is read, answered and obeyed; within a mile too.
- **Fog:** unchanged from the trunk. No gun was fired in any play of mine, secured or cast loose ("every gun of hers cast loose is loaded"), the log said so, and the consort knew nothing of the signal, at 1.2 miles or at 0.2.

## 5. Saves, in the middle

Five places (bending on; up and not read; read and not answered; her answer bending on; her answer up), by night and by day, by all three roads, played on fifteen minutes.

- **Made on 63a381e1f:** thirty of thirty the same, both ships' logs line for line.
- **Made on the trunk, by day:** all the same.
- **Made on the trunk, by night:** by checkpoint the same at the save, and then her light reaches us where nothing did; by the orders, parted from where she would answer. That is the mend. **The load says so**, with the two ticks between which it parted.

## 6. By day

The same orders with each of the three strangers by: **every line of all the ships is the trunk's.**

## SHOULD 1: a ship of ours sailed by her plan is still deaf by night beyond a mile

Four in company, the cap at two: the two sailed whole read, answered and hove to. The cutter Lark at 1.4 miles and the Juno at 2.5, each with a captain but past the cap, stood on, and nothing told us. A merchant brig under our orders at 1.5 miles, the same by night; by day she answers and heaves to. The trunk is no better. But "it reaches a ship as far as a lantern is seen, three miles" is not true of her, and the game's own cap is three. By reading: `far_minute` goes over the strangers in her sight, and beyond the hull's loom a light is not one of them.

## SHOULD 2: with two consorts answering, nothing says which

Two with their lanterns lit, at 1.6 and 1.7 miles, answer in the same second: "The light answers the signal: one light." twice, and no bearing. A light first seen has its bearing in the line before; one already in sight has none. The line for a stranger's light gives it, and this one could.

## Edges

- "Bring to on the starboard tack": she hove to on the larboard. Older.
- A captain under way for his station shapes his course and heaves to in the same minute. Older.

## Tests

`test_signal_guns`, `test_signals`, `test_signal_long_past`, `test_signal_to_a_sleeper`, `test_weigh_signals_checkpoint`, `test_flag_drawings`: 132 passed, none failed; 18 slow ones left out.

## Not done

A consort held by a seated captain; a signal by the director's hand; the picture of the lights; a French or American squadron's own night; a gun truly fired; the code and its pins, which are the view's reader's; the whole suite; Windows.
