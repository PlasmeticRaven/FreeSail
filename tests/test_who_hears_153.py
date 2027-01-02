"""Package 153, group B: who hears a word, and where it is written that it was said (carried
faults 323, 512, 515, 524 and 537, met in the owner's two long games of December 2026)."""

from __future__ import annotations

import pytest

from freesail.agents import tools
from freesail.agents.agent import OFFICER
from freesail.core import replay
from freesail.world import knowledge as K
from freesail.world import movement
from tests.test_knowledge import _officer_seated, seat_player, world_at

HIS = "the officer of the watch"
SECRET = "the packet is false"


def _ships(cables: float = 2.0):
    """The frigate with an officer seated, and the brig X promoted `cables` off her."""
    w = world_at({"lat_deg": 49.5, "lon_deg": -5.5})
    w.submit("heave to")
    at = f"49 {30 + cables * 0.1:.2f} N 5 30 W"
    e = w.world_order(f'ship: a merchant brig "X" of Britain at {at}, bound for Falmouth', "t")
    assert e.data["result"] == "done", e.text
    w.world_order('ship "X": intent bound for Falmouth', "t")
    w.run(61)
    x = w.vessels.find("X")
    assert x.crew.shape == "full"
    return w, x.crew


def _of_hers(her, role: str):
    return next(p for p in her.people.people if p.role == role)


def _say_as(w, text: str) -> str:
    e = w.world_order(text, "t")
    assert e.data["result"] == "done", e.text
    return e.text


def _spoken(world) -> list[str]:
    return [e.text for e in world.log if e.kind == "person.spoke"]


def _his_log(w) -> str:
    out = tools.read_log(w, OFFICER, since_tick=0, count=1000)
    return "\n".join(x["text"] for x in out["lines"])


def _sampled(w, h) -> str:
    """What of the log reaches his station, by the rule his samples ask."""
    return "\n".join(e.text for e in w.log if h._reaches(e))


# -- 524 and 537: a word has a place ----------------------------------------------------------


def test_truth_7_1159_private_talk_below_is_shown_to_those_who_were_there():
    """Truth 7-1159: what is told and asked in the cabin is not in the log that the officer on
    deck reads back, nor in his samples, by any of its lines; what is said to him is."""
    w = world_at()
    h = _officer_seated(w)
    w.run(5)
    w.submit("go below")
    for line in (f"tell the master {SECRET}", f"say {SECRET}", f"ask the master if {SECRET}"):
        w.submit(line)
    assert any(SECRET in e.text for e in w.log)
    assert SECRET not in _his_log(w) and SECRET not in _sampled(w, h)
    assert w.submit("say to the officer keep her so").kind == "agent.told"
    assert "keep her so" in _his_log(w) and "keep her so" in _sampled(w, h)
    # and on deck, beside him, he hears it as he always did
    w.submit("come on deck")
    assert w.submit("tell the master the wind is fair").kind == "agent.told"
    assert "the wind is fair" in _his_log(w) and "the wind is fair" in _sampled(w, h)


def test_a_line_from_before_words_had_a_place_is_read_as_it_was():
    w = world_at()
    _officer_seated(w)
    w.run(5)
    e = w.record("routine", "agent.told", "The captain to the master: old words", actor="captain")
    e.data.update({"station": "master", "words": "old words"})
    assert "old words" in _his_log(w)


@pytest.mark.parametrize(("captain", "heard"), [("cabin", True), ("quarterdeck", False)])
def test_truth_7_1160_two_stations_talk_beside_the_captain_is_shown_the_captain(captain, heard):
    """Truth 7-1160: a word one station says to another in the cabin is shown to the player who
    sits there as captain, and not to a captain on the quarterdeck."""
    w = world_at()
    _officer_seated(w)
    w.run(5)
    people = w.people
    w.stations.holder(OFFICER).where = "cabin"
    people.captain.where = captain
    e = w.submit(f"tell the master {SECRET}", actor=HIS)
    assert e.kind == "agent.told" and e.data["said_at"][2] == "cabin", e.data
    assert K.hears(w, K.senses_of(w, people.captain), e) is heard
    # it is read by where it was said, wherever he goes afterwards
    people.captain.where = "quarterdeck" if heard else "cabin"
    assert K.hears(w, K.senses_of(w, people.captain), e) is not heard


