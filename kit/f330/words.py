import sys,os,re,yaml,glob; root="/home/user/wt-h2"; sys.path.insert(0,root); os.chdir(root)
from freesail.world.chart import load_chart
from freesail import units
c=load_chart("atlantic-east")
U=r"(?:cables?(?:'s|s')?(?: length)?|musket|musquet|pistol|gun-?shot|stone'?s throw|ship'?s length|boat'?s length|oars?'? length|fathoms (?:off|from|distance|of)|toesas|toises|yards|paces)"
pat=re.compile(r"[^.;:]*\b"+U+r"\b[^.;:]*",re.I)
n=0
print("### the dangers' own words")
for f in sorted(c.features.values(),key=lambda f:f.id):
    if not (f.is_ground and f.head_above_datum_m() is not None): continue
    m=[x.strip() for x in pat.findall(f.says or "")]
    if m: n+=1; print("%-28s own %4d reach %4d | %s"%(f.id,f.extent_m,max(f.extent_m,units.CABLE)," || ".join(m)[:330]))
print(n)
print("### the ports' words")
for p in sorted(glob.glob("data/ports/*.yaml")):
    d=yaml.safe_load(open(p,encoding="utf-8")); w=((d.get("pilot") or {}).get("words") or {}) if isinstance(d,dict) and isinstance(d.get("pilot"),dict) else {}
    for k in ("channel","marks","anchorage"):
        for x in pat.findall(str(w.get(k) or "")): print("%-16s %-9s %s"%(os.path.basename(p)[:-5],k,x.strip()[:300]))
