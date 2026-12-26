"""A prisoner asked his parole by an order, and released on it (package 151, step 1, road A).

The owner, on the words a model is told when its person is made a prisoner (26 December 2026):
"We should include in the statement that freedom is possible and that the confinement is not
interminable. This also included in the design, such that a station taken prisoner can actually be
freed either by the ship being retaken or the captive being freed by other means." This is the
first of the other means: a captor's captain frees a prisoner who gives "the usual obligation not
to serve again until exchanged" (James, The Naval History of Great Britain, vol. 3, p. 30).

The scene: the frigate hove to off the Lizard, a French brig two cables from her, the director's
`ship "Furet": a prize of the Amazon`, and where a release wants one a Danish brig, a neutral,
hove to within a boat's pull. The orders are the player's at the frigate's prompt, or a scripted
fake's at a captain's station; every answer is read from the door, the turns the fakes were sent,
the logs and the world's own state.
"""

from __future__ import annotations

import json

import pytest

from freesail.agents.agent import SamplingPolicy, captain, officer
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import captive as C
from freesail.world import crews as K
from freesail.world import movement
from freesail.world import prizes as P
from tests.test_boat_command import Bid
from tests.test_prisoners_station import TAKEN, _made, words_told

NEUTRAL = (
    'ship: a brig "Hoop" of Denmark at 49 30.3 N 5 30.1 W, bound for Falmouth, '
    "intent: bound for Falmouth"
)
HER_OWN = (
    'ship: a brig "Belle" of France at 49 30.3 N 5 30.1 W, bound for Brest, intent: bound for Brest'
)
NOWHERE = "There is nowhere to put him"


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    return replay.write_checkpoint(_made(), tmp_path_factory.mktemp("release") / "furet.ckpt")


def scene(made, policy=None, lying=NEUTRAL):
    """The prize taken, her officer's station a model's; the other ship lying to near them."""
    w = replay.read_checkpoint(made)[1]
    hull = K.station_world(w, "Furet")[1]
    off = Bid(w, hull, officer, policy)
    w.run(12)
    assert w.world_order(TAKEN).data.get("result") == "done"
    w.run(30)
    if lying:
        name = lying.split('"')[1]
        for words in (lying, f'ship "{name}": order heave to for a watch'):
            assert w.world_order(words).data.get("result") == "done", words
        w.run(120)
    return w, hull, off


def person(w, name):
    return next(p for p in w.registry.persons() if p.name == name)


def kinds(log, kind):
    return [e for e in log if e.kind == kind]


def test_the_captor_asks_a_prisoners_parole_by_an_order_and_his_answer_is_heard(made):
    """`ask Mr Cannon for his parole` at the frigate's prompt: the question is put to him where
    he is confined, in the prize, the model at his station is woken by it and answers in its own
    words, and the parole is his. Asked of one who has given it, it is refused in words; and of
    nobody's prisoner."""
    w, hull, off = scene(made, lying="")
    out = w.submit("ask Mr Cannon for his parole")
    assert out.kind == "prize.parole_asked" and "Will you give me your parole" in out.text
    assert "Will you give me your parole" in off.told() or "your parole" in words_told(off)
    said = off.order("say to the captain: I give you my parole, sir")
    assert "nobody holds the station" not in said
    assert P.prisoners_of(hull.ship).parole["Mr Cannon"] == "given"
    again = w.submit("ask Mr Cannon for his parole")
    assert again.kind == "order.rejected" and "has given his parole already" in again.text
    nobody = w.submit("ask Mr Pearce for his parole")
    assert nobody.kind == "order.rejected" and "is no prisoner aboard this ship" in nobody.text


def test_a_release_wants_somewhere_to_put_him_and_says_what_would_serve(made):
    """At sea with no neutral and no ship of his nation within a boat's pull, a release is
    refused in words that say what would serve; nobody is freed."""
    w, hull, _off = scene(made, lying="")
    for words in ("release Mr Nash on his parole", "release the prisoners on their parole"):
        out = w.submit(words)
        assert out.kind == "order.rejected" and NOWHERE in out.text, out.text
        assert "a neutral or a ship of his own nation lying within a boat's pull" in out.text
    assert P.prisoners_of(hull.ship).count == 16 and person(w, "Mr Nash").confined_to


