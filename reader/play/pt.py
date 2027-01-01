import glob,re,os
S="/tmp/claude-0/s/268865888708/scratchpad/po/"
seen=sorted({os.path.basename(f).rsplit("-",1)[0] for f in glob.glob(S+"*.txt")})
for s in seen:
    for t in ("trunk","hash"):
        try: b=open(f"{S}{s}-{t}.txt").read()
        except FileNotFoundError: continue
        for m in re.finditer(r"==(\S+) (\w+) to tick (\d+) of (\d+) \| .*?fixes (\(.*?\)) bearings (\(.*?\)) casts (\(.*?\)) trims (\(.*?\)) \| states (\d+).*\n   fired: (.*)\n   ends: (.*)",b):
            ends=re.sub(r"\('?|'\)?","",m[11])[:190]
            lead=re.search(r"'the lead in pilot water': (\d+)",m[10]); print(f"{s:9} {m[2]:8} {t:5} {int(m[3])/3600:4.1f}h fix{m[5]:9} brg{m[6]:9} cast{m[7]:9} trim{m[8]:9} st{m[9]:4} leadorders {lead[1] if lead else 0:3} | {ends}")
