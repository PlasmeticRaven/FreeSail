# ruff: noqa
"""`make <dir>` (on the trunk's build or this one): a game with director's seats, saved by the
driver; `open <dir>`: opened by the checkpoint, by the transcript and by the acts."""
import sys, json, hashlib
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / "tests"))
what, where = sys.argv[1], Path(sys.argv[2])
from test_agent_api import WEIGHTS, Game, _door, _granted, _reply
from freesail.agents import director as D
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.orders import director_seats
def sig(w):
    return dict(log=w.log.digest()[:16], tick=w.clock.tick, seats=json.dumps(director_seats(w), sort_keys=True),
        made=w.director_seats_made, again=getattr(w, "director_seats_again", None), book=json.dumps(getattr(w, "director_seats_ended", None) or {}, sort_keys=True),
        dlog=hashlib.sha256("\n".join(e.text for e in D.log_of(w).entries).encode()).hexdigest()[:12], ndlog=len(D.log_of(w).entries), inputs=len(w.inputs))
if what == "make":
    where.mkdir(parents=True, exist_ok=True)
    g = Game(where); _granted(g, WEIGHTS, seats=3); g.world.scenario.director["seats_in_voyage"] = 9
    g.world.consent_records_dir = str(g.records)
    o = lambda t: print("  ", g.world.world_order(t, "the director").text[:200])
    def stand(st, key, n):
        for _ in range(n):
            _reply(g, st, key, "", ("stand_by", {"until": "ten minutes"})); g.driver.tick(600)
    o(f"seat: {WEIGHTS} as officer for 10 samples"); a = _door(g, "officer", WEIGHTS); stand("officer", a["key"], 2)
    if "twice" in sys.argv:  # dropped and come again within the minute, twice
        for _ in range(2):
            g.http.post("/api/agents/officer/release", json={"reason": "the door closed", "key": a["key"]}); g.driver.tick(5)
            a = _door(g, "officer", WEIGHTS); print("  ", a["words"][-110:]); stand("officer", a["key"], 1)
    g.http.post("/api/agents/officer/release", json={"reason": "the door closed", "key": a["key"]}); g.driver.tick(0 if "now" in sys.argv else 120)
    o(f"seat: {WEIGHTS} as lookout for 2 hours"); b = _door(g, "lookout", WEIGHTS); g.driver.tick(300)
    o(f"seat: {WEIGHTS} as watcher for 5 samples via codex"); g.driver.tick(60)
    if "again" in sys.argv:
        o("seat again: watcher"); o("seat again: officer of the watch"); "atonce" in sys.argv or g.driver.tick(60)
        o("seat again: watcher"); c = _door(g, "officer", WEIGHTS); print("  ", c["words"][-120:]); stand("officer", c["key"], 2)
        g.http.post("/api/agents/officer/release", json={"reason": "the door closed", "key": c["key"]}); g.driver.tick(120)
    s = g.driver.save("seats"); print(s.kind, s.text[:160])
    (where / "path").write_text(s.data["path"]); (where / "sig").write_text(json.dumps(sig(g.world)))
    (where / "plain.json").write_text(json.dumps(g.world.save()))
else:
    want = json.loads((where / "sig").read_text())
    print("the save :", want)
    def show(name, w, how=""):
        got = sig(w); diff = {k: (want.get(k), got[k]) for k in got if got[k] != want.get(k)}
        print(f"{name:12}{how:14}", "SAME" if not diff else f"DIFFERS {diff}")
        return w
    p = Path((where / "path").read_text())
    try:
        w, r = replay.load_report(p, ship_factory); show("load_report", w, r.how)
        print("   ", " ".join(r.words)[:400])
        print("   lines:", D.budget_words(w)[:500])
        for t in ("seat again: officer of the watch", "seat again: watcher"): print("   ", w.world_order(t, "the director").text[:260])
        w.run(600)
    except Exception as e: print("load_report", type(e).__name__, str(e)[:500])
    data = json.loads((where / "plain.json").read_text())
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        try: show(road, replay.replay(data, ship_factory, road=road))
        except Exception as e: print(road, type(e).__name__, str(e)[:500])