def test_a_ship_under_way_takes_no_boat(made):
    """The neutral within a boat's pull but under way: the release is refused in words that say
    she must lie to; hove to, she serves."""
    w, _hull, _off = scene(made, lying="")
    assert w.world_order(NEUTRAL).data.get("result") == "done"
    w.run(20)
    out = w.submit("release Mr Nash on his parole")
    assert out.kind == "order.rejected", out.text
    assert "is within a boat's pull but under way" in out.text and "must lie to" in out.text
    assert w.world_order('ship "Hoop": order heave to for a watch').data.get("result") == "done"
    w.run(60)
    assert w.submit("release Mr Nash on his parole").kind == "prize.released"


def test_the_games_own_prisoner_gives_his_parole_and_is_put_into_a_neutral(made):
    """A neutral lying to within a boat's pull: one of the game's own people gives the usual
    obligation and is put aboard her at once, free, his parole on him; the count of the
    prisoners is one less; he is in the neutral's people as a visitor; and no boat takes him
    back to a ship that is his captor's prize."""
    w, hull, _off = scene(made)
    out = w.submit("release Mr Nash on his parole")
    assert out.kind == "prize.released", out.text
    assert "the usual obligation not to serve again until exchanged" in out.text
    assert "put aboard the merchant brig, a neutral" in out.text
    nash = person(w, "Mr Nash")
    hoop = w.vessels.find("Hoop")
    assert nash.hull == str(hoop.id) and not nash.confined_to and not nash.liberty
    assert nash.paroled == {"by": "Amazon", "tick": out.tick, "until": "exchanged"}
    assert P.prisoners_of(hull.ship).count == 15
    assert kinds(hull.log, "prize.released") and kinds(w.log, "prize.released")


def test_a_held_prisoner_is_asked_answers_for_himself_and_is_a_free_mans_voice(made):
    """One whose station a model holds is ASKED: the offer wakes the station and says where he
    would be put, what his word binds, and how to take or refuse it. His own word takes it: he
    is put aboard the neutral, his station goes with him, a free man's voice and no prisoner's,
    told what his parole binds; he gives no order; and `come aboard` does not take him back to
    his captor's prize."""
    w, hull, off = scene(made)
    cannon = person(w, "Mr Cannon")
    out = w.submit("release Mr Cannon on his parole")
    assert out.kind == "prize.release_asked", out.text
    assert "will you give your parole not to serve again until exchanged" in out.text
    assert cannon.confined_to and hull.ship.extra[C.RELEASE_KEY]["Mr Cannon"]["place"]
    off.told()
    told = words_told(off)
    assert "offers you your release on your parole" in told
    assert "you are put aboard the merchant brig a free man" in told
    assert "he may ask you again" in told
    said = off.order("say to the captain: I give my parole")
    assert "nobody holds the station" not in said
    hoop = w.vessels.find("Hoop")
    assert cannon.hull == str(hoop.id) and not cannon.confined_to
    assert cannon.paroled and cannon.paroled["until"] == "exchanged"
    assert "Mr Cannon" not in hull.ship.extra[C.RELEASE_KEY]
    assert not off.h.agent.released and off.h.world is hoop.crew
    assert movement.is_a_visitors(off.h.station) and not movement.is_a_prisoners(off.h.station)
    off.told()
    assert "You are released on your parole and are a prisoner no longer" in words_told(off)
    assert "a visitor" in off.order("where am i")
    assert "gives no order of her deck" in off.order("steer west")
    home = off.order("come aboard")
    assert "Order not carried out" in home and "is your captor's prize" in home, home
    assert cannon.hull == str(hoop.id)


