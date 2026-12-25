import subprocess,sys
from pathlib import Path
S=Path('/scratch/plant')
PL=[
('the sign of a sounding turned','tools/build_charts.py','elevation = above - float(p["depth"]) * unit\n            elif kind == "drying"','elevation = -above - float(p["depth"]) * unit\n            elif kind == "drying"'),
('the sign of a sea patch turned','tools/build_charts.py','elevation = above - float(p["depth"]) * unit\n            else:','elevation = -above - float(p["depth"]) * unit\n            else:'),
('a drying height without the low water','tools/build_charts.py','float(p["drying_height"]) * unit + above','float(p["drying_height"]) * unit'),
('a patch\'s own unit passed over','tools/build_charts.py','unit = UNIT_M[str(p.get("units") or doc.get("units", "fathoms")).lower()]\n            if kind','unit = UNIT_M[str(doc.get("units", "fathoms")).lower()]\n            if kind'),
('the ground laid a row off','tools/build_charts.py','            i = r - row0\n            lo, hi = max(a - col0, 0), min(b - col0, cols - 1)\n            if 0 <= i < rows','            i = r - row0 + 1\n            lo, hi = max(a - col0, 0), min(b - col0, cols - 1)\n            if 0 <= i < rows'),
('the ground never laid','tools/build_charts.py','if level == 3 and not self.no_ground:','if False:'),
('the ground lowers','tools/build_charts.py','np.fmax(out[mask], tide[mask] + GROUND_OVER_TIDE_M)','tide[mask] + GROUND_OVER_TIDE_M'),
('save_tile never rewrites','tools/build_charts.py','if path.exists() and _same_arrays(path, arrays):','if path.exists():'),
('save_tile always rewrites','tools/build_charts.py','if path.exists() and _same_arrays(path, arrays):','if False:'),
('save_tile stops at a damaged tile','tools/build_charts.py','except Exception:  #','except OSError:  #'),
('the seam ignored in the build','tools/build_charts.py','if f"{level}/{tile_name(s, w)}" in taken:','if False:'),
('the seam lists its own region','tools/build_charts.py','        if other == region:\n            continue\n        for level, records','        for level, records'),
('the checksum of nothing','tools/build_charts.py','"bytes": path.stat().st_size, "sha256": sha256_of(path)}','"bytes": path.stat().st_size, "sha256": "0"}'),
('damage sealed','tools/build_charts.py','if t.get("sha256") and now["sha256"] != t["sha256"]:','if False:'),
('the manifest written in place','tools/build_charts.py','        part = path.with_suffix(".part")\n\n        def write','        part = path\n\n        def write'),
('ground past the patch untold','tools/build_charts.py','            n += b - a + 1 - inside','            n += 0'),
('a trim without the joining','tools/marks_ground.py','joined = _flood(high, ashore, eight=False)','joined = high'),
('a trim joined to the model alone','tools/marks_ground.py','ashore = high & ~ins[sl] & np.isfinite(h.el[sl]) & ~h.water[sl]','ashore = high & ~ins[sl]'),
('a body ignoring its west bound','tools/marks_ground.py','got &= h.co >= clip["west"]','pass'),
('a body ignoring its north bound','tools/marks_ground.py','got &= h.cl <= clip["north"]','pass'),
('a body over the sheet\'s sea','tools/marks_ground.py','wet = h.water & (over >= BODY_OVER_TIDE_M) & ~sea','wet = h.water & (over >= BODY_OVER_TIDE_M)'),
('a body not joined to its mark','tools/marks_ground.py','got = _flood(wet, near & wet, eight=True)','got = wet.copy()'),
('a model tile passed over','tools/marks_ground.py','names = sorted(bh.tiles_met(box) - sea)','names = sorted(n for n in bh.tiles_met(box) - sea if (cache / f"{n}.tif").exists())'),
('the chart with the ground taken','tools/marks_ground.py','if spec.get("ground"):','if False:'),
('the beds moved in silence','tools/marks_ground.py','if waters != (doc.get("waters") or []):','if False:'),
('the heights checked by their builder','tools/build_heights.py','{k: v for k, v in spec.items() if k != "heights"}','dict(spec)'),
]
only=sys.argv[1] if len(sys.argv)>1 else ''
for what,f,a,b in PL:
    if only and only not in what: continue
    p=S/f; s=p.read_text()
    if s.count(a)!=1: print('?? ',what,s.count(a)); continue
    p.write_text(s.replace(a,b))
    r=subprocess.run([sys.executable,'-m','pytest','-q','-x','--no-header','-p','no:cacheprovider','--timeout','120','tests/test_chart_tools.py','tests/test_chart_waters.py','-k','7_1018 or 7_1019 or 7_1015 or 7_1014'],cwd=S,capture_output=True,text=True)
    p.write_text(s)
    fail=[x.split('::')[1].split(' ')[0] for x in r.stdout.splitlines() if x.startswith('FAILED')]
    print('caught ' if fail else 'MISSED ',what,'|',fail[0][:80] if fail else r.stdout[-200:])
