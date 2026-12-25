"""Every intent the game writes itself, over every port, good, ground and station of every shipped scenario's world: which does the grammar not read?"""
import glob, sys, time, collections
from freesail.world.scenarios import load_scenario, make_scenario_world
from freesail.world.captains import read_intent, load_doctrine
bad = collections.defaultdict(set); n = collections.Counter(); seen = set()
for f in sorted(glob.glob("data/scenarios/*.yaml")):
    sc = f.split("/")[-1][:-5]
    try: sf = load_scenario(f)
    except Exception as e: print(sc, "not loaded", e); continue
    s = sf.scenario if hasattr(sf, "scenario") else None
    if s is None: s = sf
    key = (getattr(s, "region", None), tuple(getattr(s, "ports", []) or []), str(getattr(s,"business",None)))
    if key in seen and key[0] is not None: continue
    seen.add(key)
    try: w = make_scenario_world(sf, seed=None)
    except Exception as e: print(sc, "no world", repr(e)[:200]); continue
    ports = getattr(w, "ports", None); table = dict(getattr(ports, "ports", None) or {})
    def t(form, words):
        n[form] += 1
        try:
            i = read_intent(w, words)
            if form == "trade" and not (i.tons and i.cargo): bad[form].add((sc, words, "read without tons"))
            return i
        except ValueError as e: bad[form].add((sc, words, str(e)[:90]))
    P = list(table.values())
    for p in P:
        i = t("carry the prize", f"carry the prize to {p.name}")
        if i and i.destination != p.id: bad["carry the prize"].add((sc, p.name, "reads as " + i.destination))
        for form in ("bound for", "run home to"):
            for name in (p.name, p.id):
                i = t(form, f"{form} {name}")
                if i and i.destination != p.id: bad[form].add((sc, name, "reads as " + i.destination))
        t("blockade", f"blockade {p.name}"); t("blockade", f"blockade {p.name} within 6 miles")
        for b in P:
            if b is p: continue
            t("convoy", f"convoy the trade from {p.name} to {b.name}")
            for g in p.market.goods:
                if g not in b.market.goods: continue
                for tons in (30.0, 47.0, 120.0):
                    i = t("trade", f"trade {tons:g} tons of {g} from {p.name} to {b.name}")
                    if i and (i.origin, i.destination, i.tons, i.cargo.lower()) != (p.id, b.id, tons, g.lower()): bad["trade"].add((sc, f"{g} {p.name} {b.name}", f"reads as {i.origin} {i.destination} {i.tons} {i.cargo}"))
    chart = getattr(w, "chart", None)
    try:
        from freesail.world import fishing
        gr = list(fishing.grounds(w))
    except Exception as e: gr = []; print(sc, "grounds", e)
    for g in gr:
        for p in P: t("fish", f"fish on {g.name} for 20 hours from {p.name}")
    bz = getattr(w, "business", None)
    if bz is not None and hasattr(bz, "intents_for"):
        for nat in ("britain","france","spain","united-states","denmark","netherlands","portugal"):
            for words in bz.intents_for(nat, None if not P else P[0]): t("intents_for", words)
    print(sc, "ports", len(P), "grounds", len(gr), "features", len(getattr(chart, "features", None) or []), flush=True)
print(dict(n)); print('RAISED', {k: collections.Counter((x[0], x[2]) for x in v if not x[2].startswith('reads')).most_common(12) for k,v in bad.items()}); print('MISREAD', {k: collections.Counter((x[0], x[2] if k!='trade' else x[1].split(' ')[-1]) for x in v if x[2].startswith('reads')).most_common(12) for k,v in bad.items()})
