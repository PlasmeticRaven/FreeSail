"""No other site may show the game in a frame (carried fault 397).

Another site could show the harbour unseen over a page of its own, and lead a player to press
the game's buttons thinking them that site's: three presses ended a game that wasn't saved, and
three asked for a model's door. The browser forbids it where the answer says so.
"""

from __future__ import annotations

import socket

from own_page import PageClient
from test_console import make_console

from freesail.core.world import Scenario, World
from freesail.ui.server import CLIENT_DIR, Driver, create_app


def _fails() -> None:
    raise RuntimeError("an error of the game's own, for this test")


def test_every_answer_of_both_servers_lets_no_other_site_show_it_in_a_frame(tmp_path):
    """The game's server and the console's doors: each page, a reading, a redirect, a page that is
    not there, a wrong request, the guard's refusals, and an error of the game's own, which the web
    framework answers from outside the guard. Each has the phrase, once."""
    game = create_app(Driver(World(seed=1805, scenario=Scenario())), saves_dir=tmp_path / "saves")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    con, _out = make_console()
    server = con.serve_agents(
        port, records_dir=str(tmp_path / "consent"), saves_dir=str(tmp_path / "saves")
    )
    elsewhere, no_mark = {"host": "elsewhere.invalid"}, {"x-freesail-page": ""}
    everywhere = [
        ("GET", "/none", {}, 404),
        ("GET", "/api/agents", {}, 200),
        ("GET", "/api/agents/", {}, 307),
        ("DELETE", "/api/agents", {}, 405),
        ("GET", "/api/agents", elsewhere, 403),
        ("GET", "/fails", {}, 500),
    ]
    pages = ["/", "/harbour", *(f"/client/{p.name}" for p in sorted(CLIENT_DIR.glob("*.html")))]
    assert {"/client/library.html", "/client/painter.html"} <= set(pages)
    the_game_s = [
        *(("GET", path, {}, 200) for path in pages),
        ("HEAD", "/client/painter.html", {}, 200),
        ("GET", "/api/state", {}, 200),
        ("GET", "/client/none.js", {}, 404),
        ("POST", "/api/order", {}, 422),
        ("POST", "/api/order", no_mark, 403),
    ]
    try:
        for app, asked in ((game, [*the_game_s, *everywhere]), (server.config.app, everywhere)):
            app.add_api_route("/fails", _fails)
            with PageClient(app, raise_server_exceptions=False, follow_redirects=False) as client:
                for method, path, headers, status in asked:
                    r = client.request(method, path, headers=headers)
                    says = r.headers.get_list("content-security-policy")
                    assert (r.status_code, says) == (status, ["frame-ancestors 'none'"]), (
                        app.title,
                        method,
                        path,
                    )
    finally:
        server.should_exit = True
        con.close()
