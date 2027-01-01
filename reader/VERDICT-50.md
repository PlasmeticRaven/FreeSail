# VERDICT-50: b13e3e5e (`claude/ships-night-answers`, carried fault 559): the answers by night

**NOT YET on b13e3e5e12f131378de37b47e2035082b8b6af85: one must, and it is by day.** Read 1 January 2027, Python 3.11.18, Linux, beside the trunk at be0302cb0. By night it does what it is for.

## THE MUST (TRIED on both trees): by day something moves
`answer the signal` by day is logged in other words. Trunk: "The signal is up: the answering pendant." Hash: "The signal is up: the answering pendant: the signal seen and understood." The same is added to "Bend on the signal: ...".

- **What it breaks:** an ordinary day's game in which a signal was answered no longer replays to its own log. Played: a brig signals to tack and the frigate answers. Saved on the trunk, it replays true there; on the hash our log parts, first at that line.
- **Why:** `freesail/orders/signals.py`, `_answer`: the work's words were "the answering pendant" and are now `hoist.words()`, which adds the meaning.
- **One line cures it (TRIED in a scratch copy, pushed nowhere):** `hoist.words()` only where the hoist shows a light, else the trunk's words. The same save then replays true.
- **The new test holds the changed line:** the 11 o'clock case of `test_a_consort_answers_by_night_...` asks for the longer words, and wants the trunk's.

## 1. What a ship that signalled sees, and is told (TRIED)
The cutter signals to tack; a brig-sloop under her orders answers; both dark unless said.

| Distance | Trunk | Hash |
|---|---|---|
| 0.9 mile | "The brig-sloop of war hoists the answering pendant." | "The brig-sloop of war answers the signal: one light." |
| 1.5 and 1.9 miles | nothing | "The light answers the signal: one light." |
| 1.9 miles, both lit | "The sail hoists the answering pendant." | "The light answers the signal: one light." |
| 2.8 miles, opening | nothing | she reads ours and answers; by then she is past three miles, and we see nothing |
| 3.3 miles | nothing | nothing |

- **Is who made it told where only a light could be seen? No.** Beyond a mile the log, the reading `the signals` and the page's snapshot hold no name, rig or nation; the strangers say "no sail in sight", and no ship is drawn.
- **Is it withheld where she could know?** Beyond a mile always, **even when the one who answers shows a lantern**. So "told who made it only where she shows a light of her own" is not what the code does: a lantern makes the light seen, never the ship known. With one consort in company the light comes with its bearing ("A light abeam to starboard, bearing E by N."), and the player can reason who it is. I hold that right.

**FOR YOUR RULING, not held: a stranger is told that a light is an ANSWER.** A French cutter 1.6 or 2.5 miles off, who has our book in no form and has seen no signal before it, is told "The light answers the signal: one light." All she could see is one light shown for a while. By day the pendant's form is known to everyone, and the code's rule for it (`read_flying`, `can_read`) is carried into the night, where it is not so. The player meets it the other way round, with two of the enemy's ships. The trunk does as much with a lit ship ("hoists the answering pendant", in the dark); the hash does it with dark ones too. Words such as "The light shows one light." would serve, where her book is not ours.

## 2. The one who answers (TRIED)
- **Answering dark gives her away by the light's reach and no further:** a third ship sees it at 1.6 and 2.5 miles and not at 3.5.
- **She is not warned of anything, and need not be:** her answer always carries a light. The warning is for a SIGNAL by guns alone from a dark ship.
- **That warning is true, and the order it names works, but it says too little.** "A ship more than a mile off will not see who makes it" reads as if the signal still arrives. At 1.9 miles nothing of it reaches her: no gun, no line. With the stern lantern hoisted she reads it. "Will not see it" would be the truth. (Edge.)

## 3. The picture (TRIED, READ)
Within a mile the page is given the answer as a light to draw ("one light") and no pendant. Beyond a mile no ship is given to draw at all. I did not look at the picture itself.

## 4. The model's door (TRIED)
A seated officer of the watch reads the same log and the same words as the player; the consort's name, rig and id are nowhere in what the door serves as the state.

## 5. A save between the signal and its answer (TRIED, the tender's scenario begun at 23:30)
Saved with our signal up and not yet answered: played on, opened by its checkpoint and replayed, the three logs are the same. (A night game with an answer in it, saved on the trunk, must part here: that is the mend.)

## 6. The tests
**The mended line (READ):** "1.9 miles, no lantern" went from not read to read. It protected that a ship showing no light is not read beyond a mile. That is still held, by the new test of a signal by guns alone.

**Plants, seven (TRIED), six of them red:** the pendant again by night; a signal's lights no light to the lookout; "the sail" for a light; the warning out; the light seen before the hoist is up; flags drawn for an answer by lights; the answer's light not given to the picture. **The last is not caught:** no test of `test_signal_guns.py` or `test_flag_drawings.py` holds that the page is given the light to draw (`api/viewer_flags.py`, `NIGHT_BOOKS`). It is right today, by my own look at the snapshot, and is worth a line.

**Counts:** the seven files of signals and flags whole, slow in: 157 passed.

## EDGES, older, the same on both trees
- A signal by guns of which none was fired ("no gun of hers is cast loose to fire it") is read by the other ship as four guns. Only a signal in fog asks whether the guns spoke.
- An answer is told as an answer whoever it was made to: a consort answering another ship reads as though she answered us.

**Not checked:** pinned days with night signals (the Linux stage judges them); the whole suite; the page in a browser; other nations' night books in play; fog by night, where the answer is still the pendant.

Probes: `reader/probes/p54/`.
