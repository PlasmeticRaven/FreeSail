PASS for the depth sweep, by the tree 5fcd9fc4 over e4c975a3 (and the kit's commit a865bb3e). The two musts and the should of VERDICT-22 are closed. I found no new must and no should.

The twenty-third reading, 26 December 2026: the delta alone, 03b5c405 to 5fcd9fc4. Python 3.11. OBSERVED means I ran it and saw it; READ means I read it. The first three patches are unchanged, and the four give 5fcd9fc4 (OBSERVED). Seven files change: five of the game's data, the manifest's fingerprint and the report. No test, no tile, nothing under `freesail/`.

**(a) The two musts are closed. OBSERVED.**
- Girgenti stands at 37.2725 N 13.5245 E with the figure 7, San Fiorenzo at 42.6875 N 9.2900 E with the figure 8, each in the port's file and in the chart's features.
- I sent all eighteen captains to each. Girgenti: 14 ashore. San Fiorenzo: 1 ashore. All 36 end as at the old marks, to the minute.
- The five that were lost are kept: San Fiorenzo's two brigs are brought up in the port, 0.17 and 0.12 miles from the anchorage. Girgenti's three are afloat out at sea.

**(b) Nothing is broken.**
- No other mark is touched (READ, the whole delta).
- 38 fast tests pass, truths 7-1117, 7-1123, 7-1126 and the audit among them (OBSERVED).
- The report says that truth 7-1126 sees each of the 26 old marks under its new figure. By the truth's rule, worked by my own script, it does: 26 of 26 (OBSERVED).

**(c) The words are true of the places.**
- Girgenti: 9.3 cables from the chart's mole, in 5.4 fathoms. San Fiorenzo: 4.1 cables from the Fornali tower, in 6.9 (OBSERVED).
- With some 18 degrees of westerly variation (from memory), Fornali bears WNW and Mortella NNW by compass, and the town a little more than a point east of SSE, as the file says.
- Dunkirk's pilot names the western berth first, and keeps the clay and sand to the eastern (READ).
- The report gives my counts as I gave them. Its sums for the 26 roads follow from them: 134 and 116 of 468; fewer at sixteen, the same at five, one more at five.

**NOT CHECKED:** the slow tests, the full suite, the browser, Windows, the merge with the trunk; the report's count of how many of the 39 struck more than a mile off.

The scripts are in `reader/depth-sweep-23/`.
