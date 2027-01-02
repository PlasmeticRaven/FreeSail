"""The captain's trials (spec M6 §9 item 1; decision 41; package 40c, the lead): the
rules-based captain of `freesail.world.captains` under weather scripts and world orders,
each trial a scenario of `data/scenarios/trials/` sailed by the intent alone, the states
he enters and the books he loads proved against the doctrine's table, and the whole run
pinned to its digest at seed 7 (measured on the build machine; docs/dev/TuningNotes.md,
package 40c). The gate's owner runs the same scenarios with no order of the ship's given.

The player's hand (decision 41) is tested here too, on the intent scenario: an order of
the ship's at the prompt makes the captain stand aside, `captain: carry on` gives her back.
"""

from __future__ import annotations

import pytest

from freesail.core.world import World
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from tests.systems import digest_as_pinned

TRIALS = "data/scenarios/trials"
HOURS = 20


def trial(name: str, hours: int = HOURS) -> World:
    sf = load_scenario(f"{TRIALS}/{name}.yaml")
    world = make_scenario_world(sf)
    begin(world, sf)
    world.run(hours * 3600)
    return world


def states(world: World) -> list[tuple[int, str]]:
    return [(e.tick, e.data["state"]) for e in world.log if e.kind == "captain.state"]


def books(world: World) -> list[str]:
    return [
        e.data.get("state", "")
        for e in world.log
        if e.kind == "captain.state" and e.data.get("book")
    ]


# -- the King's ship on her station -----------------------------------------------------

# package 37p: chasing at 9240 and keeping station again at 9840 (7260 and 7980 before),
# within hail at 9798 (7972 before): the stranger made out half an hour later, the
# frigate by the wind under the period's trim (TuningNotes, package 37p)
# package 45: chasing at 9180 and the station again at 24660 (9240 and 9840 at 37p): by the
# wind under the helm's new rules she meets the brig differently, the chase's lead puts her
# across the brig's bows and the brig draws forward 145 degrees and to windward in the first
# half hour; she is never within hail and the chase is given up at 10:51 (the chase rule's
# own, said for the lead in docs/dev/TuningNotes.md, package 45)
# package 45c: the chase rule mended (the chaser's own way across the line of sight from her
# run between the bearings, the lead to seventy degrees, a crossed chase laid for her
# bearing again): chasing at 9180, within hail at 10423 and keeping station at 10440
# (never within hail and the station at 24660 at package 45; docs/dev/TuningNotes.md, 45c)
# package 43 (merged after 45c): the Palinure has a captain of her own (the cruiser's
# doctrine, brains.py): she investigates the frigate at 06:00, makes her out overmatched and
# hauls off at 06:36 as the frigate makes her out and chases (9360; 9180 at 45c, when she
# held her leg); the frigate gives the chase up at 18960, 09:16, under the new rule of a
# chase that has not gained a mile in three hours (`chase stale`; 45c's mended chase had her
# within hail at 10423 and back on the station at 10440 with a brig that did not run), and
# the brig is bound on her way and gone before the end
# package 57: the chase given up at 18060, 09:01 (18960 before): her new rig aloft, and the
# brig's polar drawn from her file with Steel's staysails (docs/dev/TuningNotes.md, 57)
TRIAL_STATION_STRANGER_STATES = [
    (300, "keeping station"),
    (7200, "investigating a stranger"),
    # package 133 (a named exception, the lead's ruling of 2026-12-04): chasing at 9720 for
    # 9360 and on her station again at 19140 for 18060. Her watch braces her yards for the
    # course as her first square sail is set (218 s; carried fault 27); her captain's course
    # at 300, across the wind's eye, is held for her sail (kept full and by until her mizzen
    # topgallant is set, 959), she is put about, hangs in stays (1044), is boxed off and is
    # tacked at 1126, where the trunk wore her at once (worn 723); she stands on from another
    # place, and her captain's minutes fall otherwise: the stranger is looked at from 7200 as
    # before, chased six minutes later and twelve minutes longer (9420 s for 8700), and she is
    # on her station again eighteen minutes later; never aback, no stay missed
    (9720, "chasing"),  # 9360 before package 133 (9180 at package 45c)
    (19140, "keeping station"),  # 18060 before 133 (18960 at 43, 10440 at 45c, 24660 at 45)
]
TRIAL_STATION_STRANGER_WITHIN_HAIL_TICKS: list[int] = []  # [10423] at 45c; never at 45
# package 71: the King's brig makes the private signal to the Palinure once her colours are
# made out and reads no answer (a man of war's rig: the tell), thirty-one lines of the
# challenge and its reading; the states and the chase as before, proved by bisection
# (`signalling.CHALLENGES` off gives 756 and 9c24b2e01bb801e7 again)
# package 84, step 6 (the one clock): the Palinure's lookout reads the brig's hoists as flying by
# the game's tick, where her World's clock, counted from her promotion, stood behind the tick
# the private signal broke out at and never showed it her; she answers it now (a reply at
# 9840, one line more), the states, the books and the chase as before (TuningNotes, step 6)
# package 127: 8 turn-waits (788 before), the states unmoved
# package 133: 818 lines for 796, the watch's bracing and the longer chase (as above)
# package 136: 819 for 818, the states, the books and the hail as before. The Palinure, a French
# rules captain holding her own table, answers the frigate's British challenge with her own reply
# (wrong to British eyes) at once by her signal hands (`answer_private_signal`, line 5): ordered
# at 9,840, up at 9,911, where on the trunk it waited behind her wear and her own private signal
# and was up at 10,232, after the frigate's five minutes. The frigate judges her "answers the
# private signal wrong" at 9,960 for "makes no answer" at 10,140, an enemy on both. One line more:
# the line of the reply due on the frigate's deck at 10,200 (line 6); her own reply runs 10,200
# to 10,273 on both (docs/dev/TuningNotes.md, package 136)
# package 136, pass 2: 819 still, the one line more now the lookout's "The brig right ahead
# stands towards us." at 9,720 (item 3), the reply-due line at 10,200 gone (item 5)
# package 135, step 3: 819 lines for 818, her colours hauled down at sunset (57697) by the lead's
# ruling 3; every other line the same (TuningNotes, step 3)
# package 135, step 3, merged with package 136 (the trunk at 21cb4e84), sailed again on the merged
# tree: 820 (step 3's 819, the trunk's 819): the trunk's day line for line with step 3's colours
# line added (down 57697), and step 3's with package 136's its lines of the private signal's reply
# and the lookout's (its passes 1 and 2); every other line, tick and figure the same.
TRIAL_STATION_STRANGER_LINES = 820  # 818 at package 133 (796 at 84 step 6; 787 at 71; 756 at 56)
# package 75, SW-4: the brig-sloop made out "ten ports a side" (RMG ZAZ4491, read), where the
# words had sixteen; every tick and line the same, proved by bisection (the word put back gives
# d56963daf49d566a again; docs/dev/TuningNotes.md, SW-4)
# package 75, the trim's words by the alias: the trim's reply names each sail by its file's
# first plain alias, as the done line does ("the spanker" for "the mizzen spanker"); every line
# the same, proved by bisection (the base head 93a15ee5 gives c1d54413006885aa; TuningNotes)
# package 127, words alone, the states unmoved: was d1a7b668bec784ff
# package 133: was 0e39292a7c3de4ff; another day from 218 s, the states and the lines as above
# package 136: was 44c4e7636c10355d; the nine lines of the private signal at 9,960 to 10,260 above,
# and sixteen whose data alone differ (the reply's evolution named at 10,273; fifteen lines of her
# leeway and speed, helm, trim and lookout from 13,328 to 62,340, downstream of them; TuningNotes)
# package 136, pass 2 (the lead's word of 11 December, 14:28): was 345cfa38bf66bd00; the 819
# lines, one out and one in: the reply-due line at 10,200 gone (the Palinure's challenge is in
# the French form, which the frigate's table has no reply to: item 5), and the lookout's "The
# brig right ahead stands towards us." at 9,720 (item 3); every other line, tick and figure the
# same (TuningNotes, Package 136, pass 2)
# package 135, step 3 (her colours by the hour, the line above): was 44c4e7636c10355d
# package 135, step 3, merged with package 136 (the trunk at 21cb4e84), sailed again on the merged
# tree: a705bbf489e4fde2, the same day (step 3's 843b7eacc0707614, the trunk's 77e6037f2107c3f8).
# package 135, the sails' keys: was 77e6037f2107c3f8; one line of the 819, her captain's order at
# 9,720, which told the log the brig's true name before anybody aboard had had it ("showing the
# private signal to palinure") and names no ship now; every other line and her place at the end
# the same (TuningNotes, Package 135, the sails' keys)
# merged with step 3's hash, sailed again on the merged tree: ebef78a326bbf017 for
# a705bbf489e4fde2, the keys' a2cb7fe8314d8572 and the line of her colours at sunset
TRIAL_STATION_STRANGER_DIGEST = (
    # (c1d54413006885aa at SW-4); package 90, the waits said as they are (the lead's nudge
    # 259, item (b)), words alone: the wait at 69863 is "... behind 'wear ship', which the
    # hands are still at, and the same work, which waits for hands." for "... behind 'wear
    # ship' and the same work, which the hands are still at."; the 819 lines, every tick
    # and kind the same: was 77e6037f2107c3f8 on the trunk `465cf6da`
    # package 90's ships and package 135's step 9 joined for the gate of milestone 8a, sailed on the
    # joined tree: the ships' day line for line, her colours hauled down at sunset (57697) added;
    # and step 9's with the one wait at 69863 in the ships' words. cb2dfddcfabaffdc on the ships'
    # side, ebef78a326bbf017 on step 9
    # carried fault 673: two lines' words of the 820, the course shaped at 300 for the other tack
    # (NW for NW by N, without the leeway of the tack she lies on) and the helm's judgement on it
    # at 959; every other line and figure the same, her end to the bit: was 13a84c7dcab42a71
    "06baa3d1f08b07fe"
)


