import json,glob,collections
O='SCRATCH/out31/'; T=collections.defaultdict(lambda:[0]*5); n=m=z=0; asked=[0,0]; L=[]
for f in sorted(glob.glob(O+'g2-*.json')):
    b=json.load(open(f)); a=json.load(open(f.replace('/g2-','/g0-'))); same=a['hulls']==b['hulls'] and a['state']==b['state'] and a['tick']==b['tick']; n+=same; z+=not same
    if not same: print('PARTS',b['name'])
    if b['most']>=2: m+=1
    asked=[x+y for x,y in zip(asked,b['asked'])]; L+=[l for l in b['lost'] if l[1]==0]
    for k,v in b['T'].items(): T[k]=[x+y for x,y in zip(T[k],v)]
print('same',n,'part',z,'with two sails or more',m,'asked',asked); [print(l) for l in L[:8]]
F=[0]*5; O_=[0]*5
for k,v in sorted(T.items()):
    print(f'{k:32} n {v[0]:5} old right {v[1]:5} new right {v[2]:5} lost {v[3]:4} gained {v[4]:4}')
