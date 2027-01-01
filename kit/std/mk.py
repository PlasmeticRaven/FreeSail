import re,collections,sys
S='/KIT/p147/std/'
def rd(f):
    d=collections.OrderedDict()
    for l in open(S+f):
        m=re.match(r'(\S+) (fair|beam) (-?\d+) (.*)',l)
        if not m: continue
        r=m[4]; t=re.search(r'(\d+) min',r); g=re.search(r"\['(?:ward|dships)?,? ?(.*)",r)
        if 'AGROUND' in r: k='aground '+t[1]
        elif r.startswith('out'): k='out '+t[1]
        elif r.startswith('waits'): k='waits'
        elif r.startswith('still'): k='under way'
        elif r.startswith('lost'): k='-'
        else: k='?'+r[:20]
        d.setdefault(m[1],{})[m[2]]=(k,'schooner' if 'schooner' in r else 'frigate')
    return d
a,b=rd(sys.argv[1]),rd(sys.argv[2])
c=lambda d:collections.Counter(re.sub(r' \d+','',v[0]) for p in d.values() for v in p.values())
print(sys.argv[3] if len(sys.argv)>3 else '')
print('| | out | waits at anchor for the tide or the wind | still under way | aground | lost before he had her |\n|---|---|---|---|---|---|')
for n,d in (('the trunk',a),('now',b)): x=c(d); print(f"| {n} | {x['out']} | {x['waits']} | {x['under way']} | {x['aground']} | {x['-']} |")
print('\n| port | fair, the trunk | fair, now | beam, the trunk | beam, now |\n|---|---|---|---|---|')
for p in sorted(a):
    f=lambda d,w:(d.get(p,{}).get(w) or ('?',''))[0]; same=f(a,'fair')==f(b,'fair') and f(a,'beam')==f(b,'beam')
    cell=lambda o,n:(o,'same' if o==n else n)
    x=cell(f(a,'fair'),f(b,'fair'))+cell(f(a,'beam'),f(b,'beam')); print(f'| {p} | '+' | '.join(x)+' |')
