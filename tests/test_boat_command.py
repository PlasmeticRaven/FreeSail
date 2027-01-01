"""Who commands a ship's boat, and the word that brings a station home (carried fault 167; the
first hash of package 151; the standard's fourth point: "it can always be taken again and always
has a word that brings it home").

The owner, 26 December 2026: "it did surprise me to see that even a captain doesn't have authority
in their own boat." A held station that went down into its own ship's boat was given a visitor's
voice in her: every order of her oars, her lug and her helm was refused ("may not ... without the
captain", "level 1 is beyond the station"), it was told it was "aboard the the Nancy's jolly boat
as a visitor, on the quarterdeck ... the deck the captain's", and `come aboard` answered "She
carries no boat: the ship's file lists none". The design had said who commands her from the start
(`docs/design/Design-BoatAndPersonAboard.md`, section 2: "in his own ship's boat he is her
commander: the senior officer in a boat has her").

The scenes: the frigate hove to off the Lizard and the merchant brig Nancy two cables from her
(the scene of `tests/test_hails.py`), every station the scripted fake's, every move made by an
order as a model or a player would give it. What came of each is read from the door's answer, the
turns the fake was sent, the logs and the world's own state, never from the function that chose it.
"""

from __future__ import annotations

import json

import pytest

from freesail.agents import Fake, Harness, Reply, SamplingPolicy, call, reply
from freesail.agents.agent import captain, officer
from freesail.api.session import ship_factory
from freesail.core import acts, replay
from freesail.physics.oars import oars_of
from freesail.world import boats as B
from tests import test_hails as H
from tests.test_crews import hove_to_world

REFUSED = ("may not", "not carried out", "beyond the station", "as a visitor")


@pytest.fixture(scope="module")
def ships(tmp_path_factory):
    at = tmp_path_factory.mktemp("boat-command")
    return {"crewed": H._within_hail(H.CREWED, at / "crewed.ckpt")}


EVERY = 10  # the fakes are sampled by the glass every ten seconds, in lockstep, and by nothing
# from outside the game: a word put by the test's hand is in no save, and no replay would wake them


class Bid:
    """A station of the scripted fake's that gives the orders it is bid, one at each sample, and
    otherwise only looks: `order(words)` gives one and returns the door's answer to it."""

    def __init__(self, w, hull, station, policy=None):
        self.w, self.bid = w, []

        def act(_last, _turns):
            if self.leaves:
                self.leaves = False
                return reply("", call("stand_down", note="I leave the station."))
            if self.bid:
                return reply("", call("submit_order", text=self.bid.pop(0)))
            return Reply()

        self.leaves, self.act = False, act

        policy = policy or SamplingPolicy.in_lockstep(EVERY, "notable", "urgent")
        self.h = Harness(
            hull, station(policy, world=hull), Fake([act], loop=True), save=lambda _w, _why: None
        )
        self.h.model_name, self.h.door = "the fake", "runner"
        self.h.start()

    def order(self, words: str, run: int = 0) -> str:
        n = len(self.h.turns)
        self.bid.append(words)
        for _ in range(4 * EVERY):
            self.w.run(1)
            for t in self.h.turns[n:]:
                results = t.content.get("tool_results", ()) if isinstance(t.content, dict) else ()
                for ran in results:
                    if ran["name"] == "submit_order" and ran["args"]["text"] == words:
                        self.w.run(run)
                        return str(ran["result"])
        raise AssertionError(f"{words!r} was not given: {[t.role for t in self.h.turns[n:]]}")

    def told(self) -> str:
        """The station's own line in the last sample it was sent ('You: ...')."""
        self.w.run(EVERY + 1)
        return str(H.data_turns(self.h)[-1]["you"])

    def everything_told(self) -> str:
        return json.dumps([t.content for t in self.h.turns], default=str)


def nancy(w):
    return H.K.station_world(w, "Nancy")[1]


def boat_of(w, v):
    return B.manned_hull(w, v.crew)


def until(w, there, what: str = "") -> None:
    for _ in range(240):
        if there():
            return
        w.run(5)
    raise AssertionError(what or "it never came")


# -- truth 7-1133: a held station in its own ship's boat commands her ---------------------------