@pytest.fixture(scope="module")
def station_stranger():
    return trial("trial-station-stranger")


def test_the_station_is_to_seaward_of_its_place_and_the_stranger_is_chased(station_stranger):
    """`keep the station off Ushant within 15 miles`: the station mark is the point the
    radius from the island with the most sea room, to the westward (`captains.station_off`),
    never the island itself, which the first trial ran her onto; the stranger put on the sea
    by the director (with a captain of her own since package 43, who investigates the frigate
    and runs from her) is investigated, made out and chased, the chase given up when it has
    not gained a mile in three hours, and the station kept again, the books loaded and
    unloaded by name."""
    w = station_stranger
    cap = w.captain
    assert cap.role == "kings-ship" and cap.intent is not None and cap.intent.kind == "station"
    mark = cap._station_mark()
    assert mark is not None and mark[0] == "48 33.3 N 5 26.6 W"
    assert states(w) == TRIAL_STATION_STRANGER_STATES
    assert books(w)[:3] == ["keeping station", "investigating a stranger", "chasing"]
    hail = [e.tick for e in w.log if e.kind == "sail.within_hail"]
    assert hail[:1] == TRIAL_STATION_STRANGER_WITHIN_HAIL_TICKS
    assert not [e for e in w.log if e.kind == "ship.aground"]
    assert cap.state == "keeping station"
    assert len(w.log) == TRIAL_STATION_STRANGER_LINES
    assert w.log.digest()[:16] == TRIAL_STATION_STRANGER_DIGEST


