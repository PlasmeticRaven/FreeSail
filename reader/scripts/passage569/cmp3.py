import sys,json,glob,collections
pre=sys.argv[1:]
R={'pkT':{},'g569':{},'g500':{}}
for p in pre:
    for t in R:
        for f in glob.glob(f'{p}.{t}.*'):
            for l in open(f):
                if l.startswith('RES'): d=json.loads(l[4:]); R[t][(d['port'],d['hour'],d['frm'],d['kind'])]=d
                elif l.startswith('ERR'): print(f,l.strip()[:200])
def w(d):
    if 'state' not in d: return d['end']
    e=('GROUND %d'%d['ground'][0][0] if d['ground'] else 'anchored %d'%d['atick'] if d['anchor'] else 'at sea '+d['state'])
    return f"{e:24s} road {d['road']} bear {d['bear']} fix {d['fix']} gap {d['gapfix']}m lead {d['lead']} short {d['shorten']} trim {d['trim']}"
T=collections.defaultdict(lambda:[collections.Counter(),collections.Counter(),collections.Counter()])
for k in sorted(R['pkT']):
    if k in R['g569']:
        c=R['g500'].get(k) or dict(end='LOST (no hull at the end)',ground=[(0,'')],port=k[0])
        a,b=R['pkT'][k],R['g569'][k]; print(k[:3],'\n    trunk',w(a),'\n    569  ',w(b),'\n    500  ',w(c))
        for i,d in enumerate((a,b,c)):
            T[k[0]][i]['ground' if d.get('ground') else 'anchor' if d.get('anchor') else 'sea']+=1
            for q in('bear','fix','lead','trim','shorten'): T[k[0]][i][q]+=d.get(q,0)
for p,x in T.items():
    print(p); [print('    ',n,dict(y)) for n,y in zip(('trunk','569','500'),x)]
