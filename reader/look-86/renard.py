# ruff: noqa
"""Package 152's scene (tests/test_seat_on_another_ship_replays.py) with other ends of the second: at a
whole minute, between two ticks, the Renard's captain under the director's seat strikes, and then
  order        nothing more;            leave      stands down by its own word in the same reply;
  owner        the owner's order, `unseat: Renard, <the budget's own sentence>`;
  director     the same said by a SEATED director, by its tool;
  reason       the same with an ordinary reason;
  desk         the desk ends the seat as spent (`seats.stand_down_spent`, as after a last word);
  token        leaves by the token in the same reply.
Each by both roads. argv: ends.."""
import json, os, sys, tempfile
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from test_replies_placed import EVERY, answer, first_action, lines, seat
from freesail.agents import Reply, consent, director as D, tools as T
from freesail.agents.agent import captain, officer
from tests.test_director import seat_director
from freesail.agents.fake import Fake, call
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import crews, seats
from freesail.world.orders import director_seats
MODEL = "made-up-model-of-the-renard-3"
def game(end):
    d = Path(tempfile.mkdtemp()); consent.Record(MODEL, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(d / "consent")
    world = first_action(); world.consent_records_dir = str(d / "consent"); world.scenario.director = {"models": [MODEL], "seats": 2, "seats_in_voyage": 4}; D.set_brief(world, "quiet-passage", source="the test")
    world.world_order(f"seat: {MODEL} as captain of Renard for 1 hours", "the director")
    _, renard = crews.station_world(world, "Renard"); cap = seat(renard, captain(EVERY, world=renard), MODEL); key = next(iter(director_seats(world))); seats.taken(world, key, 0)
    off = seat(world, officer(EVERY, world=world), "the fake officer")
    if end in ("director", "director_reason"): seat_director(world, Fake([Reply()], loop=True))
    idle = call("stand_by", until="a notable event"); stand_by = Fake([idle], loop=True); strike = [call("submit_order", text="strike the colours")]
    if end == "leave": strike.append(call("stand_down", note="She is struck."))
    fired, struck, lent = 0, -1, False
    while struck < 0 or world.clock.tick < struck + 20:
        assert world.clock.tick < 3000; world.tick(); t = world.clock.tick
        now = any(x.kind == "action.fired" and x.tick == t for x in world.log.tail(12)); fired += now
        if cap.open_sample is not None and not cap.agent.released:
            if struck < 0 and fired >= 6 and now and t % 60 == 0:
                cap.deliver(Reply(calls=tuple(strike), text="FREESAIL-OPT-OUT" if end == "token" else "")); struck = t
                words = f"unseat: Renard, {seats.budget_words(director_seats(world)[key])}"
                if end == "owner": print("   ", world.world_order(words, "the owner").text[:150])
                if end == "reason": print("   ", world.world_order("unseat: Renard, she has struck and her fight is done", "the director").text[:150])
                if end == "director": print("   ", str(T.call(world, "director", "world_order", {"text": words}))[:170])
                if end == "desk": print("    the desk:", seats.stand_down_spent(world, key))
            elif t % 7 == 0: cap.deliver(Reply(calls=(idle if lent else call("hand_over", note="Fight her by the book, Mr Webster."),))); lent = True
        if t % 11 == 0: answer([(off, stand_by)])
    return world, renard, struck, cap
for end in sys.argv[1:]:
    w, r, s, cap = game(end); print("##", end, "| struck at", s, "released", cap.agent.released_reason[:80], "| seat left", list(director_seats(w)), flush=True); data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        c = replay.replay(json.loads(json.dumps(data)), ship_factory, road=road); a, b = lines(w), lines(c); k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None)
        print("    ", road, "ours", a == b, "hers", lines(c.hulls[r.id]) == lines(r), "director's log", [x.text for x in D.log_of(c).entries] == [x.text for x in D.log_of(w).entries], "" if k is None else (a[k][:2], b[k][:2]), flush=True)
