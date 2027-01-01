"""Package 153, group G: the world's ships and what they say (carried faults 527 and 533, met in
the owner's two long games of December 2026)."""

from __future__ import annotations

import pytest

from freesail.crew.muster import name_lists
from tests.test_knowledge import world_at


def _met(description: str, nation: str, intent: str = ""):
    w = world_at({"lat_deg": 49.5, "lon_deg": -5.5})
    w.submit("heave to")
    e = w.world_order(
        f'ship: a {description} "X" of {nation} at 49 30.3 N 5 30 W, bound for Falmouth', "t"
    )
    assert e.data["result"] == "done", e.text
    assert w.world_order(f'ship "X": intent {intent or "bound for Falmouth"}', "t").data["result"]
    w.run(61)
    return w, w.vessels.find("X")


@pytest.mark.parametrize(
    ("description", "nation", "names"),
    [
        ("corvette", "Britain", "english"),
        ("corvette", "France", "french"),
        ("corvette", "Spain", "spanish"),
        ("merchant brig", "Britain", "english"),
        ("merchant brig", "the United States", "american"),
        ("merchant brig", "Portugal", "american"),  # no list of its own: the file's names
    ],
)
def test_truth_7_1174_a_ship_put_on_the_sea_is_manned_by_her_nations_people(
    description, nation, names
):
    """Truth 7-1174: and not by those her type's file is written for."""
    _w, x = _met(description, nation)
    assert x.crew is not None
    # a named person goes by the last word of the surname drawn ("Le Goff", Captain Goff)
    surnames = tuple(f" {n.split()[-1]}" for n in name_lists()[names][1])
    hers = [p.name for p in x.crew.people.people]
    assert len(hers) > 3 and not [n for n in hers if not n.endswith(surnames)], hers


def test_the_scenarios_own_ship_keeps_the_names_of_her_file():
    w = world_at()
    assert w.people.captain.name == "Captain Bowen"


def test_truth_7_1175_a_trader_hailed_says_the_voyage_her_captain_is_on():
    """Truth 7-1175: by the ports of his intent, and not by the goal she was put on the sea with."""
    w, x = _met("merchant brig", "Britain", "trade 60 tons of wine from Brest to Plymouth")
    assert x.goal != "bound for Plymouth"
    assert "For Plymouth" in w.submit("hail her: where bound?").text
    said = w.submit("hail her: what ship is that?").text
    assert "from Brest for Plymouth" in said and "Falmouth" not in said


@pytest.mark.parametrize(
    ("nation", "date", "says"),
    [
        ("Britain", (1805, 6, 10), "On the King's service; that is my business."),
        ("France", (1805, 6, 10), "On the Emperor's service; that is my business."),
        ("France", (1803, 6, 10), "On the Republic's service; that is my business."),
        ("the United States", (1805, 6, 10), "On the United States' service; that is my business."),
    ],
)
def test_a_man_of_war_hailed_names_the_service_of_her_nation_at_the_date(nation, date, says):
    """Carried fault 557: a French corvette answered "On the King's service"."""
    from datetime import datetime

    from freesail.world.hail import _table, answer_by_table

    w = world_at({"lat_deg": 49.5, "lon_deg": -5.5}, start=datetime(*date, 10, 0))
    e = w.world_order(
        f'ship: a corvette "X" of {nation} at 49 33 N 5 30 W, bound for Falmouth', "t"
    )
    assert e.data["result"] == "done", e.text
    x = w.vessels.find("X")
    assert answer_by_table(w, x, "where bound?") == says
    assert "King" not in answer_by_table(w, x, "what cargo?") or nation == "Britain"
    # every nation that has a navy's word has a service's
    assert set(_table()["navy"]) <= set(_table()["service"])
