import glob,re
def k(f):
    try: s=open(f).read()
    except: return None
    if 'best bower' not in s: return None
    return [re.search(r'struck at ([^,]*)',l)[1]+(' aft' if 'ground aft' in l else '') for l in s.splitlines() if l.startswith('! ') and 'taken the ground' in l]
for pat in('b/lp','b/or','c/e'):
    fs=sorted(glob.glob(pat+'*.yaml'))
    for f in fs:
        r={t:k(f[:-4]+t) for t in('a0','gc','gd','ge')}
        m='' if not(r['ge'] and (r['a0']==[] or r['gc']==[])) else '  <<<'
        print(f[2:-5].ljust(14),' | '.join(t+': '+('-' if v is None else '; '.join(v) or 'free') for t,v in r.items()),m)
    print(pat,len(fs),{t:sum(bool(k(f[:-4]+t)) for f in fs) for t in('a0','gc','gd','ge')})
