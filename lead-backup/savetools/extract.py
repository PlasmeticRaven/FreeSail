# Reads a save AS DATA (json only) and writes plain-text extracts beside nothing of the game's.
# Run with: python -I extract.py <save.json> <outdir>. Reads the save; writes text files in outdir only.
import json, sys, os, re, collections
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
d = json.load(open(src, encoding="utf-8"))
def hms(t):
    t = int(t); return f"{t//3600:3d}h{(t%3600)//60:02d}m{t%60:02d}s"
def w(name, lines):
    with open(os.path.join(out, name), "w", encoding="utf-8") as f:
        for l in lines: f.write(l.rstrip("\n") + "\n")
    return name
def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]
made = []
# 0. the head
head = [f"save: {os.path.basename(src)}", f"end_tick: {d['end_tick']} ({hms(d['end_tick'])} of the game)", f"seed: {d['seed']}", f"builds played under: {d.get('builds')}", f"scenario: {json.dumps(d['scenario'], indent=1)[:6000]}", f"ship_ref: {d.get('ship_ref')}", f"player_in: {d.get('player_in')}", f"followed_body: {d.get('followed_body')}", f"first_ship_foundered: {d.get('first_ship_foundered')}"]
for k in ("standing_orders", "chart_marks", "his_moves", "ships_gone", "stations", "director", "system", "log_end"):
    if k in d: head.append(f"--- {k}: {json.dumps(d[k], indent=1)[:8000]}")
hl = []
for h in d.get("hulls") or []:
    if isinstance(h, dict):
        hl.append("HULL keys=" + str(list(h)[:40]))
        hl.append("  " + json.dumps({k: v for k, v in h.items() if not isinstance(v, (list, dict))})[:1500])
        for k, v in h.items():
            if isinstance(v, (list, dict)): hl.append(f"  {k}: {type(v).__name__}[{len(v)}] {json.dumps(v)[:400]}")
made.append(w("00-head.txt", head)); made.append(w("01-hulls.txt", hl))
# 1. the player's orders and the lines kept among the inputs, in order
il = []
for i, x in enumerate(d["inputs"]):
    if "order" in x: il.append(f"[{x['tick']:>7} {hms(x['tick'])}] ORDER by {x.get('actor')}: {x['order']}")
    else:
        l = x.get("line") or {}
        il.append(f"[{x['tick']:>7} {hms(x['tick'])}] LINE {l.get('severity')} {l.get('kind')}: {l.get('text')}")
made.append(w("10-inputs.txt", il))
made.append(w("11-journal.txt", [f"[{t:>7} {hms(t)}] {a}: {o}" for t, a, o in d["journal"]]))
made.append(w("12-world-orders.txt", [json.dumps(x) for x in d.get("world_orders") or []]))
# 2. the stations' acts
sa = []
for x in d.get("station_acts") or []:
    sa.append(json.dumps(x) if not isinstance(x, dict) else f"[{x.get('tick', '?'):>7}] " + json.dumps({k: v for k, v in x.items() if k != 'tick'}))
made.append(w("20-station-acts.txt", sa))
# 3. each agent: its meta and its transcript
for n, a in enumerate(d.get("agents") or []):
    st = a.get("station"); name = st.get("name") if isinstance(st, dict) else str(st)
    lines = ["META " + json.dumps({k: v for k, v in a.items() if k != "transcript"}, indent=1)]
    for e in a.get("transcript") or []:
        r = e.get("reply") or {}
        calls = "; ".join(f"{c.get('name')}({json.dumps(c.get('args'))})" for c in r.get("calls") or [])
        extra = {k: v for k, v in e.items() if k not in ("tick", "reply", "seq", "after_orders", "after_inputs", "between")}
        lines.append(f"[{e.get('tick'):>7} {hms(e.get('tick') or 0)} seq {e.get('seq')}] CALLS {calls}" + (f" | TEXT {r.get('text')}" if r.get("text") else "") + (f" | {json.dumps(extra)}" if extra else ""))
    made.append(w(f"30-agent-{n}-{slug(name or 'x')}.txt", lines))
# 4. each station's journal
for k, v in (d.get("agent_journals") or {}).items():
    made.append(w(f"40-journal-{slug(k)}.txt", [f"[{x.get('tick'):>7} {hms(x.get('tick') or 0)}] ({x.get('stamp')}) {x.get('kind')}: {x.get('text')}" + ("" if set(x) <= {"tick","stamp","kind","text"} else " | " + json.dumps({a: b for a, b in x.items() if a not in ("tick","stamp","kind","text")})) for x in v]))
for m in made: print(m, os.path.getsize(os.path.join(out, m)))