# package 37p: lying a-try from 19440 to 37740 (before, the land under her lee by 25860
# as she drove up-Channel aback, and hove to again at 26520), on passage and keeping
# station again at 37740 and 37860, the gale's second hove-to at 43320
# package 45: the station kept by the wind from 06:30 to 09:33 with Ushant within ten miles
# to leeward (no sea room: the land read over the whole lee sector), hove to at 19980 (19440
# at 37p), on passage and the station again at 30780 and 30900 (37740, 37860), hove to again
# 41880 (43320), on passage and beating from 51480; sail made again at 20:30 after the gale,
# and she is aback by turns for the hour before it (docs/dev/TuningNotes.md, package 45)
# package 57: the course shaped at 300 allows the flood (she has way on by a hair, where
# before she had none to work the allowance by), and the day falls otherwise from there:
# hove to at 15060 (19980), on passage 30780, beating 31560 (the station 30900), hove to
# 32160 (41880); she lies to under the main staysail by the heavy-weather book short of the
# storm line both times (15944, 32161). Then beating from 37740 she is put about by 'the
# offing' among the islands of the Molène passage and twice will not wear under her
# close-reefed topsails and storm staysails in thirty knots ("Could not wear: she would
# not come round", 40681 and 42241), lies aback, is filled away full and by for her
# station by 'the leg', and takes the ground at 44332, La Helle two miles off, with land
# ahead called at six cables and two (43860, 44160), in distress at 44340. The xfail
# below; for the lead and package 58 (docs/dev/TuningNotes.md, package 57)
# package 58b (item 5, the gale book's mending; the judgement waits for the lead's
# playtest, so the pins below are left as they were and the trial an expected failure,
# the new figures beside the old): the fore topmast staysail is taken in at 8820 before it
# blows out (it blew out at 8983); lying a-try from 15060 she is never aback; filled away
# at 30780 she sets her close-reefed topsails and is not hove to again at 32160; beating
# for the station she is taken among the Molène islands by 'the offing' and takes the
# ground at 41415 (44332), in distress at 41460 (44340). The first states as they come now:
# 300 keeping station, 15060 hove to, 30780 on passage, 31560 beating, 41460 in distress
# (docs/dev/TuningNotes.md, package 58b)
# package 88 (item 2, the lead's ruling of 2026-10-30; the expected failure lifted by mending
# its cause): the room a wear takes read under her lee and the land ahead answered
# (`navigation.WEAR_ROOM`, `captains.DANGER_AHEAD`; with every package-88 switch off the trunk's
# figures come again: 1014 lines, aground 42394 among the Molène islands, in distress 42420).
# Keeping station in the forenoon she is tacked at 6721 and 7321 with Ushant two miles under
# her lee where she was worn, the day falls otherwise from there, and she never takes the
# ground: hove to 15060 as before, on passage 28560 and keeping station 28680 (on passage
# 30780 and beating 31560 before), hove to again 41880, on passage 49920 and beating from
# 50580 to the end. Filled away in 42 knots at 28560 she lies aback by turns for two hours
# (70 lines of it in the day, 23 before): 58b's gale book's ground, a finding in the notes.
# Carried fault 567 (a captain told of land close ahead finds where she is at once): Ushant is
# cried a mile right ahead at 7260, and with the book's putting about he now takes a bearing of
# it, which moves his account a mile to the north-north-west; it stood so till the glass's own
# bearing at 7500. The day falls otherwise from there by minutes: she lies to till 30780 and is
# on her station again at 30900, hove to again at 41880 as before, on passage at 51480 and
# beating from 52140. She comes no nearer to Ushant (926 metres at 7680 on both), and is aback 28
# times in the day for 70.
TRIAL_STATION_GALE_FIRST_STATES = [
    (300, "keeping station"),
    (15060, "hove to for weather"),  # 19980 before package 57
    (30780, "on passage"),  # 28560 before carried fault 567; 30780 before package 88
    (30900, "keeping station"),  # 28680 before 567; beating 31560 before package 88
    (41880, "hove to for weather"),  # 32160 before 88 (41880 before package 57)
]
# package 45c: the first states as they were; sail made again by steps after the gale
# (topsails 18:27, masts, reefs and jib 20:30, plain sail 21:19), keeping station at 63720
# package 43b: the first states as they were; the beating book after the gale loaded at
# 52140, ten minutes later than at 51540 (the beating verdict's dwell), and the evening's
# tacks fall otherwise: she misses stays twice in plain sail after 18:00 and lies aback by
# turns for half an hour (36 lines of sails backed and filled, 4 before) before she wears
# package 58b: 864 lines and 4cb58e9ec1ab55c0, aground at 41415; the tree before it
# (872aa61) gives 857 and cefe2cf5136fb4d9, aground at 44332 (the pin was stale before 58b)
# package 127: 26 turn-waits, 1 fill-away (1722 before), the states unmoved
# package 88 (1014 on c168c51, aground 42394; 909 at 57); 1750 for 1749 by the lead's nudge 263:
# the standing order's `shorten sail` refused at 38935 says what she stands under, which has
# changed since its last refusal, where the list's lines were the same words and went unsaid
# package 90, how she lies read and not remembered (the lead's nudge 351): 1750 before; the standing
# order's refusal at 26581 says she lies to where the last said she did not, so it is said again
# package 135, step 3 (44d95e36, its colours by the hour; re-pinned in its second hash, the lead's
# nudge 239): 1750, the colours hauled down at sunset (57582), the sun's own lines; every other
# line the same (1749 before)
# package 90's ships and package 135's step 9 joined for the gate of milestone 8a, sailed on the
# joined tree: 1752, the ships' 1751 and the colours hauled down at sunset (57582)
# carried fault 567: 1454, another day from 7260, as her states' note above
# the join of 571, 567 and the sailing fixes: 567's day line for line, and one in, at 53658, which
# is 571's: boxed off, she is given the course her captain shaped while she waited for it, "W by S
# (255°) lies too near the wind to be laid; she is kept full and by", as she was lying already. The
# days of 618 (1716) and 571 (1759) without 567 parted at 52621 and 52660, and are not hers now
# carried fault 673: 1455 before, the two days parted at 61140, where the course shaped as she lies
# on the starboard tack is NNW (338) for NNW (340), without that tack's quarter of a point of
# leeway; her states the same, and her end 360 metres from the old
TRIAL_STATION_GALE_LINES = 1459
# 75's words, passed by the lead by its lines (04f2fcd0fe9023a4 before); package 88
# (93274bb5f658a34f on c168c51)
TRIAL_STATION_GALE_DIGEST = (
    # package 127, words alone, the states unmoved: was b12065ef819367b3
    # Package 133, words alone (re-measured): 71a65daa6511cb52 on the trunk, e33d489c0666e887
    # now; the same 1749 lines at the same ticks with the same data, ten texts of the trim's
    # reply changed: seven gain "the upper yards braced in from sharp up, level by level, as for
    # a breeze" (carried fault 37a; 8123, 40061, 53221, 60020, 67190, 68960, 71079) and three
    # whose braces wait for hands say "Six yards to be braced ...; the braces wait their turn,
    # behind work the hands are still at" for "Braced six yards ..." (27c; 51558, 56025, 57873)
    # Package 90, the wear's own end with sternway (the lead's nudges 249 and 251), words alone:
    # e33d489c0666e887 on `a4d3bed1` and the trunk, ae39c66eeca93425 now; the same 1749 lines at
    # the same ticks with the same data, one text changed: the wear at 36704, "Wore ship; braced
    # sharp up on the larboard tack, heading NNW (338°)." ends "; she has sternway yet."
    # Package 90, the waits said as they are (the lead's nudge 259, item (b)), words alone:
    # ae39c66eeca93425 on the trunk `1b2f4da6`, 6e199c2f176f357e now; the same 1749 lines at the
    # same ticks with the same data, three texts of the braces' wait changed: "... behind 'box
    # off', which the hands are still at." ends "which waits its turn." (51559), "... behind
    # 'tack ship' and the same work, which the hands are still at." is "... behind 'tack ship',
    # which the hands are still at, and the same work, which waits for hands." (56026), and
    # "... behind 'wear ship', which the hands are still at." ends "which waits its turn." (57874)
    # Package 90, the gale's refusal (the lead's nudges 263 and 264, carried fault 137): the
    # standing orders' and the captain's rule's `shorten sail` refused at 11763, 15060, 25124 and
    # 41880 say what she stands under and the order that serves, where they listed the list's lines,
    # and one more such refusal is said at 38935 (1750 lines for 1749, every other line at the same
    # tick): 6e199c2f176f357e on `92daa36f`, 8ac90700552d60f1 now
    # Package 90, the words' follow-up (the reader's finding 3, the lead's nudge 287), words
    # alone: 8ac90700552d60f1 on the words' hash b9e0762d, d9d5429cec85c15f now; the same 1750
    # lines at the same ticks, one text changed: the standing order's `shorten sail` refused at
    # 25124, hove to, ends "..., which it leaves on her; she lies to by the main topsail." for
    # "...; 'take in the main topsail' takes it in.", the topsail she lay by
    # Package 90, over the storm line (the lead's nudge 303, must 1), words alone:
    # d9d5429cec85c15f on the words' hash c8934de7, 1a2908e3c931ca17 now; the same 1750 lines at
    # the same ticks, two texts changed: the standing order's `shorten sail` refused at 28800 and
    # 50040 says what she stands under and the order that serves ("...; 'take in the main topsail'
    # takes it in."), where it gave the list's lines, each already done
    # Package 90, how she lies read and not remembered (the lead's nudge 351), words and one line:
    # 1a2908e3c931ca17 before, 545c63c8c33d23be now; the standing order's `shorten sail` refused at
    # 25124, lying a-try, ends "...; she lies with her head four points and a half from the wind,
    # with two knots of sternway: out of her lie." for "..., which it leaves on her; she lies to by
    # the main topsail."; at 26581 she lies to again, and is told so (1751 lines for 1750, every
    # other line the same at the same tick)
    # Package 90, out of her lie she is told her foresail (the lead's nudges 366 and 367), words
    # alone: 545c63c8c33d23be before, 20aa9bf9a5c6b733 now; the same 1751 lines at the same ticks,
    # one text changed: the refusal at 25124, lying a-try, ends "...: out of her lie; 'set the
    # foresail' and then 'fill away' fills her, and she stands on, but the foresail may split in the
    # gusts." for "...: out of her lie."
    # package 135, step 3 (44d95e36, its colours by the hour; re-pinned in its second hash, the
    # lead's nudge 239): the colours hauled down at sunset (57582); every other line the same: was
    # e33d489c0666e887, f3142a6028431da4 on step 3
    # step 3 merged with the trunk at cc672108: both changes, 1750 lines, the trunk's day with the
    # colours hauled down at sunset (57582) and step 3's with the wear's sternway (36704): was
    # ae39c66eeca93425 on the trunk and f3142a6028431da4 on step 3
    # Package 147, step 4 (GEBCO's fill raised in the western Channel, fault 149): three lines a
    # minute sooner, the land ahead at 7260 ("right ahead", for "fine on the larboard bow" at
    # 7320) and with it the book's order and the putting about at 7261 (7321); the same 1749
    # lines, her end the same to the bit: was ae39c66eeca93425
    # package 135, step 9, with package 147's step 2b-ii taken in (10058c32), sailed on the joined
    # tree: the chart's day line for line, the colours added; 8083965e04057929 on the chart's step,
    # eee052c5279e5ab0 on step 9
    # package 90's ships and package 135's step 9 joined for the gate of milestone 8a, sailed on the
    # joined tree: step 9's day with the ships' words alone, the refusals of `shorten sail` and the
    # three waits of the braces, 1752 lines; every other line and figure the same. 20aa9bf9a5c6b733
    # on the ships' side, 979460a9e738ace3 on step 9
    # carried fault 567, the day as its states' note says above: was f124558b58d8c6d5
    # the join (TRIAL_STATION_GALE_LINES's one line in): was f537117e664bc9d6; d5bc3e5fec060e6b with
    # 571 and without 567; sailed on Linux
    # carried fault 673 (TRIAL_STATION_GALE_LINES's), and 598's two lines' words at 52140, the
    # pilot's orders in the beating book's list: was acc9110ee6f8b25f
    "8d5b8b0d50f317ab"
)


