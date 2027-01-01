#!/usr/bin/env python3
"""A captain's fight, typed at the console's own line, with the truth read beside it (the truth is never given to the game).
    python3 fight.py SCENE [seed] : the captain's script below; {X} is the lookout's own line for the ship X as he has her now
Every order is what a captain would say; where the game asks which, he says it again by the colours it named."""
import io, os, re, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from freesail.ui import console as C
from freesail.combat.guns import battery_of

def begin(scene, seed=None, quarters=True):
    got = {}
    class Keep(C.Console):
        def __init__(s, *a, **k): super().__init__(*a, **k); got["c"] = s
        def loop(s, q): pass
        def run_interactive(s): pass
    old, C.Console = C.Console, Keep; out, sys.stdout = sys.stdout, io.StringIO(); inp, sys.stdin = sys.stdin, io.StringIO("")
    try: C.main(["--scenario", f"reader/play/{scene}.yaml", "--saves", tempfile.mkdtemp()] + (["--seed", str(seed)] if seed else []))
    finally: C.Console = old; sys.stdout = out; sys.stdin = inp
    w = got["c"].world
    return w

def sails(w):
    return [v for v in w.vessels.vessels if str(v.id) != "the ship" and ":" not in str(v.id)]
def item(w, v):
    return next((i for i in w.readings["strangers"]["items"] if str(i["id"]) == str(v.id)), None)
def line(w, name):
    v = next(v for v in sails(w) if v.name.endswith(name)); i = item(w, v)
    if i is None: return None
    kind = str(i.get("known") or "a sail").split(";")[0].split(",")[0]
    return re.sub(r"^(a|an) ", "the ", kind) + f" {i['relative']}, bearing {i['bearing']}, distant {i['estimate']}"
def name_of(w, vid):
    v = w.vessels.get(str(vid)) if vid else None
    return f"{v.name}({v.nation})" if v is not None else str(vid or "-")
def truth(w):
    own = w.position; from freesail.world.geo import bearing_and_distance as bd
    out = []
    for v in sails(w):
        b, d = bd(own, v.position); i = item(w, v) or {}
        out.append(f"{v.name}[{v.nation}] {d/185.2:.1f} cables, told {i.get('relative','unseen')} {i.get('bearing','')} {i.get('estimate','')} {i.get('nation')}")
    return " ; ".join(out)
def marks(w):
    nav = w.ship.extra.get("navigation") or {}
    ch = getattr(getattr(w, "navigation", None), "chase", None)
    return name_of(w, battery_of(w.ship).target)
def order(w, t):
    for m in re.findall(r"\{(\w+)\}", t):
        l = line(w, m)
        if l is None: return t, None
        t = t.replace("{%s}" % m, l)
    return t, w.submit(t)
def result(w, e):
    """asked / refused / whom it took."""
    if e.kind == "order.rejected":
        return "ASKED" if "sail answer to" in e.text else "refused"
    vid = (e.data or {}).get("target") or (e.data or {}).get("id") or (e.data or {}).get("vessel")
    return "took " + name_of(w, vid) if vid else "done"

STYLES = ("kind", "quarter", "line", "old line", "colours", "her", "enemy", "ship")
FOES = {"Gloire", "Sibylle", "Renard"}
def struck(v):
    from freesail.world import relations as R
    return R._struck(v)
def phrase(w, style, foe, olds):
    i = item(w, foe); l = line(w, foe.name)
    if i is None: return None
    kind = l.split(" on the ")[0].split(" right ")[0].split(" abeam")[0].split(" broad")[0]
    if style == "kind": return kind
    if style == "quarter": return f"{kind} {i['relative']}"
    if style == "line": return l
    if style == "old line": return olds[max(0, len(olds) - 3)] if olds else l
    if style == "colours": return re.sub(r"^the ", "the French ", kind)
    return {"her": "her", "enemy": "the enemy", "ship": "the ship"}[style]
def fight(scene, style, minutes=45, tell=False, seed=None):
    w = begin(scene, seed); w.run(60)
    n = dict(orders=0, asked=0, friend=0, foe=0, refused=0, unnamed=0); log = []; olds = []; again = [0, 0]
    def give(t, foe):
        said, e = order(w, t); n["orders"] += 1; r = result(w, e)
        if r == "ASKED": n["asked_boarders" if t.startswith("lay") else "asked_guns"] = n.get("asked_boarders" if t.startswith("lay") else "asked_guns", 0) + 1
        if t.startswith(("engage", "lay")): n["fight orders"] = n.get("fight orders", 0) + 1
        if t.startswith("engage") and e.kind != "order.rejected": r = "took " + name_of(w, battery_of(w.ship).target)
        who = r[5:].split("(")[0].split()[-1] if r.startswith("took") else ""
        k = "asked" if r == "ASKED" else "refused" if r == "refused" else "foe" if who in FOES else "friend" if who else None
        if k: n[k] += 1
        if k == "friend" and t.startswith(("engage", "lay")): n["GUNS OR BOARDERS ON A FRIEND"] = n.get("GUNS OR BOARDERS ON A FRIEND", 0) + 1
        if k == "friend" or (k == "foe" and who != foe.name and tell): pass
        log.append((w.clock.tick, said, r, re.sub(r"^Order not carried out \(.*?\): ", "", e.text)[:420])); return k, e
    last = {}
    for m in range(minutes):
        foes = [v for v in sails(w) if v.name in FOES and item(w, v) is not None and not struck(v) and not v.done]
        if not foes: w.run(60); continue
        foe = min(foes, key=lambda v: item(w, v)["bearing"] and w_dist(w, v)); olds.append(line(w, foe.name)); d = w_dist(w, foe) / 185.2
        p = phrase(w, style, foe, olds)
        if p:
            todo = []
            if m in (0, 12): todo += ["give chase to"]
            if m in (1, 10): todo += ["the glass on"]
            if d < 12 and m % 4 == 2: todo += ["engage"]
            if d < 4 and "hail" not in last: todo += ["hail"]; last["hail"] = 1
            if d < 2.5 and m % 6 == 0: todo += ["lay her aboard:"]
            for v in todo:
                rel = item(w, foe)["relative"]; side = (" to larboard" if "larboard" in rel else " to starboard") if v == "engage" else ""
                t = f"{v} {p}{side}" + (": Strike your colours" if v == "hail" else "")
                if p == "her": t = {"lay her aboard:": "lay her aboard", "the glass on": "make her out", "give chase to": "give chase"}.get(v, t)
                k, e = give(t, foe)
                if k == "asked":  # he says it again in the question's own words for her
                    k, e = give(f"{v} {line(w, foe.name)}{side}", foe)
                    again[0] += 1
                    if k != "foe": again[1] += 1
        if m == 3: give("fire as they bear", foe)
        w.run(60)
    n['second word'], n['second word failed'] = again
    return n, log, w
def w_dist(w, v):
    from freesail.world.geo import bearing_and_distance as bd
    return bd(w.position, v.position)[1]
if __name__ == "__main__":
    scene = sys.argv[1]; styles = sys.argv[2].split(",") if len(sys.argv) > 2 else STYLES
    for s in styles:
        n, log, w = fight(scene, s, int(os.environ.get("MIN", "45")), True)
        print(f"== {scene} | {s} | {n}"); 
        for l in log: print("    ", *l, sep=" | ")
        print("     end:", truth(w)[:500]); sys.stdout.flush()
