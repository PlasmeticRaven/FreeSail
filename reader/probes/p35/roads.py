"""V35: the three numbers given at a start and at a save's opening, a stand-in captain on a ship out of
the range, and every road of a load: the numbers, each hull's log, who is awake, where each ship is.
Reads and prints; run from a tree's root."""
import json, sys, tempfile
from pathlib import Path
sys.path[:0] = ["tests", "."]
import test_harbour as T
from own_page import PageClient
from freesail.agents import Harness, SamplingPolicy
from freesail.agents.agent import captain
from freesail.agents.fake import captain_of_the_ship
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import crews as K
def look(w):
    return {"set": (*K.settings(w)[:2], K.stationed_always(w)), "logs": {i: h.log.digest()[:8] for i, h in sorted(w.hulls.items())},
            "awake": sorted(str(v.id) for v in K.crewed(w)), "at": {str(v.id): (v.position.lat_deg, v.position.lon_deg) for v in w.vessels.vessels if v.position}}
port = T.Port(Path(tempfile.mkdtemp(prefix="v35-")))
SCN = """name: A small sea
seed: 7
start: 1805-06-12T05:00
position: {lat_deg: 49.7, lon_deg: -5.3}
region: channel-west
nation: britain
ship: {file: data/ships/cutter.yaml, heading_deg: 0}
wind: {from_deg: 270, speed_kn: 12, gustiness: 0.0, variability: 0.0}
ships:
  - {id: near, description: polacre, name: Near, nation: spain, position: 49 44.5 N 5 18 W, goal: "bound from the Lizard for the Eddystone", intent: "bound for Falmouth", colours: shown}
  - {id: far, description: schooner, name: Far, nation: britain, position: 49 54 N 5 17.4 W, goal: "bound from the Lizard for the Eddystone", intent: "bound for Falmouth"}
"""
port.place.mkdir(parents=True, exist_ok=True); (port.place / "sea.yaml").write_text(SCN, encoding="utf-8")
SC = {"scenario": str(port.place / "sea.yaml")}
bad = 0
with PageClient(port.app) as c:
    def begin(**s):
        r = c.post("/api/harbour/start", json={**s, "lose_unsaved": True}); assert r.status_code == 200, r.text
        return r.json()["lines"]
    def seat():
        w = port.driver.world; _, hull = K.station_world(w, "Far")
        h = Harness(hull, captain(SamplingPolicy.in_lockstep(600, "urgent"), world=hull), captain_of_the_ship(["set the royals"])); h.model_name, h.door = "stand-in", "mcp"; h.start()
    def save(n):
        global bad
        w = port.driver.world; was = look(w); p = Path(port.driver.save(n).data["path"]); d = replay.load_file(p)
        print(f"{n}: {was['set']} awake {was['awake']} hulls {list(was['logs'])} inputs {[(e['tick'], e['crewed_settings']) for e in w.inputs if 'crewed_settings' in e]} rec {w.scenario.to_dict().get('crewed')}")
        for road in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS):
            g = replay.load_report(p, ship_factory)[0] if road == "checkpoint" else replay.replay(d, ship_factory, road=road)
            now = look(g); diff = [k for k in was if was[k] != now[k]]; bad += bool(diff)
            print("   ", road, "as played" if not diff else f"DIFFERS in {diff}: {[(was[k], now[k]) for k in diff if k != 'at']}", flush=True)
        return p
    A = {"crewed_cap": 6, "crewed_range": 9, "crewed_stationed": "always"}
    for n, s in (("plain", {}), ("always", {"crewed_stationed": "always"}), ("all", A)):
        begin(**SC, **s); port.driver.tick(40); seat(); port.driver.tick(260); p = save(n)
        if n == "plain": plain = p
        if n == "always": alw = p
    for n, frm, s in (("plain-then-always", plain, {"crewed_stationed": "always"}), ("plain-then-all", plain, A), ("plain-then-none-awake", plain, {"crewed_cap": 0}),
                      ("always-then-by-the-cap", alw, {"crewed_stationed": "by the cap"}), ("always-then-nothing", alw, {}), ("always-then-cap", alw, {"crewed_cap": 2})):
        begin(load=frm.name, **s); port.driver.tick(400); q = save(n)
        (q.parent / f"{n}.checkpoint").unlink(); print("    loader:", [l[:200] for l in begin(load=q.name)[1:] if "parted" in l or "crewed" in l])
print("differing roads:", bad)