def test_a_refusal_and_silence_close_nothing_and_he_may_be_asked_again(made):
    """A SLEEPING station (sampled by nothing but an urgent event or a word) is woken by the
    offer. It refuses: it stays a prisoner, the captor is told, and it may be asked again. Asked
    again, it says nothing for a quarter of an hour: it stays a prisoner as before, the captor
    is told that, and that he may ask again. Asked a third time, it takes it."""
    w, hull, off = scene(made, policy=SamplingPolicy.in_lockstep(None, "urgent"))
    cannon = person(w, "Mr Cannon")
    before = len(off.h.turns)
    w.run(120)
    assert len(off.h.turns) == before, "the station is not asleep"
    # it sleeps, and will say this when something wakes it
    off.bid.append("say to the captain: I refuse")
    assert w.submit("release Mr Cannon on his parole").kind == "prize.release_asked"
    w.run(5)
    assert len(off.h.turns) > before, "the offer did not wake the station"
    assert "offers you your release on your parole" in words_told(off)
    assert cannon.confined_to and not cannon.paroled
    refused = kinds(w.log, "prize.release_refused")
    assert len(refused) == 1 and "He may be asked again" in refused[0].text
    assert "Mr Cannon" not in hull.ship.extra[C.RELEASE_KEY]
    # asked again, and silent
    asked_at = w.clock.tick
    assert w.submit("release Mr Cannon on his parole").kind == "prize.release_asked"
    w.run(C.RELEASE_WAIT_S - 60)
    assert not kinds(w.log, "prize.release_unanswered")
    w.run(125)
    silent = kinds(w.log, "prize.release_unanswered")
    assert len(silent) == 1 and "no answer to the offer of his release" in silent[0].text
    assert C.RELEASE_WAIT_S <= silent[0].tick - asked_at < C.RELEASE_WAIT_S + 61
    assert "He may be asked again" in silent[0].text
    assert cannon.confined_to and not cannon.paroled and not off.h.agent.released
    assert movement.is_a_prisoners(off.h.station)
    # asked a third time (the neutral, who has filled away meanwhile, hove to again), and taken
    assert w.world_order('ship "Hoop": order heave to for a watch').data.get("result") == "done"
    w.run(60)
    off.bid.append("say to the captain: I give my parole")
    third = w.submit("release Mr Cannon on his parole")
    assert third.kind == "prize.release_asked", third.text
    w.run(5)
    assert cannon.paroled and not cannon.confined_to


def test_release_the_prisoners_frees_the_games_own_and_asks_the_held(made):
    """`release the prisoners on their parole`: the muster's men and the game's own named are
    put into the neutral; the one whose station is held is asked, and is a prisoner until he
    answers."""
    w, hull, off = scene(made)
    out = w.submit("release the prisoners on their parole")
    assert out.kind == "prize.released", out.text
    assert "15 of the prisoners released on their parole" in out.text
    assert "1 asked, who answer for themselves within a quarter of an hour" in out.text
    assert P.prisoners_of(hull.ship).count == 1
    assert person(w, "Mr Cannon").confined_to and not person(w, "Mr Cannon").paroled
    hoop = w.vessels.find("Hoop")
    for name in ("Mr Bradley", "Mr Nash", "Mr Woods", "Mr Ellicott", "Andw. Myers"):
        assert person(w, name).hull == str(hoop.id) and person(w, name).paroled, name
    off.order("say to the captain: I give my parole")
    assert P.prisoners_of(hull.ship).count == 0 and person(w, "Mr Cannon").paroled


def test_a_prisoner_is_put_into_a_ship_of_his_own_nation(made):
    """A ship of the prisoners' own nation lying within a boat's pull serves as the neutral does
    (Collingwood's wounded Spaniards, James vol. 3, p. 454)."""
    w, _hull, _off = scene(made, lying=HER_OWN)
    out = w.submit("release Mr Nash on his parole")
    assert out.kind == "prize.released" and "a ship of his own nation" in out.text, out.text
    assert person(w, "Mr Nash").hull == str(w.vessels.find("Belle").id)


def test_a_prisoner_gives_neither_order(made):
    """The two orders are her captain's: a prisoner's station is refused them as every order."""
    w, _hull, off = scene(made)
    for words in ("release Mr Nash on his parole", "ask Mr Nash for his parole"):
        answer = off.order(words)
        assert "You are a prisoner aboard the Furet; her deck is not yours" in answer, answer
    nash = person(w, "Mr Nash")
    assert nash.confined_to and not nash.paroled
    assert (
        not kinds(w.log, "prize.released")
        and "Mr Nash" not in P.prisoners_of(w.vessels.find("Furet").crew.ship).parole
    )