@pytest.fixture(scope="module")
def station_gale():
    return trial("trial-station-gale")


# package 57 to package 88 an expected failure: she took the ground among the islands of the
# Molène passage after the offing's and the leg's wears (44332 at 57, 41415 at 58b, 42394 on
# the merged tree of 58a, 67, 68 and 58b and on c168c51); lifted by package 88's mend of
# the cause, the wear with no room under her lee and the land ahead unanswered at night
def test_in_a_gale_with_sea_room_she_heaves_to_and_claws_off_a_lee_shore_by_turns(station_gale):
    """The doctrine's rows: a gale with sea room (the land to leeward beyond
    `sea_room_nm`) heaves her to; the land within `lee_shore_nm` to leeward while she lies
    to fills her away (on passage, then beating for the station to windward); the two
    thresholds apart (`no sea room` against `lee shore`) so that she does not heave to and
    fill away by turns at one line. She never takes the ground. The lead's finding on the
    way (docs/dev/TuningNotes.md, package 40c): between the turns she lay aback with no
    way for hours and was driven up-Channel at four knots. Since package 37p she lies
    a-try under the close-reefed main topsail and the storm staysails for five hours,
    drifting at a knot and a half over the ground, and is aback eleven minutes in the
    twenty hours, never three together. Since package 88 she is tacked and never worn with
    the land within the room a wear takes under her lee, puts about for the land on her bow
    or a danger ahead by the chart, and never takes the ground; filled away in the gale's
    tail she lay aback by turns for two hours (70 lines in the day), 58b's gale book's
    ground, said in the notes (28 lines since carried fault 567)."""
    w = station_gale
    st = states(w)
    assert st[:5] == TRIAL_STATION_GALE_FIRST_STATES
    assert "beating" in {s for _, s in st}
    assert not [e for e in w.log if e.kind == "ship.aground"]
    assert [e.tick for e in w.log if e.kind == "ship.hove_to"]
    assert len(w.log) == TRIAL_STATION_GALE_LINES
    assert digest_as_pinned(
        w.log.digest()[:16], TRIAL_STATION_GALE_DIGEST
    )  # the reference system's


# package 37p: lying a-try from 19440 and on passage from 37740 to the end (before,
# beating at 37860, hove to again at 42900, on passage 45120 and beating 45180)
# package 45: hove to at 06:30 as the glass falls (the gale line a force sooner), and then
# by turns of the lee shore (Ushant within six miles over the lee sector) and the gale with
# sea room again, beating from 12:35 and sail made again after the gale (37p: hove to 19440,
# on passage 37740 to the end under the main topsail); never aground
# package 45c: lying a-try from 08:11 to 11:34 (the hove-to book's "under way again" no
# longer sets plain sail in thirty knots; at package 45 on passage at 23040, hove to again
# at 28500 and beating from 30900), then keeping station; sail made again by steps (topsails 14:45,
# reefs and jib 20:29 with the masts waiting for sea room, plain sail 20:44); never aground
TRIAL_STATION_LEE_SHORE_STATES = [
    (300, "keeping station"),
    (9720, "hove to for weather"),  # 9000 before package 57
    (11940, "on passage"),
    (12060, "keeping station"),
    (15060, "hove to for weather"),
    # package 57: on passage and the station again at 30780 and 30840 (27240 and 27300),
    # hove to again at 41880, on passage and beating from 51480, and the station at 68940:
    # lying to longer under her new rig, never aground (docs/dev/TuningNotes.md, 57)
    (30780, "on passage"),  # 27240 at 43b, 23040 at package 45, then by turns to 30900
    # package 43b: beating and keeping station in the one minute at 27300 before, the
    # beating rule's two verdicts by turns; the verdict's dwell leaves the station alone
    (30840, "keeping station"),  # 27300 at 43b
    # the lead's judgement of 58b's gale book (2026-10-24), read from the trials' logs and not
    # played live (the owner's ruling): hove to again at 41940 (41880 at 57), the station at
    # 71340 (68940); the book lies her to never aback, and the expected failure is lifted
    # package 88 (items 1 and 2; every package-88 switch off gives the old list again): boxed
    # off at 12514 and 15157 by the recovery where she lay aback with sternway in the gale's
    # first hours (9 lines aback in the day, 29 before), hove to again at 32160, on passage,
    # beating and the station at 38340 and 38400, hove to at 41880 (41940 before), beating
    # from 51540 to the end (the station at 71340 before); put about for the land on her bow
    # by night, where under item 1 alone she stood on onto the Four at 61021; never aground
    (32160, "hove to for weather"),
    (38340, "on passage"),
    (38400, "beating"),
    (38400, "keeping station"),
    (41880, "hove to for weather"),  # 41940 before package 88
    (51480, "on passage"),
    (51540, "beating"),  # keeping station at 71340 before package 88
]
# the lead at the merge of 58a and 58b (2026-10-23): 58a's figure was 1669 "4720693ca65bc67b"
# package 58b (item 5, the gale book's mending; the judgement waits for the lead's
# playtest, so the pins are left as they were and the trial an expected failure, the new
# figures beside the old): filled away at 30780 with the gale's tail still blowing she sets
# her close-reefed topsails and has way, where she lay aback every three minutes under the
# storm canvas alone until 37800 (aback 19 minutes in the day, 41 before); hove to again at
# 41940 (41880), on passage and beating at 51480 and 51540 as before, keeping station at
# 71340 (68940); never aground; 1597 lines and ed48ca3d61e52f20
# package 88: 1561 lines; the trunk before it (c168c51) gives 1597 and
# 7fad0ce7e46ba366, its pinned ed48ca3d61e52f20 stale before this package (the lead to
# measure the trunk's figure in the cloud: a digest is the build machine's)
# package 127: 26 turn-waits, 4 fill-away (1561 before), the states unmoved
# package 90, how she lies read and not remembered (the lead's nudge 351): 1591 before; the standing
# order's refusal at 25124 says she has fallen off, eight points from the wind and sagging at two
# knots, for "she lies to by the main topsail.", and at 26581, nine points off, it says so again
# (its digest was kept beside this and asserted nowhere, and was no longer what the day gives: taken
# out by the lead's nudge 372. The states, the grounding and the lines are the pins.)
# package 135, step 3: 1592 lines for 1591, her colours hauled down at sunset (57651) by the
# lead's ruling 3; every other line the same, the digest here ed2d603670162bf4 before and
# f2bcbafd225aaca0 after (not asserted, below; TuningNotes, step 3)
# package 90's ships and package 135's step 9 joined for the gate of milestone 8a, sailed on the
# joined tree: 1593, the ships' 1592 and the colours hauled down at sunset (57651)
# package 90's X-9 (b93e4b04) on that tree: 1594, with one line in, at 55632, "Two minutes going
# astern and she has not paid off: 'box her off' fills her.", the order her captain gives two
# minutes after; every other line the same
# carried fault 571: 1596, with two lines in, at 53408 and 57112: boxed off, she is given the
# course her captain shaped while she waited for it, "W by S (255°) lies too near the wind to be
# laid; she is kept full and by", as she was lying already; every other line of her day the same
TRIAL_STATION_LEE_SHORE_LINES = 1596


@pytest.fixture(scope="module")
def station_lee_shore():
    return trial("trial-station-lee-shore")