@pytest.mark.parametrize("station", [captain, officer], ids=["captain", "officer"])
def test_truth_7_1133_a_held_station_in_its_own_ships_boat_commands_her(ships, station):
    """A captain's station and an officer's, each a model's: gone down into the Nancy's jolly boat
    by its own `go to the boat`, every order of the boat's is carried out at its word (the oars,
    the mast, the helm, the hail), read from the boat's own oars and helm; `BoatState.commander` is
    written; and what it is told says where it is and that she is its own."""
    w, v = H.scene(ships)
    s = Bid(w, nancy(w), station)
    man = s.h.world.stations.holder(s.h.station.name)
    went = s.order("go to the boat")
    assert "went down into the Nancy's jolly boat" in went
    assert "She is yours to command" in went and "'come aboard' takes you back to the Nancy" in went
    boat = boat_of(w, v)
    assert boat is not None and man.hull == boat.id and s.h.world is boat
    assert v.crew.dealings.boat.commander == man.name
    oars = oars_of(boat.ship)
    assert not oars.out
    for words in ("out oars", "give way", "easy all", "lie on your oars", "step the mast"):
        answer = s.order(words)
        assert not any(r in answer for r in REFUSED), (words, answer)
    assert oars.out and oars.stroke == 0.0, "the oars are out and the men lying on them"
    answer = s.order("give way")
    assert "Give way together" in answer and oars.stroke == 1.0
    answer = s.order("steer north")
    assert not any(r in answer for r in REFUSED), answer
    assert [e for e in boat.log if e.kind == "helm.order"][-1].text.startswith(
        "Helm ordered: steer N"
    )
    answer = s.order("hail the frigate: good day")
    assert "Hailed" in answer
    told = s.told()
    assert (
        f"{man.name}," in told
        and "of the Nancy, in the Nancy's jolly boat, in command of her" in told
    )
    assert "in the stern sheets" in told and "the boat yours" in told
    assert "quarterdeck" not in told and "the deck" not in told
    everything = s.everything_told()
    assert "the the" not in everything.lower(), "the boat's article doubled"
    assert "as a visitor" not in everything
    assert "the the" not in "".join(e.text for e in list(boat.log) + list(v.crew.log)).lower()


# -- truth 7-1134: one word brings a station home -----------------------------------------------


@pytest.mark.parametrize("station", [captain, officer], ids=["captain", "officer"])
def test_truth_7_1134_come_aboard_brings_a_station_home_from_its_own_ships_boat(ships, station):
    """`come aboard` in his own ship's boat: she pulls for her ship, and alongside he is aboard her
    again at his own station, whose orders are carried out. It answered "She carries no boat: the
    ship's file lists none". And there is nowhere to go in a boat: `go below` is refused in words
    that name the word home."""
    w, v = H.scene(ships)
    s = Bid(w, nancy(w), station)
    own = s.h.station.name
    man = s.h.world.stations.holder(own)
    s.order("go to the boat")
    boat = boat_of(w, v)
    s.order("out oars")
    s.order("give way")
    w.run(120)  # she pulls away from her ship
    refused = s.order("go below")
    assert "there is nowhere in her to go" in refused and "'come aboard' takes you back" in refused
    assert man.hull == boat.id and not [e for e in boat.log if e.kind == "captain.below"]
    answer = s.order("come aboard")
    assert "for the Nancy" in answer and "She carries no boat" not in answer, answer
    until(w, lambda: man.hull == v.id, "he never came home")
    assert not s.h.visiting and s.h.station.name == own and s.h.world is v.crew
    assert v.crew.agents[own] is s.h and boat_of(w, v) is None
    assert v.crew.dealings.boat.commander == "" and not v.crew.dealings.boat.away
    here = s.order("where am i")
    assert "aboard the Nancy" in here
    if station is captain:
        answer = s.order("fill away")  # an order of his own deck, his again
        assert not any(r in answer for r in REFUSED), answer


# -- truth 7-1135: the senior has her, and whoever is carried is told whose she is ---------------


def _two_in_her(w, first, second):
    hull = nancy(w)
    a, b = Bid(w, hull, first), Bid(w, hull, second)
    a.order("go to the boat")
    b.order("go to the boat")
    return a, b