def test_a_release_is_the_same_by_every_road_of_a_load(tmp_path):
    """Saved after one release taken and one asked: by the transcripts and by the acts the logs
    are the same, the freed man is aboard the neutral on his parole and his station a free man's
    voice there; and a checkpoint goes on as the game did."""
    w = _made()
    hull = K.station_world(w, "Furet")[1]
    off = Bid(w, hull, officer)
    w.run(12)
    assert w.world_order(TAKEN).data.get("result") == "done"
    w.run(30)
    for words in (NEUTRAL, 'ship "Hoop": order heave to for a watch'):
        assert w.world_order(words).data.get("result") == "done"
    w.run(120)
    assert w.submit("release Mr Nash on his parole").kind == "prize.released"
    assert w.submit("release Mr Cannon on his parole").kind == "prize.release_asked"
    off.order("say to the captain: I give my parole")
    w.run(30)
    hoop = w.vessels.find("Hoop").crew
    want = (w.players.log.digest(), hull.log.digest(), hoop.log.digest())
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        chull, choop = copy.vessels.find("Furet").crew, copy.vessels.find("Hoop").crew
        got = (copy.players.log.digest(), chull.log.digest(), choop.log.digest())
        assert got == want, road
        for name in ("Mr Nash", "Mr Cannon"):
            man = person(copy, name)
            assert man.hull == str(choop.id) and man.paroled["until"] == "exchanged", (road, name)
        held = [h for h in choop.agents.values() if not h.agent.released]
        assert len(held) == 1 and movement.is_a_visitors(held[0].station), road
        assert not movement.is_a_prisoners(held[0].station), road
    loaded = replay.read_checkpoint(replay.write_checkpoint(w, tmp_path / "freed.ckpt"))[1]
    for world in (w, loaded):
        world.run(60)
    assert loaded.players.log.digest() == w.players.log.digest()
    assert person(loaded, "Mr Cannon").paroled == person(w, "Mr Cannon").paroled


# -- in a port ------------------------------------------------------------------------------------

CASCAIS_ROAD = {"lat_deg": 38.6910, "lon_deg": -9.4100}  # Lisbon's outer road: Portugal, a neutral


def _in_port(where, put, **kw):
    """The frigate at anchor in the port's road, the French brig close by with the fake at her
    officer's station, brought to an anchor by the fake at her captain's, and then taken."""
    from freesail.agents import director as D
    from tests.test_ports import at_anchor_in

    w = at_anchor_in(where, **kw)
    D.set_brief(w, "quiet-passage", source="the test")
    assert w.world_order(put).data.get("result") == "done"
    w.run(125)
    hull = K.station_world(w, "Furet")[1]
    cap, off = Bid(w, hull, captain), Bid(w, hull, officer)
    w.run(12)
    assert "coming to an anchor" in cap.order("come to an anchor")
    for _ in range(15):
        w.run(60)
        if hull.dealings.in_port() is not None:
            break
    assert hull.dealings.in_port() is not None
    assert w.world_order(TAKEN).data.get("result") == "done"
    return w, hull, cap, off


def test_in_a_port_of_the_captors_own_nation_nobody_is_set_free_at_the_quay():
    """At Falmouth the prisoners go to the Agent for Prisoners (the Regulations, p. 413): a
    release is refused in words that say so, and within the minute they are landed to him as
    they were before."""
    from tests.test_ports import FALMOUTH_OUTER

    put = (
        'ship: a brig "Furet" of France at 50 8.10 N 5 1.98 W, bound for Brest, '
        "intent: bound for Brest"
    )
    w, hull, _cap, _off = _in_port(FALMOUTH_OUTER, put)
    out = w.submit("release Mr Nash on his parole")
    assert out.kind == "order.rejected", out.text
    assert "the prisoners go to the Agent for Prisoners at Falmouth" in out.text
    assert "nobody is set free at the quay of a port of our own nation or an ally's" in out.text
    w.run(120)
    assert kinds(hull.log, "prize.prisoners_landed")
    assert person(w, "Mr Nash").ashore_at == "agent_for_prisoners"


