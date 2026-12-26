# Carried fault 492: a captor waits for his prize by the pace of the set, and not by three reefs

Package 134, 26 December. Standard cases 12 (a prize brought home) and 13 (our own ship taken), bin 1. A hash of its own, above the guard (374). The code is in `freesail/world/squadrons.py` and `freesail/orders/station.py`, and one rule of each book, `data/squadrons/squadron.yaml` and `convoy.yaml`.

## 1. The fault

The Didon takes the player's ship at 14:00 off the north of Ushant and is bound for Brest, 40 miles by the way she has to go, in a moderate breeze from the south-west. Her commander's book tells him to shorten sail for a ship astern of her station, and to do it again every twenty minutes while one is. **On the trunk he was under three reefs, without topgallants or driver, before 17:00, and lay beating off the Isle Vierge two nights later.** His prisoners were never landed, and the player's captivity had no end.

Two things did it, and either alone was enough:

1. **The rule asked only whether a ship was astern of her station, never how fast he was going.** Beating, she always is: her station is laid along his heading, and swings from one side of him to the other at every tack. So he shortened, twenty minutes after twenty minutes, whatever way he had left. He was to make sail again when every ship was in her station, which was never; and `set plain sail` would have left the three reefs in.
2. **His prize shortened sail too.** She is told "ahead of her station" each time he goes about, for the same swing, and takes in a reef to drop back. Making sail again she set plain sail, which leaves the reefs in: she was slower for good, and he then waited for the slower ship.

## 2. Where one job was done by two roads, and which stays

| The job | The roads there were | What stays |
|---|---|---|
| Waiting for a ship astern | Far off, the set's pace: the speed of the slowest member, a twentieth or a tenth under it (`pace_cap_kn`). Near, the book's `shorten sail`, repeated without end | **The set's pace, near and far.** Near, he shortens sail while he makes more than the pace, and not else. The order is still the book's, given by the same rule |
| Which ships set the pace | Every member but the player's ship | Every member, and the player's ship when she is a prize in company |
| Making sail again after waiting | The commander's `set plain sail`; the station's `set plain sail` | **One function, `station.sail_made_again`, for both:** the reefs shaken out, then plain sail. Reefs a ship had for the weather before she dropped back stay in |

He makes sail again when every ship is in her station, as before; when he has made less than nine tenths of the pace for ten minutes; and when there is nobody to wait for: she has parted, or the slowest is as quick as he is. What the weather took in is left to his own rules, as before.

A ship out of her station altogether and more abeam of it than ahead no longer shortens sail to drop back: it brought her no nearer.

## 3. Does the Didon reach Brest

**She reaches its door and takes the ground there.** `captive` as shipped, sailed on the guard with this hash:

| | The trunk | With this hash |
|---|---|---|
| Her sail | Three reefs in the topsails by 17:00 on the first day | Plain sail and no reefs, all the way |
| Off Ushant | Never past it in forty hours | Past it at the 31st hour |
| The road of Bertheaume, Brest's outer road | Not reached | Come to at the 35th hour, 01:30 on the second night |
| Her end | Afloat, beating off the Isle Vierge | **Aground at 48.3305 N, 4.7125 W** |

So for this ship the hash alone is worse than the trunk, and it is not to be merged alone.

**Why she strikes** is not in this rule, and is the same on the trunk: begun off Ushant, the trunk's own Didon strikes on the same spot. Brest's track from sea is sound. By its marks there is never less than 9.2 m under her. But its last two marks before the road are two miles apart, and a mark counts as reached at two miles. Come within two miles of the one she is within two miles of the other as well, so both are struck off together, and she is steered from 48.315 N, 4.730 W straight for the road. That line crosses the shoal under Point Bertheaume, dry at low water by three metres.

| Line | Length | Least water by the chart |
|---|---|---|
| The third mark to the fourth | 2.1 miles | 16.5 m |
| The fourth mark to the road | 0.7 | 9.2 m |
| Where she leaves the third mark, straight to the road | 2.2 | **dries 3.1 m** |

Her last leg alone, begun off Ushant at 23:00, ended well on this tree: she let go in twelve fathoms before she came to the shoal, by a few minutes. It proves nothing.

@@BREST

## 4. Case 12, the prize brought home

The same rule took the Amazon to three reefs with the Deux Frères astern. Now she shortens sail while the prize is the slower ship, once in twenty minutes and to the prize's pace, and makes it again later in the day. The prize parts company in the afternoon in both. **It is no worse than the trunk, and it is not what brings a prize home;** the order to send her in (491) is.

## 5. The tests

In `tests/test_squadrons.py`, by the fault's number:

- he shortens sail for a ship astern while he outsails the set's pace, and not under it;
- he makes sail again when he drops under it (with the reefs in, and without), and when there is nobody to wait for;
- not when the weather took the sail in, nor in stays, nor at an anchor;
- the player's ship, a prize astern, sets the pace like any other;
- out of her station and abeam of it a ship does not shorten sail; ahead of it, and near it, she does;
- the reefs taken in to drop back are shaken out again, and those taken in for the weather are not;
- slow, standard case 13: `captive` as shipped with the parole given, 48 hours, the Didon at Brest and never aground.

**What was run:** @@RUN

## 6. What moves

@@MOVES
