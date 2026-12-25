import sys,re
src=open("/tmp/claude-0/s/090418368502/scratchpad/p147/f352/sheet.py").read()
rows=[l.split("|") for l in open("/tmp/claude-0/s/090418368502/scratchpad/p147/f359/roads59.txt") if "|" in l]
want=sys.argv[1].split(","); out=sys.argv[2]; half=sys.argv[3]
txt=""
for r in rows:
    if r[0] in want:
        m=re.search(r"at ([\d.-]+) ([\d.-]+) level",r[6]); txt+=f"== {r[1]}: x\n"+(f"   swing 150: 0 m N: {m[1]} {m[2]}, x\n" if m else "")
open("/tmp/claude-0/s/090418368502/scratchpad/p147/f359/tmp59.txt","w").write(txt)
src=src.replace("p147/f352/place.txt","p147/f359/tmp59.txt").replace("/home/user/wt-h2","/home/user/wt-roads")
sys.argv=["sheet",out,half,",".join(r[1] for r in rows if r[0] in want),"80","350"]
exec(src)
