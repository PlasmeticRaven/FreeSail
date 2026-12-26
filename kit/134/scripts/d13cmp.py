"""The 13 shipped days: 24 h on the guard (day8c json) beside the first 24 h of 404's 36 h logs (daylog)."""
import json,gzip,glob,os,collections,sys
S='/tmp/claude-0/s/216819874483/scratchpad/'
for p in sorted(glob.glob(S+'d13_new/*.json')):
    n=os.path.basename(p)[:-5]
    d=json.load(open(p)); T=86400
    new=[(int(e[0]),e[1],e[4]) for e in d['log'] if e[0]<=T]
    old=[]
    for l in gzip.open(S+f'dl_404/{n}.log.gz','rt').read().splitlines():
        t,imp,k,tx=l.split(' ',3)
        if int(t)<=T: old.append((int(t),k,tx))
    same=new==old
    i=next((i for i,(a,b) in enumerate(zip(old,new)) if a!=b),None)
    ag=lambda L:[t for t,k,x in L if 'ground' in k and ('aground' in k or 'takes the ground' in x)]
    print(n,'lines',len(old),'->',len(new),'SAME' if same else f'parts at {old[i][0] if i is not None else "end"}', 'aground',ag(old),'->',ag(new))
    if not same and i is not None:
        co,cn=collections.Counter(old),collections.Counter(new)
        for t,q in (('-',sorted((co-cn).elements())),('+',sorted((cn-co).elements()))):
            for s in q[:int(sys.argv[1]) if len(sys.argv)>1 else 6]: print('   ',t,s[0],s[1],s[2][:170])
            print('   ',t,len(q),'in all')