def test_in_a_neutral_port_a_prisoner_is_released_at_the_quay_and_none_is_landed_to_an_agent():
    """At Lisbon, a neutral's port, no agent of the captor's is there to take them: they are not
    landed (they were, to "the agent for prisoners" of whatever port she lay in), and a prisoner
    released on his parole is free at the quay. The held one answers for himself, and ashore is
    a free man's voice: he walks to the tavern, and no boat is sent him from his captor's
    prize."""
    put = (
        'ship: a brig "Furet" of France at 38 41.50 N 9 24.55 W, bound for Lisbon, '
        "intent: bound for Lisbon"
    )
    w, hull, _cap, off = _in_port(CASCAIS_ROAD, put, chart="atlantic-east")
    w.run(180)
    assert not kinds(hull.log, "prize.prisoners_landed")
    assert P.prisoners_of(hull.ship).count == 16
    out = w.submit("release Mr Nash on his parole")
    assert out.kind == "prize.released" and "put ashore at Lisbon, a neutral port" in out.text
    nash = person(w, "Mr Nash")
    assert not nash.aboard and nash.port == "lisbon" and nash.ashore_at == "quay"
    assert nash.paroled and not nash.confined_to
    assert w.submit("release Mr Cannon on his parole").kind == "prize.release_asked"
    off.order("say to the captain: I give my parole")
    cannon = person(w, "Mr Cannon")
    assert not cannon.aboard and cannon.ashore_at == "quay" and cannon.paroled
    assert not off.h.agent.released and not movement.is_a_prisoners(off.h.station)
    off.told()
    assert "you are ashore at Lisbon, free" in words_told(off)
    assert "ashore at Lisbon" in off.order("where am i")
    assert "went to the tavern" in off.order("go to the tavern")
    home = off.order("come aboard")
    assert "Order not carried out" in home and "is your captor's prize" in home, home
    assert not cannon.aboard


# -- a French captor ----------------------------------------------------------------------------


def test_a_french_captor_releases_only_the_surplus_into_a_neutral_and_keeps_two_for_the_exchange():
    """The arrêté of 2 prairial an XI (Pistoye and Duverdy, vol. 1, pp. 279-280): a French brig
    of eleven fit men with sixteen British prisoners in her prize. With no neutral near, a
    release is refused and the rule named; with one, the prize's captain (a merchantman's
    master) and one principal officer are kept for the exchange (art. 38), and of the rest only
    those over a third of his own people go (art. 36): three are held still."""
    from freesail.agents import director as D
    from tests.test_crews import hove_to_world

    w = hove_to_world()
    D.set_brief(w, "quiet-passage", source="the test")
    for words in (
        'ship: a brig "Furet" of France at 49 34 N 5 40 W, bound for Brest, '
        "intent: bound for Brest",
        'ship "Furet": order heave to for a watch',
        'ship: a brig "Nancy" of Britain at 49 34.1 N 5 40 W, bound for Falmouth, '
        "intent: bound for Falmouth",
        'ship "Nancy": order heave to for a watch',
    ):
        assert w.world_order(words).data.get("result") == "done", words
    w.run(125)
    furet, nancy = K.station_world(w, "Furet")[1], K.station_world(w, "Nancy")[1]
    cap = Bid(w, furet, captain)
    w.run(12)
    assert w.world_order('ship "Nancy": a prize of the Furet').data.get("result") == "done"
    w.run(60)
    pris = P.prisoners_of(nancy.ship)
    named = [p.name for p in C._captives_aboard(nancy)]
    assert pris.count == 16 and C._own_fit(furet) == 11 and len(named) == 6
    nowhere = cap.order(f"release {named[2]} on his parole")
    assert "Order not carried out" in nowhere and "art. 36" in nowhere, nowhere
    assert "only into a neutral ship, and none lies within a boat's pull" in nowhere
    for words in (
        'ship: a brig "Hoop" of Denmark at 49 34.05 N 5 40.1 W, bound for Falmouth, '
        "intent: bound for Falmouth",
        'ship "Hoop": order heave to for a watch',
    ):
        assert w.world_order(words).data.get("result") == "done", words
    w.run(120)
    for kept in named[:2]:
        answer = cap.order(f"release {kept} on his parole")
        assert "art. 38" in answer and f"{kept} is not released" in answer, answer
    assert "put aboard the merchant brig, a neutral" in cap.order(
        f"release {named[2]} on his parole"
    )
    everyone = cap.order("release the prisoners on their parole")
    assert "12 of the prisoners released on their parole" in everyone, everyone
    assert pris.count == 3 == C._own_fit(furet) // 3
    assert [p.name for p in C._captives_aboard(nancy)] == named[:2]
    once_more = cap.order("release the prisoners on their parole")
    assert "Order not carried out" in once_more and "art. 3" in once_more, once_more
    assert pris.count == 3