def test_truth_7_1135_the_senior_of_two_held_stations_in_her_has_her(ships):
    """The Nancy's officer of the watch goes down into her jolly boat and has her; her captain
    follows him, and has her from then: the boat's log says so, the officer is told whose she is,
    and his orders of the boat are refused in words where the captain's are carried out. The
    captain gone aboard the frigate out of the boat, she is the officer's again."""
    w, v = H.scene(ships)
    hull = nancy(w)
    off = Bid(w, hull, officer)
    cap = Bid(w, hull, captain)
    junior = hull.stations.holder("officer of the watch")
    senior = hull.people.captain
    assert junior is not None and junior is not senior
    off.order("go to the boat")
    state = v.crew.dealings.boat
    boat = boat_of(w, v)
    assert state.commander == junior.name
    assert "The oars in" in cap.order("go to the boat")
    assert state.commander == senior.name
    said = [e.text for e in boat.log if e.kind == "boat.commanded"]
    assert (
        said[-2:]
        == [
            f"{senior.name} has her: {junior.name} commands her no longer.",
            f"{senior.name} is in her; {senior.name} has her.",
        ]
        or f"{senior.name} has her: {junior.name} commands her no longer." in said
    ), said
    refused = off.order("out oars")
    assert "may not out oars" in refused, refused
    assert not oars_of(boat.ship).out
    assert f"in the Nancy's jolly boat, which {senior.name} commands" in off.told()
    assert f"the boat {senior.name}'s" in off.told()
    home = off.order("come aboard")
    assert f"She is {senior.name}'s to command" in home and junior.hull == boat.id, home
    answer = cap.order("out oars")
    assert "Out oars" in answer and oars_of(boat.ship).out
    assert "in command of her" in cap.told() and "the boat yours" in cap.told()
    # the captain goes aboard the frigate, and the boat is the officer's
    cap.order("come alongside the frigate")
    until(w, lambda: senior.hull == w.players.id, "he never boarded the frigate")
    if junior.hull == boat.id:  # whoever is in her but her crew goes aboard with him
        assert state.commander == junior.name
        assert "in command of her" in off.told()


def test_truth_7_1135_the_captains_station_let_go_in_her_the_mate_has_her_and_comes_home(ships):
    """The ships session's must on d0947089. The Nancy's captain and her mate, both models, are in
    her jolly boat and the captain has her; the captain's model stands down by its own word. Who
    has her was settled only when somebody moved, so the mate was still told "which Mr Bradley
    commands", was refused her oars, and was told to ask a man nobody held to put him aboard. Now
    the mate is told that she is his, pulls her, and comes home by `come aboard`."""
    w, v = H.scene(ships)
    cap, off = _two_in_her(w, captain, officer)
    hull = v.crew
    senior = hull.people.captain
    boat = boat_of(w, v)
    junior = next(p for p in w.registry.aboard(boat.id) if p is not senior and p.home == hull.id)
    assert hull.dealings.boat.commander == senior.name
    cap.leaves = True
    until(w, lambda: cap.h.agent.released, "the captain's station was not let go")
    assert senior.hull == boat.id, "he is in her still"
    assert hull.dealings.boat.commander == junior.name
    assert f"{junior.name} has her: {senior.name} commands her no longer." in [
        e.text for e in boat.log if e.kind == "boat.commanded"
    ]
    told = off.told()
    assert "in the Nancy's jolly boat, in command of her" in told and "the boat yours" in told
    assert senior.name not in told
    assert "Out oars" in off.order("out oars") and oars_of(boat.ship).out
    assert "Give way together" in off.order("give way")
    w.run(60)
    answer = off.order("come aboard")
    assert "Nancy" in answer and "may not" not in answer and "to command" not in answer, answer
    until(w, lambda: junior.hull == hull.id, "the mate never came home")
    assert senior.hull == hull.id, "and her captain with him, whom nobody holds"
    assert not off.h.visiting and off.h.station.name == "officer of the watch"


def test_truth_7_1135_the_captains_station_taken_again_in_her_has_her_back(ships):
    """...and the captain's station, let go in the boat and taken again there as the desk takes a
    station (`Harness.reseat`, a door's act and no order), has her back: the mate is carried
    again, told whose she is, and refused her oars."""
    w, v = H.scene(ships)
    cap, off = _two_in_her(w, captain, officer)
    hull = v.crew
    senior = hull.people.captain
    boat = boat_of(w, v)
    junior = next(p for p in w.registry.aboard(boat.id) if p is not senior and p.home == hull.id)
    cap.h.stand_down("his model's day is done", by="the test")
    assert cap.h.agent.released and hull.dealings.boat.commander == junior.name
    assert "in command of her" in off.told()
    cap.h.reseat(Fake([cap.act], loop=True), identity="another fake", door="runner")
    w.run(2)
    assert not cap.h.agent.released and hull.dealings.boat.commander == senior.name
    assert (
        f"{senior.name} has her: {junior.name} commands her no longer."
        in [e.text for e in boat.log if e.kind == "boat.commanded"][-1:]
    )
    assert f"which {senior.name} commands" in off.told()
    assert "may not out oars" in off.order("out oars")
    assert "Out oars" in cap.order("out oars")
    assert "in command of her" in cap.told()


