PASS

Carried fault 617's mend, `ddc4675d6beca4a3cc72c36900a171476358d753`, the delta above 639601535. Player B, 1 January 2027. By my own play (`reader/play/weigh/`), beside 639601535 and the trunk c53cebdb1. Stand-ins only.

## My must is closed
- **With the wind abaft her beam she is held no more.** Dover, Ceuta and Toulon, eight winds, both tacks named, with a course (`astold.py`): she is held five times of 48, each with the wind five and a half to six and a half points on the other bow. On 639601535 Dover SW and W and Ceuta SW, W and NW held her; here she goes.
- **The order the hands name works at the first asking**, all five times.

## A captain who names a tack
`bare.py`, no course given, frigate at six ports and brig at three, eight winds.
- **Told:** where the tack stands in and the other has a mile more, he is told, in the words the builder gave, as the work begins. I found no clear case where he was not; my own measure of the water leaves out the tide, so it is a near check and not an exact one.
- **Obeyed:** each time, or held once and told why. The trunk often cast her on the other tack and said nothing. So more named orders end ashore where the trunk went its own way: that is the order, and he was told.

## A captain who names none
| 72 departures, 25 minutes, nobody steering | Trunk | Here |
|---|---|---|
| ashore, no tack named | 46 | 36 |

- Dover N, NE, E; Ceuta SW, W, NW; Portsmouth NE, SW; Toulon W: she takes the tack I would, with that chart.
- **One I would not:** Dover, the frigate, wind NW, no course. She lies six and a half points on the larboard bow, is cast so, and is ashore 422 metres on. By the chart the starboard has far more water. That is the rule (four to seven points, as she lies), and the trunk's ship is lost too. She is told she "is cast on that tack", and nothing of the land.
- In Syracuse and much of Toulon and Falmouth neither tack has water, and a ship nobody steers is ashore on both trees.

## The two lost that were not (`lost.py`)
- **Falmouth, the frigate, SE.** Nothing is said of the land when the order is given, for neither tack has a mile. "Land ahead, on the starboard bow, three cables" comes at 1,920 s; she strikes at 2,316. **He can save her:** `let go the best bower` at the cry, and she rides. `put her about` is refused (not close-hauled) and `wear ship` is too slow.
- **Ceuta, the brig, NE.** She is put on the starboard tack, which has three miles by the chart. But she pays off toward the shore as she casts. The one cry, "Land right ahead, three cables", comes at 1,680 s, before she is under way, and she strikes at 1,875. **I could not save her:** the anchor, going about and wearing are each accepted, and she strikes before any is done. The water asked for is close-hauled, and not the ground she pays off over.

## 613 and 618: as I passed them
- **613:** Dover and Ceuta with a course, 48 orders: 6 ashore here, 5 on 639601535. Every difference is in the tack or the hold. No drag.
- **618:** `trim.py`, 24 cases, as before: only the two with `brace sharp up` leave her aback.
- Tests `test_under_way_to_the_tide` and `test_trim_order`: passed, fast tier.

## The rest (holds nothing)
- Lost here and not on the trunk with no tack named, beside the builder's own: Toulon N (2,358 metres out, where the trunk's had run 2,365) and Toulon SW (the trunk's had made 280 metres).
- By the code, a captain who names a tack **and** a course is told nothing of the water on that tack. Dover, E, the starboard tack and steering SE: ashore at 256 metres.
- With her head paid off already she may still go astern before she gathers way: 2.3 knots at Falmouth, SE.

Not played: the 74; saves on this hash; a rules captain's departures on it; the long days.
