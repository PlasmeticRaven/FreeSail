"""V33: what the start's form and the settings give a game, by the harbour's own route, and what
each road of a load plays it at. Run from a tree's root; reads and prints, writes in a temporary
folder. `python choices.py [ticks]`"""
import hashlib, sys, tempfile, time
from pathlib import Path
sys.path[:0] = ["tests", "."]
import test_harbour as T
from own_page import PageClient
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import crews as K

N = int(sys.argv[1]) if len(sys.argv) > 1 else 900

def dig(w):
    h = hashlib.sha256(w.log.digest().encode()); n = 0
    for v in w.vessels.vessels:
        log = getattr(v.crew, "log", None)
        if log is not None: h.update(log.digest().encode()); n += 1
    return f"{h.hexdigest()[:10]} {n} logs {len(K.crewed(w))} awake"
def of(w):
    return (*K.settings(w)[:2], K.stationed_always(w))
def rec(w): return w.scenario.to_dict().get("crewed")

tmp = Path(tempfile.mkdtemp(prefix="v33-"))
port = T.Port(tmp)
with PageClient(port.app) as c:
    def begin(**s):
        r = c.post("/api/harbour/start", json={**s, "lose_unsaved": True})
        return port.driver.world if r.status_code == 200 else print("  REFUSED", r.status_code, r.json()["detail"])
    def keep(**k):
        s = c.get("/api/harbour/settings").json()["settings"]; s["game"]["crewed"].update(k)
        r = c.post("/api/harbour/settings", json={"settings": s}); print("settings", k, r.status_code)
    def roads(name):
        p = Path(port.driver.save(name).data["path"]); d = replay.load_file(p)
        print("   played   ", of(port.driver.world), dig(port.driver.world))
        w, rep = replay.load_report(p, ship_factory); print("   by", rep.how, of(w), dig(w))
        for r in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
            w = replay.replay(d, ship_factory, road=r); print("   by", r, of(w), dig(w))
        return p
    SC = {"scenario": "data/scenarios/smack-falmouth.yaml", "seed": 7}
    for name, start in (("nothing", {}), ("cap 6", {"crewed_cap": 6}), ("all", {"crewed_cap": 6, "crewed_range": 9, "crewed_stationed": "always"}), ("cap 0", {"crewed_cap": 0})):
        w = begin(**SC, **start); port.driver.tick(N); print(name, "record", rec(w)); p = roads(name.replace(" ", "-"))
        if name == "nothing": plain = p
    print("odd words")
    for odd in ({"crewed_stationed": "sometimes"}, {"crewed_stationed": " ALWAYS "}, {"crewed_stationed": True}, {"crewed_stationed": ["always"]}, {"crewed_cap": -1}, {"crewed_range": 0}, {"crewed_cap": "x"}):
        w = begin(**SC, **odd); print(odd, w and rec(w))
    keep(cap=5, stationed="always")
    for s in ({}, {"crewed_stationed": ""}, {"crewed_stationed": "by the cap"}, {"crewed_cap": 2}):
        w = begin(**SC, **s); print("  form", s, of(w), rec(w))
    w = begin(load=plain.name); print("  a save opened", of(w), rec(w), w.__dict__.get("crewed_settings"))
    keep(cap=6, range_nm=9)
    w = begin(load=plain.name); port.driver.tick(N); p = roads("played-on")
    p.with_name(p.name + ".checkpoint").exists()
    for f in p.parent.glob("*checkpoint*"):
        if "played-on" in f.name: f.unlink(); print("  checkpoint gone:", f.name)
    keep(cap=None, range_nm=None, stationed="")
    r = c.post("/api/harbour/start", json={"load": p.name, "lose_unsaved": True}); print(r.status_code)
    for l in r.json().get("lines", [r.text]): print("   |", l)