# -- the parole ended, and the player's own person -------------------------------------------------


def test_the_directors_exchange_gives_one_at_liberty_on_parole_his_word_back(made):
    """Released "until exchanged": the director's `person: "<name>" is exchanged` ends it where he
    is, and moves him nowhere. It refused him as "no prisoner" before, so that a parole once
    given had no end in the game."""
    w, _hull, _off = scene(made)
    assert w.submit("release Mr Nash on his parole").kind == "prize.released"
    nash = person(w, "Mr Nash")
    where = nash.hull
    out = w.world_order('person: "Mr Nash" is exchanged', "the test")
    assert out.data.get("result") == "done", out.text
    assert "at liberty on his parole to the Amazon, is exchanged" in out.text
    assert nash.paroled is None and nash.hull == where


def test_a_french_captor_keeps_the_players_own_person_a_captain_for_the_exchange():
    """The player's person, a captain taken by a French frigate: her captain's order to release
    him is refused by art. 38, in words, and he is her prisoner as before."""
    from tests.test_captive import _struck_to_a_crewed_frigate

    w, enemy = _struck_to_a_crewed_frigate()
    me = C.captive_person(w)
    out = enemy.captain.give("release Captain Bowen on his parole", why="the test")
    assert out.kind == "order.rejected" and "art. 38" in out.text, out.text
    assert "Captain Bowen is not released" in out.text
    assert me.confined_to and not me.paroled and C.captive_of(w) is not None


# -- a game's own captain, by his doctrine --------------------------------------------------------


def test_a_games_own_captain_releases_his_surplus_and_a_prize_master_nobody():
    """`prisoners_released: the surplus when too many to be kept` (James vol. 3, p. 30). A French
    brig-sloop under the game's own captain, a British frigate her prize, a neutral lying to
    within a boat's pull. While her own hold has no prisoners nothing is released: the two
    hundred in the prize are her prize master's, who releases nobody by himself. Sixty taken
    into her own hold by her captain's order are more than a third of her fit men: within the
    minute the surplus go into the neutral on their parole, and a third's worth are held."""
    from freesail.agents import director as D
    from tests.test_crews import hove_to_world

    w = hove_to_world()
    D.set_brief(w, "quiet-passage", source="the test")
    for words in (
        'ship: a brig-sloop "Furet" of France at 49 30.2 N 5 30 W, bound for Brest, '
        "intent: bound for Brest",
        'ship "Furet": order heave to for a watch',
        'ship: a frigate "Nancy" of Britain at 49 30.3 N 5 30 W, bound for Falmouth, '
        "intent: bound for Falmouth",
        'ship "Nancy": order heave to for a watch',
        'ship: a brig "Hoop" of Denmark at 49 30.25 N 5 30.1 W, bound for Falmouth, '
        "intent: bound for Falmouth",
        'ship "Hoop": order heave to for a watch',
    ):
        assert w.world_order(words).data.get("result") == "done", words
    w.run(125)
    furet, nancy = K.station_world(w, "Furet")[1], K.station_world(w, "Nancy")[1]
    assert w.world_order('ship "Nancy": a prize of the Furet').data.get("result") == "done"
    w.run(125)
    held = P.prisoners_of(nancy.ship).count
    assert held > 200 and P.prisoners_of(furet.ship) is None
    assert not kinds(furet.log, "prize.released") and not kinds(nancy.log, "prize.released")
    out = furet.captain.give("take sixty of the prisoners aboard", why="the test")
    assert out.kind == "prize.prisoners_aboard", out.text
    assert P.prisoners_of(furet.ship).count == 60
    w.run(65)
    keep = C._own_fit(furet) // 3
    freed = kinds(furet.log, "prize.released")
    assert len(freed) == 1 and freed[0].data["count"] == 60 - keep, freed
    assert "put aboard the merchant brig, a neutral" in freed[0].text
    assert P.prisoners_of(furet.ship).count == keep
    assert P.prisoners_of(nancy.ship).count == held - 60
    w.run(125)
    assert len(kinds(furet.log, "prize.released")) == 1 and not kinds(nancy.log, "prize.released")
