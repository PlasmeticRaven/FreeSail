PASS WITH FINDINGS: 5b38584c passes by name. It cures M1. Read finding F1 before the directions go to the owner: it corrects my own second verdict, and it is not this commit's fault.

The third reading, 22 December 2026, on `claude/trial` at 541b6a32. All of it OBSERVED unless marked INFERRED.

## FINDINGS

**F1. The directions are true bearings, and the ship answers in compass bearings. As shipped they differ by two and a half degrees.**
- `the bearing of <mark>` carries the old chart's variation and the ship's own iron, as the period's did. At seed 7, the shipped seed, the answer is 2 to 3 degrees above the true bearing. Frigate, 74 and lugger are alike; so is `lugger-roscoff` as shipped.
- So a player who holds "088" by asking is holding about 085½.
- **At the top of the neap (21 June, 10:25) a frigate steered by asking 088, 120, 110 and 040 struck at 31 minutes, at 48.7349 N 3.9944 W.** At the spring and on 12 June she passes.
- *My error.* My second verdict's column "every minute, whole degrees" has her through at that neap with 1.51 m. I had worked those bearings from the true places and not asked them of the ship. An early run of mine by asking had struck there, and I did not follow it up or tell you. The table is right for true bearings only.
- **The cure is in the words.** For bearings as asked aboard at the shipped seed: **the Castle on 090; when the Isle Verte bears 122, the Pierre Blanche on 112; east when the Castle bears 042.** Sailed by asking once a minute:

| ship | entering | least under her |
|---|---|---|
| frigate | 28 June 17:20, spring | 3.24 m |
| frigate | 21 June 10:25, neap | 1.80 m |
| frigate | 12 June 16:40 | 2.95 m |
| 74 | 28 June 17:20 | 1.50 m |
| lugger | 12 June 16:40 | 4.41 m |

  One degree more on each (091, 123, 113, 043) passes all five too.
- **Other seeds have other compasses.** By the figures as now written, a frigate at seeds 1, 3, 11 and 42 passes on 12 June every time. At the spring she strikes at seed 1. At the neap she strikes at seeds 3 and 11, and clears by 4 cm at seed 42. Say on the gate's page that the figures are for the shipped game, and that 12 June is the kind day.
- Truth 7-1016 steers by true bearings, so it cannot see this. A case that asks the ship would.

**F2, a should. Out of sight, the English name is refused in other words than the French.**
- "The Grand Château aux Anglois are not in sight (a mark of the chart); in sight: ..."
- "The english castle is not in sight; did you mean Pendennis castle? In sight: ..."
- It is false help, and her name loses its capitals. The same comes from `take a fix by`, and in thick weather, there without the "did you mean".
- INFERRED: the refusal in `freesail/orders/navigation.py`, about line 2362, looks for the name among the features' own names alone. *Least mend:* let it try `also` there too.
- Older than this commit, and harmless in the channel by day.

## 1. MY OWN SCENE

| where | the English Castle, by her three names | the Grand Château aux Anglois |
|---|---|---|
| western entrance, 28 June, by day | "E (93°)", and the bearing is taken | "E (93°)", the same moment, and taken |
| the same, 23:30 | not in sight; refused | not in sight; refused in the same words |
| thick weather, half a mile | not in sight; refused | the same, the refusal's words differ (F2) |
| off the Lizard | not in sight; refused | the same, the refusal's words differ (F2) |

I made the thick weather by setting the visibility, as `tests/test_lookout.py` does.

## 2. THE DIRECTIONS BY ASKING

At the spring a frigate goes through by 088, 120, 110 and 040, asked once a minute, in 46 minutes with 4.40 m under her at the least. She turned at 25 and at 37 minutes. **Every asking answered:** the Castle 39 times, the Isle Verte 26, the Pierre Blanche 13. A 74 went through too, with 2.36 m. For the neap, see F1.

## 3. OTHER NAMES

- **Nothing else moves.** I put the old `find` beside the new, on ten worlds: six places in the Western Channel, and `prize-home`, `lugger-roscoff`, `first-action` and `convoy-six`. I asked each for every mark's name, modern name and id, every sail in sight, and words such as "the castle", "the brig" and "the English ship". 137,952 askings. 32 answers changed, all of them the English Castle's two names, from nothing to her.
- **No name is claimed by two.** She is the only feature on any chart with an `also`, and neither name is another mark's own in the Western Channel.
- **No order names her so.** I searched every file under `data/` and every test. Only her own entries and the tests of this step say "English Castle". So no pinned day or shipped scenario can reach the new lines. INFERRED: I did not sail the days again.

## 4. ANYTHING ELSE

- The reply to a bearing taken says her chart name, "The Grand Château aux Anglois bore E, three miles". Good: a player learns that the two are one.
- `where is the English Castle` answers in sight and out. `chase` and `make out` treat both names alike.
- A sail that had truly given the name "English Castle" would now give way to the mark in a plain `find`. For orders given of a stranger the ship still comes first. INFERRED, and it is how every mark's own name already behaves.

## RUN

Truth 7-1091 with the bearing and fix tests of `tests/test_reckoning.py`, on this tree: 21 passed.

## NOT CHECKED

The rest of the suite, the pinned days, the browser's page, a model's door, and X-9.
