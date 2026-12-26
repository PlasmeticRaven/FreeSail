"""The standard cases of people and boats, played by orders alone, there and back
(`docs/dev/StandardCases.md`; the owner's word of 26 December 2026: "we should be able to solve
these things ... at a basic systematic level so that they function in their standard cases").

Each test is one case as a player plays it at the prompt of the `tender` scenario (the frigate
Amazon at anchor, the cutter Raven two cables off): the orders, the time between them, and what
the game says at each step of where everybody is. Nothing is done by the test's hand. What these
hold is the one fact the first playing found untrue in cases 3, 4 and 6: `where is`, `the people`
and `send for` say which ship, or which boat, a person is in, a visitor as one of our own.
"""

from __future__ import annotations

from freesail.ui.server import prepare_game, server_parser


def tender():
    args = server_parser().parse_args(["--scenario", "data/scenarios/tender.yaml"])
    w = prepare_game(args, say=lambda _line: None)
    w.run(300)
    return w


def said(w, words):
    out = w.submit(words)
    return out.text


def until(w, words, wanted, most=3600, step=30):
    """The reading asked every half minute until it says what is wanted; the last answer."""
    for _ in range(most // step):
        answer = said(w, words)
        if wanted in answer:
            return answer
        w.run(step)
    raise AssertionError(f"{words!r} never said {wanted!r}; the last: {answer}")


def test_case_3_an_officer_sent_across_is_said_to_be_where_he_is_and_comes_home():
    """Mr Pearce sent to the Raven in the launch: in the boat, then aboard the Raven, by `where
    is` and by the list; `send for` says he is aboard her and how he is fetched; the boat comes
    home without him; fetched, he is in the boat and then aboard us again. He was "on the
    quarterdeck", ours, throughout."""
    w = tender()
    assert w.submit("send the boat to the Raven with Mr Pearce").kind == "order.accepted"
    w.run(120)
    assert "Mr Pearce, in the boat" in said(w, "where is Mr Pearce")
    assert "Mr Pearce, first lieutenant: in the boat." in said(w, "the people")
    until(w, "where is Mr Pearce", "Mr Pearce, aboard the Raven.")
    # the ship, and not the room he is in aboard her: nobody on our deck can see that
    assert "Mr Pearce, first lieutenant: aboard the Raven." in said(w, "the people")
    sent = w.submit("send for Mr Pearce")
    assert sent.kind == "order.rejected" and "he cannot be sent for from here" in sent.text
    assert "'send the boat to the Raven for Mr Pearce' fetches him" in sent.text
    raven = w.vessels.find("Raven").crew
    with w.as_hull(raven):
        hers = said(w, "the people")
    # as her deck names us: by our name, which a consort has had
    assert "Mr Pearce, first lieutenant of the Amazon, a visitor aboard: on the quarterdeck" in hers
    until(w, "the boat", "the launch at the booms")
    assert "aboard the Raven" in said(w, "where is Mr Pearce")  # she came home without him
    assert w.submit("send the boat to the Raven for Mr Pearce").kind == "order.accepted"
    until(w, "where is Mr Pearce", "Mr Pearce, in the boat")
    until(w, "the boat", "the launch at the booms")
    home = said(w, "where is Mr Pearce")
    assert "aboard the Raven" not in home and "in the boat" not in home, home
    with w.as_hull(raven):
        assert "Mr Pearce" not in said(w, "the people")


def test_case_4_a_visitor_fetched_is_found_listed_and_sent_home():
    """Her master fetched to us in our launch: he is found by `where is`, he is in our list as a
    visitor, `send for` knows him, and his own ship says he is aboard us; sent home, he is in
    her again and in no list of ours. He "came aboard" and then nobody aboard answered to
    him."""
    w = tender()
    # her people are nobody until she has a hull (the first playing's case 4, item 3: not mended
    # here), and a first boat to her to make one would take the half hour in which she drifts
    # out of a boat's pull (its item 8, the ships session's). So she is opened as the harbour's
    # door opens a ship for a station, which is an input of the game and no hand on her people
    from freesail.world import crews

    raven = crews.ship_opened(w, "Raven")[1]
    master = raven.people.captain.name
    assert w.submit(f"send the boat to the Raven for {master}").kind == "order.accepted"
    found = until(w, f"where is {master}", "a visitor aboard")
    assert f"{master}, master of the Raven, a visitor aboard" in found, found
    assert f"{master}, master of the Raven, a visitor aboard:" in said(w, "the people")
    assert "Nobody aboard answers" not in w.submit(f"send for {master}").text
    with w.as_hull(raven):
        assert f"{master}, master: aboard the Amazon" in said(w, "the people")
    until(w, "the boat", "the launch at the booms")
    back = w.submit(f"send the boat to the Raven with {master}")
    assert back.kind == "order.accepted", back.text
    until(w, "the boat", "the launch at the booms")
    assert master not in said(w, "the people")
    with w.as_hull(raven):
        hers = said(w, "the people")
    assert f"{master}, master: in command, on the quarterdeck." in hers, hers


def test_case_1_in_her_own_boat_the_list_says_who_is_in_her_and_who_has_her():
    """The captain gone down into the launch: her list has her coxswain at the yoke lines and
    the captain in the stern sheets, who has her; nobody is "a visitor aboard" his own ship's
    boat, nor on a quarterdeck she has not; and the ship's list says he is away in her."""
    w = tender()
    frigate = w.players
    me = frigate.people.captain.name
    assert w.submit("go to the boat").kind != "order.rejected"
    w.run(5)
    listed = said(w, "the people")
    assert f"{me}: in the stern sheets, and has her." in listed, listed
    assert "at the yoke lines" in listed
    assert "a visitor" not in listed and "quarterdeck" not in listed, listed
    # every mouth that says where he is says the same: `where is`, and `send for` refuses
    found = said(w, f"where is {me}")
    assert f"{me}, in the stern sheets, and has her" in found, found
    assert "a visitor" not in found and "on the deck" not in found
    cox = said(w, "where is the coxswain")
    assert "at the yoke lines" in cox and "quarterdeck" not in cox, cox
    sent = w.submit(f"send for {me}")
    assert sent.kind == "order.rejected" and "Nobody is sent for in a boat" in sent.text
    with w.as_hull(frigate):
        assert f"{me}: away in the Amazon's launch" in said(w, "the people")
        assert f"{me}, away in the Amazon's launch" in said(w, f"where is {me}")


def test_case_8_the_second_man_of_a_post_sent_ashore_comes_home_with_the_boat():
    """`send the boat ashore with Mr Morris`, a plain first errand with nothing refused: he is
    the second of the frigate's master's mates (his id "masters_mate_2"), and the boat's own
    finder asked a reader of WORDS for that id, found nobody, and left him "in the boat" for
    good when she was hoisted in (the play of 7d2556ae). Every officer of a post that has two
    men is sent in turn and is aboard again when the boat is home."""
    from tests.test_ports import FALMOUTH_OUTER, at_anchor_in

    w = at_anchor_in(FALMOUTH_OUTER)
    seconds = [p for p in w.people.people if p.id.rsplit("_", 1)[-1].isdigit()]
    assert any(p.id == "masters_mate_2" for p in seconds), [p.id for p in w.people.people]
    for man in seconds:
        out = w.submit(f"send the boat ashore with {man.name}")
        assert out.kind != "order.rejected", out.text
        w.run(60)
        assert f"{man.name}, in the boat" in said(w, f"where is {man.name}"), man.id
        until(w, "the boat", "at the booms", most=7200)
        home = said(w, f"where is {man.name}")
        assert "in the boat" not in home and "ashore" not in home, (man.id, home)
        assert man.aboard and man.hull == w.players.id, man.id
    assert "in the boat" not in said(w, "the people")


def test_case_3_a_word_to_a_man_aboard_another_ship_says_which_ship():
    """With Mr Pearce aboard the Raven, `tell Mr Pearce to shorten sail` is refused as out of
    hail in words that say he is aboard her: it said "Mr Pearce is on the quarterdeck, and you
    are on the quarterdeck: he is out of hail"."""
    w = tender()
    assert w.submit("send the boat to the Raven with Mr Pearce").kind == "order.accepted"
    until(w, "where is Mr Pearce", "aboard the Raven")
    out = w.submit("tell Mr Pearce to shorten sail")
    assert out.kind == "order.rejected", out.text
    assert "Mr Pearce is aboard the Raven, and you are on the quarterdeck" in out.text, out.text


def test_case_8_a_refused_boat_leaves_everybody_where_he_was():
    """`send the boat ashore with Mr Ward` while the boat is away is refused, and Mr Ward is
    where he was: he was "in the boat" for good, in no boat, and could not be sent for (the
    second playing, case 8: "Two people lost to the ship"). The officer properly sent comes home
    with the boat."""
    from tests.test_ports import FALMOUTH_OUTER, at_anchor_in

    w = at_anchor_in(FALMOUTH_OUTER)
    before = said(w, "where is Mr Ward")
    assert w.submit("send the boat ashore with Mr Pearce").kind != "order.rejected"
    w.run(60)
    refused = w.submit("send the boat ashore with Mr Ward")
    assert refused.kind == "order.rejected" and "away already" in refused.text, refused.text
    assert said(w, "where is Mr Ward") == before
    assert "in the boat" not in before
    # ...and in the ship still, by her own word for him: he is sent for and comes
    sent = w.submit("send for Mr Ward")
    assert sent.kind != "order.rejected" and "Mr Ward" in sent.text, sent.text
    until(w, "the boat", "at the booms", most=7200)
    home = said(w, "where is Mr Pearce")
    assert "in the boat" not in home and "ashore" not in home, home
    assert "in the boat" not in said(w, "the people")


def test_case_5_a_prize_is_one_ship_with_one_company_by_both_decks():
    """The `prize-home` scenario, whose prize is taken before she has a hull. From our deck: the
    prize under Mr Ward with eight men and sixteen prisoners; Mr Ward is found, in her, her prize
    master, and our list says he is away in her. From hers: Mr Ward in command and nobody else,
    her own master a prisoner in her cabin, sixteen prisoners, a prize crew of eight. The first
    playing had Mr Ward on our quarterdeck and not in her, "Commanding: Mr Winslow,
    prize-master", "no prisoners" by her reading and sixteen by ours."""
    args = server_parser().parse_args(["--scenario", "data/scenarios/prize-home.yaml"])
    w = prepare_game(args, say=lambda _line: None)
    ours = until(w, "the prize", "taken, under Mr Ward", most=600)
    assert "a prize crew of eight and 16 prisoners" in ours, ours
    found = said(w, "where is Mr Ward")
    assert "Mr Ward, prize master of the Deux Frères, aboard her, on the quarterdeck" in found
    assert "Mr Ward, master's mate: away in the Deux Frères, her prize master." in said(
        w, "the people"
    )
    assert "no prisoners" in said(w, "the prisoners")  # none in OUR hold
    prize = w.vessels.find("Deux Frères").crew
    assert prize is not None
    with w.as_hull(prize):
        people = said(w, "the people")
        prisoners = said(w, "the prisoners")
        crew = said(w, "the prize crew")
        ship = said(w, "the ship")
    assert "Mr Ward, master's mate: in command, on the quarterdeck." in people, people
    assert "Mr Winslow, master: in the cabin." in people, people
    assert people.count("in command") == 1
    assert "16 prisoners, confined below" in prisoners and "Mr Winslow in the cabin" in prisoners
    assert "a prize crew of eight of the Amazon's" in crew and "under Mr Ward" in crew
    assert "Commanding: Mr Ward, prize-master" in ship, ship
    registry = w.registry
    assert len([p for p in registry.persons() if p.name == "Mr Ward"]) == 1
    # more men are hers to have from her captor (the lead's ruling of 26 December): the order is
    # not refused as another ship's to man, nor by the Admiralty's-order rule, which stands for
    # a consort; under way it says what the boat wants
    more = w.submit("transfer Mr Russell and six hands to the Deux Frères")
    assert "not yours to man" not in more.text and "Admiralty" not in more.text, more.text
    assert "heave to or come to an anchor before the boat is hoisted out" in more.text, more.text


def test_case_11_a_prize_crew_of_nobody_is_refused_in_words_and_sent_when_hands_are_free():
    """Carried fault 490 (the second playing, case 11: "Mr Pearce and 0 hands", and the prize was
    retaken two hours on). With every fit seaman at work, `take possession of her` is refused in
    words that say why and what to do, and nothing is taken; the work done, the same order sends
    a prize master and men. The hands are put to work here by the test's hand on the muster (the
    playing met it with all hands splicing after the action), and freed the same way."""
    from freesail.world import prizes as P
    from tests.test_prizes import _struck_brig

    w, brig, _hull = _struck_brig()
    crew = w.ship.extra["crew"]
    busy = [s for s in crew.sailors if s.fit and s.at is None]
    for s in busy:
        s.at = "the splicing"
    out = w.submit("take possession of her")
    assert out.kind == "order.rejected", out.text
    assert "No hands can be spared for a prize crew this minute" in out.text
    assert "give the order again when the work in hand is done" in out.text
    assert not P.is_prize(brig)
    for s in busy:
        s.at = None
    out = w.submit("take possession of her")
    assert out.kind == "prize.taken", out.text
    assert P.record_of(brig)["crew"] >= 1


def test_case_7_ashore_to_a_place_there_and_aboard_again():
    """At anchor in Falmouth's outer road: `go ashore` takes the captain off in the boat and
    lands him on the quay; he walks to the tavern and back; `come aboard` sends the boat for him;
    he is aboard his own ship again and said to be so by every mouth on the way."""
    from tests.test_ports import FALMOUTH_OUTER, at_anchor_in

    w = at_anchor_in(FALMOUTH_OUTER)
    me = w.people.captain
    assert w.submit("go ashore").kind != "order.rejected"
    until(w, "where am i", "ashore at Falmouth", most=3600)
    assert not me.aboard and me.port == "falmouth" and me.ashore_at == "quay"
    assert "went to the tavern" in said(w, "go to the tavern")
    assert "the tavern" in said(w, "where am i")
    assert "went to the quay" in said(w, "go to the quay")
    # the launch that landed him is still pulling home, and `come aboard` is refused until she is
    # there ("wait for her at the quay": carried fault 494, not mended here); he waits, as a
    # player must
    for _ in range(60):
        called = w.submit("come aboard")
        if called.kind != "order.rejected":
            break
        assert "wait for her at the quay" in called.text, called.text
        w.run(60)
    assert called.kind != "order.rejected", called.text
    for _ in range(240):
        if me.aboard:
            break
        w.run(30)
    assert me.aboard and me.hull == w.players.id
    here = said(w, "where am i")
    assert "ashore" not in here and "in the boat" not in here, here
    assert "the launch at the booms" in until(w, "the boat", "at the booms", most=3600)


def test_no_file_but_the_mover_writes_a_person_out_of_the_port_dealings_by_hand():
    """A source-reading guard for H2's first part: `freesail/world/dealings.py` moves a person
    by the mover's functions (`put_in_the_boat`, `put_ashore`, `put_home`, `put_back`,
    `put_aboard`) and writes his hull, his being aboard and his place ashore nowhere by hand. The
    one hand left is named: the boat's people stood on the quay while her errand is done, and
    put in her again (`where` alone, two lines), which is the next part's."""
    import re
    from pathlib import Path

    text = Path("freesail/world/dealings.py").read_text(encoding="utf-8")
    by_hand = re.findall(
        r"^\s*(?:p|person)\.(?:aboard|hull|ashore_at)\b[^=\n]*=[^=].*$", text, flags=re.M
    )
    assert by_hand == [], by_hand
    where = re.findall(r"^\s*(?:p|person)\.where\b[^=\n]*=[^=].*$", text, flags=re.M)
    assert sorted(w.strip() for w in where) == ['p.where = "boat"', 'p.where = "shore"'], where


def test_case_5_men_sent_into_a_prize_are_of_her_and_come_home_when_she_ends():
    """A person moved for good, there and back (player A's play of 15e2cee1, must 1). In
    `tender`, at anchor, a French brig brought to an anchor a cable off and made our prize by
    the director's form: `transfer Mr Russell and six hands to the Fly` sends them by the launch;
    he is in her list and gone from ours, and our deck says where he is; `burn the prize`
    brings him home with her prize master and her hands, ours again and no visitor, the muster
    whole. He came home "third lieutenant of the Fly, a visitor aboard: in the hold"."""
    w = tender()
    here = w.position

    def dm(x, pos, neg):
        return f"{int(abs(x))} {(abs(x) - int(abs(x))) * 60:.2f} {pos if x >= 0 else neg}"

    place = f"{dm(here.lat_deg + 0.002, 'N', 'S')} {dm(here.lon_deg, 'E', 'W')}"
    for words in (
        f'ship: a brig "Fly" of France at {place}, bound for Torbay, intent: bound for Torbay',
        'ship "Fly": order come to an anchor',
    ):
        assert w.world_order(words).data.get("result") == "done", words
    w.run(600)
    whole = len(w.ship.extra["crew"].sailors)
    assert w.world_order('ship "Fly": a prize of the Amazon').data.get("result") == "done"
    w.run(120)
    sent = w.submit("transfer Mr Russell and six hands to the Fly")
    assert sent.kind == "company.transfer", sent.text
    found = until(w, "where is Mr Russell", "sent into the Fly", most=2400)
    assert "Mr Russell, sent into the Fly, aboard her" in found, found
    assert "Mr Russell, third lieutenant: away in the Fly." in said(w, "the people")
    fly = w.vessels.find("Fly").crew
    with w.as_hull(fly):
        hers = said(w, "the people")
    assert "Mr Russell, third lieutenant: on the quarterdeck." in hers, hers
    assert "Mr Ward, master's mate:" in hers
    until(w, "the boat", "the launch at the booms", most=2400)
    burnt = w.submit("burn the prize")
    assert burnt.kind == "prize.burnt", burnt.text
    w.run(60)
    home = said(w, "where is Mr Russell")
    assert "Mr Russell, on the deck" in home and "visitor" not in home, home
    russell = next(p for p in w.registry.persons() if p.name == "Mr Russell")
    assert russell.home == w.players.id == russell.hull and not russell.confined_to
    listed = said(w, "the people")
    assert "Mr Russell, third lieutenant: on the deck." in listed
    assert "away in the Fly" not in listed and "a visitor aboard" not in listed, listed
    assert len(w.ship.extra["crew"].sailors) == whole
