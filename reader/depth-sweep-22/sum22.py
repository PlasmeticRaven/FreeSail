# the eighteen at each road: the kit's six (captains.txt) and my twelve (out22/cap-*), ashore at the old mark and at the new
import glob,re,collections,os
six=collections.defaultdict(lambda:[0,0,0]); sec=0
for l in open('kit22/s3/captains.txt'):
    if l.startswith('## '): sec+=1
    if sec>1: break
    if ' | ' in l and not l.startswith('#'):
        k=l.split()[0]; p=re.split(r' \| (?=AGROUND|time|at anchor|at sea|gone)',l)
        assert len(p)==3,l
        six[k][0]+=1; six[k][1]+=p[1].startswith('AGROUND'); six[k][2]+=p[2].startswith('AGROUND')
T=collections.defaultdict(dict)
for f in glob.glob('out22/cap-?22-*.txt'):
    n=os.path.basename(f)[4:-4]; t,r=n.split('-',1)
    L=[l for l in open(f) if l.startswith('## ')]
    m=re.match(r'(.*)-(merchant-brig|frigate-36|seventy-four|topsail-schooner)-(\d+)-(\d+)$',r)
    T[m[1]][(m[2],m[3],m[4]),'o' if t=='b22' else 'n']=L[-1] if L else None
for k in sorted(T):
    D=T[k]; ks=sorted({a for a,_ in D if a[0] in('topsail-schooner','seventy-four') or a[2]=='16'})
    miss=[a for a in ks for s in 'on' if D.get((a,s)) is None]
    o=[a for a in ks if 'AGROUND' in (D[a,'o'] or '')]; n=[a for a in ks if 'AGROUND' in (D[a,'n'] or '')]
    s=six[k]; O,N=s[1]+len(o),s[2]+len(n)
    print(f"{k:28} six {s[1]}->{s[2]}  twelve({len(ks)}) {len(o)}->{len(n)}  eighteen {O}->{N}",'<<< WORSE' if N>O else '', 'MISSING %s'%miss if miss else '')
    if N>O:
        for a in ks:
            if (a in o)!=(a in n): print('     ',a,'\n        old',D[a,'o'][3:].split('|',1)[1][:150],'\n        new',D[a,'n'][3:].split('|',1)[1][:150])
