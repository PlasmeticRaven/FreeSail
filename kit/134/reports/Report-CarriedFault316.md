# What a ship's log says of the hours she slept (carried faults 316 and 364)

By package 134's builder, 25 December 2026, above the waking (`c1de01f6`). For the lead and one reader, or two if a day moves.

A ship far from the player is put to sleep: her hull and her people stand still, and a far body carries her on along her plan. When she comes near again she is woken. Two things in her log were wrong over such a sleep. Neither ever touched the player's own ship, which does not sleep.

## 1. Her run since noon (316)

**What was wrong.** At a waking, her run took in every hour she had slept at the last speed she had logged. After three hours asleep she read 24.6 miles, where she had logged half a mile.

**What is done** (`Navigation.sleep`, `wake`, `run_now_nm`). When she goes to sleep her run is kept as it stands, with the place. At the waking it is that run and the miles from there to where she woke. While she sleeps it is said the same way, so the figure does not leap.

- The miles are the straight line between the two places. If she went round a head in her sleep, she is said to have run less than she did.
- Nothing she does is read from this figure. It is said in her noon's words, and in answer to a question.

## 2. Her noon (364)

**What was wrong.** A ship asleep at noon had no noon. It was worked in the first second after she woke, however late, and with the latitude of the place she woke in. A ship woken at five in the afternoon wrote "Noon", and observed the sun on the meridian.

**What is done** (`Navigation.noon_asleep`, called once a minute by `crews.far_tick`). Her noon is worked at noon, asleep, from where the far body then has her. The line stands in her log dated at that minute, and there is none at the waking. Asleep over two noons she has two. Her run is counted from there on.

**Is the latitude the one she would have observed awake?** The sun and the sky are the same:

| | Awake | Asleep |
|---|---|---|
| The sun | her own noon, by her place | the same |
| The sky | the followed ship's | the same. Under cloud she gets no sight, and says so |
| The master, his instrument and his error | hers | the same |
| The sea she judges the horizon by | the sea now | the sea as it was when she fell asleep. It sets only the size of the error, half a mile for each metre of it |
| The place observed | where her hull is | where her far body is |

So the kind of answer is the same, and the figure is not to the minute the same. A ship awake would have sailed another track, by her own trim and leeway, and she would have had her own draw of the error.

## 3. The tests (`tests/test_crews.py`)

| Test | Before |
|---|---|
| Her run over a sleep is the miles from where she slept to where she woke | the whole sleep at her last logged speed |
| The noon says the run right over a sleep | the same |
| A sleeping ship works her noon at noon, and not at her waking; her run is counted from it | one line, hours late |
| Asleep over two noons she has two lines; under cloud, no sight | one line |
| Woken a minute after noon, she has one line, at noon | at her waking |
| Woken a minute before noon, she works it awake, once | holds before too: it guards the join |

One word more: `tests/test_prizes.py` now says of the second case of 315's test that it passed before that mend, and is no second proof of it.

## 4. What moves

@@DAYS

## 5. Checked, and not run

@@CHECKS