def test_truth_7_1135_the_only_station_in_her_let_go_she_is_in_her_coxswains_charge(ships):
    """The one held station in her let go: nobody at a station has her, and her log says so."""
    w, v = H.scene(ships)
    cap = Bid(w, nancy(w), captain)
    cap.order("go to the boat")
    boat = boat_of(w, v)
    senior = v.crew.people.captain
    cap.leaves = True
    until(w, lambda: cap.h.agent.released, "the captain's station was not let go")
    assert v.crew.dealings.boat.commander == "" and senior.hull == boat.id
    assert [e.text for e in boat.log if e.kind == "boat.commanded"][-1] == (
        f"{senior.name}'s station is let go, and nobody at a station has her: she is in her "
        "coxswain's charge."
    )


def test_truth_7_1135_a_junior_who_follows_his_captain_into_her_commands_nothing(ships):
    """The captain first, the officer after him: the officer takes nothing, and is told who has."""
    w, v = H.scene(ships)
    cap, off = _two_in_her(w, captain, officer)
    hull = v.crew
    senior, junior = hull.people.captain, None
    boat = boat_of(w, v)
    junior = next(p for p in w.registry.aboard(boat.id) if p is not senior and p.home == hull.id)
    assert hull.dealings.boat.commander == senior.name
    assert f"{junior.name} is in her; {senior.name} has her." in [e.text for e in boat.log]
    assert "may not give way" in off.order("give way")
    assert "Give way together" in cap.order("give way") or "Out oars" in cap.order("out oars")


def test_truth_7_1135_a_held_station_of_another_ship_carried_in_her_commands_nothing(ships):
    """The frigate's officer of the watch, a model's, put into the Nancy's jolly boat by the
    director's order while the Nancy's captain has her: he commands nothing, his orders of the boat
    are refused, he is told whose boat she is and who commands her, and `come aboard` tells him so
    in words. No order of a station's own puts a man into another ship's manned boat today."""
    w, v = H.scene(ships)
    cap = Bid(w, nancy(w), captain)
    guest = Bid(w, w.players, officer)
    his = w.players.stations.holder("officer of the watch")
    cap.order("go to the boat")
    boat = boat_of(w, v)
    senior = v.crew.people.captain
    from freesail.world.movement import put_aboard

    with w.as_hull(boat):
        put_aboard(w, his, boat, B.BOAT_DECK, by="the test")
    w.run(2)
    assert his.hull == boat.id and guest.h.world is boat
    assert v.crew.dealings.boat.commander == senior.name
    assert "may not give way" in guest.order("give way")
    told = guest.told()
    assert (
        f"of the {w.players.ship.name}, in the Nancy's jolly boat, which {senior.name} commands"
        in told
    )
    home = guest.order("come aboard")
    assert f"She is {senior.name}'s to command" in home, home
    assert "the the" not in guest.everything_told().lower()


# -- truth 7-1136: the player's words in the launch are the player's, not her coxswain's ---------


