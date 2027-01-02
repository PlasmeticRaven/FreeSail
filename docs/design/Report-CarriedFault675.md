# Report: carried fault 675, the course that has water is named in the answer

*The chart session, 2 January 2027. Above the join of the three (`Report-JoinOfThree.md`), and laid again above its successor, which has the trunk's twentieth merge in it.*

**What was wrong.** `shape a course for` says what the line crosses and passes: "the line crosses the Black Rock". It did not say what course is clear of it. In Carrick Road, weighed with the wind at NNW, a captain who shapes for Ushant is steered for the rock. The answer says so and the lookout hails it three times, and he is left to find the way out by himself.

**What is done, by the lead's ruling (shape (a)).** Where the course has not water for her as far as two miles, or as far as the place if that is nearer, the answer says how far it has and which course has more:

> She has water on it for four cables; SSE (153°) is the nearest to it with 2 miles of water for her, by the chart.

It is worked from her account, for her draught and half a metre at low water, a cable off every danger, with the tide the master allows at three knots and at six: the same question that is asked where there is no room to wear (carried fault 650). Nothing is turned for it. The helm has the course ordered, and the line's dangers are still the captain's business, as milestone 5 has it. `data["water"]` of the event has the two figures, `for_m` and `course_deg`. Nothing is said where she has been given the course with water already (650), nor where the course was refused her. Nor where she has the two miles in the words they would be said in: miles are said to the nearest whole one, so a shoal a mile and a half off or more is left to the line's own dangers.

**What it is worth, counted.** The owner's road out, 108 games: the frigate in Carrick Road and in the Sound, six winds, Ushant or Plymouth shaped for three to five and a half minutes after aweigh, fifty minutes more.

| | the trunk, 44a10808d | the join | the join, and the captain steers what the answer names |
|---|---|---|---|
| ashore | 82 | 38 | **22** |

Of the eighteen that struck the Black Rock in the middle column sixteen are saved, and two more that took the mud. Two are still lost on the rock and two are lost on the mud that were not.

**Of a course she must come round for, the answer says so (the chart's reader's must, 2 January).** In seven of the reader's 48 games out of Carrick Road, all for Plymouth, the course named lies across the wind by the stern, and she was told that it had "2 miles of water for her, by the chart". It was looked at from where a wear will have left her, two cables on. But she is still getting under way, the wear waits some minutes for the hands, and she comes round three or four cables farther on, where the same course leads on to the rock or the mud. The promise was not true. Now it reads:

> She has water on it for two cables; SSE (152°) is the nearest to it with 2 miles of water for her, by the chart, if she comes round for it at once: shape the course again when she has.

A course that the helm alone takes her to has no such words. **That is where the line falls:** 96 games from Carrick Road (six winds, both first orders, which sail alike, Ushant and Plymouth, three to five and a half minutes after aweigh), the course named steered. Of 62 told of another course, 34 went to it by the helm and 32 of those float; the other two were told of "a mile" and no more, and had six cables and a half. Of the 28 that had to come round 20 are lost, and every one of them now has the words. **What asking again is worth:** asked once more, as soon as she is round, two of those 20 are saved, eight strike ten to sixteen minutes later, and ten where and when they did; none that was safe is lost. (The reader, asking at eight and at sixteen minutes, floats six of the seven.) By then she is where she is, and the answer mostly finds Plymouth's course too near the wind and keeps her by it, and does not say what water she has so. The words are true now; that is left, and told to the lead.

**A captain by the rules is not given it.** The lead asked whether he takes it. He does not, and I tried him with it: the frigate bound in from the outer mark and out from the berth, at Falmouth, Plymouth, Dartmouth and Brest, eight winds, five hours. Of 64 he puts 18 ashore when he does not steer it and 18 when he does, two saved and two lost. He sails by a track of marks and has his own answer to land ahead, and the nearest course with two miles of water is not the way along a track. Fifteen of the eighteen are going out, which is standard case 7's, and is mended there.

**Tests:** `tests/test_course_with_water.py`: the answer whole, in Carrick Road; steered, she is clear, and not steered she is on the rock in a quarter of an hour; and nothing said in the open sea, nor for a mark that comes before the shore beyond it.

**What moves:** words alone, in every day that shapes a course near a shore. Three pinned digests, each day sailed whole without it and with it and laid side by side; no line, tick or other word differs:

| Day | Lines | The join's successor | With this | The answers that name a course |
|---|---|---|---|---|
| the merchant passage | 3,147 | `2bf763f0d7385661` | `2f7e824d03f32458` (`eba8f4244b93eaff` till one of them had the words of coming round) | seven, off Bertheaume |
| the same under the scripted captain, truth 78 | as it was | `c590c31c861dfa68` | `128130acf158ed43` (`f2c51f7739c8db6e`) | the same |
| the schooner on an intent alone | 2,175 | `363ab89ac555f600` | `dc32e9d887fb2e21` | one, coming to the same road |

(Above the join as first named, 8d12749ec: `ba419436dbd60e67` to `8104f30d36ebf276`, `a6408223f31c1a4e` to `3308aca030de95b6`, `f1ca00b232ceaffc` to `b29513b9b2bcd873`.)

The captain's trials, the naval cruise and the others of the known truths that were sailed did not move.

**With the join's successor beneath it,** a course she gybes for by the helm is looked at from where she is (the officer's reader's must), here as there. The three days were sailed again, and the officer's reader's 27 games off the Gull rock, the same as without this.

**With the words of coming round,** on frozen copies: the merchant passage and the schooner's day whole, laid beside the days without them (one answer of the seven differs, and none of the schooner's), and the merchant passage again with the trunk at its twenty-seventh merge beneath it, the same to the last line; truth 78, the cruise, the merchant passage and the intent with their truths, slow ones in, 11 passed; `test_course_with_water.py`, `test_no_room_to_wear.py`, `test_queued_wear.py` and `test_close_ahead.py` with the slow tier, 108 passed; via, the reckoning and the primer's chapters, the fast tests, 1,211 passed; the longitude, the captains, the orders, the ships and the grammar's book, the fast tests, 824 passed and one expected failure.

**Left, from the chart's reader's verdict on this (none of them a must):** "WNW has the most water for her, a mile of it" where the course ordered has "a mile" too, and nothing is said by it (three of 25); "she has water on it" after "she is kept full and by" reads as the tack she is on, where it is of the course asked for; "2 miles" is said from a mile and a half. With what is left above, the water on the course that she is kept on by the wind, they are one small change of words, and would lay the three days again.

**What ran,** on a frozen copy of 980be822f, above the join as first named: the twelve files that shape courses (via, the reckoning, the longitude, the captains, the orders, the ships, the course tests, the grammar's book), the fast tests, 1,010 passed; the captain's trials whole, the cruise, the merchant passage and the intent with their truths, 23, the three above laid; the fifteen guards. **Not run:** the slow tier whole, and the trials of 144 on it: a rules' captain's answers have the new words, and their rows pin counts and figures and no words.
