"""The drowned-ground table from drowned-all/<region>.json: by region and box, then each body
of SIZE cells or more (and every body holding a feature), with the measure's reading."""
import json, glob, sys, os, math

P = "/scratch/p147/drowned-all/"
SIZE = int(sys.argv[1]) if len(sys.argv) > 1 else 200
CELL_M2 = 15.4 * 15.4 * 0.7  # a level-3 cell, about 166 m² at 45 N


def reading(r):
    n = r["cells"]
    nat, hi = r["natural5_cells"], r["high5_cells"]
    if nat >= 0.25 * n and nat >= 50:
        if r["elongation"] >= 4.0 and r["touches_chart_land"]:
            return "shore strip: the chart's coast drawn inside high land"
        return "old high ground: a head or island the chart lost"
    if r["elongation"] >= 4.0 and nat < 0.1 * n:
        return "line-shaped: a mole, quay or breakwater?"
    if hi < 0.1 * n:
        return "low ground: a sheet needed, or the model's error"
    return "mixed: high ground thin or patchy (roofs, quays?)"


regions = sorted(glob.glob(P + "*.json"))
SC = json.load(open("/scratch/p147/scen-by-region.json"))
out = []
tot_cells = tot_bodies = 0
by_region = []
big = []
for f in regions:
    d = json.load(open(f))
    rows = d["rows"]
    reg = d["region"]
    cells = sum(r["cells"] for r in rows)
    tiles = sorted({t for r in rows for t in r["tiles"]})
    mtiles = sorted({t for r in rows if r["marks_in_body"] for t in r["tiles"]})
    firsts = [r for r in rows if reading(r).startswith(("shore strip", "old high ground"))]
    acells = sum(r["cells"] for r in firsts)
    atiles = sorted({t for r in firsts for t in r["tiles"]})
    mcells = sum(r["cells"] for r in rows if r["marks_in_body"])
    models = sorted({m for s in d["summary"].values() for m in s.get("model_tiles", [])})
    missing = sorted({m for s in d["summary"].values() for m in s.get("model_missing", [])})
    by_region.append((reg, len(d["summary"]), len(rows), cells, len(tiles), mcells, len(mtiles), len(models), missing, d["summary"], acells, len(atiles), len(SC.get(reg, []))))
    tot_cells += cells
    tot_bodies += len(rows)
    for r in rows:
        if r["cells"] >= SIZE or r["marks_in_body"]:
            big.append(r)

print(f"# Drowned ground in every region's harbour boxes (bodies of {SIZE} cells or more, and every body holding a feature)\n")
print("| region | boxes | bodies | cells | level-3 tiles | (A) heads, islands and shore strips: cells / tiles | (B) bodies holding a named mark: cells / tiles | shipped scenarios calling there | model tiles read |")
print("|---|---|---|---|---|---|---|---|---|")
TA = TB = 0
for reg, nb, nbod, cells, nt, mc, mt, nm, missing, _, ac, at, ns in by_region:
    TA += ac
    TB += mc
    print(f"| {reg} | {nb} | {nbod} | {cells:,} | {nt} | {ac:,} / {at} | {mc:,} / {mt} | {ns} | {nm}{' (no tile, sea: ' + ', '.join(x.split('_')[4] + '_' + x.split('_')[6] for x in missing) + ')' if missing else ''} |")
print(f"| **all** | | **{tot_bodies:,}** | **{tot_cells:,}** | | **{TA:,}** | **{TB:,}** | | |\n")
print("## By box\n")
print("| region / box | bodies | cells |")
print("|---|---|---|")
for reg, nb, nbod, cells, nt, mc, mt, nm, missing, summ, *_ in by_region:
    for hid, s in summ.items():  # noqa
        print(f"| {reg} / {hid} | {s.get('bodies', '-')} | {s.get('drowned_cells', s.get('note', '-'))} |")
print("\n## The bodies\n")
print("| region / box | body | cells | centre | over the tide (m) | past the shore (m) | high (≥5 m) / of it natural | elongation | touches the chart's land | nearest feature (m) | features in it | the measure's reading |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in sorted(big, key=lambda r: (r["region"], r["patch"], -r["cells"])):
    print(
        f"| {r['region']} / {r['patch']} | {r['body']} | {r['cells']:,} | {r['lat']:.4f} N {abs(r['lon']):.4f} {'W' if r['lon'] < 0 else 'E'} | {r['over_tide_m']} | {r['past_shore_m']} | {r['high5_cells']} / {r['natural5_cells']} | {r['elongation']} | {'yes' if r['touches_chart_land'] else 'no'} | {r['nearest_name']} ({r['nearest_m']}) | {', '.join(r['marks_in_body']) or '-'} | {reading(r)} |"
    )
counts = {}
for r in big:
    counts[reading(r)] = counts.get(reading(r), 0) + 1
print("\nReadings among them:", "; ".join(f"{k}: {v}" for k, v in sorted(counts.items())))