def test_with_ushant_under_her_lee_she_is_not_left_hove_to_onto_it(station_lee_shore):
    """Started five miles west of Ushant with a westerly gale coming on: hove to once she
    has sea room, and never aground (the first trial grounded her in thirty-seven minutes
    on a course shaped for the island). Before package 37p she drove to leeward aback at
    four knots and was filled away for the land under her lee and beat off; since, she
    lies a-try at a knot and a third over the ground until the gale is done, the land
    never within the lee-shore line, and goes on passage after it."""
    w = station_lee_shore
    assert states(w) == TRIAL_STATION_LEE_SHORE_STATES
    assert not [e for e in w.log if e.kind == "ship.aground"]
    assert len(w.log) == TRIAL_STATION_LEE_SHORE_LINES
    # no digest is pinned (the lead at package 88's merge, 2026-10-31): it is the machine's, and
    # this trial's differed by machine with the states and the line count the same


# -- the merchant on her passage ----------------------------------------------------------

# package 37p: on passage again at 8100 (8040), at anchor 33960 (34080) and 40980
# (39720), the bower let go at 34292 and 41307 (34413 and 40105)
# package 45 (item 3): at anchor within the port's reach she is in port and does her
# business from the road by the boat; the second anchorage of 37p (at anchor 33960, under
# way 38160 for the wind, at anchor again 40980) is not sought
# package 43 (merged after 45c): the Renard has a captain of her own (the cruiser's
# doctrine): she chases the schooner from 05:05 and gives the chase up at 08:05 (`chase
# stale`); the schooner hauls off until the brig is lost to sight at 08:58 (8100 at 45c,
# when the brig held a fixed course), is set back forty miles to the south-westward by it,
# beats up to Falmouth by turns from the forenoon, anchors in Carrick Road on the evening
# ebb at 19:23 and is in port at 19:24 (13:54 at 45c) -- and took the ground at 21:48 (the
# anchorage's let-go five minutes after its decision, with her way on into two fathoms of
# the chart; an xfail at package 43).
# package 43b: the beating rule one rule with a band and a dwell (`_course_verdict`): the
# four changes of state in six minutes at 08:58 are gone, and the beats fall otherwise
# (beating 31740 to 38340 and 44880 to 56340, against 18000 to 39060 and 44220 to 51720);
# she comes into Carrick Road later, at 19:41, and lets go in fifteen fathoms and a half
# (the let-go's cast, also 43b, is not wanted there), in port at 19:42; never aground, and
# the xfail lifted. The stand-back the cast brings is proved on this trial's old shoal in
# tests/test_anchor.py.
# package 57: the brig-sloop's polar drawn from her file with Steel's staysails stowed;
# the beats fall a minute or two otherwise (31680 to 38460 and 44940 on, against 31740 to
# 38340 and 44880 to 56340) and she comes to an anchor in Carrick Road at 57324, 19:55,
# at anchor at 57000 and in port at 57360 (in port at 56520 from her way into the road)
# package 58b (items 1 and 2, by bisection: the tree with both turned off gives every old
# figure): the brig's own captain lays his chasing leg again for the stream (her course in
# her own World's log), so the schooner's hauling-off marks fall a tenth of a minute
# otherwise from 15660; on passage she lays her leg again for the stream at 19680 and
# beats from 20400, on passage 22980, beating 31620, on passage 37560, is brought to for a
# cast of the deep-sea lead off the Lizard at 40740, beats from 46140, and comes to the
# outer road of Falmouth at 53040 with the wind foul to go in, lets go at 53669 in
# eighteen fathoms and a half and is in port from the road at 53700 (docs/dev/TuningNotes.md,
# package 58b). The old figures beside each.
# package 88 (items 1 and 2 with the lead's ruling of 2026-10-30; the switches
# `captains.ABACK_RECOVER`, `navigation.WEAR_ROOM`, `captains.DANGER_AHEAD` and
# `captains.ENGAGING_CHASE_STALE` all off give every old figure below again): taken aback at
# 368 (04:06), she lay with a knot or two of sternway for fifty-four minutes until she turned
# to evade at 3660; the captain's recovery boxes her off at 840 and she makes four knots by
# 04:16, so the French brig meets her at 14580 (08:03), not 05:01; her haul-off now keeps the
# sea (it steered the reciprocal across the land about Coverack and grounded her under item 1
# alone), and the brig, engaging her two to four miles astern and never in gunshot, gives the
# stale chase up after three hours (34200); she never fires. The recovery and the longer
# evasion cost her the port: at the twentieth hour she is on passage eleven miles from
# Falmouth by account, where before she anchored in the outer road at 51849 and was in port
# at 51900 (docs/dev/TuningNotes.md, package 88). The old figures beside each.
# Package 133 (a difference declared to the lead and accepted, 2026-12-04; the privateer's
# rules untouched): the schooner's plain sail is made head sails first where she must pay off
# (carried fault 29), she stands on from another place, and the brig-sloop closes inside her
# engaging mile, which starts her chase afresh. The schooner evades from 14640 (14580) until
# 57840 (34200), hauling off 72 times (33), never fired into, never taken, never aground;
# the trunk's nine tacks beating back are not reached in the twenty hours, and at the end
# she is beating for Falmouth, 49 miles from the town by the straight line and 48 from the
# outer road (the trunk's on passage, eleven miles off by her account).
# With that one mend taken out her day is the trunk's.
TRIAL_TRADE_STRANGER_STATES = [
    (300, "on passage"),
    (14640, "evading"),  # 14580 before package 133 (3660 before package 88)
    (57840, "on passage"),  # 34200 before 133 (18300 before 88; 17880 at 58b; 8100 at 45c)
    (60240, "beating"),  # 59940 before T-w3; 36720 before 133 (19020 before 88; 20400 at 58b)
    # package 90, T-w3 (the owner's ruling): the brig-sloop, giving up her chase at 52440 and
    # running with her sails' wind on her larboard quarter, is worn for her course WSW where she
    # was given to the helm braced for the old tack; the schooner, hauling off from her on
    # another course, wears to heave to for her cast at 57841: beating 300 s later (31680 at 57)
    # before 133: on passage again at 66000; before 88: on passage 37380, beating 45600, at
    # anchor 51240 and in port 51900 (53040 at anchor and 53700 in port at 58b; 57360 at 57)
]
# package 58b ([57324] at 57, [56498] at 43b, [55413] at 43)
TRIAL_TRADE_STRANGER_ANCHORED_TICKS: list[int] = []  # 88 ([51849] at 70; [53669] at 58b)
# package 71: the French brig's cruiser doctrine makes the private signal to the schooner
# (one line, her lookout's), and the brig's chase goes about for a chase on the other side
# of the wind's eye (`navigation.CHASE_TACKS_FOR_HER`, three lines fewer); every state and
# the anchor at 51849 as at 70, proved by bisection (the switches off give 1248 and
# 0a480f7a4b7f321a again)
# package 73: the butcher's bill said once after the brig's fire ("nobody hurt"), and the
# brig-sloop's captain serving out the small arms on entering the action, so that her fire on
# the schooner falls differently (the same lines, other texts); docs/dev/TuningNotes.md, 73
# package 127: 23 turn-waits (1594 before), the states unmoved
# package 133: 1336 lines for 1617 (the longer evasion: no beat back, no tack; as above)
# package 90, T-w3: 1347 lines for 1336, the brig-sloop's wear at 52440 (as above)
# package 136, pass 2 (item 3): 1354 for 1347, seven lines more and none other moved: the
# lookout's of the brig-sloop chasing her, "The brig right astern bears down on us." (14640,
# 21600, 34500), "The brig-sloop of war right astern bears down on us." (19680, 29400) and "...
# runs out her guns." (18963), and the officer's report of one to the captain below (29460)
# package 135, step 3 (44d95e36, its colours by the hour; re-pinned in its second hash, the lead's
# nudge 239): 1348, the colours hauled down at sunset (57820), the sun's own lines; every other
# line the same (1347 before)
# package 135, step 3, merged with package 136 (the trunk at 21cb4e84), sailed again on the merged
# tree: 1355 (step 3's 1348, the trunk's 1354): the trunk's day line for line with step 3's colours
# line added (down 57820), and step 3's with package 136's its seven lines of the lookout and the
# report; every other line, tick and figure the same.
# package 90's X-9 (b93e4b04), on package 90's ships and package 135's step 9 joined: 1356, with one
# line in, at 725, "Two minutes going astern and she has not paid off: 'box her off' fills her.",
# said of the schooner; every other line the same
TRIAL_TRADE_STRANGER_LINES = 1356  # 1347 at 90; 1336 at 133; 1617 at 88 (1247 at 73; 1407 at 58b)
# decision 45, the pilot's news: 0efa38e1d5d2f172 before; package 37p (a04a80a960eabc53 before)
# package 43b on the merged tree with 44: every tick and line as on 43b's branch, a line's
# words 44's (acd7581476d8ee74 on 43b's branch)
# the lead at the merge of 58a and 58b (2026-10-23): 58a's figure was "9eb41044fc6e9907"
# package 56, the glass: 7b8012b076ebea42 (e73870448a788eac at 57)
# the merged tree of 58a and 58b (2026-10-23): 58b alone gave 5bbca78fdc6b5093; the digest reads
# severity, and 58a's recurring lines are routine in this passage too
# package 84, step 6 (the one clock): the butcher's bill at 20220, ten minutes after the brig's
# last shot by the game's tick; at 17520 before, the shot's tick written by the brig's World's
# clock, counted from her promotion and behind the game's (TuningNotes, step 6)
TRIAL_TRADE_STRANGER_DIGEST = (
    # package 76 (item 8): the French brig-sloop's pendant said where her colours are made out
    # ("...; she wears a pendant at the main: a man-of-war", two lines' words at 14580 and
    # 18540); the words off (`flags.FLAGS_SPOKEN = False`) give 5e7bdba2a4f4770b again, the
    # states, the anchored ticks and the 1,594 lines unmoved (TuningNotes, package 76, item 8)
    # package 75, SW-4: the brig-sloop made out as "ten ports a side" (RMG ZAZ4491) where she was
    # "sixteen", the word served from brig.yaml's own descriptions; the one word put back gives
    # the old digest again, the states, the anchored ticks and the lines unmoved (the lead, on
    # the build machine, 2026-11-07)
    # 75's words, passed by the lead by its lines (aa04702e062bc64b before); package 76, item 8
    # (5e7bdba2a4f4770b at 75 SW-4; bf059c3211b7cc9c at 88;
    # package 127, words alone, the states unmoved: was 323b8966ceab6857
    # package 133: was 7aafdf0eda574cd7; another day from the first hour, the states and the
    # lines as above
    # package 136, pass 2: was b671f1c835ad9076; the seven lines of the lookout and the report
    # above, every other line, tick and figure the same (TuningNotes, Package 136, pass 2)
    # package 147, step 2b-ii (the Mewstone at its own rock, 650 m south of its old point): one
    # line, "The Mewstone bearing N by E, distant four leagues." at 46080 for "bearing N" at
    # 47400; every other line, her states and her end the same to the bit: was 0b1dc5860e8812ab
    # 02313d83240a11d5 at 84 step 6; 11b8a45bdc8c935a at 73)
    # package 90, A2 (the words of a rig with no yards, at their cause): the schooner, whose
    # yards are head yards alone, mans her head braces to heave to and fill away (11094, 12493,
    # 34488, 35890, 66601 and 67820: "Hands to the after braces; heave to." and "Fill away; man
    # the after braces." before) and is not told to brace in after yards she has not as she wears
    # (34201: "... Up helm; brace in the after yards." before); seven lines' words, the 1,594
    # lines, every tick and every kind and the states the same (48c8948f87088a76 before;
    # TuningNotes, "Package 90, A2")
    # package 90, T-w3: the brig-sloop worn for her course at 52440, as above; the mean wind's
    # answer at that tick alone gives b7f431f01cc7c4dc, the states and the 1,336 lines again
    # (TuningNotes, "Package 90, the merchant's trial and T-w3")
    # package 135, step 3 (44d95e36, its colours by the hour; re-pinned in its second hash, the
    # lead's nudge 239): the colours hauled down at sunset (57820); every other line the same: was
    # b671f1c835ad9076
    # package 135, step 3, merged with package 136 (the trunk at 21cb4e84), sailed again on the
    # merged tree: b19cdf22cb1015db, the same day (step 3's 41d9f99dada4391e, the trunk's
    # 0b1dc5860e8812ab).
    # package 135, step 9, with package 147's step 2b-ii taken in (10058c32), sailed on the joined
    # tree: the chart's day line for line, the colours added; 19b89421b9738236 on the chart's step,
    # b19cdf22cb1015db on step 9
    # package 90's X-9 (b93e4b04), on package 90's ships and package 135's step 9 joined, sailed on
    # Linux on the joined tree: one line in, at 725, "Two minutes going astern and she has not paid
    # off: 'box her off' fills her.", said of the schooner, whose captain boxes her off two minutes
    # after; every other line the same, and without X-9 the joined tree gives b271c7aa447c96a4
    # carried fault 356 (package 135): the schooner's lookout on her main crosstrees, 19.7 m up for
    # 29.0: the height written beside each sighting, and no line, moment or word besides: was
    # 71086bd222bea759
    # carried fault 598: the pilot's orders in the beating book's list, two lines' words at 60240;
    # the other 1,354 lines and her end the same to the bit: was ffa9bd03f95016fa
    "7b056f3af679c7df"
)


