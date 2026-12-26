# The three small hashes at their new tips, played: a ship at anchor left, and met again

**PASS, all three.** No must.

| | the tip I judge | what was played on it |
|---|---|---|
| 1. The anchoring | f70064f0 | both roads below, `tender` with the signals, the Fly taken up at her anchor, `tests/test_consort_at_anchor.py` (8 passed, `--slow`) |
| 2. The first five minutes | 86e5e67c | `convoy`, the first order at one minute |
| 3. Told whoever has the deck | 4a11bf04 | `first-action`, half an hour |

The change from the older tips is the same five files in all three, so the two roads were played on f70064f0 only. What I played on 9b05298b, 84e8a6f8 and 0ffc3973 stands (`VERDICT-play-anchor-five-told.md`).

Python 3.11.18. All typed at the console through a pty. No file of the game was changed and no model was seated. The two roads are `tender` with `crewed: {cap: 2, range_nm: 0.6}` (`scripts/play/near1.yaml`), so that she is put to sleep and met again within a morning. The anchors and sails of the Raven are read with `follow the Raven`.

## Left at anchor, signalled to weigh, met again: right

| | f70064f0 |
|---|---|
| 06:05 | "Raven asleep at far detail" |
| 06:54, coming back | "the Raven ... distant eight cables, at anchor" |
| `make the signal to weigh` | 06:58 "The cutter hoists the answering pendant"; the glass: "hove to on the larboard tack" |
| 07:18, met at a cable | "lying to"; **best bower at the bows**, topsail set, the rest furled |
| 07:33 | "standing to the south-eastward (SE), under plain sail"; bower still at the bows |

On the old tip 9b05298b no answer to the signal was shown and the Raven was not in sight afterwards. At 08:36 her hull still slept with 46 fathoms out.

## Left under way, signalled to anchor, met again: right

| | f70064f0 |
|---|---|
| 06:13 | asleep, under way, her bower at the bows |
| 06:44, coming back | the glass: "hove to on the larboard tack" (9b05298b said "at anchor" here, which was untrue) |
| 06:45 `make the signal to anchor` | 06:49 "The cutter hoists the answering pendant"; the glass: "at anchor" |
| 07:05, met at five cables | "at anchor"; **best bower down, 42 fathoms out, every sail furled** |
| 07:20 | the same |

Played a second time and asked every minute from 07:05 to 07:16: the same answer each time. The signal was made two miles off, while she still slept; I did not sail out of her sight a second time after it.

## The rest

- **`tender` as it ships, f70064f0:** at anchor at 05:30 and 06:00; signalled to weigh, "lying to"; signalled to anchor, "at anchor" again. Each signal was answered.
- **The Fly, f70064f0:** an hour and a half after I took command, her best bower was still down with 72 fathoms out. `weigh`: aweigh in 15 minutes. She then touched the mud, because I set plain sail in the harbour and gave no course.
- **`convoy`, 86e5e67c:** `make the signal to anchor` at 10:01: "Captain Bowen stands aside at your order", and the convoy anchors.
- **`first-action`, 4a11bf04:** the opening line; the private signal shown by the captain, and "The cutter answers the private signal wrong: a stranger under false colours, an enemy."

## Not played

- A ship weighed by her own business while far off, and met again: not sailed. I used the signal, which the task allowed instead.
- The two roads in `convoy`.

## For later (the same on the trunk)

- A consort lying to, met again and brought to full detail, does not lie to. She goes off under one topsail, at 07:33 here. On the trunk 0335b5bf she did it too, at 07:20 and 07:35, with her topsail aback.
