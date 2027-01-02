# ruff: noqa
"""The player at the officer's post: the coxswain's seat for 3 samples, gone with the launch, its API door comes naming captain: under the budget, or under none? How many samples it is given."""
import base; globals().update({k: v for k, v in vars(base).items() if not k.startswith("__")})
from freesail.agents.seat import seat_player
from tests.test_seat_kept_while_he_is_away import _seated
from tests.test_replies_placed import call
p = folder(); g, ship, _ = _seated(p, ""); w = g.world; w.scenario.director["seats"] = 4; seat = seat_player(w, "officer", door="console"); seat.submit("go to the boat"); [seat.submit(x) for x in ("out oars", "give way")]; g.driver.tick(30); print("ordered:", _order(g, _seat("coxswain", 3)).text[-330:]); seat.submit("come aboard"); g.driver.tick(5); print("hulls", list(w.hulls))
c = GameClient("http://localhost:8000", "captain", http=g.http)
try: print("door:", str(c.station(WEIGHTS, "api").get("words"))[-230:])
except Exception as x: print("door REFUSED:", str(x)[:300]); raise SystemExit
h = ship.agents.get("captain"); print("sits as", h and (h.station.person, h.agent.state))
for i in range(600):
    if h.agent.released: break
    if i % 40 == 0: h.add_word("Well done.", "a word from the officer of the watch")
    g.driver.tick(1)
    if h.open_sample is not None: c.reply(Reply(calls=(call("stand_by", until="eight bells"),)))
print("samples given:", h.agent.samples, "| released", h.agent.released, h.agent.released_reason, "| seats", [(k, s["what"], s.get("admitted"), s.get("samples")) for k, s in director_seats(w).items()], "|", _seat_lines(w)[-2:])