def test_truth_7_1136_the_players_words_in_the_launch_are_the_players_and_not_her_coxswains():
    """The unseated player in the frigate's launch. `come aboard` answered "You are aboard already,
    on the quarterdeck" and `go below` "The captain went below to his cabin; the deck is the officer
    of the watch's", the player's words being taken as her coxswain's. Now `go below` is refused in
    words, `come aboard` brings the player's captain home, and the frigate's log says that he went
    down into her launch (it said "went aboard the sail")."""
    w = hove_to_world()
    w.run(60)
    frigate = w.players
    me = frigate.people.captain
    w.submit("go to the boat")
    boat = w.own
    assert B.is_boat(boat) and me.hull == boat.id
    assert frigate.dealings.boat.commander == me.name
    assert f"{me.name} went down into the Amazon's launch." in [e.text for e in frigate.log]
    assert "went aboard the sail" not in "".join(e.text for e in frigate.log)
    e = w.submit("go below")
    assert e.kind == "order.rejected" and "there is nowhere in her to go" in e.text
    assert "'come aboard' takes you back to the Amazon" in e.text
    assert not [x for x in boat.log if x.kind == "captain.below"]
    coxswain = boat.people.captain
    assert coxswain is not me and coxswain.where != "cabin"
    assert w.readings.words("boats").startswith(
        "you are in the Amazon's launch; the Amazon carries"
    )
    # a man's needs in a boat are kept by the ship he came from: it was the coxswain that ate
    how = w.submit("how am i").text
    assert f"{me.name}, captain of the Amazon, in the Amazon's launch, in command of her" in how
    assert "the boat yours" in how and "You last ate" in how
    e = w.submit("eat")
    assert e.kind == "order.rejected" and "nothing is served out in a boat" in e.text
    assert "'come aboard' takes you back to the Amazon" in e.text
    assert w.readings.words("boat").startswith("the launch manned and away as a hull of her own")
    w.submit("give way")
    w.run(60)
    e = w.submit("come aboard")
    assert e.kind != "order.rejected" and "Amazon" in e.text, e.text
    until(w, lambda: me.hull == frigate.id, "he never came home")
    assert w.own is frigate and frigate.dealings.boat.commander == ""
    assert f"{me.name} went aboard the Amazon." not in "".join(e.text for e in frigate.log)


# -- truth 7-1137: the same by every road of a load, and an older save's acts in a boat -----------


def _voyage(w):
    v = w.vessels.find("Nancy")
    s = Bid(w, nancy(w), captain)
    for words in ("go to the boat", "out oars", "give way", "steer north"):
        s.order(words)
    w.run(90)
    return v, s


def _made():
    w = hove_to_world()
    for words in (H.CREWED, 'ship "Nancy": order heave to for a watch'):
        assert w.world_order(words).data.get("result") == "done"
    w.run(125)
    return w


def test_truth_7_1137_a_station_in_its_boat_is_the_same_by_every_road_of_a_load(tmp_path):
    """The Nancy's captain, a model's, in his boat under oars when the game is saved: by the
    checkpoint the game goes on as it did, he commanding her and coming home by his word; by the
    transcripts and by the acts the logs of the frigate, the Nancy and her boat are the same, and he
    is in her, in command of her."""
    w = _made()
    v, s = _voyage(w)
    boat = boat_of(w, v)
    man = v.crew.people.captain
    assert man.hull == boat.id and oars_of(boat.ship).out
    want = (w.players.log.digest(), v.crew.log.digest(), boat.log.digest())
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        cv = copy.vessels.find("Nancy")
        cboat = B.manned_hull(copy, cv.crew)
        assert cboat is not None, road
        got = (copy.players.log.digest(), cv.crew.log.digest(), cboat.log.digest())
        assert got == want, road
        assert cv.crew.dealings.boat.commander == man.name, road
        assert cv.crew.people.captain.hull == cboat.id, road
    loaded = replay.read_checkpoint(replay.write_checkpoint(w, tmp_path / "boat.ckpt"))[1]
    lv = loaded.vessels.find("Nancy")
    lboat = B.manned_hull(loaded, lv.crew)
    held = next(iter(lboat.agents.values()))
    assert held.station.name == s.h.station.name and held.visiting
    # a station taken up from a save meets its brief as it stands now: a commander's, and not
    # the voice's that its kind would give it
    held._refresh_station()
    assert held.station.brief.startswith("You are ") and "yours to command" in held.station.brief
    assert "'come aboard' takes you home" in " ".join(held.station.brief.split())
    for world in (w, loaded):
        world.run(60)
    assert loaded.players.log.digest() == w.players.log.digest()
    assert lboat.log.digest() == boat.log.digest()


