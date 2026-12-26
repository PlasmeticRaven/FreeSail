"""Carried fault 493: another game begun from the harbour asks before the running one is lost.

Found by the standard cases' player at the harbour's page (case 20): "Beginning another game
from the harbour throws the running one away, eighteen minutes past its save, without a word.
*End the game* is meant to warn; *begin* did not."

The mend is the question *end the game* already asks, at the other place where a game in play
is let go (`Harbour.start`): `Driver.unsaved()` says in words what would be lost, and the start
is refused with them until the page sends `lose_unsaved`. On the page the begin panel and the
start form show the words and a second button, as *end the game* has.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_harbour import (  # noqa: E402
    Port,
    browser_page,  # noqa: F401
    client,  # noqa: F401
    port,  # noqa: F401
)

from freesail.ui.harbour import BEGIN_ALL_THE_SAME_WORDS  # noqa: E402

FIRST = {"scenario": "data/scenarios/tender.yaml"}
OTHER = {"scenario": "data/scenarios/encounter.yaml"}


def test_another_game_is_begun_over_one_played_past_its_save_only_on_the_players_word(
    port: Port,  # noqa: F811
    client,  # noqa: F811
):
    """The road as a player takes it: a game begun and played; another asked for: refused with
    the words of what would be lost, and the game in play untouched; asked again with the
    second button's word: the first is gone and the second runs."""
    assert client.post("/api/harbour/start", json=FIRST).status_code == 200
    first = port.driver.world
    port.driver.tick(18 * 60)
    asked = client.post("/api/harbour/start", json=OTHER)
    assert asked.status_code == 409
    said = asked.json()["detail"]
    assert said.startswith("This game has not been saved; what has passed in it, to ")
    assert said.endswith(f"is lost if it is ended. {BEGIN_ALL_THE_SAME_WORDS}")
    assert port.driver.world is first and first.clock.tick == 18 * 60 and port.harbour.games == 1
    begun = client.post("/api/harbour/start", json=OTHER | {"lose_unsaved": True})
    assert begun.status_code == 200, begun.text
    assert port.driver.world is not first and port.driver.world.clock.tick == 0
    assert port.harbour.games == 2 and port.harbour.game["scenario"] == OTHER["scenario"]


def test_a_game_with_nothing_unsaved_begins_another_without_being_asked(
    port: Port,  # noqa: F811
    client,  # noqa: F811
):
    """Nothing played since it was begun, and then saved and nothing played since: each lets
    another game begin at the first asking. Played on after the save, it asks, and says since
    when; a save taken up over it asks the same."""
    assert client.post("/api/harbour/start", json=FIRST).status_code == 200
    assert client.post("/api/harbour/start", json=OTHER).status_code == 200  # nothing played
    port.driver.tick(120)
    kept = port.driver.save("kept-before-another")
    assert kept.kind == "driver.saved", kept.text
    assert client.post("/api/harbour/start", json=FIRST).status_code == 200  # saved, not played on
    port.driver.tick(60)
    saved = port.driver.save("kept-again")
    port.driver.tick(60)
    asked = client.post("/api/harbour/start", json={"load": Path(saved.data["path"]).name})
    assert asked.status_code == 409
    assert asked.json()["detail"].startswith("This game was last saved at ")
    assert BEGIN_ALL_THE_SAME_WORDS in asked.json()["detail"]
    assert port.driver.world.clock.tick == 120


def test_a_start_that_would_be_refused_anyway_is_asked_nothing_first_and_no_game_none(
    port: Port,  # noqa: F811
    client,  # noqa: F811
):
    """With no game in play there is nothing to lose and nothing is asked; and a start with
    nothing chosen is told that, as before, whatever is in play."""
    assert client.post("/api/harbour/start", json=FIRST).status_code == 200
    port.driver.tick(60)
    nothing = client.post("/api/harbour/start", json={})
    assert nothing.status_code != 200 and "Choose a scenario" in nothing.json()["detail"]
    assert client.post("/api/harbour/end", json={"lose_unsaved": True}).status_code == 200
    assert client.post("/api/harbour/start", json=OTHER).status_code == 200


def test_in_the_browser_the_begin_panel_and_the_start_form_ask_with_a_second_button(
    browser_page,  # noqa: F811
):
    """At the page, as the standard cases' player met it: a game in play, played past its start;
    the begin panel's button for another game shows the words and a second button, and the game
    in play is untouched; the start form on the games' page does the same with its own second
    button, and that button begins the other game."""
    pg, live, port, errors = browser_page  # noqa: F811
    port.harbour.start(FIRST)
    first = port.driver.world
    port.driver.tick(18 * 60)
    pg.goto(live.url + "/harbour")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    pg.click("nav.tabs button[data-tab=begin]")
    assert not pg.is_visible("#btn-b-sure")
    pg.click("#btn-b-first")
    pg.wait_for_selector("#btn-b-sure:not([hidden])", timeout=20_000)
    said = pg.inner_text("#b-words")
    assert said.startswith("This game has not been saved; what has passed in it, to ")
    assert said.endswith(f"is lost if it is ended. {BEGIN_ALL_THE_SAME_WORDS}")
    assert port.driver.world is first and first.clock.tick == 18 * 60
    # the start form, on the page of all the games
    pg.click("#btn-b-all")
    assert pg.is_visible("#start-form") and not pg.is_visible("#btn-start-sure")
    pg.click("#btn-start")
    pg.wait_for_selector("#btn-start-sure:not([hidden])", timeout=20_000)
    assert pg.inner_text("#start-words").endswith(BEGIN_ALL_THE_SAME_WORDS)
    assert port.driver.world is first and port.harbour.games == 1
    pg.click("#btn-start-sure")
    pg.wait_for_function(
        "!document.getElementById('start-words').classList.contains('refusal')", timeout=60_000
    )
    assert port.driver.world is not first and port.harbour.games == 2
    assert not pg.is_visible("#btn-start-sure")
    assert errors == []


def test_help_at_the_pages_order_line_names_the_library(port: Port):  # noqa: F811
    """Carried fault 494, its page part: `help` typed at the page's order line was refused as
    no order of the ship's ("'help' is not an order this ship understands ..."), and no refusal
    named the library, which is the page's help. It is answered now, as the driver's own
    queries are, and nothing is written to the game's log or its inputs."""
    from freesail.ui.server import PAGE_HELP_WORDS

    port.harbour.start(FIRST)
    world = port.driver.world
    before = len(world.log), len(world.inputs)
    for typed in ("help", "  HELP "):
        said = port.driver.submit(typed)
        assert said.kind == "query.help" and said.text == PAGE_HELP_WORDS, said.text
    assert "library button" in PAGE_HELP_WORDS and "'library'" in PAGE_HELP_WORDS
    assert (len(world.log), len(world.inputs)) == before
    # and a word that is no order is still refused as one
    assert "not an order this ship understands" in port.driver.submit("helpp").text
