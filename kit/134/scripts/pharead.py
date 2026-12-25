import json,sys,collections
S="/scratch/"
for tag in sys.argv[1:]:
    try: R=[json.loads(l) for l in open(f"{S}pha_{tag}.jsonl")]
    except FileNotFoundError: continue
    D={r["seed"]:r for r in R}; print("==",tag,len(D),"prize",collections.Counter(r.get("prize_ends","gone")+(" (struck)" if r.get("prize_aground") else "") for r in D.values()),"Amazon",collections.Counter(r["amazon_ends"]+(" (struck)" if r.get("amazon_aground") else "") for r in D.values()))
    for r in D.values(): print(r["seed"],"prize",r.get("prize_ends"),r.get("prize_anchored"),r.get("prize_aground"),r.get("prize_off_road_nm"),r.get("prize_depth"),"lost" if r.get("prize_lost") or r.get("prize_gone") else "","| Amazon",r["amazon_ends"],r.get("amazon_anchored"),r.get("amazon_aground"),r["amazon_off_road_nm"],"| said",len(r["said"]))
