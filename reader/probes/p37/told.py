"""V37 (b): what a model is told with a picture, from every place, of every sail and mark in sight, beside
what the deck may know: the master's bearing, the sail's own name for the deck, the lookout's estimate.
A stand-in canvas; reads and prints. Run from a tree's root."""
import math, re, sys
sys.path[:0] = ["tests", "."]
from test_picture_gl import _Kept, _sees, MILE, P
from freesail.ui.painter import ORBIT, Painter
from freesail.agents import tools
from freesail.api import queries, readings
from freesail.api import sail_keys
OTH = [("merchant brig", 40.0, 1300.0), ("frigate", 200.0, 9 * MILE), ("xebec", 330.0, 4 * MILE), ("cutter", 120.0, 700.0), ("frigate", 75.0, 13 * MILE)]
places = [("quarterdeck", "come on deck", "captain"), ("deck", "go to the deck", "captain"), ("tops", "go aloft", "captain"), ("masthead", "", "lookout")]
SAFE = re.compile(r"^What is seen from her (deck|forecastle|fore top|main top|masthead), looking (at (?P<n>[^,]+), )?(to leeward, )?(ahead|astern|to starboard|to larboard|\d+ degrees from the bow to (starboard|larboard))(, through the glass \((8|20) times\))?, at .+?: a picture")
odd = 0; seen = set()
for ship in sys.argv[1:] or ["frigate-36", "topsail-schooner", "cutter"]:
    w = _sees(ship + ".yaml", OTH); w.run(60)
    kept = _Kept(); P.set_painter(w, Painter(canvas=kept, gl=True, orbit=ORBIT))
    print("==", ship, w.ship.name)
    things = list(w.lookout.sightings)[:14]
    for place, order, st in places:
        if order:
            e = w.submit(order); w.run(2)
            if e.kind == "order.rejected": print("  ", order, "->", e.text); 
        for s in things:
            v = w.lookout._vessel(w, s) if s.seen_as == "sail" else None
            name = w.lookout.sail_name(s.feature.id) if v is not None else s.feature.name
            key = sail_keys.key_of(w, v.id) if v is not None else name
            for args in ({"focused_on": key}, {"focused_on": key, "orbit": "yes"}):
                got = tools.call(w, st, "ship_view", args); words = got["words"] if isinstance(got, dict) else got
                ok = SAFE.match(words) if "orbit" not in args else None
                true = {str(x) for x in ([v.name, v.id] if v is not None else []) if x and str(x) not in name}
                leak = [t for t in true if re.search(rf"\b{re.escape(t)}\b", words)]
                nums = re.findall(r"\d+\.\d+|\[", words.split(": a picture")[0])
                if ("orbit" not in args and not ok) or leak or nums: odd += 1; print("   ODD", place, args, leak, nums, words[:300])
                if "orbit" not in args and (place, key) not in seen:
                    seen.add((place, key)); r = readings.REGISTRY
                    b = w.submit(f"take a bearing of {name}") if False else None
                    try: br = readings._bearing_of(w, name)
                    except Exception as x: br = None
                    rel = None if br is None else (math.degrees(br) - math.degrees(float(w.ship.heading))) % 360
                    print("  ", place, "|", words.split(", at ")[0], "| deck's own bearing, from the bow:", None if rel is None else round(rel, 1), "| true name", v and v.name)
        got = tools.call(w, st, "ship_view", {}); print("   nothing more:", (got["words"] if isinstance(got, dict) else got)[:110])
    for bad in ("the Victory", "xebec", OTH[1][0], "the merchantman", "B1"):
        got = tools.call(w, "captain", "ship_view", {"focused_on": bad}); print("  name", bad, "->", (got["words"] if isinstance(got, dict) else got)[:140])
    for v in w.vessels.vessels:
        got = tools.call(w, "captain", "ship_view", {"focused_on": v.name}); print("  true name", v.name, "deck has:", w.lookout.sail_name(v.id) if hasattr(w.lookout,"sail_name") else None, "->", (got["words"] if isinstance(got, dict) else got)[:120])
print("odd", odd)
