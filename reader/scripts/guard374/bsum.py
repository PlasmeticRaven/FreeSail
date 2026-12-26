import glob,re,os
print('%-14s| %-50s| %s'%('run','trunk','guard'))
def d(f):
    if not os.path.exists(f): return '-'
    s=open(f).read(); L=[l for l in s.splitlines() if l.startswith('! ') and 'taken the ground' in l]
    k=[(re.search(r'\((\d\d:\d\d)\)',l) or [0,'?'])[1]+' '+re.search(r'struck at ([^,]*)',l)[1] for l in L]
    a=re.search(r'best bower, 11 cwt.*?: (.*)',s); c=re.search(r'The captain: .*?; the intent: [^;]*; ([^;]*)',s)
    r=len(set(re.findall(r'\* .*Could not come to an anchor.*',s)))
    return f"{'; '.join(k) or 'never aground'} | {a[1].rstrip('.') if a else 'unfinished'} | {c[1] if c else ''} | failed {r}"
for g in sorted(glob.glob('b/*.gd')): n=g[:-3]; print(n[2:]); print('    T',d(n+'.a0')); print('    G',d(g))
