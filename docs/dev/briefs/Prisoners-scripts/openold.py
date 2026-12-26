from scene import *

for p in sorted(Path(sys.argv[1]).glob("r*.json")):
    if "checkpoint" in p.name:
        continue
    g, r = replay.load_report(p, ship_factory)
    y = g.vessels.find("X").crew
    print("==", p.name, r.how, m(y))
    [print("   :", l) for l in r.words]
