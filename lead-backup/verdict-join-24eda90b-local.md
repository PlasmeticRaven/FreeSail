# The seats in the join named again, 24eda90bf (staged as a7f3bbd2d)

**FAIL: one must.** My earlier must (a prize's captain's seat sent home to our watch) is closed, and the
loads are sound. The must left is at the door: while the prize's captain is held, no door can man our
watch. It is no fault of this commit's making (d0ee5acf refuses the same), but the ruling (nudge 530) is
that our watch "may be manned while he is away", held or let go, and the commit's test does not go
through the door.

RUN = I ran it. READ = from the code only. My own scenes use the stand-in models of the tests.

## Must

**M1. Our watch cannot be manned by the desk while the prize's captain is held. RUN.**
The officer of the watch is seated by the desk, and is made prize master: he is captain of the X, and
the Amazon has nobody at her watch. In the same session:
- another model asks for the Amazon's watch: refused (409), "The station of the officer of the watch is
  held by ... Stand it down first ('stand down the officer of the watch' in the game)";
- the captain gives that order: refused, "There is no officer of the watch at the station; nobody has
  been stationed there." So the remedy named is no remedy;
- the SAME model asks (one model for both seats): it is told that it is seated at the officer of the
  watch's, and what it has is the X's captain's seat again under a new key. By the desk's rule the newest
  key holds the seat, so the first door is to be refused at its next call (that last step READ).

Cause: `Desk.station` (agents/remote.py) looks first for a seat by the address it was asked at
(`seat_at`), and finds his, before `home_harness`, which now rightly says that nobody has the watch. With
a new desk, as after a load, it is given. Once he is let go it is given too. The test by the desk
(`test_what_the_door_says_it_seated_is_what_it_seated`) lets him go first, and the test of both seats
makes the second seat by hand, so neither meets it.

A mend tried: after the line for a replaced game, a seat still held, whose hull is not this world and
which `home_harness(world, name)` does not give, is no seat of this address. Then both are seated, and
each door's key finds its own. test_door_follows.py and test_between_hulls.py pass with it (34, slow
ones in; the mend of S1 was in the same run). It needs a test by the desk, held.

## Shoulds

**S1. A seat that waits is carried off by its man, and a load by the transcripts then has it twice. RUN.**
The prize is taken; another officer is given our watch; he goes aboard the X and comes back; then a model
is seated at our watch. Play: two seats. Load by the transcripts: three entries: the X's captain, our watch,
and "officer of the watch, the seat before", the last two being ONE seat (one identity) under two names,
with a parting noted "its station was held when it was seated", which is untrue; and the X's log is
another. The checkpoint and the acts are right.
Cause: `movement.harness_of` takes a seat not yet started for a seat its man holds. The same fault is
older for a single seat (no prize; the officer visits before a model is seated): seats right, but the
X's log differs, on d0ee5acf too. Mend tried: `harness_of` passes over one that has not `started`: both
scenes are then the same by both roads.

**S2. Home again while another has our watch, he is told what is not so, and he shuts the post. RUN**
(he was made ours again by hand, then put aboard).
Nobody is turned out: that is as ruled. But:
- his brief says that he is "aboard another ship as a visitor" and that his station "has gone with you
  from your own ship"; an order is refused with "a visitor aboard another ship gives no order of her
  deck"; his station is "officer of the watch, of the amazon, aboard the amazon". He is in his own ship;
- the comment in `put_aboard` says that he "has it when it is let go". He has not: when the other let it go,
  nothing moved. And a new desk refuses the watch to everybody, "held already in this game (by the
  game's own agent ...)", because `home_harness` gives his visitor's seat before the empty post. The
  watch can be taken again only when he is let go as well.
Either he is given it as it falls free, or `home_harness` does not count a visitor's seat in the post's
own ship; and the words want a case for a man in his own ship without a post.

**S3. The prize's captain is still listed as our officer. RUN.** The desk's list has him as "The
officer of the watch, of the Amazon, aboard the X". His brief and his own line are right ("You are the
captain"). The list goes by `visiting` (he has a home kept), and not by whose post it is, as the ruling
now has it. This is what an owner reads beside M1's refusal.

## May

**Y1.** A game played on d0ee5acf itself, with the old fault in it (sent home and taken again at our
watch): by the checkpoint it opens as it was. By the transcripts he is captain in the X, with three
partings noted; by the acts he is in the X, let go, his second seating missed and nothing said. Such
saves are only of that unreleased tip, so nothing need be done.

## The questions

1. **My must: closed. RUN.** My scenes as they were: held from a visit, sent straight, and let go: the X's
   captain asked for is captain in the X and gives orders there; our watch is ours, in our ship.
   *My tried mend beside what was built*, on the test's own recorded scene ("take possession of her"),
   held, and let go and taken again. In play they give the same seats. In a load they differ:
   with mine, the transcripts' road STOPPED ("a game has one harness to a station"), and the acts' road
   gave the seats and logs, but the first seat with no transcript and the second with another count. What was
   built loads by both roads with the same seats, counts and logs. It is the better one.
2. **A save from before with a name that two had: opened right. RUN.** Three made on d0ee5acf (as it
   stands, and with my mend, held and let go), opened on the tip by checkpoint, transcripts and acts:
   each time both seats, each in its ship, with its own man, state, count of seatings and length of transcript as
   in play; none lost, doubled or changed over; no parting. d0ee5acf could open none of the three by the
   transcripts.
3. **The second seat while it waits: nobody is told the name. RUN.** "the seat after" is in no log and no
   transcript after a whole load. A load stopped before the first has gone, between his going and the
   second's seating, and just after: the desk lists no waiting seat; the watch asked for is given; the
   game runs on 120 seconds. It has no brief until it starts, and starts under its right name. The one
   untruth is S1's.
4. **Plants: all caught. RUN** (13 tests of the seats; output in plants.txt).
   The builder's three: M2's mend out, 2 fail; the first seated not given the station, 2 fail; our own
   man from the shore by the old way, 1 fails: as the builder said.
   Mine: a record not found by its identity, 2 fail; a prize's captain's seat counted as our watch's, 2
   fail; he turns out whoever has the watch as he comes home, 1 fails.
5. **Tests. RUN:** test_between_hulls.py, test_visitor_ashore.py, test_door_follows.py, fast and slow,
   two workers, Python 3.11: **65 passed** in 18 min 28 s, none cut off.

## Not checked

The whole suite; Python 3.12 and later; the MCP and command-line doors by themselves (I used the API door
on the same desk); a real model; an owner's save; the player's own seat as prize master; three seats at
one name (READ: looks right); whether the trunk at be8fab3c refuses as M1 does; the visitor's orders,
signals, chart and door parts of the join, which are other readers'.