def test_truth_7_1137_what_an_older_save_holds_of_a_station_in_a_boat_is_given_to_it():
    """A save of an older build holds what a station did in a boat under the name it had there,
    the boat's article doubled ("captain, of the nancy, aboard the the nancy's jolly boat"): it is
    the same station, and its acts are given to it under the name it has now."""
    old = "captain, of the nancy, aboard the the nancy's jolly boat"
    now = "captain, of the nancy, aboard the nancy's jolly boat"
    assert acts.named_now(old) == now and acts.named_now(f"the {old}") == f"the {now}"
    assert acts.named_now("captain") == "captain" and acts.named_now(now) == now
    w = _made()
    v, s = _voyage(w)
    assert s.h.station.name == now
    data = json.loads(json.dumps(w.save()))
    mine = [a for a in data["station_acts"] if a.get("station") == now]
    assert mine, "he gave orders in the boat"
    for a in data["station_acts"]:  # the save as an older build wrote it
        if a.get("station") == now:
            a["station"] = old
            if "order" in a:
                a["order"]["actor"] = a["order"]["actor"].replace(now, old)
    copy = replay.replay(data, ship_factory, road=replay.BY_ACTS)
    cv = copy.vessels.find("Nancy")
    cboat = B.manned_hull(copy, cv.crew)
    assert cboat is not None and oars_of(cboat.ship).out, "his orders in the boat were dropped"
    assert cboat.log.digest() == boat_of(w, v).log.digest()


# -- the player at a seat: an officer of the frigate in her launch --------------------------------


def test_truth_7_1133_the_player_seated_as_an_officer_commands_the_launch_and_comes_home():
    """The player seated as the frigate's officer of the watch (`--seat officer`), without the
    deck: `go to the boat` takes that officer down into her launch, her oars answer the seat's
    orders, and `come aboard` brings the officer home to the seat's own station (carried fault 167,
    "Met sooner": `give way` and `come alongside` were refused, "level 1 is beyond the station",
    and `come aboard` answered "She carries no boat"; "It found no way home")."""
    from freesail.agents.seat import seat_player

    w = hove_to_world()
    w.run(60)
    frigate = w.players
    seat = seat_player(w, "officer", door="console")
    me = frigate.stations.holder("officer of the watch")
    e = seat.submit("go to the boat")
    assert "went down into the Amazon's launch" in e.text and "She is yours to command" in e.text
    boat = B.manned_hull(w, frigate)
    assert boat is not None and me.hull == boat.id and seat.world is boat and seat.visiting
    assert frigate.dealings.boat.commander == me.name
    for words in ("out oars", "give way"):
        e = seat.submit(words)
        assert e.kind != "order.rejected" and not any(r in e.text for r in REFUSED), e.text
    assert oars_of(boat.ship).stroke == 1.0
    w.run(60)
    e = seat.submit("come aboard")
    assert e.kind != "order.rejected" and "Amazon" in e.text, e.text
    until(w, lambda: me.hull == frigate.id, "he never came home")
    assert seat.world is frigate and not seat.visiting
    assert seat.station.name == "officer of the watch" and frigate.player_seat is seat


# -- carried fault 472's bound: a boat nobody's station manned has the second she always had ------

# Where the Nancy's jolly boat lies 700 seconds into the scene below, PINNED FROM THE TRUNK at
# 0335b5bf (Linux, Python 3.11), which this piece must not move; a band of five hundredths of a
# millionth of a degree (a few millimetres): the second she lost moved her four and a half times
# that in latitude and seven in longitude.
#
# THE PIN MOVED, OLD BESIDE NEW (package 151, on player B's must on 3451ec99d: the tow is her
# LARGEST boat's, and the Nancy's standing order "tow her with the boat" mans her long-boat now
# where it manned her jolly boat). OLD, the jolly boat, from the trunk at 0335b5bf:
#     (49.51093970101372, -5.502651837933627)
# NEW, the long-boat in the same scene, manned at the same tick (425), read twice on Linux,
# Python 3.11 at the commit that moved it. The test says which boat she is, so that the pin is
# of one boat; the second she keeps is asserted as it was (no "manned_tick", and the same game
# by both roads of the replay).
TOW_BOAT_ON_THE_TRUNK = (49.51097713672143, -5.502713054417939)
TOW_BAND_DEG = 5e-8
TOW = 'ship "Nancy": order standing order "tow": every 5 minutes then tow her with the boat'


