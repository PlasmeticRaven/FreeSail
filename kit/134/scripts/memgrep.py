import re,sys
pid=sys.argv[1]; pats=[re.compile(p.encode()) for p in sys.argv[2:]]
seen=set()
mem=open(f'/proc/{pid}/mem','rb',0)
for l in open(f'/proc/{pid}/maps'):
    a,p=l.split()[:2]
    if 'r' not in p or 'vsyscall' in l or 'vvar' in l: continue
    s,e=(int(x,16) for x in a.split('-'))
    try: mem.seek(s); b=mem.read(e-s)
    except Exception: continue
    for pat in pats:
        for m in pat.finditer(b):
            t=b[max(0,m.start()-200):m.end()+900]
            k=m.group()
            if k in seen: continue
            seen.add(k); print('-----',k[:120]); print(t.decode('utf8','replace').replace('\0',' ')[:1100])