@pytest.fixture(scope="module")
def trade_stranger():
    return trial("trial-trade-stranger")


# Carried fault 89 as it was (package 128, step 3): on Windows the schooner was fired on at
# 25,621 s, her captain's hauling-off mark a tenth of a minute of latitude from the
# reference's at 20,640 s. With the tide's amplitude made by `math.hypot` (carried fault
# 74's patch) she is not: the step's probe sailed this day on Windows with that arithmetic,
# and her states, their seconds and her 1,347 lines are Linux's, no gun fired. So the trial
# stands unmarked on every system, its digest the reference system's alone.
def test_the_merchant_hauls_off_from_a_privateer_and_waits_in_the_road_for_a_wind(trade_stranger):
    """A British schooner bound for Falmouth (the merchant's doctrine by her wardroom
    file's binding, a master commanding, whatever the muster says), a French brig-sloop
    within two miles (and a captain of her own since package 43, who chased for three hours
    and gave it up; since package 133 for twelve, below): evading, hauling off every ten
    minutes until she is lost to sight,
    then on passage again; the pilot taken off Falmouth; and in pilot water a course the
    wind will not allow is not beaten (the first trial beat her onto the Black Rock): she
    comes to an anchor in the outer road and is in port from it at the end. Since package 88
    she is recovered from lying aback at the start, meets the brig three hours later, and at
    the twentieth hour is on passage for Falmouth, eleven miles off, never aground and never
    taken (the port's hour what the recovery and the longer evasion cost her; the lead's
    ruling of 2026-10-30). Since package 133 the brig-sloop holds her chase twelve hours (the
    schooner standing on from another place, the chase started afresh inside her engaging
    mile), and at the twentieth hour the schooner is beating for Falmouth, forty-nine miles
    from the town, never fired into, never aground and never taken (the lead's ruling of
    2026-12-04)."""
    w = trade_stranger
    cap = w.captain
    assert cap.role == "merchant"
    assert states(w) == TRIAL_TRADE_STRANGER_STATES
    hauled = [e for e in w.log if "hauling off" in e.text and e.kind == "order.accepted"]
    assert len(hauled) >= 6
    anchored = [e.tick for e in w.log if e.kind == "ship.anchored"]
    assert anchored == TRIAL_TRADE_STRANGER_ANCHORED_TICKS
    waits = [e for e in w.log if "the wind does not serve to enter Falmouth" in e.text]
    # package 45: in port from the road, no wait to go in (2 before); package 58b: she comes
    # to the outer road beating with the wind foul to go in and anchors there for it (the
    # tide's words at 57000 before), in port from the road as at 45; package 70: fired into
    # and run clear, she comes to the road an hour earlier, the wind foul to go in, and waits
    # for it as at 58b; package 88: not at the road within the twenty hours (one wait before)
    assert len(waits) == 0
    # package 70: the brig's fire; package 88: met later and never in gunshot, she gives the
    # stale chase up unfired (fired into at 17362 before)
    assert not [e for e in w.log if e.kind == "action.fired_at"]
    assert not getattr(w.ship, "struck", False)
    # in port before package 88 (at anchor before package 45); on passage for Falmouth at
    # package 88; beating for it since package 133, her evasion ended at 57840 (as above)
    assert cap.state == "beating" and cap.intent is not None
    assert len(w.log) == TRIAL_TRADE_STRANGER_LINES
    assert digest_as_pinned(
        w.log.digest()[:16], TRIAL_TRADE_STRANGER_DIGEST
    )  # the reference system's
    assert not [e for e in w.log if e.kind == "ship.aground"]  # package 43b: no xfail