@pytest.mark.parametrize(("master", "heard"), [("cabin", True), ("forecastle", False)])
def test_an_answer_below_is_read_back_by_those_who_were_there(master, heard):
    """What the officer answers in the cabin is in the log of a master who was there, and not of
    one forward on deck; the line says who heard it and where it was said."""
    w = world_at()
    h = _officer_seated(w)
    seat_player(w, "master")
    w.run(5)
    w.stations.holder(OFFICER).where = "cabin"
    w.stations.holder("master").where = master
    w.people.captain.where = "cabin"
    h.answer(SECRET)
    e = next(e for e in w.log if e.kind == "agent.said")
    assert e.data["said_at"][2] == "cabin" and ("master" in e.data["heard_by"]) is heard
    out = tools.read_log(w, "master", since_tick=0, count=1000)
    assert any(SECRET in x["text"] for x in out["lines"]) is heard


# -- 512: aboard another ship ----------------------------------------------------------------


def test_truth_7_1161_words_said_aboard_another_ship_are_heard_and_written_there():
    """Truth 7-1161: the director's words for a person of another ship are in her log and heard on
    her deck, and nothing of them is in ours."""
    w, her = _ships(cables=30)
    h = _officer_seated(w)
    w.run(5)
    man = _of_hers(her, "mate")
    said = _say_as(w, f'say as {man.name}: "{SECRET}"')
    assert "aboard the X" in said and "Pearce" not in said
    assert any(SECRET in x for x in _spoken(her)) and not _spoken(w.own)
    assert SECRET not in _his_log(w) and SECRET not in _sampled(w, h)
    # one of ours is heard at home, and one of hers who has come aboard us is heard here
    movement.put_aboard(w, man, w.own, place="quarterdeck")
    assert "Mr Pearce" in _say_as(w, f'say as {man.name}: "A fine ship."')
    assert "A fine ship." in _spoken(w.own)[-1] and "A fine ship." in _sampled(w, h)


# -- 515: the trumpet, and a man aloft ---------------------------------------------------------


@pytest.mark.parametrize(
    "order",
    [
        'say as Mr Kemp: "Brig ahoy! My name is Kemp!"',
        'say as Mr Kemp, hailing the X: "My name is Kemp!"',
        'say as Mr Kemp to the X: "My name is Kemp!"',
    ],
)
def test_truth_7_1162_a_person_at_the_rail_is_heard_aboard_the_ship_hailed(order):
    """Truth 7-1162: a person of ours on deck who hails a ship within hail is heard and answered
    aboard her as the captain's hail is, and heard on our own deck."""
    w, her = _ships()
    said = _say_as(w, order)
    heard = [e for e in her.log if e.kind == "hail.heard"]
    assert len(heard) == 1 and "A voice from" in heard[0].text and "is Kemp!" in heard[0].text
    assert "heard aboard" in said and "who answers" in said
    assert "is Kemp!" in _spoken(w.own)[-1]


def test_a_hail_beyond_hail_or_from_below_is_said_to_be_so():
    w, her = _ships(cables=9)
    e = w.world_order('say as Mr Kemp, hailing the X: "Ahoy!"', "t")
    assert e.data["result"] == "refused" and "beyond hail" in e.text
    assert "heard aboard" not in _say_as(w, 'say as Mr Kemp: "Brig ahoy!"')
    assert not [e for e in her.log if e.kind == "hail.heard"]
    w, her = _ships()
    w.people.find("Mr Kemp").where = "hold"
    e = w.world_order('say as Mr Kemp, hailing the X: "Ahoy!"', "t")
    assert e.data["result"] == "refused" and "is below" in e.text


@pytest.mark.parametrize("place", ["tops", "masthead"])
def test_a_named_man_aloft_is_heard_on_his_own_deck(place):
    w = world_at()
    h = _officer_seated(w)
    w.run(5)
    w.people.find("Mr Kemp").where = place
    assert "Mr Pearce" in _say_as(w, 'say as Mr Kemp: "The yard is sprung!"')
    e = next(e for e in w.log if e.kind == "person.spoke")
    assert h._reaches(e) and K.hears(w, K.senses_of(w, w.people.captain), e)
    w.people.captain.where = "cabin"
    assert not K.hears(w, K.senses_of(w, w.people.captain), e)


