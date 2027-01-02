# ruff: noqa
"""The convoy day old beside new: argv: folder of the trunk's run, folder of the new."""
import gzip, json, sys
J = lambda p: [json.loads(x) for x in gzip.open(p, "rt")]
for f in sys.argv[1:]:
    d = f + "/d/convoy-station/"; r = json.load(open(d + "rules.json")); t = J(d + "rules.truth.jsonl.gz"); l = J(d + "rules.jsonl.gz")
    print("#####", f.rsplit("/", 1)[-1], {k: (v if not isinstance(v, dict) else {a: b for a, b in v.items() if a in ("n", "minutes_out", "of", "value")}) for k, v in r.items() if k in ("measures",)} or ""); print(json.dumps(r.get("measures"))[:1500]); print(t[0].keys() if isinstance(t[0], dict) else t[0], len(t)); print(str(t[60])[:900])
    print("signal lines:"); [print("  ", x.get("tick"), x.get("kind"), str(x.get("text"))[:260]) for x in l if "signal" in str(x.get("kind")) or "make more sail" in str(x.get("text"))][:14]
