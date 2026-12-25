import re,sys; S='/KIT/sweep3/'
from collections import defaultdict
def rd(f):
    R={}
    try: L=open(S+f)
    except OSError: return R
    for l in L:
        m=re.match(r"## \S+ in (\S+) (\S+) w(\d+) h\d+ \| (.*?) at minute (\d+) \| anchored (\w+) \| ([\d.]+) nm from the road ([\d.]+) from the anchorage in (-?\d+) fm \| least under her \((-?[\d.]+)",l)
        if m: R[(m[1],m[2][:3],int(m[3]))]=('ASHORE' if m[4]=='AGROUND' else 'in port' if 'in the port' in m[4] else 'off' if m[6]=='True' else 'under way',int(m[5]),float(m[8]),int(m[9]),float(m[10]))
        elif l.startswith('##') or 'Error' in l: print('?',l[:200])
    return R
a,b=rd('cap-old.txt'),rd('cap-new.txt'); P=[]
for k in b:
    if k[0] not in P: P.append(k[0])
sh=defaultdict(int)
for p in P:
    ks=sorted(k for k in b if k[0]==p); o=sum(a.get(k,(0,))[0]=='ASHORE' for k in ks); n=sum(b[k][0]=='ASHORE' for k in ks); have=sum(k in a for k in ks); print(f"{p:28s} new ashore {n} of {len(ks)}; old {o} of {have}", "" if n<=o and have==len(ks) else "<<" if have==len(ks) else "")
    if '-v' in sys.argv or n>o:
        for k in ks: print("     ",k[1:],a.get(k),'->',b[k])
