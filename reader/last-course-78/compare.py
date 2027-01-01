"""compare.py TRUNK.json.. -- HERE.json..: the same games on both trees, where they end otherwise,
and here the games in which the last course accepted is not the one she steers."""
import json
import sys

from play import DEG

i = sys.argv.index("--")
a = [g for f in sys.argv[1:i] for g in json.load(open(f))]
b = [g for f in sys.argv[i + 1:] for g in json.load(open(f))]
pairs = list(zip(a, b, strict=True))


def on_last(g):
    last = next((s for s in reversed(g["said"]) if s[2] in ("helm.order", "helm.set")), None)
    if last is None or not last[1].startswith("steer ") or last is not g["said"][-1]:
        return None
    want = DEG[last[1][6:]]
    if g["mode"] == "heading":
        return abs((g["target"] - want + 180) % 360 - 180) < 3
    lies = abs((want - g["wind"] + 180) % 360 - 180)
    side = "larboard" if (want - g["wind"]) % 360 < 180 else "starboard"
    return g["mode"] == "full_and_by" and lies < 70 and g["tack"] == side


n = dict(games=len(pairs))
for x, y in pairs:
    assert x["orders"] == y["orders"]
    for who, g in (("trunk", x), ("here", y)):
        if "error" in g:
            n[who + " error"] = n.get(who + " error", 0) + 1
            continue
        n[who + " aground"] = n.get(who + " aground", 0) + g["aground"]
        k = on_last(g)
        if k is False and not g["aground"] and g["held"] is None:
            n[who + " off"] = n.get(who + " off", 0) + 1
        elif k is False and g["held"] is not None:
            n[who + " held still"] = n.get(who + " held still", 0) + 1
    if "error" in y:
        print("ERROR", y["g"], y["orders"], y["error"][-400:])
        continue
    if "error" in x:
        continue
    flag = []
    if y["aground"] and not x["aground"]:
        flag.append("ASHORE HERE ALONE")
    if x["aground"] and not y["aground"]:
        flag.append("ashore on the trunk alone")
    if on_last(y) is False and not y["aground"]:
        flag.append("OFF HERE" + (", trunk too" if on_last(x) is False else ", TRUNK RIGHT"))
    if flag:
        print(y["g"], flag, y["where"], y["ship"], f"wind {y['wind']} {y['kn']}", y["aweigh"], y["work"],
              y["orders"], "| trunk", x["mode"], x["target"], x["ground_s"], "| here", y["mode"],
              y["target"], y["head"], y["kn"], y["ground_s"], y["held"], y["work"])
        if "-v" in sys.argv[0:1] or y["aground"] and not x["aground"] or "OFF" in str(flag):
            for s in y["said"]:
                print("      >", s[0], s[1], "|", s[3][-200:])
            for e in y["log"]:
                if e[1] not in ("helm.order", "ship.aback"):
                    print("       ", e[0], e[1], e[2][:170])
print(n)
