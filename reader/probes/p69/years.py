"""V68: what the drawn entries' own words say of a year after 1805."""
from shot import *; import re,yaml,glob
names=[f for f in CH.features.values() if M._drawn_kind(f) and f.id not in M.UNDRAWN]
print(len(names)); f=names[0]; print([a for a in dir(f) if not a.startswith("_")])
for f in names:
    if f.kind in M.DANGERS_OF or f.kind=="island": continue
    if f.kind=="light" and not(f.lit and f.lit.get("from") and f.lit["from"]<=1805): continue
    t=" ".join(str(getattr(f,a,"") or "") for a in ("words","note","notes","source","sources","text","description","lit","remarks","sailing")); ys=[int(y) for y in re.findall(r"\b(1[89]\d\d)\b",t) if int(y)>1805]
    if ys: print(f.kind,f.id,sorted(set(ys)),"|",t[:260])
