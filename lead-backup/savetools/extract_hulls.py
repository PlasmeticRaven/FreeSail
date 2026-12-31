# Reads a save AS DATA and writes the OTHER SHIPS' stations (hulls[].agents and their journals) as text.
# Run with python -I extract_hulls.py <save.json> <outdir>. Reads the save; writes text in outdir only.
import json, sys, os, re
src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding="utf-8"))
def hms(t):
    t = int(t or 0); return f"{t//3600:3d}h{(t%3600)//60:02d}m{t%60:02d}s"
def slug(s): return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")[:50]
def w(name, lines):
    with open(os.path.join(out, name), "w", encoding="utf-8") as f:
        for l in lines: f.write(str(l).rstrip("\n") + "\n")
    print(name, os.path.getsize(os.path.join(out, name)))
for i, h in enumerate(d.get("hulls") or []):
    if not isinstance(h, dict): continue
    hn = h.get("name") or h.get("ship_name") or h.get("id") or i
    print("HULL", i, hn, "keys:", [k for k in h if isinstance(h[k], (list, dict))][:30])
    for n, a in enumerate(h.get("agents") or []):
        st = a.get("station"); name = st.get("name") if isinstance(st, dict) else str(st)
        lines = ["META " + json.dumps({k: v for k, v in a.items() if k != "transcript"}, indent=1)]
        for e in a.get("transcript") or []:
            r = e.get("reply") or {}
            calls = "; ".join(f"{c.get('name')}({json.dumps(c.get('args'))})" for c in r.get("calls") or [])
            lines.append(f"[{e.get('tick'):>7} {hms(e.get('tick'))} seq {e.get('seq')}] CALLS {calls}" + (f" | TEXT {r.get('text')}" if r.get("text") else ""))
        w(f"35-hull-{i}-{slug(hn)}-agent-{n}-{slug(name)}.txt", lines)
    for k, v in (h.get("agent_journals") or {}).items():
        w(f"45-hull-{i}-{slug(hn)}-journal-{slug(k)}.txt", [f"[{x.get('tick'):>7} {hms(x.get('tick'))}] ({x.get('stamp')}) {x.get('kind')}: {x.get('text')}" for x in v])