# package 37p: at anchor at 17280 (17220), the bower let go at 17688 (17669)
# package 45 (item 3): at anchor in the outer road, within Falmouth's reach, she is in port
# package 58b (items 1 and 2, by bisection: both turned off give every old figure, either
# alone does not): running for shelter in the fog she is brought to for a cast of the
# deep-sea lead inside the hundred-fathom line at 3900 and filled away at 4800, her leg laid
# again for the stream, and comes to the outer road earlier, at anchor at 12540 and the
# bower let go at 12850 in thirteen fathoms, in port at 12900 (docs/dev/TuningNotes.md,
# package 58b). The old figures beside each.
TRIAL_TRADE_THICK_STATES = [
    (300, "on passage"),
    (300, "running for shelter"),
    # 12540 before carried fault 569, 12000 before 602 and 614; 14400 at 45 (17280 at 37p)
    (13320, "at anchor"),
    # 12900 before carried fault 569, 12360 before 602 and 614; 14820 at 45
    (13680, "in port"),
]
# carried faults 602 and 614: 13651; 569: 12310; 12850 from package 58b (14775 at 45, 17688 at 37p)
TRIAL_TRADE_THICK_ANCHORED_TICK = 13651
# package 127: 2 turn-waits, 1 fill-away (426 before), the states unmoved
# package 136, pass 2 (item 3): 431 for 429, the lookout's two lines of the pilot's cutter, "The
# Falmouth pilot's cutter right ahead bears down on us." (11100) and "... right astern stands
# towards us." (12000), and none other moved
# package 135, step 3 (44d95e36, its colours by the hour; re-pinned in its second hash, the lead's
# nudge 239): 430, the colours hauled down at sunset (50976), the sun's own lines; every other line
# the same (429 before)
# package 135, step 3, merged with package 136 (the trunk at 21cb4e84), sailed again on the merged
# tree: 432 (step 3's 430, the trunk's 431): the trunk's day line for line with step 3's colours
# line added (down 50976), and step 3's with package 136's its two lookout lines; every other line,
# tick and figure the same.
# package 128, step 3 (the tide's amplitude by `math.hypot`, carried fault 74's patch; the
# one pinned day of the whole suite it moves on the reference system): 427 lines for 429,
# the states and the anchored tick unmoved. Two changes of her motion at anchor in the
# road are not said (motion.change 10 for 12: "Pitching into it." at 25,200 s and
# "Rolling." at 25,620 s), the tide's height there differing in its last place. The lines
# kept do not all stand where they stood. As two of the step's readers measured line by
# line, the second on the tree before package 136 and the fifth on the tree with it (the
# trunk's log beside the merged one): sixteen lines from 5,585 to 5,746 s fall one or two
# seconds sooner, and the helm's "steady" among them now stands before the leeway's line
# at 5,584 where it stood after it; a leeway at 5,464 reads 4 degrees for 5; a yard reads
# 36 degrees from square for 35; the sounding at 12,170 reads "And a quarter sixteen ...
# fourteen fathoms and a half" on the chart for "And a half sixteen ... fifteen fathoms";
# and three changes of motion move (21,240 to 21,300, 66,600 to 66,420, 68,160 to 68,100).
# The same 427 on Windows with the patch.
# The two together (measured at the merge of the trunk at 74cea572, the day sailed with both
# in): 429 lines. Package 136 alone made it 431 for 429 (the lookout's two lines), the tide's
# patch alone 427 for 429 (the two changes of motion not said); with both, the 427 of the
# patch and the lookout's two lines at 11,100 and 12,000 s, line for line and nothing else
# (the logs of the three trees compared). The states and the anchored tick unmoved by
# either. That it is 429 again is chance: these are not the 429 lines of package 58b.
# package 135, step 3, merged with the trunk at 2dcb5725 (package 128's tide patch in it), sailed
# again on the merged tree: 430, the trunk's 429 with step 3's colours line added (down 50976),
# and step 3's 432 with the tide patch's moves; every other line, tick and figure the same.
# carried fault 569 (an order that is the same on the new leg keeps its glass): 469 for 430.
# "Every ten minutes, heave the lead" keeps its ten minutes over the mark passed at 1,380 s, so a
# cast of the hand lead falls in the very second, 3,900, that he brings her to for the deep-sea
# lead; he takes the one for the other and fills away at once, without the 46 fathoms, and is at
# the road nine minutes sooner, nearer in: let go in nine and a half fathoms for thirteen. No
# ground touched on either (docs/dev/TuningNotes.md, carried fault 569)
# carried faults 602 and 614: 522 for 469. He waits for the deep-sea cast again, as before 569, has
# forty-five fathoms, and shapes for the outer road at 7260, the second he did before 569. From
# there her sheets are tended every glass. The course cannot be laid, she is kept full and by,
# and lies up a point and more nearer the wind than she did with her sheets untended; so she
# fetches in a mile and a half farther west, by an account that stands two miles east of her as it
# did then. The pilot puts it right (11400), she bears up for the road from off Nare Point and lets
# go in eleven and a half fathoms. Never aback, and no ground touched
TRIAL_TRADE_THICK_LINES = 522
# decision 45, the pilot's news: 50901cf162ea95aa before; package 37p (10fee882c789666e before)
# package 45c: every tick and the lines as they were; a line's words moved (the pilot's
# conn and the weather's sky, both this package's)
# package 56, the glass: ce964d9f346034de (7915dc59337bd31d at 44); package 68 (item 1,
# riding): every tick and line the same, the account run while she came to her anchor at
# 14775 and was not yet brought up: the noon's longitude by account in its data moves in
# the fifth decimal (-5.03015 to -5.03016); the old rule restored gives the old digest
# package 68, riding: 3c2b220e06496db5 (ce964d9f346034de)
# 75's words, passed by the lead by its lines (cfa538b19cb0d2fe before); package 58b
# (3c2b220e06496db5 at 68)
# package 90, A2 (the words of a rig with no yards, at their cause, its wider reach): the
# schooner, whose yards are head yards alone, mans her head braces to heave to and fill away
# (3901 and 5323: "Hands to the after braces; heave to." and "Fill away; man the after braces."
# before); two lines' words, the 426 lines, every tick and every kind and the states the same
# (506bf46eaa6d66fe before; TuningNotes, "Package 90, A2")
TRIAL_TRADE_THICK_DIGEST = (
    # package 127, words alone, the states unmoved: was f2f52d500f050950
    # package 133, one line's words (carried fault 27c: a trim whose braces only wait says so):
    # at 451, "Two yards to be braced to the wind, ...; the braces wait for hands: the watch is
    # setting the fore topsail, the fore topgallant and the fore staysail; ..." for "Braced two
    # yards to the wind, ...". The 429 lines, every tick and kind, the states and the anchored
    # tick the same; was 87ddf99e007efcde
    # package 136, pass 2: was 254ad5d9aa78d1ce; the lookout's two lines above, every other line,
    # tick and figure the same (TuningNotes, Package 136, pass 2)
    # package 135, step 3 (44d95e36, its colours by the hour; re-pinned in its second hash, the
    # lead's nudge 239): the colours hauled down at sunset (50976); every other line the same: was
    # 254ad5d9aa78d1ce
    # package 135, step 3, merged with package 136 (the trunk at 21cb4e84), sailed again on the
    # merged tree: 5352bffc8784e977, the same day (step 3's 230c27ef633c1df3, the trunk's
    # 2a7827a0c5c7f9f1).
    # package 128, step 3, with it (the trunk at 74cea572 merged): the tide's patch alone gave
    # 4e1d7d2275373371 (427 lines) and package 136 alone 2a7827a0c5c7f9f1 (431 lines); the day
    # with both in, the 429 lines above
    # package 90, no driver named where she has none (the lead's nudge 259, item (f)), words
    # alone: the veer at 12918 is "Veered to sixty-five fathoms.", without "; brail up the
    # spanker.", the schooner having none; the 431 lines, every tick and kind the same: was
    # 2a7827a0c5c7f9f1 on the trunk `465cf6da`
    # the two together (package 90's words with the trunk at 42815c28, package 128's tide in):
    # the same veer at 12918 without the brail, the 429 lines, every tick and kind the same: was
    # ef35633f381e890a on the trunk `42815c28`, 44af0558b35bb389 on the words hash before it
    # package 135, step 3, merged with the trunk at 2dcb5725 (package 128's tide patch in it),
    # sailed again on the merged tree: 874691eb314a7cdd, the same day (step 3's 5352bffc8784e977,
    # the trunk's ef35633f381e890a).
    # package 90's ships and package 135's step 9 joined for the gate of milestone 8a, sailed on the
    # joined tree: step 9's day with the veer at 12918 in the ships' words; every other line and
    # figure the same. a3e04f3c6228d31d on the ships' side, 874691eb314a7cdd on step 9
    # carried fault 356 (package 135): the schooner's lookout on her main crosstrees, 19.7 m up for
    # 29.0: the height written beside each sighting, and no line, moment or word besides: was
    # 4603ff694a4b1e21
    # carried fault 569, the day as its lines say above: was 721994a9550babff
    # carried faults 602 and 614, the same: was 7211ba164fad0f37
    "3a760640b0c3a71e"
)