# -- 323: another ship's man aboard us ----------------------------------------------------------


@pytest.mark.parametrize("by", ["name", "post"])
def test_truth_7_1163_a_visitor_with_no_station_is_found_spoken_to_and_sent_for(by):
    """Truth 7-1163: another ship's man aboard us answers to his name, and to his post in his own
    ship; and a word to our own carpenter is not his."""
    w, her = _ships()
    man = _of_hers(her, "carpenter")
    name = man.name if by == "name" else "the carpenter of the X"
    movement.put_aboard(w, man, w.own, place="gunroom")
    assert "a visitor aboard, in the gunroom" in w.submit(f"where is {name}").text
    e = w.submit(f"say to {name} Sir, we have not time for this.")
    assert e.kind == "agent.told" and f"to {man.name}, the carpenter" in e.text
    assert e.text.endswith("Sir, we have not time for this.") and e.data["person"] == man.name
    # his post is said with his ship, as the deck knows her (her name not yet had), and is not
    # read as our own
    assert f"to {man.name}, the carpenter of the merchant brig (in the gunroom): Sir" in e.text
    w.world_order(f'say as {man.name}: "She is holed, sir."', "the director")
    said = f"{man.name}, the carpenter of the merchant brig, in the gunroom: She is holed"
    assert said in _spoken(w.own)[-1]
    assert w.submit(f"send for {name}").kind == "person.sent_for"
    w.run(70)
    assert man.where == "quarterdeck"
    assert "Mr Chambers" in w.submit("where is the carpenter").text
    w.world_order('say as the carpenter: "Aye, sir."', "the director")
    assert "the carpenter, " in _spoken(w.own)[-1]  # our own has no ship named


def test_of_two_men_of_one_name_the_one_aboard_here_is_he_who_speaks():
    """Two of a brig's people have one name, and one of them is aboard us: the word the director
    puts in that name's mouth is said where we hear it, by the one that is found and spoken to."""
    w, her = _ships()
    man, other = _of_hers(her, "carpenter"), _of_hers(her, "master")
    other.name = man.name
    movement.put_aboard(w, man, w.own, place="gunroom")
    assert "a visitor aboard, in the gunroom" in w.submit(f"where is {man.name}").text
    _say_as(w, f'say as {man.name}: "She is holed, sir."')
    assert "the carpenter of the merchant brig, in the gunroom: She is holed" in _spoken(w.own)[-1]


# -- the save -----------------------------------------------------------------------------------


@pytest.mark.parametrize("checkpoint", [True, False])
def test_what_was_said_below_is_kept_from_the_deck_in_a_game_saved_and_opened(checkpoint, tmp_path):
    from freesail.api.session import ship_factory

    w = world_at()
    _officer_seated(w)
    w.run(5)
    w.submit("go below")
    w.submit(f"tell the master {SECRET}")
    w.run(5)
    path = tmp_path / "said.json"
    replay.save_to_file(w, path, checkpoint=checkpoint)
    copy, _report = replay.load_report(path, ship_factory)
    line = next(e for e in copy.log if e.kind == "agent.told" and SECRET in e.text)
    assert list(line.data["said_at"])[2] == "cabin" and SECRET not in _his_log(copy)


def test_a_player_at_the_officers_station_hears_what_a_model_there_would():
    w = world_at()
    seat_player(w, "officer", door="browser")
    w.run(5)
    w.submit("go below")
    e = w.submit(f"tell the master {SECRET}")
    assert OFFICER not in e.data["heard_by"]
    his = K.station_senses(w, OFFICER, w.stations.holder(OFFICER))
    assert not K.hears(w, his, e, OFFICER)


def test_a_person_is_known_by_a_name_said_without_its_accents():
    w = world_at()
    e = w.world_order('person: make "Doña Inés Valcárcel", a passenger, in the gunroom', "t")
    assert e.data["result"] == "done", e.text
    her = w.people.find("Doña Inés Valcárcel")
    assert her is not None
    for said in ("Dona Ines Valcarcel", "doña inés valcárcel", "Valcarcel"):
        assert w.people.find(said) is her, said
