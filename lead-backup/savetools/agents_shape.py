# Reads a save AS DATA and prints the shape of its agents, journals and inputs. python -I. Reads and prints only.
import json, sys, collections
d = json.load(open(sys.argv[1], encoding="utf-8"))
print("builds:", d.get("builds"))
print("keys:", list(d))
for a in d["agents"]:
    t = a.get("transcript") or []
    print("AGENT", {k: (v if not isinstance(v, (list, dict)) else f"{type(v).__name__}[{len(v)}]") for k, v in a.items()})
    if t:
        print("  transcript[0] keys:", list(t[0]) if isinstance(t[0], dict) else type(t[0]))
        print("  transcript[0]:", json.dumps(t[0])[:700])
        print("  transcript[-1]:", json.dumps(t[-1])[:500])
        print("  roles:", collections.Counter((x.get("role") if isinstance(x, dict) else "?") for x in t))
        print("  chars:", sum(len(json.dumps(x)) for x in t))
for k, v in d["agent_journals"].items():
    print("JOURNAL", repr(k), len(v), json.dumps(v[0])[:300] if v else "")
print("journal[0..2]:", d["journal"][:3])
print("inputs sample:", d["inputs"][:3], d["inputs"][-2:])
print("actors:", collections.Counter(i.get("actor", "line") for i in d["inputs"]))
for k in d:
    if k not in ("agents", "agent_journals", "journal", "inputs", "scenario"):
        v = d[k]
        print("TOP", k, (f"{type(v).__name__}[{len(v)}]" if isinstance(v, (list, dict)) else repr(v)[:100]))
