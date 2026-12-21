"""Identity at a distance, from a passenger's name to the actual receiving deck."""

import pytest

from freesail.agents import codex
from freesail.agents.journal import journal_of, journal_seen, person_journal
from freesail.world import movement, seats
from tests.test_between_hulls import _brig_alongside
from tests.test_director import SEATED, granted
from tests.test_orders_places import in_falmouth
from tests.test_world_orders import _fake_officer

WATCH = "officer of the watch"


def test_namesakes_keep_separate_books_when_transferred_and_restored():
    from freesail.core.replay import trial_copy
    from tests.test_brains import world_at

    w = world_at(49.5, -5.5)
    first = w.stations.holder(WATCH)
    second = w.stations.holder("master")
    assert first is not second
    second.name = first.name
    book = journal_of(w, WATCH)
    book.append(w, "The fore yard sprung.")
    assert journal_seen(w, "master") is None
    other = person_journal(w, second)
    assert other is not book and len(other) == 0
    assert journal_of(w, "master") is other
    other.append(w, "The lead gives six.")
    restored = trial_copy(w, raising=True)
    officer = restored.stations.holder(WATCH)
    master = restored.stations.holder("master")
    assert officer.name == master.name
    assert [e.text for e in journal_of(restored, WATCH).entries] == ["The fore yard sprung."]
    assert [e.text for e in journal_of(restored, "master").entries] == ["The lead gives six."]
    master.name = "Mr Ellis"
    restored.stations.bind(WATCH, master)
    assert journal_of(restored, WATCH) is person_journal(restored, master)
    assert journal_of(restored, WATCH) is not person_journal(restored, officer)


def test_quiet_wait_is_requested_for_both_kinds_of_launch(tmp_path):
    for opts in ({"harbour_mcp": "test"}, {"number": 1, "game_key": "test"}):
        argv = codex.seat_command("agent", tmp_path, "test", WATCH, "", "sample", **opts)
        assert "yield_time_ms of 14400000" in argv[-1]
        assert "No periodic progress reports" in argv[-1]
        assert "mcp_servers.freesail.tool_timeout_sec=14430" in argv


def test_directors_word_only_reaches_the_deck_where_it_was_said():
    w, _, brig = _brig_alongside()
    local = _fake_officer(w)
    remote = _fake_officer(brig)
    speaker = brig.people.find("Mr Nash")
    assert speaker.where == "deck"
    words = "Have the yawl alongside."
    result = w.world_order(f'say as {speaker.name}: "{words}"', "the director")
    assert result.data["result"] == "done", result.text
    assert w.stations.holder(WATCH).name not in result.text
    assert brig.stations.holder(WATCH).name in result.text
    assert not any(words in msg for msg in local.agent.heard)
    assert sum(words in msg for msg in remote.agent.heard) == 1
    here = [e for e in w.log if words in e.text and e.kind == "person.spoke"]
    there = [e for e in brig.log if words in e.text and e.kind == "person.spoke"]
    assert len(there) == 1 and there[0].data["heard_by"] == [WATCH]
    assert remote._reaches(there[0]) and remote._heard_between(there[0])
    assert all(not local._reaches(e) and not local._heard_between(e) for e in here)
    from freesail.agents.tools import read_log

    assert words not in str(read_log(w, WATCH, since_tick=w.clock.tick))
    assert words in str(read_log(brig, WATCH, since_tick=w.clock.tick))


@pytest.mark.parametrize("end", ["budget", "ship", "name", "lapse"])
def test_ending_a_named_officers_seat_preserves_both_posts(tmp_path, end):
    w, vessel, brig = _brig_alongside()
    granted(w, tmp_path)
    local = _fake_officer(w)
    own = w.stations.holder(WATCH)
    mate = brig.stations.holder(WATCH)
    assert own and mate and own is not mate
    e = w.world_order(f"seat: {SEATED} as {mate.name} for 3 samples, within an hour")
    assert e.data["result"] == "done", e.text
    key = seats.match(w, vessel.id, WATCH, SEATED)
    assert key is not None
    if end == "budget":
        remote = _fake_officer(brig)
        remote.model_name = SEATED
        seats.admit(w, key, 0)
        remote.agent.samples = 3
        seats.enforce(w)
        assert remote.agent.released
    elif end == "lapse":
        w.director_seats[key]["tick"] = w.clock.tick - 3601
        seats.enforce(w)
    else:
        name = mate.name if end == "name" else vessel.name
        assert w.world_order(f"unseat: {name}").data["result"] == "done"
    assert key not in w.director_seats
    assert not local.agent.released
    assert w.stations.holder(WATCH) is own and brig.stations.holder(WATCH) is mate


@pytest.mark.parametrize("waterman", [True, False])
def test_return_from_quay_uses_the_brokers_id_even_when_it_is_not_a_name(waterman):
    w = in_falmouth()
    e = w.world_order('person: make "Mr Fox", a broker of sixty, ashore at Falmouth')
    assert e.data["result"] == "done"
    p = w.people.find("Mr Fox")
    assert w.people.find(p.id) is None
    d = w.dealings
    if waterman:
        d.waterman(p)
        job = next(j for j in d.jobs if j.kind == "waterman")
        assert p.where == "boat"
        d._apply_job(job)
        assert p.where == "quarterdeck"
    else:
        port = d.in_port()
        d.fetch_person(p)
        d._land_and_take_off(port)
        assert p.where == "boat" and p.id in d.boat.people
        d._boat_back(port)
        assert p.where == "deck"
    assert p.hull == w.own.id


def test_a_temporary_remote_voice_is_bound_and_released_on_her_own_ship(tmp_path):
    w, vessel, brig = _brig_alongside()
    granted(w, tmp_path)
    name = "Mr Nash"
    nash = brig.people.find(name)
    e = w.world_order(f"seat: {SEATED} as {name} for 3 samples")
    assert e.data["result"] == "done", e.text
    assert seats.match(w, vessel.id, "mr nash", SEATED)
    assert brig.stations.holder("mr nash") is nash
    assert "mr nash" not in w.stations.names()
    assert w.world_order(f"unseat: {name}").data["result"] == "done"
    assert "mr nash" not in brig.stations.names()
    assert "mr nash" not in w.stations.names()


def test_fetch_a_visitor_with_the_same_post_id_as_the_host():
    w, _, brig = _brig_alongside()
    visitor = w.people.find("the boatswain")
    host = brig.people.find("the boatswain")
    assert visitor.id == host.id and visitor.home != host.home
    movement.put_aboard(w, visitor, brig, "quarterdeck")
    w.dealings.send_boat_to(brig, [], [visitor])
    out, back = [j for j in w.dealings.jobs if j.kind == "boat_to"]
    w.dealings._apply_job(out)
    assert visitor.where == "boat" and host.hull == brig.id
    w.dealings._apply_job(back)
    assert visitor.hull == w.own.id and host.hull == brig.id
