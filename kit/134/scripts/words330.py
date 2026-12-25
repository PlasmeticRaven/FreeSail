import re,glob,yaml
rx=re.compile(r"[^.;:]*\b(oar'?s?[ -]length|cables?'?s? ?(length)?|boat'?s length|ship'?s length|yards|fathoms (off|distance|from)|pistol|musket|stone'?s throw|close (to|along|by|under)|berth|steep-to|bold-to)\b[^.;]*",re.I)
import freesail.world.chart as C
n=0
for p in sorted(glob.glob("data/charts/features/*.yaml")):
    d=yaml.safe_load(open(p)) or {}
    for f in (d.get("features") or [] if isinstance(d,dict) else d):
        if isinstance(f,dict) and "lat_deg" in f:
            g=C.Feature.from_dict(f)
            if g.is_ground:
                for m in rx.finditer(g.says or ""):
                    n+=1; print(f"{g.kind:6s} {g.extent_m:5.0f} {g.name}: ...{m.group(0).strip()[:220]}")
print(n)
