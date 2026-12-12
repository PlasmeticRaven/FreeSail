# Carried faults 88 and 89: where the Windows day first parts in what is decided

**Read this first (added when the tide's patch was in, 6167b37c).** What follows was read
before the tide's amplitude was made by `math.hypot`. With that patch's arithmetic the
probe sailed both days on Windows again (its fifth run):

- **Fault 88 stands.** The merchant brig still takes the ground on Windows (2,935 lines,
  thirteen groundings, anchored once at 100,918, the tin never sold), her fix at 93,300 s
  as described below.
- **Fault 89 is not reproduced.** On Windows the trade stranger's schooner is no longer
  fired on: her captain's states and their seconds, her 1,347 lines and every pinned count
  are Linux's (evading 14,640 to 57,840, beating at 60,240, no gun fired). Her trial
  carries no mark on any system. The tick below is where the Windows day decided otherwise
  BEFORE the patch, kept for whoever looks at how near that trial sails to its margin.

Package 128, step 3, for the captains' pass. Read from the probe's logs of the two days
as sailed in the cloud on the tree 77e94b02 (the trunk merged at 4fd1ccd0), the
reference system (ubuntu-24.04) beside Windows; nothing here is mended.

"What is decided" is every line that a standing order, a captain's rule or the captain
gave (orders accepted, courses shaped, the captain's states, fixes taken by an order),
compared in order. Two firsts are given for each day: the first decision made at another
second, and the first decision that is another decision (its kind, who gave it, or its
words), whatever its second.

## Fault 88: the merchant passage (`data/scenarios/merchant-passage.yaml`, seed 7)

| | tick | the reference system | Windows |
|---|---|---|---|
| first decision at another second | 21,057 / 21,056 | standing order 'round the Manacles': shaping a course for 49 52 n 5 06 w | the same order and course, one second sooner |
| **first decision that is another decision** | **93,300** | standing order 'pilot water', taking a fix: "Fixed by cross bearings: Point Conquet NNE, St Matthew's Point NE by N, Béniguet NNW; the lines met in a point. The account moved three cables ..." | the same order at the same second: "Fixed by cross bearings: Point Conquet NNE, Béniguet NNW, Point Bertheaume NE by E; the lines met within five cables. The account moved a cable ..." |
| what follows | | the Brest pilot aboard at 96,540; anchored in the road of Bertheaume at 100,616 and in the Bay at 115,907; the tin sold at 124,710; never aground | the pilot aboard at 96,480; anchored at 100,918; aground at 101,155 and twelve times more to 119,562; no second anchoring; the tin never sold |

Up to 93,300 s the two days make the same decisions in the same order, a second apart
here and there. At 93,300 the fix by cross bearings takes another third mark (Point
Bertheaume for St Matthew's Point) and moves the account a cable where the reference
moved it three; her account in pilot water is another account from there, and the book's
points for the Goulet are laid from the account.

On the newer Linux (glibc 2.43) before the tide's patch the brig takes the ground the
same way (2,938 lines, fourteen groundings, anchored at 100,918); with the tide's
amplitude made by `math.hypot` the newer Linux sails the reference's day to the digest.

## Fault 89: the trade stranger (`data/scenarios/trials/trial-trade-stranger.yaml`, seed 7)

| | tick | the reference system | Windows |
|---|---|---|---|
| first decision at another second | 12,678 / 12,677 | standing order 'trim to the course': trimming sails | the same, one second sooner |
| **first decision that is another decision** | **20,640** | captain's rule 'evading': "shaping a course for 50 14.8 n 4 38.4 w (hauling off from a brig-sloop of war ...)" | the same rule at the same second: "shaping a course for 50 14.7 n 4 38.4 w ..." |
| what follows | | evading from 14,640 to 57,840; never fired on; beating at 60,240 | evading from 14,640 to 57,840; "A brig-sloop of war opens fire on us at 5 cables." at 25,621; "The butcher's bill: nobody hurt." at 27,960; beating at 59,940 |

The captain's hauling-off mark differs by a tenth of a minute of latitude at 20,640 s,
the first of his evading courses to differ; eighty-three minutes later the brig-sloop is
within five cables and fires. The states and their seconds are the same on both systems
until the last (beating at 60,240 for 59,940).
