"""rep.py 2|3 PUTBACK.. : the batch's section with each road's captains out of the logs, the marks put back taken out of the table."""
import sys,re; S='/KIT/sweep3/'; n,back=sys.argv[1],set(sys.argv[2:])
def rd(f):
    R={}
    try: L=open(S+f)
    except OSError: return R
    for l in L:
        m=re.match(r"## \S+ in (\S+) (\S+) w(\d+) h(\d+) \| (.*?) at minute",l)
        if m: R[(m[1],m[2],m[3],m[4])]=m[5]=='AGROUND'
    return R
a,b,ma,mb=map(rd,('cap-old.txt','cap-new.txt','more-old.txt','more-new.txt'))
def lost(k):
    A=[v for x,v in a.items() if x[0]==k]; B=[v for x,v in b.items() if x[0]==k]; t=f"{sum(A) if len(A)==6 else '??'}, {sum(B) if len(B)==6 else '??'}"
    A2=[v for x,v in ma.items() if x[0]==k]; B2=[v for x,v in mb.items() if x[0]==k]
    if A2 or B2: t=f"{sum(A)+sum(A2) if len(A2)==12 else '??'}, {sum(B)+sum(B2) if len(B2)==12 else '??'} of 18"
    return t
N={'Le Havre':'le-havre','Porto Farina':'porto-farina','Alderney':'alderney','Ivica':'ivica','La Rochelle':'la-rochelle','Maddalena':'maddalena','St Paul':'st-pauls-bay','Tabarka':'tabarka','Bizerta':'bizerta','Dunkirk':'dunkirk','La Goletta':'la-goletta','Naples':'naples','Reggio':'reggio','St Peter Port':'st-peter-port','Almería':'almeria','Tarifa':'tarifa','Trapani':'trapani','Gaeta':'gaeta','Angra':'angra','Girgenti':'girgenti','Leghorn':'leghorn','Licata':'licata','San Fiorenzo':'san-fiorenzo','Horta':'horta','Le Palais':'le-palais','Lagos':'lagos','Carloforte':'carloforte','Tangier':'tangier'}
out=[]
for l in open(S+f'rep{n}.md',encoding='utf-8').read().split('\n'):
    if l.startswith('| road'): l=l.replace('| by whose words','| captains lost, of six, before and now | by whose words')
    elif l.startswith('|---'): l+='---|'
    elif l.startswith('| '):
        k=next(v for x,v in N.items() if l[2:].startswith(x))
        if k in back: continue
        c=l.rsplit('| ',1); l=f"{c[0]}| {lost(k)} | {c[1]}"
    out.append(l)
print('\n'.join(out))
tot=lambda R,ks: sum(v for x,v in R.items() if x[0] in ks)
