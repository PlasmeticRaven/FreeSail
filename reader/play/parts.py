"""Reader A's trial: a game played a second at a time, in sevens and in one run, and its saves by both roads.
Run from the top of a tree: python parts.py. It changes nothing; the saves go to a temporary directory."""
import hashlib, json, os, sys, tempfile
from datetime import datetime
from pathlib import Path
sys.path.insert(0, os.getcwd())
import freesail
from freesail.api.session import ship_factory
from freesail.core import replay
from tests.test_clock_fault import ROADS, _comes_home, _goes_across, _held, loaded
from tests.test_between_hulls import _brig_alongside
from tests.test_known_truths import CUTTER, _sea_at

print("tree", Path(freesail.__file__).parents[1])

def brig():
    return _brig_alongside()[0]

def consort():
    """A brig-sloop of ours two cables off in a light air, put there by the game's own orders."""
    w = _sea_at(49.5, -5.5, CUTTER, datetime(1805, 6, 12, 10, 0), crewed={"cap": 2})
    e = w.world_order('ship: a brig-sloop "Harpy" of Britain at 49 30 N 5 29.6 W, bound for Falmouth')
    assert e.data.get("result") == "done", e.text
    assert w.world_order('ship "Harpy": intent bound for Falmouth').data.get("result") == "done"
    return w

ME = lambda s: (lambda w: w.submit(s))
HER = lambda s: (lambda w: w.world_order('ship "Harpy": order ' + s))
def officer(w):
    _held(w.own, "officer of the watch", every=30)
TOW, IN = "tow her with the boat to the NE", "the boat alongside"
# (begin, steps of (order, seconds after it))
SCENES = {
    "old scene, officer held": (brig, [(ME("go to the launch"), 10), (officer, 0), (ME("come alongside"), 200)], True),
    "old scene, nobody held": (brig, [(ME("go to the launch"), 10), (ME("come alongside"), 200)], False),
    "new scene, officer held": (brig, [(ME("go to the launch"), 10), (officer, 0), (ME("pull to the north"), 90), (ME("come alongside"), 400)], True),
    "ours in and out at once": (brig, [(ME("go to the launch"), 10), (ME("come alongside"), 0), (ME("go to the launch"), 3), (ME("come alongside"), 20), (ME("go to the launch"), 200)], False),
    "officer across": (brig, [(lambda w: _goes_across(w), 1500)], True),
    "consort's tow in, once": (consort, [(lambda w: None, 61), (HER("heave to"), 125), (HER(TOW), 120), (HER(IN), 200)], False),
    "consort's tow in and out at once": (consort, [(lambda w: None, 61), (HER("heave to"), 125), (HER(TOW), 120), (HER(IN), 3), (HER(TOW), 130), (HER(IN), 130)], False),
    "consort's boat sent to us and home": (consort, [(lambda w: None, 61), (HER("heave to"), 60), (ME("heave to"), 60), (HER("send the boat to the %s"), 1800)], False),
}

def go(w, n, size):
    while n > 0:
        k = min(n, size); w.run(k); n -= k

def dig(w):
    return {h: (len(x.log), x.log.digest()) for h, x in w.hulls.items()}

def short(d):
    return hashlib.sha256(json.dumps(sorted(d.items())).encode()).hexdigest()[:12]

def state(w):
    s = json.loads(json.dumps(w.save(), default=str))
    return {k: hashlib.sha256(json.dumps(v, sort_keys=True).encode()).hexdigest()[:10] for k, v in s.items()}

def play(begin, steps, size, upto=None, tell=False):
    w = begin()
    for i, (order, n) in enumerate(steps):
        e = order(w)
        if tell and hasattr(e, "text"):
            print("     ", w.clock.tick, e.kind, "|", e.text[:110], "|", str(e.data.get("result", ""))[:20], "| hulls", sorted(map(str, w.hulls)))
        if upto == i:
            return w, n
        go(w, n, size)
    return w, 0

only = sys.argv[1:]
for name, (begin, steps, held) in SCENES.items():
    if only and not any(o in name for o in only):
        continue
    if "%s" in name or "sent to us" in name:
        who = consort().ship.name
        steps = steps[:-1] + [(HER(f"send the boat to the {who}"), 1800)]
    print("==", name)
    games = {k: play(begin, steps, k, tell=(k == 1))[0] for k in (1, 7, 10**6)}
    ds = {k: dig(w) for k, w in games.items()}
    st = {k: state(w) for k, w in games.items()}
    print("   logs  ", {k: short(d) for k, d in ds.items()}, "SAME" if ds[1] == ds[7] == ds[10**6] else "DIFFER", "| tick", games[1].clock.tick, "| hulls", sorted(map(str, ds[1])))
    parts = sorted({k for a in (7, 10**6) for k in st[1] if st[1][k] != st[a].get(k)})
    print("    save, parts unlike between the three:", parts or "none")
    # saves: in the very second of the last order but the end, a second on, 30 on
    last = len(steps) - 1
    with tempfile.TemporaryDirectory() as t:
        for late in (0, 1, 30, 130):
            w, n = play(begin, steps, 10**6, upto=last)
            go(w, late, 10**6)
            data = json.loads(json.dumps(w.save()))
            saved = replay.save_to_file(w, Path(t) / f"c{late}.json")
            at = dig(w)
            out = []
            go(w, 100, 10**6)
            for road in ("checkpoint", *ROADS):
                p = Path(t) / "g.json"; p.write_text(json.dumps(data))
                try:
                    if road == "checkpoint":
                        a, rep = replay.load_report(saved, ship_factory)
                        assert rep.how == "checkpoint", (rep.how, rep.words)
                    else:
                        a = loaded(p, road)
                except BaseException as x:
                    out.append(f"{road}: {type(x).__name__} {str(x)[:160]}"); continue
                ok = dig(a) == at
                word = "same" if ok else "PARTS " + str([h for h in set(at) | set(dig(a)) if at.get(h) != dig(a).get(h)])
                if not held:
                    go(a, 100, 1)
                    word += ", 100 s on " + ("same" if dig(a) == dig(w) else "PARTS " + str([h for h in set(dig(w)) | set(dig(a)) if dig(w).get(h) != dig(a).get(h)]))
                out.append(f"{road}: {word}")
            print(f"    save {late:>3} s after the last order |", " | ".join(out))
    sys.stdout.flush()