@pytest.fixture(scope="module")
def trade_thick():
    return trial("trial-trade-thick")


def test_in_thick_weather_near_the_land_the_merchant_runs_for_the_road_and_waits(trade_thick):
    """Fog with the Lizard two leagues off by account (the land judged by the account on
    the chart in his hands, since the lookout sees none): running for shelter at his first
    judgement, the pilot taken, the anchor let go in the outer road, and there she stays
    while it is thick (the at-anchor book goes in only when the visibility is better than
    a mile; the first trial took her in through the fog and onto the Black Rock)."""
    w = trade_thick
    assert w.captain.role == "merchant"
    assert states(w) == TRIAL_TRADE_THICK_STATES
    assert [e.tick for e in w.log if e.kind == "ship.anchored"] == [TRIAL_TRADE_THICK_ANCHORED_TICK]
    assert not [e for e in w.log if e.kind == "ship.aground"]
    assert w.captain.state == "in port"  # package 45: the outer road is within Falmouth's reach
    assert len(w.log) == TRIAL_TRADE_THICK_LINES
    assert digest_as_pinned(w.log.digest()[:16], TRIAL_TRADE_THICK_DIGEST)  # the reference system's


# -- the player's hand (decision 41) ------------------------------------------------------


def intent_world(ticks: int = 21600) -> World:
    """The intent scenario with the schooner at sea: the tin bought, the Falmouth pilot
    taken out and put off (she heaves to for his boat at 10:21), the first leg shaped."""
    sf = load_scenario("data/scenarios/merchant-intent.yaml")
    world = make_scenario_world(sf)
    begin(world, sf)
    world.run(ticks)
    return world


def test_an_order_at_the_prompt_makes_the_captain_stand_aside_and_carry_on_gives_her_back():
    """On an intent scenario the player at the prompt is the captain: his first order of
    the ship's strikes the rules-based captain's book and he stands aside, said once; a
    reading or a station's sentence is not a hand; `captain: carry on` gives her back, his
    plan worked afresh; the scenario's opening orders before his first judgement are not
    a hand either (the intent scenario's digest stands)."""
    w = intent_world()
    cap = w.captain
    assert cap.commands and cap.state == "on passage"
    w.submit("the reckoning")
    assert cap.commands and not cap.aside
    e = w.submit("steer S")
    assert e.kind != "order.rejected"
    assert cap.aside and not cap.commands and cap.state is None
    aside = [x for x in w.log if x.kind == "captain.aside"]
    assert len(aside) == 1 and "stands aside at your order" in aside[0].text
    assert "'on passage' struck" in aside[0].text
    assert w.standing.books_loaded() == []
    w.run(1800)
    assert cap.aside and cap.state is None  # no judgement while he stands aside
    assert "standing aside" in w.readings["captain"]["words"]
    w.submit("steer SW")
    assert len([x for x in w.log if x.kind == "captain.aside"]) == 1  # said once
    from freesail.world.orders import apply, parse

    words, _ = apply(w, parse("captain: carry on"))
    assert "carries on" in words
    assert not cap.aside and cap.commands
    w.run(120)
    assert cap.state is not None
    # carry on when he is not aside, or with no intent, is refused in words
    with pytest.raises(Exception, match="not standing aside"):
        apply(w, parse("captain: carry on"))


def test_a_word_said_at_the_prompt_is_the_players_own_and_no_hand_on_the_ship(monkeypatch):
    """A word said is a person's own and no order of the ship's, as a free line is (the
    lead's word of 2026-11-10): on his own ship the player's `say` and `tell` leave her
    rules-based captain commanding (measured: they are `agent.spoke` and `agent.told`
    there, never a hand), and so does a word recorded as `person.spoke` by whatever road
    gives one (a captive's and a visitor's are; the rule is stated for the kind); an order
    of the ship's after them is the hand it always was."""
    w = intent_world()
    cap = w.captain
    assert cap.commands and cap.state == "on passage"
    for line in ("say good morning to you all", "tell the master: mind the tide"):
        e = w.submit(line)
        assert e.kind in ("agent.spoke", "agent.told"), (line, e.kind, e.text)
        assert cap.commands and not cap.aside, line
    real = w.ship.handle_order
    monkeypatch.setattr(
        w.ship,
        "handle_order",
        lambda text: ("person.spoke", f"The captain, on the quarterdeck: {text}", {}),
    )
    e = w.submit("good morning to you, Mr Ward")
    assert e.kind == "person.spoke"
    assert cap.commands and not cap.aside
    monkeypatch.setattr(w.ship, "handle_order", real)
    assert not [x for x in w.log if x.kind == "captain.aside"]
    e = w.submit("steer S")
    assert e.kind != "order.rejected" and cap.aside and not cap.commands


def test_the_players_hand_replays_with_him_aside():
    from freesail.api.session import ship_factory
    from freesail.core import replay as replay_mod

    w = intent_world()
    w.submit("steer S")
    w.run(600)
    copy = replay_mod.replay(w.save(), ship_factory)
    assert copy.captain.aside and copy.log.digest() == w.log.digest()