def test_truth_7_1137_a_consorts_boat_manned_by_her_own_standing_order_keeps_her_second():
    """The officer's reader's must on d0947089. A boat manned by a STATION's order at its sample
    has her first second the tick after (carried fault 472); every boat was so marked, whoever
    manned her, and a consort's boat manned by her own standing order, which fires at the same
    place of the tick in play and in every replay, lost a second she had on the trunk: she and
    her ship lay elsewhere from then, and a save of the trunk's replayed otherwise by the acts.
    She lies where she lay on the trunk, and the game replays the same by both roads."""
    w = hove_to_world()
    assert w.world_order(H.CREWED).data.get("result") == "done"
    w.run(125)
    for words in ('ship "Nancy": order heave to for a watch', TOW):
        assert w.world_order(words).data.get("result") == "done"
    w.run(700)
    v = w.vessels.find("Nancy")
    boat = boat_of(w, v)
    assert boat is not None and "manned_tick" not in boat.__dict__
    assert [e.tick for e in v.crew.log if e.kind == "boat.manned"] == [425]
    assert boat.ship.name == "the Nancy's long-boat"
    lat, lon = boat.position.lat_deg, boat.position.lon_deg
    assert abs(lat - TOW_BOAT_ON_THE_TRUNK[0]) < TOW_BAND_DEG, lat
    assert abs(lon - TOW_BOAT_ON_THE_TRUNK[1]) < TOW_BAND_DEG, lon
    want = (w.players.log.digest(), v.crew.log.digest())
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        got = (copy.players.log.digest(), copy.vessels.find("Nancy").crew.log.digest())
        assert got == want, road


# -- carried fault 478: a game of an older build taken up with a captain in his boat --------------


def test_a_captain_an_older_build_left_in_his_boat_has_her_when_the_game_is_taken_up(tmp_path):
    """The officer's reader's finding (carried fault 478). A game of the trunk's taken up by its
    checkpoint with a captain in his own ship's boat left that captain a visitor's voice in her,
    commanding nothing, till `come aboard`. The station is made here as the trunk left it (a
    visitor's, under the name with the boat's article doubled, and no commander written), by the
    test's hand, since this build cannot make it by an order; the door then takes the game up:
    the load says so, she is his, and her oars answer him."""
    from freesail.world import movement

    w = _made()
    v, s = _voyage(w)
    boat = boat_of(w, v)
    man = v.crew.people.captain
    h = s.h
    old = "captain, of the nancy, aboard the the nancy's jolly boat"
    was_name = h.station.name
    visitor = movement.visiting_station(boat, man, h.policy, h._home[1])
    import dataclasses

    boat.stations.bind(old, man, kind="passenger", quiet=True)
    h.move_to(boat, dataclasses.replace(visitor, name=old), h._home)
    movement._unbind_visit(boat, man, "as an older build had it", was_name)
    v.crew.dealings.boat.commander = ""
    assert movement.is_a_visitors(h.station) and old in boat.agents
    path = replay.save_to_file(w, tmp_path / "older.json")
    back, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint"
    bv = back.vessels.find("Nancy")
    bboat = B.manned_hull(back, bv.crew)
    told = [t for t in report.words if "with no command of her" in t]
    assert told == [
        f"{man.name} was in the Nancy's jolly boat with no command of her, as an older build "
        "left him: she is his to command, and 'come aboard' takes him home."
    ]
    assert bv.crew.dealings.boat.commander == man.name
    held = [x for x in bboat.agents.values() if not x.agent.released]
    assert len(held) == 1 and movement.commands_her_boat(held[0].station)
    assert held[0].station.name == "captain, of the nancy, aboard the nancy's jolly boat"
    assert old not in bboat.agents


def test_a_visiting_captain_going_down_into_his_own_boat_is_told_his_own_ship_by_name(ships):
    """The Nancy's captain, a held station, pulls to the frigate in his own jolly boat and goes
    aboard her; going down into his boat again from the frigate's deck he is told that `come
    aboard` takes him back to the NANCY, whose boat she is, and it does. He was told "back to
    the Amazon", the ship he was leaving (the play of 7d2556ae, cases 2 and 15): the act was
    right and its words were not."""
    w, v = H.scene(ships)
    hull = nancy(w)
    cap = Bid(w, hull, captain)
    me = hull.people.captain
    cap.order("go to the boat")
    cap.order("out oars")
    for _ in range(6):  # her own lookout makes the frigate out within the minute
        if "Order not carried out" not in cap.order("come alongside the frigate"):
            break
        w.run(20)
    until(w, lambda: me.hull == w.players.id, "he never boarded the frigate")
    went = cap.order("go to the boat")
    assert "'come aboard' takes you back to the Nancy" in went, went
    assert "back to the Amazon" not in went and "back to the frigate" not in went
    cap.order("come aboard")
    until(w, lambda: me.hull == hull.id, "he never came home to the Nancy")
