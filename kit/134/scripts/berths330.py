"""What berth the pilots' own words give each danger (features' says/source, ports' words), and how many sources state a size."""
import glob, yaml, re, collections
K={"rock","ledge","drying"}
unit=r"(?:a|an|one|two|three|four|half|quarter|\d[\d/ ]*)[a-z\- ]{0,24}?(?:cable|fathom|mile|league|yard|vara|toise|pistol|musket|ship'?s length)s?"
berth=re.compile(r"[^.;:]*\b(?:berth|give (?:it|them|her)|not (?:nearer|closer)|pass(?:es|ing)? (?:it )?(?:at|within)|steep.?to|close to)\b[^.;:]*",re.I)
size=re.compile(r"[^.;:]*\b(?:in extent|in length|in breadth|in diameter|long|broad|across|in circumference|in compass)\b[^.;:]*",re.I)
nb=[];ns=[];n=0;un=0
for p in sorted(glob.glob("data/charts/features/*.yaml")):
    for f in (yaml.safe_load(open(p)) or {}).get("features") or []:
        if not(f.get("kind") in K or (f.get("kind")=="island" and f.get("grid_lacks"))): continue
        n+=1; t=str(f.get("source",""))+" . "+str(f.get("says",""))
        b=[m.group(0).strip() for m in berth.finditer(t)]; s=[m.group(0).strip() for m in size.finditer(t)]
        if b: nb.append((f["id"],f.get("extent_m"),b))
        if s: ns.append((f["id"],f.get("extent_m"),s))
        if not f.get("extent_m"): un+=1
print(n,"dangers; unsized",un,"; with a word of berth or steep-to",len(nb),"; with a word of size",len(ns), "unsized with a word of size",sum(1 for x in ns if not x[1]),"unsized with berth words",sum(1 for x in nb if not x[1]))
print("--- UNSIZED, size words"); [print(x[0],"|",x[2][0][:170]) for x in ns if not x[1]]
print("--- BERTH words"); [print(x[0],x[1],"|",x[2][0][:170]) for x in nb]
